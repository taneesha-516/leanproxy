"""End-to-end through the app, with a fake provider. No API keys or network needed."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from leanproxy.__main__ import main
from leanproxy.app import Config, create_app
from leanproxy.transforms import METHODS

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


def test_broken_character_does_not_change_how_old_results_are_sent(client, provider):
    body = anthropic_body("Bash")
    client.post("/v1/messages", content=json.dumps(body))
    use = {"type": "tool_use", "id": "2", "name": "Bash"}
    result = {"type": "tool_result", "tool_use_id": "2", "content": "bad \ud800 character"}
    body["messages"] += [
        {"role": "assistant", "content": [use]},
        {"role": "user", "content": [result]},
    ]
    client.post("/v1/messages", content=json.dumps(body))
    first, second = (json.loads(r.content)["messages"] for r in provider.requests)
    assert second[:2] == first
    assert second[2:] == body["messages"][2:]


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


LONG = "\n".join(f"step {i} compiled module_{i}" for i in range(60))
# One text per method that only this method shortens. `duplicate` needs the same text twice.
SHORTENED_BY = {
    "json": json.dumps({"rows": [1, 2, 3]}, indent=2),
    "noise": "\x1b[31mred\x1b[0m",
    "repeats": NOISY,
    "paths": "src/a.py:1:x\nsrc/a.py:2:y",
    "duplicate": LONG,
}


def send_all(client: TestClient, provider: Provider) -> dict[str, str]:
    """Send every text in one request; return what the provider got for each method."""
    texts = {**SHORTENED_BY, "first": LONG}
    order = ["first", *METHODS]
    content = [{"type": "tool_result", "tool_use_id": m, "content": texts[m]} for m in order]
    body = {"model": "m", "messages": [{"role": "user", "content": content}]}
    client.post("/v1/messages", json=body)
    sent = json.loads(provider.requests[-1].content)["messages"][0]["content"]
    return {block["tool_use_id"]: block["content"] for block in sent}


@pytest.mark.parametrize("off", ["", *METHODS])
def test_only_the_listed_method_is_off(monkeypatch, provider, off):
    monkeypatch.setenv("LEAN_DISABLE_METHODS", f" {off} ,")
    upstream = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    with TestClient(create_app(client=upstream)) as client:
        monkeypatch.setenv("LEAN_DISABLE_METHODS", "json,noise,repeats,duplicate,paths")
        sent = send_all(client, provider)  # the change after start has no effect
    assert {m for m in METHODS if sent[m] == SHORTENED_BY[m]} == ({off} if off else set())


def test_unknown_method_name_stops_the_start(monkeypatch):
    monkeypatch.setenv("LEAN_DISABLE_METHODS", "json,pathz")
    monkeypatch.setattr("uvicorn.run", lambda *_, **__: pytest.fail("the proxy started"))
    with pytest.raises(SystemExit, match="pathz.*json, noise, repeats, duplicate, paths"):
        main()


FAKE_KEY = "sk-fake-key-in-a-tool-result"
TEST_RUN = [f"tests/a.py::test_{i} PASSED" for i in range(30)]
TEST_RUN += [f"FAILED {FAKE_KEY}", "== 1 failed, 30 passed in 1s =="]


def send_test_run(provider, monkeypatch, home, tool="Bash") -> str:
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    upstream = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    body = anthropic_body(tool)
    body["messages"][1]["content"][0]["content"] = "\n".join(TEST_RUN)
    with TestClient(create_app(Config("http://anthropic.test"), upstream)) as test_client:
        test_client.post("/v1/messages", json=body)
    return sent_result(provider)


def test_hidden_lines_are_saved_first_and_never_logged(
    provider, monkeypatch, tmp_path, caplog, capfd
):
    caplog.set_level(0)
    monkeypatch.setenv("LEAN_ENABLE_METHODS", "tests")
    sent = send_test_run(provider, monkeypatch, tmp_path)
    assert "PASSED" not in sent and FAKE_KEY in sent
    [copy] = (tmp_path / ".leanproxy/store").iterdir()
    assert f"leanproxy show {copy.name}]" in sent
    assert copy.read_text() == "\n".join(TEST_RUN)
    assert FAKE_KEY not in caplog.text + "".join(capfd.readouterr())


@pytest.mark.parametrize(
    ("settings", "tool"),
    [({}, "Bash"), ({"tests": "1", "LEAN_DOCKER": "1"}, "Bash"), ({"tests": "1"}, "Read")],
)
def test_nothing_is_hidden_by_default_in_docker_or_in_a_file(
    provider, monkeypatch, tmp_path, settings, tool
):
    if "tests" in settings:
        monkeypatch.setenv("LEAN_ENABLE_METHODS", "tests")
    if "LEAN_DOCKER" in settings:
        monkeypatch.setenv("LEAN_DOCKER", "1")
    assert send_test_run(provider, monkeypatch, tmp_path, tool) == "\n".join(TEST_RUN)
    if tool == "Bash":
        assert not (tmp_path / ".leanproxy").exists()


def test_the_full_text_is_sent_if_it_cannot_be_saved(provider, monkeypatch, tmp_path):
    (tmp_path / ".leanproxy").write_text("a file is in the way")
    monkeypatch.setenv("LEAN_ENABLE_METHODS", "tests,logs,traces")
    assert send_test_run(provider, monkeypatch, tmp_path) == "\n".join(TEST_RUN)


def test_an_unknown_hiding_method_stops_the_start(monkeypatch):
    monkeypatch.setenv("LEAN_ENABLE_METHODS", "tests,log")
    with pytest.raises(SystemExit, match="LEAN_ENABLE_METHODS has unknown names: log"):
        Config()
