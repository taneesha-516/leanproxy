"""The project's core promise: adding a turn never changes how earlier turns are sent."""

import copy
import json

from leanproxy.adapters import rewrite_anthropic, rewrite_openai
from leanproxy.transforms import optimise

NOISY = "\n".join(["retrying connection to database"] * 30)
PRETTY = json.dumps({"rows": [{"id": i} for i in range(20)]}, indent=2)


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


def check_prefix_stable(rewrite, make_turn):
    history: list[dict] = [{"role": "user", "content": "debug this"}]
    previous: list[dict] = []
    for n, output in enumerate([NOISY, PRETTY, NOISY, "short"]):
        history += make_turn(n, output)
        body = {"messages": copy.deepcopy(history)}
        rewrite(body, optimise, ())
        sent = body["messages"]
        assert json.dumps(sent[: len(previous)]) == json.dumps(previous)
        previous = sent


def test_anthropic_prefix_is_stable():
    check_prefix_stable(rewrite_anthropic, anthropic_turn)


def test_openai_prefix_is_stable():
    check_prefix_stable(rewrite_openai, openai_turn)
