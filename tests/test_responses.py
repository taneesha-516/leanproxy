"""The Responses API gets the same shrinking as the other two formats, and is as careful."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from leanproxy.adapters import rewrite_anthropic, rewrite_openai, rewrite_responses
from leanproxy.app import Config, create_app
from leanproxy.transforms import new_optimiser

NOISY = "\n".join(["waiting for server to start"] * 40)
LOG = "\n".join(f"step {i} compiled module_{i}" for i in range(60))
OUTPUTS = [NOISY, LOG, "short", LOG]


def parts(text: str, kind: str) -> list[dict]:
    return [{"type": kind, "text": text}, {"type": "image", "data": NOISY}]


def items(output, name="bash", kind="function_call", call_id="1") -> list[dict]:
    call = {"type": kind, "call_id": call_id, "name": name}
    return [call, {"type": f"{kind}_output", "call_id": call_id, "output": output}]


def rewritten(rewrite, body: dict) -> dict:
    rewrite(body, new_optimiser(body), {"Read"})
    return body


@pytest.mark.parametrize("as_parts", [False, True])
@pytest.mark.parametrize("kind", ["function_call", "custom_tool_call"])
def test_all_three_formats_send_the_same_text(as_parts, kind):
    def content(text, part_type):
        return parts(text, part_type) if as_parts else text

    claude, openai, responses = [], [], []
    for n, text in enumerate(OUTPUTS):
        use = {"type": "tool_use", "id": str(n), "name": "bash"}
        result = {"type": "tool_result", "tool_use_id": str(n), "content": content(text, "text")}
        claude += [{"content": [use]}, {"content": [result]}]
        openai += [
            {"tool_calls": [{"id": str(n), "function": {"name": "bash"}}]},
            {"role": "tool", "tool_call_id": str(n), "content": content(text, "text")},
        ]
        responses += items(content(text, "input_text"), kind=kind, call_id=str(n))
    a = rewritten(rewrite_anthropic, {"messages": claude})["messages"][1::2]
    b = rewritten(rewrite_openai, {"messages": openai})["messages"][1::2]
    c = rewritten(rewrite_responses, {"input": responses})["input"][1::2]

    def text(value):
        return value[0]["text"] if as_parts else value

    sent = [text(item["output"]) for item in c]
    assert sent == [text(m["content"]) for m in b]
    assert sent == [text(m["content"][0]["content"]) for m in a]
    assert "repeated 39 more times" in sent[0] and sent[3].startswith("[same text as")
    if as_parts:
        assert c[0]["output"][1] == {"type": "image", "data": NOISY}


@pytest.mark.parametrize(
    "input_items",
    [
        items(NOISY, name="Read"),
        items(parts(NOISY, "input_text"), name="Read"),
        items(NOISY)[1:],  # no call, so no name
        [*items(NOISY, call_id="other")[:1], *items(NOISY)[1:]],
        [{"type": "local_shell_call_output", "call_id": "1", "output": NOISY}],
        [{"type": "message", "role": "user", "content": NOISY}],
    ],
)
def test_file_reads_unnamed_tools_and_other_items_stay_exact(input_items):
    before = json.dumps(input_items)
    assert json.dumps(rewritten(rewrite_responses, {"input": input_items})["input"]) == before


def test_a_pointer_is_not_used_when_it_also_fits_an_unnamed_result():
    twin = LOG.replace("module_30", "module_XX")  # same first and last line
    body = {"input": [*items(twin, call_id="0")[1:], *items(LOG), *items(LOG, call_id="2")]}
    assert rewritten(rewrite_responses, body)["input"][-1]["output"] == LOG


def test_through_the_proxy():
    requests: list[httpx.Request] = []

    def provider(request: httpx.Request) -> httpx.Response:
        async def chunks():
            yield b"{}"

        requests.append(request)
        return httpx.Response(200, content=chunks())

    upstream = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    config = Config("http://anthropic.test", "http://openai.test", True, frozenset({"Read"}))
    odd = [
        b"not json",
        b'{ "input" : "hi" }',
        b'{ "input" : [1, null, {"type": "function_call_output"}] }',
        b'{ "input" : [{"type": "function_call_output", "output": 7}, {"type": [] }] }',
    ]
    with TestClient(create_app(config, upstream)) as client:
        client.post("/v1/responses", json={"input": items(NOISY)})
        assert "repeated 39 more times" in requests[0].content.decode()
        assert requests[0].url == "http://openai.test/v1/responses"
        for raw in odd:
            assert client.post("/v1/responses", content=raw).status_code == 200
            assert requests[-1].content == raw
