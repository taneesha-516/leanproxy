"""The published results, and a check that nothing private is in them."""

import json
import re

from bench import COUNTS, ROOT
from task_list import TASKS
from waste import KNOWN

PUBLISHED = ROOT / "benchmarks" / "published.jsonl"
SECRETS = {
    "a key": r"\b(sk-|nvapi-|gh[a-z]_|github_pat_|xox[a-z]-)[\w-]{8,}|\bAKIA[A-Z0-9]{12,}",
    "an email address": r"[\w.+-]+@[\w-]+\.[a-z]{2,}",
    "a path from a computer": r"[A-Za-z]:[\\/]+Users\b"
    r"|(?<![\w.])(/[a-z])?/(home|Users|mnt|root)/\w",
}
_NOTE = r"(timeout|crash|no requests|runner error|never finished|limit|other model|old cache"
_NOTE += r"|no counts|provider error \d{3})"
_MODEL = r"[\w.:-]+(/[\w.:-]+)?"
# A saved run may hold only these texts and numbers. Anything else could be message text.
TEXTS = {
    "id": r"[0-9a-f]{16}",
    "date": r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00",
    "task": "|".join(map(re.escape, TASKS)),
    "setup": r"[a-z][a-z0-9-]*",
    "model": _MODEL,
    "cheap_model": _MODEL,
    "note": rf"({_NOTE}(, {_NOTE})*)?",
    "code": r"unknown|[0-9a-f]{12,40}(-changed)?",
}
NUMBERS = {"cost", "passed", "seconds", "requests", "cheap_requests", "delay_p95_ms", *COUNTS}
KINDS = KNOWN | {"other tool", "test output", "error trace", "long output", "other command"}


def secrets_in(text: str) -> list[str]:
    """What looks private and on which line. Never the text itself."""
    return [
        f"  line {number}: {what}"
        for number, line in enumerate(text.splitlines(), 1)
        for what, pattern in SECRETS.items()
        if re.search(pattern, line)
    ]


def _expected(name: str, value: object) -> bool:
    if name in TEXTS:
        return isinstance(value, str) and re.fullmatch(TEXTS[name], value) is not None
    if name == "tool_chars":
        return isinstance(value, dict) and all(
            kind in KINDS and type(chars) is int for kind, chars in value.items()
        )
    return name in NUMBERS and (value is None or type(value) in (bool, int, float))


def private(lines: str) -> list[str]:
    """Problems in saved runs, one run on each line."""
    out = secrets_in(lines)
    for number, line in enumerate(lines.splitlines(), 1):
        bad = [name for name, value in json.loads(line).items() if not _expected(name, value)]
        # An unknown name could itself be private text.
        shown = sorted({name if name in {*TEXTS, *NUMBERS, "tool_chars"} else "?" for name in bad})
        if shown:
            out.append(f"  line {number}: unexpected {', '.join(shown)}")
    return out
