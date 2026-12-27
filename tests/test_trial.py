"""The trial's table and the price of the full run. Nothing here costs money."""

import bench
import pytest
import trial
from task_list import TASKS


def row(task: str, setup: str = "no-proxy", cost: float | None = 0.1, passed: bool = True) -> dict:
    counts = {"input_new": 100, "cache_read": 20, "cache_write_5m": 3, "cache_write_1h": 0}
    run = {"id": task + setup, "task": task, "setup": setup, "model": "m", "note": ""}
    return {**run, "cost": cost, "passed": passed, "seconds": 10.0, "output": 7, **counts}


def test_the_trial_has_five_tasks_of_every_kind():
    assert len(set(trial.TRIAL)) == 5
    assert {TASKS[name].kind for name in trial.TRIAL} == {"bug", "edit", "hunt"}


def test_the_table_adds_up_the_saved_runs():
    rows = [row(name, passed=name != "edit-between") for name in trial.TRIAL]
    rows += [row(name, "leanproxy", 0.05) for name in trial.TRIAL]
    lines = [text.split() for text in trial.report(rows).splitlines()]
    assert ["no-proxy", "4/5", "615", "35", "$0.5000", "50s"] in lines
    assert ["leanproxy", "5/5", "615", "35", "$0.2500", "50s"] in lines
    # By hand: $0.10 and $0.05 for one run, 20 tasks x 3 = 60 runs
    assert ["no-proxy", "$6.0000"] in lines and ["leanproxy", "$3.0000"] in lines
    assert ["all", "setups", "$9.0000"] in lines


def test_a_task_that_ran_twice_is_shown_twice_but_counts_once():
    rows = [row(name) for name in trial.TRIAL] + [row(trial.TRIAL[0], cost=0.3)]
    # By hand: (0.2 + 4 x 0.1) / 5 = 0.12 for one run, x 60
    assert trial.full_price(rows) == pytest.approx(7.2)
    assert trial.report(rows).count(f"no-proxy: {trial.TRIAL[0]}") == 2


def test_a_missing_task_or_cost_gives_no_price():
    rows = [row(name) for name in trial.TRIAL]
    assert trial.full_price(rows[1:]) is None
    assert trial.full_price([*rows[1:], row(trial.TRIAL[0], cost=None)]) is None


def test_the_trial_runs_its_tasks_and_a_bare_command_is_free(monkeypatch, tmp_path, capsys):
    calls = []
    monkeypatch.setattr(bench, "main", lambda args: calls.append(args) or 0)
    monkeypatch.setattr(bench, "RESULTS", tmp_path / "none.jsonl")
    assert trial.main([]) == 0 and calls == []
    assert "No trial runs" in capsys.readouterr().out
    trial.main(["--limit", "1"])
    assert calls == [["--limit", "1", *trial.TRIAL]]
