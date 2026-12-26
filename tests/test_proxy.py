"""End-to-end through the app, with a fake provider. No API keys or network needed."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from leanproxy.app import Config, create_app

NOISY = "\n".join(["waiting for server to start"] * 40)
STREAM = b'data: {"delta":"hi"}\n\ndata: [DONE]\n\n'


class Provider:
    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)

        async def chunks():
            yield STREAM[:10]
            yield STREAM[10:]

        headers = {"content-type": "text/event-stream", "x-request-id": "abc"}
        return httpx.Response(200, headers=headers, content=chunks())


@pytest.fixture
def provider() -> Provider:
    return Provider()


@pytest.fixture
def client(provider):
    config = Config("http://anthropic.test", "http://openai.test", True, frozenset({"Read"}))
    upstream = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    with TestClient(create_app(config, upstream)) as test_client:
        yield test_client


def anthropic_body(tool: str) -> dict:
    return {
        "model": "m",
        "messages": [
            {"role": "assistant", "content": [{"type": "tool_use", "id": "1", "name": tool}]},
            {
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": "1", "content": NOISY}],
            },
        ],
    }


def sent_result(provider: Provider) -> str:
    return json.loads(provider.requests[0].content)["messages"][1]["content"][0]["content"]


def test_anthropic_is_shrunk_and_stream_is_relayed(client, provider):
    response = client.post(
        "/v1/messages?beta=true",
        json=anthropic_body("Bash"),
        headers={"x-api-key": "test-key", "anthropic-version": "2023-06-01"},
    )
    assert response.content == STREAM
    assert response.headers["x-request-id"] == "abc"
    assert str(provider.requests[0].url) == "http://anthropic.test/v1/messages?beta=true"
    assert provider.requests[0].headers["x-api-key"] == "test-key"
    assert "repeated 39 more times" in sent_result(provider)
    assert client.get("/stats").json()["estimated_tokens_saved"] > 0


def test_file_reads_are_not_touched(client, provider):
    client.post("/v1/messages", json=anthropic_body("Read"))
    assert sent_result(provider) == NOISY


def test_opt_out_header(client, provider):
    client.post("/v1/messages", json=anthropic_body("Bash"), headers={"x-leanproxy": "off"})
    assert sent_result(provider) == NOISY
    assert "x-leanproxy" not in provider.requests[0].headers


def test_openai_goes_to_openai(client, provider):
    body = {"messages": [{"role": "tool", "tool_call_id": "1", "content": NOISY}]}
    client.post("/v1/chat/completions", json=body)
    assert provider.requests[0].url.host == "openai.test"
    assert len(provider.requests[0].content) < len(NOISY)


def test_unchanged_and_invalid_bodies_pass_through_byte_for_byte(client, provider):
    for raw in [b'{ "messages" : [] }', b"not json"]:
        client.post("/v1/chat/completions", content=raw)
        assert provider.requests[-1].content == raw


def test_unreachable_upstream_returns_502():
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("boom", request=request)

    upstream = httpx.AsyncClient(transport=httpx.MockTransport(fail))
    with TestClient(create_app(Config(), upstream)) as test_client:
        assert test_client.get("/v1/models").status_code == 502


LOG = "\n".join(f"line {i}" for i in range(200))


def test_repeated_result_is_sent_once(client, provider):
    body = {"messages": [{"role": "tool", "tool_call_id": str(i), "content": LOG} for i in "12"]}
    client.post("/v1/chat/completions", json=body)
    client.post("/v1/chat/completions", json=body)
    assert provider.requests[0].content == provider.requests[1].content  # no memory between them
    first, second = json.loads(provider.requests[0].content)["messages"]
    assert first["content"] == LOG
    assert second["content"].startswith("[same text as the earlier tool output")


def repeated_body(tools: list[tuple[str, str]], **extra) -> dict:
    uses = [{"type": "tool_use", "id": str(i), "name": t} for i, (t, _) in enumerate(tools)]
    results = [
        {"type": "tool_result", "tool_use_id": str(i), "content": text}
        for i, (_, text) in enumerate(tools)
    ]
    messages = [{"role": "assistant", "content": uses}, {"role": "user", "content": results}]
    return {"messages": messages, **extra}


def test_no_pointer_when_the_provider_may_drop_old_results(client, provider):
    management = {"edits": [{"type": "clear_tool_uses_20250919"}]}
    tools = [("Bash", LOG), ("Bash", LOG)]
    client.post("/v1/messages", json=repeated_body(tools))
    client.post("/v1/messages", json=repeated_body(tools, context_management=management))
    assert b"[same text as" in provider.requests[0].content
    assert b"[same text as" not in provider.requests[1].content


def test_no_pointer_when_it_would_also_fit_a_file_read(client, provider):
    edited = LOG.replace("line 100", "line changed")
    body = repeated_body([("Bash", LOG), ("Read", edited), ("Bash", LOG)])
    client.post("/v1/messages", json=body)
    sent = json.loads(provider.requests[0].content)["messages"][1]["content"]
    assert [block["content"] for block in sent] == [LOG, edited, LOG]
