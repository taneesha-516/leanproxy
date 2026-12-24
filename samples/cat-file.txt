"""Text transforms for tool results.

Every function here must be pure: the output depends only on the input. That keeps
earlier turns byte-identical between requests, so provider prompt caches still hit.
Never add time, randomness, counters or "what did we see last request" state.
"""

import json
import re

# A JSON string (kept) or a run of JSON whitespace (dropped).
_JSON_STRING_OR_SPACE = re.compile(r'("(?:\\.|[^"\\])*")|[ \t\r\n]+')
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
MIN_REPEATS = 4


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


def optimise(text: str) -> str:
    """Run all transforms. Returns the original if nothing got shorter."""
    minified = minify_json(text)
    if minified != text:
        return minified if len(minified) < len(text) else text
    result = collapse_repeats(strip_terminal_noise(text))
    return result if len(result) < len(text) else text
