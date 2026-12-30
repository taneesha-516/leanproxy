"""Real token counts on /stats, with a fake provider. No API keys or network needed."""

import asyncio
import json
import logging

import httpx
import pytest
from fastapi.testclient import TestClient

from leanproxy.app import USAGE_FIELDS, Config, create_app
from leanproxy.usage import UsageReader


def sse(*events: dict | str) -> bytes:
    lines = [e if isinstance(e, str) else json.dumps(e, ensure_ascii=False) for e in events]
    return "".join(f"event: x\ndata: {line}\n\n" for line in lines).encode()


CLAUDE_USAGE = {
    "input_tokens": 10,
    "cache_read_input_tokens": 200,
    "cache_creation_input_tokens": 70,
    "cache_creation": {"ephemeral_5m_input_tokens": 30, "ephemeral_1h_input_tokens": 40},
    "output_tokens": 5,
}
CLAUDE = {"type": "message", "model": "claude-x", "content": [], "usage": CLAUDE_USAGE}
CLAUDE_EVENTS = [
    {"type": "message_start", "message": {**CLAUDE, "usage": {**CLAUDE_USAGE, "output_tokens": 1}}},
    {"type": "content_block_delta", "delta": {"text": 'é 🎉 "usage" "message_stop"'}},
    {"type": "message_delta", "delta": {}, "usage": {"output_tokens": 5, "input_tokens": None}},
    {"type": "message_stop"},
]
OPENAI_USAGE = {
    "prompt_tokens": 210,
    "completion_tokens": 5,
    "prompt_tokens_details": {"cached_tokens": 200},
}
OPENAI = {"object": "chat.completion", "model": "gpt-x", "choices": [], "usage": OPENAI_USAGE}
OPENAI_EVENTS = [
    {"model": "gpt-x", "choices": [{"delta": {"content": "é 🎉"}}], "usage": None},
    {"model": "gpt-x", "choices": [], "usage": OPENAI_USAGE},
    "[DONE]",
]
RESPONSES = {
    "object": "response",
    "model": "gpt-x",
    "output": [],
    "usage": {
        "input_tokens": 210,
        "input_tokens_details": {"cached_tokens": 200},
        "output_tokens": 5,
        "total_tokens": 215,
    },
}
RESPONSES_EVENTS = [
    {"type": "response.created", "response": {**RESPONSES, "usage": None}},
    {"type": "response.output_text.delta", "delta": 'é 🎉 "usage"'},
    {"type": "response.completed", "response": RESPONSES},
]
CLAUDE_COUNTS = (10, 200, 30, 40, 5)
OPENAI_COUNTS = (10, 200, 0, 0, 5)
FORMATS = {
    "claude": ("/v1/messages", json.dumps(CLAUDE).encode(), CLAUDE_COUNTS),
    "claude stream": ("/v1/messages", sse(*CLAUDE_EVENTS), CLAUDE_COUNTS),
    "openai": ("/v1/chat/completions", json.dumps(OPENAI).encode(), OPENAI_COUNTS),
    "openai stream": ("/v1/chat/completions", sse(*OPENAI_EVENTS), OPENAI_COUNTS),
    "responses": ("/v1/responses", json.dumps(RESPONSES).encode(), OPENAI_COUNTS),
    "responses stream": ("/v1/responses", sse(*RESPONSES_EVENTS), OPENAI_COUNTS),
}


def without(usage: dict, **changes: object) -> bytes:
    return json.dumps({**CLAUDE, "usage": {**usage, **changes}}).encode()


UNKNOWN = {
    "no counts": b'{"type": "message", "content": []}',
    "an error": b'{"type": "error", "error": {"message": "overloaded"}}',
    "not JSON": b"<html>bad gateway</html>",
    "empty": b"",
    "a list": b"[1]",
    "text as count": without(CLAUDE_USAGE, output_tokens="5"),
    "negative count": without(CLAUDE_USAGE, input_tokens=-1),
    "hour above total": without(CLAUDE_USAGE, cache_creation_input_tokens=1),
    "extra steps": without(CLAUDE_USAGE, iterations=[{"type": "compaction"}]),
    "unknown format": json.dumps({**CLAUDE, "type": None}).encode(),
    "cut-off responses stream": sse(*RESPONSES_EVENTS[:-1]),
    "failed response": sse({"type": "response.failed", "response": {**RESPONSES, "usage": None}}),
    "cut-off stream": sse(*CLAUDE_EVENTS[:-1]),
    "stream without counts": sse(OPENAI_EVENTS[0], "[DONE]"),
    "broken stream": sse('{"usage": ', *CLAUDE_EVENTS),
}


def proxy(reply: bytes, requests: list[httpx.Request] | None = None) -> TestClient:
    def provider(request: httpx.Request) -> httpx.Response:
        if requests is not None:
            requests.append(request)

        async def chunks():
            yield reply

        kind = "text/event-stream" if b"data: " in reply else "application/json"
        return httpx.Response(200, headers={"content-type": kind}, content=chunks())

    config = Config("http://anthropic.test", "http://openai.test", True, frozenset())
    return TestClient(
        create_app(config, httpx.AsyncClient(transport=httpx.MockTransport(provider)))
    )


