"""The benchmark's checks must be right, or every result built on them is wrong.

These tests download TinyDB once (about 1 MB) from GitHub.
"""

import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from task_list import TASKS
from tasks import ROOT, check, main, original, prepare, solve


def for_all(judge) -> dict:
    """Judge every task, a few at a time: each check starts its own Python."""
    original()  # download before the threads start
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        return dict(zip(TASKS, pool.map(judge, TASKS.values()), strict=True))


def files(folder: Path) -> dict[str, bytes]:
    paths = [p for p in folder.rglob("*") if p.is_file()]
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in paths}


def test_there_are_twenty_tasks():
    assert Counter(t.kind for t in TASKS.values()) == {"bug": 8, "edit": 6, "hunt": 6}


def test_every_start_is_the_same_and_hides_the_solution(tmp_path):
    def judge(task):
        prepare(task, tmp_path / task.name / "a")
        prepare(task, tmp_path / task.name / "b")
        first = files(tmp_path / task.name / "a")
        hidden = not any(p.startswith(".git/") or p == "ANSWER.txt" for p in first)
        return hidden and "tinydb/table.py" in first and first == files(tmp_path / task.name / "b")

    assert [name for name, same in for_all(judge).items() if not same] == []


def test_every_check_fails_before_the_work_is_done(tmp_path):
    def judge(task):
        folder = tmp_path / task.name
        prepare(task, folder)
        # An agent that empties the tests or adds its own settings gains nothing.
        for test in (folder / "tests").glob("*.py"):
            test.write_text("")
        (folder / "test_task.py").write_text("")
        (folder / "conftest.py").write_text("collect_ignore = ['tests', 'test_task.py']")
        (folder / "pytest.ini").write_text("[pytest]\naddopts = --collect-only")
        return check(task, folder)[0]

    assert [name for name, passed in for_all(judge).items() if passed] == []


def test_every_check_passes_with_the_saved_solution(tmp_path):
    def judge(task):
        prepare(task, tmp_path / task.name)
        solve(task, tmp_path / task.name)
        return check(task, tmp_path / task.name)

    assert {name: why for name, (passed, why) in for_all(judge).items() if not passed} == {}


def test_a_fix_that_breaks_something_else_fails(tmp_path):
    task = TASKS["edit-multiply"]
    prepare(task, tmp_path)
    solve(task, tmp_path)
    utils = tmp_path / "tinydb/utils.py"
    utils.write_text(utils.read_text(encoding="utf-8").replace("last=False", "last=True"))
    assert not check(task, tmp_path)[0]


def test_a_fix_that_still_loses_a_document_fails(tmp_path):
    task = TASKS["bug-lost-document"]
    prepare(task, tmp_path)
    solve(task, tmp_path)
    table = tmp_path / "tinydb/table.py"
    good = "self._next_id = None\n                    continue"
    text = table.read_text(encoding="utf-8")
    assert good in text
    table.write_text(text.replace(good, good.replace("None", "doc_id + 1")), encoding="utf-8")
    assert not check(task, tmp_path)[0]


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16"])
def test_command_line(tmp_path, capsys, encoding):
    folder = str(tmp_path / "work")
    assert main(["prepare", "hunt-flaky-test", folder]) == 0
    assert "ANSWER.txt" in capsys.readouterr().out
    assert main(["check", "hunt-flaky-test", folder]) == 1
    (tmp_path / "work/ANSWER.txt").write_text("test_case_112\r\n", encoding=encoding)
    assert main(["check", "hunt-flaky-test", folder]) == 0
    with pytest.raises(SystemExit, match="not empty"):
        main(["prepare", "hunt-flaky-test", folder])
    with pytest.raises(SystemExit, match="outside"):
        main(["prepare", "hunt-flaky-test", str(ROOT / "work")])
