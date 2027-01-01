import json
import re
from pathlib import Path

import pytest

from leanproxy.transforms import (
    collapse_repeats,
    group_paths,
    minify_json,
    new_optimiser,
    optimise,
    strip_terminal_noise,
)

HITS = "src/a.py:1:import json\nsrc/a.py:7:  x = {\nsrc/a.py:9:\nsrc/b.py:2:y\nsrc/b.py:4:z"
LOG = "\n".join(f"step {i} compiled module_{i}" for i in range(60))


def test_minify_keeps_values_exactly():
    text = '{\n  "big": 12345678901234567890.10,\n  "s": "a  b \\" c",\n  "s": 1\n}'
    assert minify_json(text) == '{"big":12345678901234567890.10,"s":"a  b \\" c","s":1}'


def test_minify_ignores_non_json():
    assert minify_json("{ not json }") == "{ not json }"


def test_terminal_noise():
    assert strip_terminal_noise("\x1b[32mok\x1b[0m") == "ok"
    assert strip_terminal_noise("10%\r50%\r100%\ndone") == "100%\ndone"
    assert strip_terminal_noise("a\r\nb\r\n") == "a\r\nb\r\n"


def test_collapse_repeats():
    text = "\n".join(["start"] + ["connection refused, retrying"] * 50 + ["end"])
    assert collapse_repeats(text) == (
        "start\nconnection refused, retrying\n[previous line repeated 49 more times]\nend"
    )


def test_short_runs_are_left_alone():
    assert collapse_repeats("}\n}\n}\n}") == "}\n}\n}\n}"


def test_optimise_never_grows_and_is_stable():
    for text in ["", "plain", HITS, json.dumps({"a": [1, 2]}, indent=2), "x\n" * 100]:
        once = optimise(text)
        assert len(once) <= len(text)
        assert optimise(once) == once


def test_duplicate_becomes_a_pointer():
    transform = new_optimiser({})
    pointer = (
        "[same text as the earlier tool output starting 'step 0 compiled module_0'"
        " and ending 'step 59 compiled module_59']"
    )
    assert [transform(LOG) for _ in range(3)] == [LOG, pointer, pointer]


def test_each_request_starts_with_no_memory():
    assert new_optimiser({})(LOG) == LOG
    assert new_optimiser({})(LOG) == LOG


def test_no_pointer_for_short_text():
    transform = new_optimiser({})
    assert [transform("ok"), transform("ok"), transform(""), transform("")] == ["ok", "ok", "", ""]


def test_no_pointer_when_it_would_fit_two_results():
    other = LOG.replace("module_30", "module_XX")
    transform = new_optimiser({})
    assert [transform(t) for t in (LOG, other, LOG, other)] == [LOG, other, LOG, other]


def test_no_pointer_when_another_result_only_begins_and_ends_alike():
    longer = f"{LOG.replace('module_0', 'module_01', 1)}\nredo {LOG.splitlines()[-1]}"
    transform = new_optimiser({})
    assert [transform(t) for t in (longer, LOG, LOG)] == [longer, LOG, LOG]


def test_pointer_quotes_the_text_as_it_was_sent():
    transform = new_optimiser({})
    text = json.dumps([{"id": i} for i in range(100)], indent=2)
    assert transform(text).startswith('[{"id":0},')
    assert """starting '[{"id":0},""" in transform(text)


def test_pointer_is_off_unless_old_results_are_sure_to_stay():
    def points(management: object) -> bool:
        transform = new_optimiser({"context_management": management})
        return [transform(LOG), transform(LOG)][1] != LOG

    assert points(None)
    assert points({"edits": [{"type": "clear_thinking_20251015"}]})
    assert not points({"edits": [{"type": "clear_tool_uses_20250919"}]})
    both = [{"type": "clear_thinking_20251015"}, {"type": "clear_tool_uses_20250919"}]
    assert not points({"edits": both})
    assert not points({"edits": "unexpected"})
    assert not points(["unexpected"])


def ungroup(text: str) -> str:
    """Undo group_paths, to prove that nothing was lost."""
    lines, out, path = text.split("\n"), [], ""
    for line, following in zip(lines, [*lines[1:], ""], strict=True):
        if re.fullmatch(r"(?!\d+:).+:", line) and re.match(r"\d+:", following):
            path = line
        elif path and re.match(r"\d+:", line):
            out.append(path + line)
        else:
            path = ""
            out.append(line)
    return "\n".join(out)


def test_path_is_written_once_per_file():
    assert group_paths(HITS) == "src/a.py:\n1:import json\n7:  x = {\n9:\nsrc/b.py:\n2:y\n4:z"


@pytest.mark.parametrize(
    "text",
    [
        (Path(__file__).parent.parent / "samples/grep-results.txt").read_text(encoding="utf-8"),
        HITS,
        HITS.replace("\n", "\r\n"),
        HITS.replace("src/", "C:\\my-app\\"),
        f"Found 5 matches\n\n{HITS}\n--\n{HITS}\n",
        f"src/a.py:\n{HITS}\nsrc/b.py:",
        "Makefile.am:3:all:\nMakefile.am:4:\tcc x.c\n./.env.example:1:A\n./.env.example:2:B",
    ],
)
def test_grouping_is_shorter_and_can_be_undone(text):
    grouped = group_paths(text)
    assert len(grouped) < len(text)
    assert ungroup(grouped) == text


@pytest.mark.parametrize(
    "text",
    [
        "a.py:1:x\nb.py:1:x\nc.py:1:x",  # one hit per file: nothing to gain
        "10:42:07 start\n10:42:09 stop",
        "2026-12-26T10:42:07 start\n2026-12-26T10:42:09 stop",
        "2026/12/26 10:42:07 start\n2026/12/26 10:42:09 stop",
        "2026/12/26T10:42:07 start\n2026/12/26T10:42:09 stop",
        "http://localhost:8080:up\nhttp://localhost:8080:down",
        "127.0.0.1:8787: open\n127.0.0.1:8787: closed",
        "src/a.py:1:x\nsrc/a.py:2:y\n3:which file is this from?",
        "src/a.py:\n3:already grouped\nsrc/b.py:1:x\nsrc/b.py:2:y",
    ],
)
def test_other_text_is_not_grouped(text):
    assert group_paths(text) == text


def test_a_bug_in_a_hiding_method_leaves_the_text_alone():
    def broken(text: str) -> str:
        raise ValueError

    assert new_optimiser({}, shorten=broken)("a\nb") == "a\nb"
