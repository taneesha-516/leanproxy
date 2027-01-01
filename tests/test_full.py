"""The full comparison's report. Nothing here costs money."""

import bench
import full
import pytest
from task_list import TASKS
from waste import tool_results

FIRST, SECOND = list(TASKS)[:2]


def row(task: str = FIRST, setup: str = "leanproxy", cost: float | None = 0.1, **more) -> dict:
    run = {"id": "x", "date": "2027-01-11T09:00:00+00:00", "model": "m", "passed": True}
    return {**run, "note": "", "task": task, "setup": setup, "cost": cost, **more}


def every(setup: str, cost: float, times: int = 1) -> list[dict]:
    return [row(task, setup, cost) for task in TASKS for _ in range(times)]


def table(rows: list[dict], rounds: int = 3) -> list[list[str]]:
    return [line.split() for line in full.report(rows, rounds).splitlines()]


def test_the_report_shows_costs_passes_and_delay():
    rows = every("no-proxy", 0.2, 3) + every("leanproxy", 0.1, 3)
    for i, one in enumerate(rows):
        one["delay_p95_ms"] = i % 40
        one["passed"] = i not in (0, 1, 2, 60)
    # By hand: 60 x 0.2 and 60 x 0.1; three and one of 60 failed; the highest delay is 39
    assert ["no-proxy", "57/60", "$12.0000", "$0.2000", "-"] in table(rows)
    assert ["leanproxy", "59/60", "$6.0000", "$0.1000", "39", "ms"] in table(rows)
    assert "NOT COMPLETE" not in full.report(rows)
    assert "NOT COMPLETE" in full.report(rows[1:])


def test_an_unknown_delay_is_not_zero():
    assert table([row(delay_p95_ms=3), row(delay_p95_ms=None)])[2][-1] == "unknown"


def test_an_unknown_cost_is_listed_and_never_zero():
    rows = [row(), row(cost=None, id="lost")]
    assert ["leanproxy", "2/2", "$0.1000", "$0.1000", "unknown"] in table(rows)
    assert ["lost", "leanproxy", FIRST] in table(rows)
    assert table([row(cost=None)])[2][2] == "unknown"


def test_extra_and_stopped_runs_do_not_count():
    rows = [row(passed=False), row(note="crash, limit"), row(), row(), row(cost=9)]
    assert ["leanproxy", "2/3", "$0.3000", "$0.1000", "unknown"] in table(rows)


def test_the_two_biggest_wastes_are_named():
    rows = [
        row(tool_chars={"Read": 400, "Grep": 40, "test output": 4000}),
        row(tool_chars={"Read": 800}),
        row(setup="no-proxy", tool_chars={"Grep": 99_999}),
    ]
    text = full.report(rows)
    assert "test output: about 1000 tokens" in text and "Read: about 300 tokens" in text
    assert "Grep" not in text


def test_each_method_shows_its_worth_and_the_tasks_it_breaks():
    rows = every("leanproxy", 0.1) + every("leanproxy-no-json", 0.11)
    rows += every("leanproxy-no-noise", 0.101) + every("leanproxy-no-paths", 0.2)
    rows += [row(FIRST, "leanproxy-no-repeats", 0.2)]
    for one in rows:
        # FIRST passes only without paths. SECOND never passes, so no method broke it.
        if one["task"] == FIRST:
            one["passed"] = one["setup"] == "leanproxy-no-paths"
        if one["task"] == SECOND:
            one["passed"] = False
    lines = table(rows)
    assert ["json", "20", "+10.0%", "keep", "-"] in lines
    assert ["noise", "20", "+1.0%", "off", "-"] in lines
    assert ["paths", "20", "+100.0%", "off", FIRST] in lines
    assert ["repeats", "1", "+100.0%", "unknown", "-"] in lines
    assert ["duplicate", "0", "unknown", "unknown", "-"] in lines


def with_routing(cost: float, failed: int, steps: int = 5, times: int = 3) -> list[dict]:
    rows = every("leanproxy-routing", cost, times)
    for i, one in enumerate(rows):
        one |= {"passed": i >= failed, "cheap_model": "small", "cheap_requests": steps}
    return rows


