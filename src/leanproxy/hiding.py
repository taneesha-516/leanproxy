"""Find lines an AI rarely needs: passing tests, routine log lines and library trace frames.

These methods lose text, so they are off unless LEAN_ENABLE_METHODS names them, and the full text
is saved first (`store.py`). Each one is pure: lines in, numbers of the lines to hide out. When in
doubt a line is kept.
"""

import re
from collections.abc import Callable, Collection

from leanproxy.store import text_id
from leanproxy.transforms import strip_terminal_noise

MIN_HIDDEN = 10  # lines; below this the note about them is not worth it
KEEP_ENDS = 20  # lines at the start and the end of a log

_PASSED = re.compile(
    r"\S+::[^\s\[]+(\[.*\])? PASSED(\s+\[\s*\d+%\])?"  # pytest -v
    r"|\[gw\d+\]\s+\[\s*\d+%\]\s+PASSED\s+\S+::.*"  # pytest-xdist
    r"|PASSED \S+::.*"  # pytest -rA
    r"|(\S+\.py )?\.+\s+\[\s*\d+%\]"  # pytest, only dots
    r"|\s*[✓✔√]\s(?!.*\d+ failed).*"  # jest, vitest, mocha
    r"|PASS\s+\S+\.[cm]?[jt]sx?(\s.*)?"  # jest, one file
    r"|\s*--- PASS: .*"  # go
    r"|\S.* \.\.\. ok"  # cargo, unittest
    r"|\s*ok \d+\b.*"  # TAP
)
_SUMMARY = re.compile(
    r"^(=.*|[ \t]*((Tests:?|\d+ \w+,)[ \t].*)?)\b\d+ (passed|passing)\b"
    r"|^test result: |^Ran \d+ tests? in |^(ok|FAIL)\s+\S+\s+[\d.]+s|^# pass \d+|^1\.\.\d+\s*$",
    re.MULTILINE,
)
# From here on, a line that looks like a passing test may be the output of a failed one.
_FAILURES = re.compile(r"=+ (FAILURES|ERRORS) =+|failures:")

_STAMP = r"\[?(\d{4}[-/]\d\d[-/]\d\d[T ])?\d\d:\d\d:\d\d\S*"
_LOG_LINE = re.compile(
    rf"({_STAMP}(\s|$)"
    r"|\[?(trace|debug|info|verbose|notice|warn(ing)?|error|fatal|critical)\b[\]: ])",
    re.IGNORECASE,
)
_TROUBLE = re.compile(
    r"err(or|no)?s?\b|error|warn|fail|fatal|crit|except|panic|traceback|denied|refus|reject|time"
    r"d? ?out|cannot|can't|could ?n[o']t|unable|not found|no such|missing|invalid|kill|abort|crash"
    r"|unexpected|assert|segfault|conflict|deprecat|unreachable|corrupt|out of memory|\boom\b"
    r"|retry|exit(ed)? (code|status|with)|\b[45]\d\d\b",
    re.IGNORECASE,
)

_PY_FRAME = re.compile(r'(\s+)File "(.+)", line \d+, in .*')
_PY_LIBRARY = re.compile(
    r"[/\\](site|dist)-packages[/\\]|[/\\]lib[/\\]python\d|^<frozen "
    r"|[/\\](python\d+(-32|-arm64)?|cpython-\d[^/\\]*)[/\\]lib[/\\]",
    re.IGNORECASE,
)
_JS_FRAME = re.compile(r"\s+at (?:.* \()?(.+?):\d+:\d+\)?")
_JS_LIBRARY = re.compile(r"^(node:|internal/)|[/\\]node_modules[/\\]")


def _passing_tests(lines: list[str]) -> set[int]:
    if not _SUMMARY.search("\n".join(lines)):
        return set()
    hidden = set()
    for i, line in enumerate(lines):
        if _FAILURES.fullmatch(line):
            break
        if _PASSED.fullmatch(line):
            hidden.add(i)
    return hidden


def _routine_logs(lines: list[str]) -> set[int]:
    if _SUMMARY.search("\n".join(lines)):  # log lines of a failed test matter
        return set()
    logs = {i for i, line in enumerate(lines) if _LOG_LINE.match(line)}
    if 2 * len(logs) < len(lines):  # not a log
        return set()
    middle = range(KEEP_ENDS, len(lines) - KEEP_ENDS)
    return {i for i in logs if i in middle and not _TROUBLE.search(lines[i])}


def _library_frames(lines: list[str]) -> set[int]:
    hidden = {
        i
        for i, line in enumerate(lines)
        if (frame := _JS_FRAME.fullmatch(line)) and _JS_LIBRARY.search(frame[1])
    }
    if "Traceback (most recent call last):" not in (line.strip() for line in lines):
        return hidden
    i = 0
    while i < len(lines):
        frame = _PY_FRAME.fullmatch(lines[i])
        start, i = i, i + 1
        if not frame:
            continue
        # The source line and the ^^^^ under it are indented deeper than the frame itself.
        while i < len(lines) and (
            lines[i].startswith(frame[1] + " ")
            or lines[i].startswith(frame[1] + "[Previous line repeated")
        ):
            i += 1
        if _PY_LIBRARY.search(frame[2]):
            hidden.update(range(start, i))
    return hidden


HIDERS: dict[str, Callable[[list[str]], set[int]]] = {
    "tests": _passing_tests,
    "logs": _routine_logs,
    "traces": _library_frames,
}


def hide(text: str, methods: Collection[str]) -> str:
    """Replace the lines that `methods` find by one note. Returns `text` if that is not worth it."""
    plain = [line.rstrip("\r") for line in strip_terminal_noise(text).split("\n")]
    hidden: set[int] = set()
    for name, find in HIDERS.items():
        if name in methods:
            hidden |= find(plain)
    if len(hidden) < MIN_HIDDEN:
        return text
    lines = text.split("\n")
    note = f"[leanproxy hid {len(hidden)} lines; full text: leanproxy show {text_id(text)}]"
    lines[min(hidden)] = note
    return "\n".join(x for i, x in enumerate(lines) if i not in hidden or i == min(hidden))
