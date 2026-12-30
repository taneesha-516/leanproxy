"""Text transforms for tool results.

Every function here must be pure: the output depends only on the input. That keeps
earlier turns byte-identical between requests, so provider prompt caches still hit.
Never add time, randomness, counters or "what did we see last request" state.

`new_optimiser` is the one exception: it remembers earlier results of the same request, so
it can point back to them. Make a new one for every request.
"""

import json
import re
from collections.abc import Callable, Collection
from typing import Any

# A JSON string (kept) or a run of JSON whitespace (dropped).
_JSON_STRING_OR_SPACE = re.compile(r'("(?:\\.|[^"\\])*")|[ \t\r\n]+')
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
# A search hit: `src/app.py:12:text` or `C:\app.py:12:text`. Paths with spaces are left alone.
_HIT = re.compile(r"((?:[A-Za-z]:(?=[/\\]))?[^\s:]+):\d+:.*", re.DOTALL)
# The last part of a path must look like a file name, so `2026/12/26T10:42:07` is not a hit.
_FILE_NAME = re.compile(r"[A-Za-z_.]|[^.]+\.[A-Za-z]")
_NUMBERED = re.compile(r"\d+:")
METHODS = ("json", "noise", "repeats", "duplicate", "paths")  # names for LEAN_DISABLE_METHODS
MIN_REPEATS = 4
MIN_DUPLICATE = 500  # characters; below this a pointer saves too little to be worth it


def minify_json(text: str) -> str:
    """Drop whitespace from a JSON object or array without re-serialising its values."""
    stripped = text.strip()
    if not stripped.startswith(("{", "[")):
        return text
    try:
        json.loads(stripped)
    except (ValueError, RecursionError):
        return text
    return _JSON_STRING_OR_SPACE.sub(lambda m: m.group(1) or "", stripped)


def strip_terminal_noise(text: str) -> str:
    """Remove colour codes and progress-bar frames that a terminal would overwrite."""
    text = _ANSI.sub("", text)
    if "\r" not in text:
        return text
    lines = []
    for line in text.split("\n"):
        ending = "\r" if line.endswith("\r") else ""  # keep CRLF line endings
        body = line[: len(line) - len(ending)]
        frames = [frame for frame in body.split("\r") if frame]
        lines.append((frames[-1] if frames else "") + ending)
    return "\n".join(lines)


def collapse_repeats(text: str) -> str:
    """Replace a run of identical lines with one copy and a count."""
    lines = text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        j = i + 1
        while j < len(lines) and lines[j] == lines[i]:
            j += 1
        run = j - i
        marker = f"[previous line repeated {run - 1} more times]"
        saved = (run - 1) * (len(lines[i]) + 1) - (len(marker) + 1)
        if run >= MIN_REPEATS and saved > 0:
            out += [lines[i], marker]
        else:
            out += lines[i:j]
        i = j
    return "\n".join(out)


def group_paths(text: str) -> str:
    """Write a path once above neighbouring search hits in the same file.

    Lossless: `path:` followed by `12:text` lines means `path:12:text` for each of them.
    """
    lines = text.split("\n")
    paths = [_path(line) for line in lines]
    # A line that already looks like `12:text` would seem to belong to the path above it.
    if any(_NUMBERED.match(line) for line in lines):
        return text
    out: list[str] = []
    i = 0
    while i < len(lines):
        path = paths[i]
        j = i + 1
        while path and j < len(lines) and paths[j] == path:
            j += 1
        if j - i > 1:
            out += [f"{path}:", *(line[len(path) + 1 :] for line in lines[i:j])]
        else:
            out.append(lines[i])
        i = j
    return "\n".join(out)


def _path(line: str) -> str:
    """The file a search hit is in, or "" when the line is not a search hit."""
    hit = _HIT.fullmatch(line)
    path = hit.group(1) if hit else ""
    has_separator = any(c in path for c in "/\\.")
    return path if has_separator and _FILE_NAME.match(re.split(r"[/\\]", path)[-1]) else ""


def optimise(text: str, disabled: Collection[str] = ()) -> str:
    """Run all transforms not in `disabled`. Returns the original if nothing got shorter."""
    minified = text if "json" in disabled else minify_json(text)
    if minified != text:
        return minified if len(minified) < len(text) else text
    result = text
    for name, method in (
        ("noise", strip_terminal_noise),
        ("repeats", collapse_repeats),
        ("paths", group_paths),
    ):
        if name not in disabled:
            result = method(result)
    return result if len(result) < len(text) else text


def _provider_may_drop_results(body: dict[str, Any]) -> bool:
    """True if the provider may delete old results itself, leaving a pointer to nothing."""
    if body.get("truncation") == "auto":  # Responses API: drops the oldest items when too long
        return True
    management = body.get("context_management")
    if not management:
        return False
    edits = management.get("edits") if isinstance(management, dict) else None
    if not isinstance(edits, list):
        return True
    return not all(
        isinstance(edit, dict) and str(edit.get("type")).startswith("clear_thinking")
        for edit in edits
    )


def new_optimiser(
    body: dict[str, Any],
    disabled: Collection[str] = (),
    shorten: Callable[[str], str] = lambda text: text,
) -> Callable[[str], str]:
    """Return `optimise` plus the duplicate pointer, for the tool results of one request.

    Call the result on each tool result in order. Each output depends only on that result
    and the ones before it, so adding a turn never changes how earlier turns are sent.
    `shorten` may hide lines first (`hiding.py`); it returns the text itself if it hides nothing.
    """

    def shrink(text: str) -> str:
        lossless = optimise(text, disabled)
        try:
            short = shorten(text)
        except Exception:  # a bug in a method must never stop a request
            return lossless
        return lossless if short is text else min(lossless, optimise(short, disabled), key=len)

    if "duplicate" in disabled or _provider_may_drop_results(body):
        return shrink
    seen: dict[str, str] = {}  # every earlier result -> the same text without outer whitespace

    def transform(text: str) -> str:
        result = shrink(text)
        stripped = result.strip()
        # The pointer names a text by its first and last line, so the model can find it.
        lines = stripped.split("\n")
        start, end = lines[0][:60].strip(), lines[-1][-60:].strip()
        fits = [
            earlier
            for earlier, trimmed in seen.items()
            if trimmed.startswith(start) and trimmed.endswith(end)
        ]
        seen[result] = stripped
        if len(result) >= MIN_DUPLICATE and fits == [result]:  # it fits this text and no other
            return f"[same text as the earlier tool output starting '{start}' and ending '{end}']"
        return result

    return transform
