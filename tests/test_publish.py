"""Publishing the benchmark: honest about losses, and nothing private. Costs no money."""

import json
import re
import subprocess

import bench
import full
import publish
import pytest
from test_full import FIRST, SECOND, every, row, with_routing

ONE = "0123456789ab"
OTHER = "ba9876543210"


def losses(rows: list[dict], rounds: int = 1) -> str:
    return full.report(rows, rounds).split("Where leanproxy lost:")[1].split("All saved runs")[0]


def test_every_lost_task_is_named():
    rows = every("no-proxy", 0.2) + every("headroom", 0.3) + every("leanproxy", 0.1)
    assert "no task in these runs" in losses(rows)
    ours = {one["task"]: one for one in rows if one["setup"] == "leanproxy"}
    ours[FIRST]["cost"] = 0.25
    ours[SECOND]["passed"] = False
    text = losses(rows)
    assert f"{FIRST}: cost $0.2500 per run, no-proxy $0.2000" in text
    assert f"{SECOND}: passed 0/1, no-proxy 1/1" in text
    assert f"{SECOND}: passed 0/1, headroom 1/1" in text
    assert len(text.strip().splitlines()) == 3
    # An unknown cost is no win
    ours[FIRST]["cost"] = None
    assert f"to be sure:\n  {FIRST} with no-proxy" in losses(rows)


def test_routing_and_methods_are_not_rivals():
    rows = every("leanproxy", 0.1) + with_routing(0.01, 0, times=1)
    rows += every("leanproxy-no-json", 0.01)
    assert "Where leanproxy lost" not in full.report(rows)


def test_no_run_is_hidden():
    rows = [row(code=ONE, passed=False), row(code=ONE), row(note="limit"), row(code=ONE)]
    text = full.report([*rows, row(code=ONE)])
    assert "All saved runs: 5. In the tables: 3, 1 failed." in text
    assert "Left out: 1 that the benchmark itself cut short, 1 extra." in text


@pytest.mark.parametrize("codes", [(ONE, OTHER), (ONE + "-changed",) * 2, (ONE, None)])
def test_mixed_or_unsaved_code_is_not_final(codes):
    rows = [row(code=code) if code else row() for code in codes]
    assert "NOT FINAL" in full.report(rows)
    assert "NOT FINAL" not in full.report([row(code=ONE), row(code=ONE)])


def test_the_code_version_is_for_the_proxy_only(monkeypatch, tmp_path):
    def git(*args: str) -> None:
        who = ["-c", "user.name=x", "-c", "user.email=x@example.com"]
        subprocess.run(["git", "-C", str(tmp_path), *who, *args], check=True, capture_output=True)

    monkeypatch.setattr(bench, "ROOT", tmp_path)
    code = tmp_path / "src" / "leanproxy" / "a.py"
    code.parent.mkdir(parents=True)
    code.write_text("1")
    git("init")
    assert bench.code_version() == "unknown"  # nothing is committed
    git("add", ".")
    git("commit", "-m", "1")
    first = bench.code_version()
    assert re.fullmatch("[0-9a-f]{12}", first)
    (tmp_path / "README.md").write_text("new")
    git("add", ".")
    git("commit", "-m", "2")
    assert bench.code_version() == first
    code.write_text("22")
    assert bench.code_version() == first + "-changed"


@pytest.fixture
def files(monkeypatch, tmp_path):
    monkeypatch.setattr(bench, "RESULTS", tmp_path / "results.jsonl")
    monkeypatch.setattr(full, "PUBLISHED", tmp_path / "published.jsonl")
    return tmp_path


def good(**more) -> dict:
    return row(**{"id": "0" * 16, "code": ONE, **more})


def test_the_published_report_can_be_made_again_from_its_runs(files, capsys):
    rows = [good(), good(setup="no-proxy", note="crash, provider error 529"), good(cost=None)]
    for i, one in enumerate(rows):
        one["id"] = f"{i:016x}"
    old = good(id="f" * 16, date="2026-01-01T00:00:00+00:00")
    bench.RESULTS.write_text("".join(json.dumps(one) + "\n" for one in [old, *rows]))
    assert full.main(["--publish", "--since", "2027-01-01"]) == 0
    assert [json.loads(x) for x in full.PUBLISHED.read_text().splitlines()] == rows
    capsys.readouterr()
    bench.RESULTS.unlink()  # a stranger has only the published files
    assert full.main(["--published"]) == 0
    assert capsys.readouterr().out == (files / "published.txt").read_text()


@pytest.mark.parametrize(
    "more",
    [
        {"note": "the user said hello"},
        {"prompt": "hello"},
        {"model": "m sk-ant-api03-abcdefgh"},
        {"setup": "someone@mail.org"},
        {"tool_chars": {"my_private_tool": 1}},
        {"tool_chars": {"Read": "hello"}},
        {"cost": "C:\\Users\\someone"},
        {"code": 1},
    ],
)
def test_private_text_is_never_published_or_shown(files, capsys, more):
    bench.RESULTS.write_text(json.dumps(good(**more)) + "\n")
    assert full.main(["--publish"]) == 1
    assert not full.PUBLISHED.exists()
    out = capsys.readouterr().out
    assert "line 1" in out
    assert not re.search("hello|sk-ant|someone|my_private_tool|prompt", out)


@pytest.mark.parametrize(
    "args",
    [
        ["--publish", "--limit", "5"],
        ["--published", "--methods"],
        ["--publish", "--hiding"],
        ["--publish", "--published"],
    ],
)
def test_publishing_never_starts_a_run(files, monkeypatch, args):
    monkeypatch.setattr(bench, "main", lambda *_: pytest.fail("started a run"))
    with pytest.raises(SystemExit):
        full.main(args)


def test_no_published_results_is_said_clearly(files, capsys):
    with pytest.raises(SystemExit):
        full.main(["--published"])
    assert "no results are published yet" in capsys.readouterr().err


@pytest.mark.parametrize(
    "text",
    ["nvapi-" + "a" * 20, "ghp_" + "a" * 20, "AKIA" + "A" * 16, "a@b.org"]
    + ["C:\\\\Users\\\\me", "/c/Users/me", "/home/me/x"],
)
def test_private_things_are_found_without_showing_them(text):
    [found] = publish.secrets_in(f"fine\nsee {text} here")
    assert "line 2" in found and text not in found


def test_the_benchmark_files_hold_nothing_private():
    names = ["benchmarks", "samples", "docs", "README.md"]
    command = ["git", "-C", str(bench.ROOT), "ls-files", "-co", "--exclude-standard", *names]
    listed = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    found = []
    for name in listed.splitlines():
        text = (bench.ROOT / name).read_bytes().decode("utf-8", errors="ignore")
        text = re.sub(r"[\w.+-]+@example\.(com|org)", "", text)
        found += [name + line for line in publish.secrets_in(text)]
    assert found == []