def counted(client: TestClient) -> tuple[int, ...]:
    stats = client.get("/stats").json()
    return tuple(stats[name] for name in (*USAGE_FIELDS, "usage_unknown"))


@pytest.mark.parametrize("name", FORMATS)
def test_counts_are_added_up_and_the_reply_is_unchanged(name):
    path, reply, counts = FORMATS[name]
    with proxy(reply) as client:
        for _ in range(2):
            assert client.post(path, json={"messages": []}).content == reply
        assert counted(client) == (*(2 * n for n in counts), 0)


@pytest.mark.parametrize("name", ["claude stream", "openai stream", "responses stream"])
@pytest.mark.parametrize("ending", [b"\n", b"\r\n"])
def test_a_stream_can_be_split_anywhere(name, ending):
    _, reply, counts = FORMATS[name]
    reply = reply.replace(b"\n", ending)
    for size in range(1, len(reply) + 1):
        reader = UsageReader(streamed=True)
        for start in range(0, len(reply), size):
            reader.feed(reply[start : start + size])
        usage = reader.result()
        assert usage and tuple(getattr(usage, field) for field in USAGE_FIELDS) == counts
        assert usage.model in ("claude-x", "gpt-x")


@pytest.mark.parametrize("name", UNKNOWN)
def test_unreadable_counts_are_unknown_and_not_zero(name):
    with proxy(UNKNOWN[name]) as client:
        assert client.post("/v1/messages", json={"messages": []}).content == UNKNOWN[name]
        assert counted(client) == (0, 0, 0, 0, 0, 1)


def test_a_write_without_a_split_is_a_five_minute_one():
    reader = UsageReader(streamed=False)
    reader.feed(without(CLAUDE_USAGE, cache_creation=None))
    usage = reader.result()
    assert usage and (usage.cache_write_5m, usage.cache_write_1h) == (70, 0)


def test_a_huge_reply_is_unknown(monkeypatch):
    monkeypatch.setattr("leanproxy.usage.MAX_BUFFER", 10)
    with proxy(FORMATS["claude"][1]) as client:
        assert client.post("/v1/messages", json={}).content == FORMATS["claude"][1]
        assert counted(client) == (0, 0, 0, 0, 0, 1)


def test_requests_that_use_no_tokens_are_not_counted():
    with proxy(b'{"input_tokens": 9}') as client:
        client.post("/v1/messages/count_tokens", json={"messages": []})
        client.post("/v1/responses/input_tokens", json={"input": []})
        client.get("/v1/models")
        assert counted(client) == (0, 0, 0, 0, 0, 0)


def test_no_usage_option_is_added():
    requests: list[httpx.Request] = []
    body = {"stream": True, "messages": [{"role": "tool", "content": "same line\n" * 50}]}
    with proxy(FORMATS["openai stream"][1], requests) as client:
        client.post("/v1/chat/completions", json=body)
    assert json.loads(requests[0].content).keys() == body.keys()


@pytest.mark.parametrize("hang_up", [False, True])
def test_each_chunk_is_passed_on_before_the_next_is_made(hang_up):
    """Also counts a reply when the agent hangs up while it gets the last chunk."""
    chunks = [sse(event) for event in CLAUDE_EVENTS]
    log: list[tuple[str, bytes]] = []

    async def produce():
        for chunk in chunks:
            log.append(("made", chunk))
            yield chunk

    def provider(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=produce())

    async def send(message):
        if message["type"] == "http.response.body" and message["body"]:
            log.append(("sent", message["body"]))
            if hang_up and message["body"] == chunks[-1]:
                raise OSError("client is gone")

    async def receive():
        if not started:
            started.append(True)
            return {"type": "http.request", "body": b"{}", "more_body": False}
        await asyncio.Event().wait()

    started: list[bool] = []
    app = create_app(
        Config("http://a.test"), httpx.AsyncClient(transport=httpx.MockTransport(provider))
    )
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.4"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/v1/messages",
        "raw_path": b"/v1/messages",
        "query_string": b"",
        "headers": [],
    }

    async def run() -> dict:
        try:
            await app(scope, receive, send)
        except Exception:
            assert hang_up
        # The server's event loop finishes a reply that nobody reads any more.
        await asyncio.get_running_loop().shutdown_asyncgens()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app)) as client:
            return (await client.get("http://proxy.test/stats")).json()

    stats = asyncio.run(run())
    assert log == [(what, chunk) for chunk in chunks for what in ("made", "sent")]
    assert tuple(stats[field] for field in USAGE_FIELDS) == CLAUDE_COUNTS


def test_keys_and_messages_are_never_logged(caplog, capfd):
    caplog.set_level(logging.DEBUG)
    body = {"messages": [{"role": "user", "content": "MARKER-TEXT"}]}
    replies = [FORMATS["claude stream"][1], b"data: MARKER-TEXT {broken", b"MARKER-TEXT"]
    for reply in replies:
        with proxy(reply) as client:
            client.post("/v1/messages", json=body, headers={"x-api-key": "sk-fake-key"})
            stats = client.get("/stats").text
        out = capfd.readouterr()
        for secret in ("MARKER-TEXT", "sk-fake-key"):
            assert secret not in caplog.text + out.out + out.err + stats
