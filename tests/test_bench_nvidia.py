"""Free runs on NVIDIA, with a pretend NVIDIA and a pretend agent. Nothing here goes online."""

import json

import bench
import pytest
from test_bench import AGENT, HUNT, KEY, provider  # noqa: F401
from translate import to_anthropic, to_openai, to_stream

USAGE = {
    "prompt_tokens": 100,
    "completion_tokens": 7,
    "prompt_tokens_details": {"cached_tokens": 0},
}
CALL = {"id": "c1", "type": "function", "function": {"name": "Bash", "arguments": '{"command":1}'}}


def chat(**message) -> dict:
    return {"id": "x", "choices": [{"message": message, "finish_reason": "stop"}], "usage": USAGE}


@pytest.fixture
def nvidia(provider, monkeypatch):  # noqa: F811
    monkeypatch.setattr(bench, "NVIDIA", bench.PROVIDER)
    monkeypatch.setattr(bench, "PROVIDER", "http://127.0.0.1:1")  # must never be used
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    monkeypatch.setenv("NVIDIA_API_KEY", KEY)
    answer = bench.TASKS[HUNT].answer
    monkeypatch.setattr(bench, "AGENT", [bench.sys.executable, "-c", AGENT, "2", "stream", answer])
    provider.reply = (200, json.dumps(chat(content="hi")).encode())
    return provider


def run() -> list[dict]:
    assert bench.main(["--nvidia", "--model", "a/free-model", "--setup", "no-proxy", HUNT]) == 0
    return bench.load()


def test_a_free_run_needs_no_limit_and_counts_tokens(nvidia, capfd):
    [row] = run()
    assert (row["passed"], row["cost"], row["note"]) == (True, 0, "")
    assert (row["input_new"], row["output"], row["requests"]) == (200, 14, 2)
    headers, body = nvidia.seen[0]
    assert headers["authorization"] == f"Bearer {KEY}" and body["model"] == "a/free-model"
    shown = "".join(capfd.readouterr()) + bench.RESULTS.read_text(encoding="utf-8")
    assert KEY not in shown


def test_free_runs_go_on_without_counts_but_say_so(nvidia):
    nvidia.reply = (200, json.dumps({**chat(content="hi"), "usage": None}).encode())
    [row] = run()
    assert (row["cost"], row["note"]) == (0, "no counts")


def test_nvidia_refusing_is_a_fail_that_says_why(nvidia):
    nvidia.reply = (429, b"{}")
    [row] = run()
    assert (row["passed"], row["note"]) == (False, "crash, provider error 429")


def test_the_conversation_is_translated_in_order():
    body = {
        "model": "m",
        "max_tokens": 64_000,
        "system": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}],
        "tools": [{"name": "Bash", "description": "d", "input_schema": {"type": "object"}}],
        "messages": [
            {"role": "user", "content": "do it"},
            {
                "role": "assistant",
                "content": [
                    {"type": "thinking", "thinking": "hm"},
                    {"type": "tool_use", "id": "c1", "name": "Bash", "input": {"command": 1}},
                ],
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "next"},
                    {"type": "tool_result", "tool_use_id": "c1", "content": "out"},
                ],
            },
        ],
    }
    new = to_openai(body)
    assert new["messages"] == [
        {"role": "system", "content": "a\nb"},
        {"role": "user", "content": "do it"},
        {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {**CALL, "function": {"name": "Bash", "arguments": '{"command": 1}'}},
            ],
        },
        {"role": "tool", "tool_call_id": "c1", "content": "out"},
        {"role": "user", "content": "next"},
    ]
    assert new["tools"][0]["function"]["parameters"] == {"type": "object"}
    assert new["max_tokens"] == 16_384


def test_every_reply_gets_its_own_id():
    """Claude Code merges replies that share an id, and then repeats the same step forever."""
    assert to_anthropic(chat(content="a"))["id"] != to_anthropic(chat(content="a"))["id"]


def test_a_tool_call_comes_back_as_claude_code_expects():
    usage = {**USAGE, "prompt_tokens_details": {"cached_tokens": 40}}
    message = to_anthropic({**chat(content=None, tool_calls=[CALL]), "usage": usage})
    assert message["stop_reason"] == "tool_use"
    [block] = message["content"]
    assert block == {"type": "tool_use", "id": "c1", "name": "Bash", "input": {"command": 1}}
    counts = bench.read_counts(to_stream(message), streamed=True)
    assert (counts["input_new"], counts["cache_read"], counts["output"]) == (60, 40, 7)