def test_routing_has_its_own_line_and_changes_no_other():
    plain = every("leanproxy", 0.1, 3)
    lines = table(plain + with_routing(0.05, 2))
    assert ["leanproxy-routing", "58/60", "$3.0000", "$0.0500", "-"] in lines
    # Only the count of all saved runs differs
    assert all(line in lines for line in table(plain) if line[:2] != ["All", "saved"])


@pytest.mark.parametrize(
    ("cost", "failed", "advice"),
    [(0.05, 2, "worth using"), (0.05, 3, "an experiment"), (0.11, 0, "an experiment")],
)
def test_routing_is_an_experiment_if_it_costs_or_fails_more(cost, failed, advice):
    text = full.report(every("leanproxy", 0.1, 3) + with_routing(cost, failed))
    assert advice in text and "300 steps to small" in text


def test_no_routing_advice_without_enough_real_routing():
    plain = every("leanproxy", 0.1, 3)
    assert "say nothing" in full.report(plain + with_routing(0.05, 0, steps=0))
    assert "No advice yet" in full.report(plain + with_routing(0.05, 0, times=2))
    unknown = with_routing(0.05, 0)
    unknown[0]["cost"] = None
    assert "No advice yet" in full.report(plain + unknown)
    assert "Routing" not in full.report(plain)


def test_a_hiding_method_is_compared_with_normal_leanproxy():
    rows = every("leanproxy", 0.11) + every("leanproxy-with-logs", 0.1)
    rows += every("leanproxy-with-tests", 0.05)
    for one in rows:
        one["passed"] = one["task"] != FIRST or one["setup"] != "leanproxy-with-tests"
    lines = table(rows)
    assert ["logs", "20", "+10.0%", "keep", "-"] in lines
    assert ["tests", "20", "+120.0%", "off", FIRST] in lines
    assert ["traces", "0", "unknown", "unknown", "-"] in lines
    assert not any(line and line[0] == "json" for line in lines)
    assert not any("leanproxy-with-logs" in line for line in lines)  # not in the comparison


def test_free_runs_give_no_advice():
    rows = every("leanproxy", 0.0) + every("leanproxy-no-json", 0.0)
    assert ["json", "20", "unknown", "unknown", "-"] in table(rows)


def test_a_bare_command_is_free(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(bench, "RESULTS", tmp_path / "none.jsonl")
    monkeypatch.setattr(bench, "main", None)
    assert full.main([]) == 0
    assert "No runs" in capsys.readouterr().out


def test_old_runs_can_be_left_out(monkeypatch, capsys):
    monkeypatch.setattr(bench, "load", lambda: [row(), row(date="2027-01-10T23:59:59+00:00")])
    full.main(["--since", "2027-01-11"])
    assert "1/1" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("tool", "text", "kind"),
    [
        ("Read", "Traceback (most recent call last)", "Read"),
        ("Bash", "=== 1 failed, 2 passed in 0.1s ===", "test output"),
        ("Bash", "Ran 3 tests in 0.1s\n\nOK", "test output"),
        ("Bash", "Traceback (most recent call last):\n  ...", "error trace"),
        ("Bash", "x" * 10_000, "long output"),
        ("Bash", "x", "other command"),
        ("SECRET", "x", "other tool"),
    ],
)
def test_each_tool_result_gets_a_fixed_kind(tool, text, kind):
    use = {"type": "tool_use", "id": "a", "name": tool}
    for content in (text, [{"type": "text", "text": text}]):
        result = {"type": "tool_result", "tool_use_id": "a", "content": content}
        body = {"messages": [{"content": [use]}, {"content": [result]}, {"content": "hi"}]}
        assert tool_results(body) == {"a": (kind, len(text))}


@pytest.mark.parametrize("body", [{}, {"messages": 1}, {"messages": [{"content": [1]}]}])
def test_an_unusual_request_is_not_an_error(body):
    assert tool_results(body) == {}
