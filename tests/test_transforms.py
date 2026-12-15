import json

from leanproxy.transforms import collapse_repeats, minify_json, optimise, strip_terminal_noise


def test_minify_keeps_values_exactly():
    text = '{\n  "big": 12345678901234567890.10,\n  "s": "a  b \\" c",\n  "s": 1\n}'
    assert minify_json(text) == '{"big":12345678901234567890.10,"s":"a  b \\" c","s":1}'


def test_minify_ignores_non_json():
    assert minify_json("{ not json }") == "{ not json }"


def test_terminal_noise():
    assert strip_terminal_noise("\x1b[32mok\x1b[0m") == "nope"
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
    for text in ["", "plain", json.dumps({"a": [1, 2]}, indent=2), "x\n" * 100]:
        once = optimise(text)
        assert len(once) <= len(text)
        assert optimise(once) == once
