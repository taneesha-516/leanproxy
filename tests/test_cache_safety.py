"""The project's core promise: adding a turn never changes how earlier turns are sent."""

import copy
import json

import pytest

from leanproxy.adapters import rewrite_anthropic, rewrite_openai, rewrite_responses
from leanproxy.hiding import HIDERS, hide
from leanproxy.transforms import METHODS, new_optimiser

NOISY = "\n".join(["retrying connection to database"] * 30)
PRETTY = json.dumps({"rows": [{"id": i} for i in range(20)]}, indent=2)
LOG = "\n".join(f"step {i} compiled module_{i}" for i in range(60))
HITS = "\n".join(f"src/app.py:{i}:value_{i} = {i}" for i in range(20))
LOG_TWIN = LOG.replace("module_30", "module_XX")  # same first and last line, other content
OUTPUTS = [NOISY, PRETTY, NOISY, "short", LOG, LOG, "short", LOG_TWIN, LOG, LOG_TWIN, LOG, PRETTY]
OUTPUTS += [HITS, f"{HITS}\nsrc/b.py:1:x", HITS]
TESTS = "\n".join([f"tests/a.py::test_{i} PASSED" for i in range(30)] + ["== 30 passed in 1s =="])
SERVER = "\n".join(f"INFO request {i} done" for i in range(90))
OUTPUTS += [TESTS, SERVER, TESTS, TESTS + "\n", SERVER]


def anthropic_turn(n: int, output: str) -> list[dict]:
    use = {"type": "tool_use", "id": f"t{n}", "name": "Bash", "input": {}}
    result = {"type": "tool_result", "tool_use_id": f"t{n}", "content": output}
    return [{"role": "assistant", "content": [use]}, {"role": "user", "content": [result]}]


def openai_turn(n: int, output: str) -> list[dict]:
    call = {"id": f"c{n}", "type": "function", "function": {"name": "bash", "arguments": "{}"}}
    return [
        {"role": "assistant", "tool_calls": [call]},
        {"role": "tool", "tool_call_id": f"c{n}", "content": output},
    ]


def responses_turn(n: int, output: str) -> list[dict]:
    call = {"type": "function_call", "call_id": f"r{n}", "name": "bash", "arguments": "{}"}
    parts = [{"type": "input_text", "text": output}]
    return [call, {"type": "function_call_output", "call_id": f"r{n}", "output": parts}]


def check_prefix_stable(rewrite, make_turn, disabled=(), shorten=str, key="messages", **extra):
    history: list[dict] = [{"role": "user", "content": "debug this"}]
    previous: list[dict] = []
    for n, output in enumerate(OUTPUTS):
        history += make_turn(n, output)
        body = {key: copy.deepcopy(history), **extra}
        rewrite(body, new_optimiser(body, disabled, shorten), ())
        sent = body[key]
        assert json.dumps(sent[: len(previous)]) == json.dumps(previous)
        previous = sent
    return previous


def test_anthropic_prefix_is_stable():
    sent = check_prefix_stable(rewrite_anthropic, anthropic_turn)
    assert "[same text as" in json.dumps(sent)  # the pointer really was in play


def test_openai_prefix_is_stable():
    sent = check_prefix_stable(rewrite_openai, openai_turn)
    assert "[same text as" in json.dumps(sent)


@pytest.mark.parametrize("extra", [{}, {"truncation": "auto"}])
def test_responses_prefix_is_stable(extra):
    sent = check_prefix_stable(rewrite_responses, responses_turn, key="input", **extra)
    # The provider may drop old items with truncation, so a pointer could point to nothing.
    assert ("[same text as" in json.dumps(sent)) is not bool(extra)


@pytest.mark.parametrize("edit", ["clear_tool_uses_20250919", "compact_20260112"])
def test_prefix_is_stable_when_the_provider_drops_results(edit):
    management = {"edits": [{"type": edit}]}
    sent = check_prefix_stable(rewrite_anthropic, anthropic_turn, context_management=management)
    assert "[same text as" not in json.dumps(sent)


@pytest.mark.parametrize("method", METHODS)
def test_prefix_is_stable_with_a_method_off(method):
    check_prefix_stable(rewrite_anthropic, anthropic_turn, disabled={method})


@pytest.mark.parametrize(
    ("rewrite", "make_turn"), [(rewrite_anthropic, anthropic_turn), (rewrite_openai, openai_turn)]
)
def test_prefix_is_stable_with_hidden_lines(rewrite, make_turn):
    sent = json.dumps(check_prefix_stable(rewrite, make_turn, shorten=lambda x: hide(x, HIDERS)))
    assert "[leanproxy hid 30 lines" in sent and "[leanproxy hid 50 lines" in sent
