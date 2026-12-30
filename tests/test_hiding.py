"""Which lines are hidden, and above all: which lines never are."""

from pathlib import Path

import pytest

from leanproxy.hiding import HIDERS, hide
from leanproxy.store import text_id

SAMPLES = Path(__file__).parent.parent / "samples"


def sample(name: str) -> str:
    return (SAMPLES / f"{name}.txt").read_text(encoding="utf-8")


def many(line: str, times: int = 12) -> str:
    return "\n".join(line.format(i) for i in range(times))


def gone(text: str, method: str) -> list[str]:
    """The hidden lines. Also checks the note, and that no other line changed."""
    short = hide(text, {method})
    if short is text:
        return []
    before, after = text.split("\n"), short.split("\n")
    [note] = [line for line in after if line.startswith("[leanproxy hid ")]
    after.remove(note)
    hidden = []
    for line in before:
        if after and line == after[0]:
            after.pop(0)
        else:
            hidden.append(line)
    assert not after
    assert note == (
        f"[leanproxy hid {len(hidden)} lines; full text: leanproxy show {text_id(text)}]"
    )
    return hidden


def test_a_test_run_keeps_every_failure_and_the_summary():
    text = sample("pytest-fail")
    hidden = gone(text, "tests")
    assert len(hidden) == 14 and all(" PASSED " in line for line in hidden)
    assert len(gone(sample("pytest-pass"), "tests")) == 14


@pytest.mark.parametrize(
    ("line", "end"),
    [
        ("tests/a.py::test_{}[a b] PASSED [ 5%]", "=== 1 failed, 12 passed in 1s ==="),
        ("tests/a_{}.py ..... [ 5%]", "=== 60 passed in 1s ==="),
        ("  \u2713 adds {} (2 ms)", "Tests:       1 failed, 12 passed, 13 total"),
        ("  \u2713 adds {}", "  12 passing (9ms)\n  1 failing"),
        ("--- PASS: TestA{} (0.00s)", "FAIL\texample.com/a\t0.01s"),
        ("test a::b{} ... ok", "test result: FAILED. 12 passed; 1 failed"),
        ("test_{} (a.B) ... ok", "Ran 13 tests in 0.1s\n\nFAILED (failures=1)"),
        ("ok {} - adds", "1..13"),
    ],
)
def test_other_test_tools(line, end):
    failed = "FAILED one\nFAIL src/a.test.js\nnot ok 13 - b\ntest x ... FAILED"
    passed = many(line)
    assert gone(f"start\n{passed}\n{failed}\n{end}", "tests") == passed.split("\n")
    assert gone(f"start\n{passed}\n{failed}", "tests") == []  # no summary: unclear


def test_what_a_failed_test_printed_is_kept():
    inner = many("tests/a.py::test_{} PASSED")
    text = f"=== FAILURES ===\n{inner}\n=== 1 failed in 1s ===\n=== 1 passed in 1s ==="
    assert gone(text, "tests") == []


@pytest.mark.parametrize(
    "trouble",
    [
        "INFO ERROR: disk", "INFO request 7 returned 503", "12:00:00 connection refused",
        "WARN slow", "DEBUG retrying", "    at app.py:3", "INFO ModuleNotFoundError", "",
        "INFO process killed", "INFO timed out",
    ],
)  # fmt: skip
def test_a_log_keeps_both_ends_and_all_trouble(trouble):
    lines = [f"INFO step {i} done" for i in range(100)]
    lines[50] = trouble
    assert gone("\n".join(lines), "logs") == lines[20:50] + lines[51:80]


def test_logs_of_real_tools():
    for name in ("build-log", "pip-install"):
        hidden = gone(sample(name), "logs")
        assert len(hidden) > 50 and all(line.startswith("DEBUG ") for line in hidden)


def test_a_log_inside_a_test_run_is_kept():
    text = many("INFO step {}", 100) + "\n=== 1 failed, 1 passed in 1s ==="
    assert gone(text, "logs") == []


def test_a_real_long_trace_keeps_the_message_and_your_own_lines():
    text = sample("stack-trace-long")
    short = hide(text, {"traces"})
    assert len(gone(text, "traces")) == 125
    assert short.count("shop.py") == text.count("shop.py") == 4
    assert "return sum(PRICES[name] for name in basket)" in short
    assert short.endswith("KeyError: 'pear'\n")
    assert "-packages" not in short.split("Traceback")[1]


def test_a_javascript_trace():
    library = many("    at next (/app/node_modules/express/lib/router.js:{}:5)", 9)
    library += "\n    at node:internal/main/run_main_module:23:47"
    own = "TypeError: x is undefined\n    at total (/app/src/shop.js:9:3)"
    assert gone(f"{own}\n{library}\n    at /app/src/index.js:1:1", "traces") == library.split("\n")


@pytest.mark.parametrize("method", HIDERS)
@pytest.mark.parametrize(
    "text",
    [
        "", "short", many("one line of text {}", 200), many("tests/a.py::test_{} PASSED", 5),
        "Exception in thread main\n" + many("\tat org.lib.A.b(A.java:{})", 40),
        sample("stack-trace"), sample("cat-file"), sample("grep-results"), sample("json-api"),
        sample("git-log-diff"), sample("ls-recursive"),
    ],
)  # fmt: skip
def test_short_or_unclear_text_is_unchanged(method, text):
    assert hide(text, {method}) is text


def test_nothing_is_hidden_unless_asked_and_windows_line_ends_work():
    text = sample("pytest-fail")
    assert hide(text, ()) is text
    assert hide(text.replace("\n", "\r\n"), {"tests"}).count("PASSED") == 1
