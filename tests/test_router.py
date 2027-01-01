"""The rule for the cheaper model. The example steps are the table in docs/routing.md."""

import copy
from pathlib import Path

import pytest

from leanproxy import router
from leanproxy.router import Route, route, switch_saving

STRONG, HAIKU, SONNET = "claude-opus-5-6", "claude-haiku-5-5", "claude-sonnet-5-6"
DOC = Path(__file__).parents[1] / "docs" / "routing.md"
ROWS = [
    [cell.strip() for cell in line.strip("|\n").split("|")]
    for line in DOC.read_text(encoding="utf-8").splitlines()
    if line.startswith("| ")
][2:]


def request(tool: str = "Read", chars: int = 1_000, old: int = 40_000, **more) -> dict:
    """An agent's request whose last step returned `chars` characters from `tool`."""
    cache = {"cache_control": {"type": "ephemeral"}}
    use = {"type": "tool_use", "id": "a", "name": tool, "input": {}}
    result = {"type": "tool_result", "tool_use_id": "a", "content": "x" * chars, **cache}
    if tool == "none":
        use, result = {"type": "text", "text": "Done."}, {"type": "text", "text": "x" * chars}
    body = {
        "model": STRONG,
        "max_tokens": 32_000,
        "stream": True,
        "system": [{"type": "text", "text": "You are an agent.", **cache}],
        "tools": [{"name": tool, "description": "d", "input_schema": {"type": "object"}}],
        "messages": [
            {"role": "user", "content": "x" * old},
            {"role": "assistant", "content": [use]},
            {"role": "user", "content": [result]},
        ],
    }
    return body | more


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row[0])
def test_every_example_in_the_document(row):
    _, tool, chars, old, small, last, answer = row
    cheap = {"haiku": HAIKU, "sonnet": SONNET}[small]
    body = request(tool, int(chars.replace(",", "")), int(old.replace(",", "")))
    used = {"strong": STRONG, "cheap": cheap, "none": None}[last]
    chosen = route(body, used, STRONG, cheap)
    assert chosen.model == {"cheap": cheap, "agent": STRONG}[answer]
    assert chosen.reason


def test_there_are_enough_examples():
    assert len(ROWS) >= 20


def test_the_saving_by_hand(monkeypatch):
    # 40,000 old and 4,000 new characters. Strong: 10,000 and 1,000 tokens. Cheap: 14,666.
    monkeypatch.setattr(router.json, "dumps", lambda x, **_: '"cache_control": {'.ljust(size(x)))

    def size(part):
        return 4_000 if isinstance(part, list) else 44_000

    stay = (0.20 * 10_000 + 5 * 1_000 + 20 * 300) + (0.20 * 11_000 + 5 * 300)
    switch = (0.125 * 14_666 + 0.50 * 300) + (0.20 * 10_000 + 5 * 1_300)
    assert switch_saving(request(), STRONG, HAIKU) == pytest.approx((stay - switch) / 1e6)


def test_the_switch_must_pay():
    """Search the size where a switch stops paying: just below it, switch; just above, do not."""
    low, high = 1_000, 1_000_000
    while high - low > 1:
        middle = (low + high) // 2
        saving = switch_saving(request(old=middle), STRONG, HAIKU)
        low, high = (middle, high) if saving > 0 else (low, middle)
    assert route(request(old=low), STRONG, STRONG, HAIKU).model == HAIKU
    assert route(request(old=high), STRONG, STRONG, HAIKU) == (STRONG, "the switch does not pay")


def test_a_one_hour_cache_costs_more_to_write():
    body = request()
    hour = copy.deepcopy(body)
    hour["system"][0]["cache_control"]["ttl"] = "1h"
    assert switch_saving(hour, STRONG, SONNET) < switch_saving(body, STRONG, SONNET)


def test_without_a_cache_there_is_no_discount_to_lose():
    body = request(system="You are an agent.")
    del body["messages"][-1]["content"][0]["cache_control"]
    assert route(body, STRONG, STRONG, SONNET).model == SONNET


def test_an_unknown_price_keeps_the_agents_model():
    body = request(model="claude-new-9")
    assert route(body, None, "claude-new-9", HAIKU) == ("claude-new-9", "unknown price")
    assert route(request(), None, STRONG, "claude-new-9").model == STRONG


def test_another_model_is_the_users_choice():
    body = request(model="claude-fable-5-2")
    assert route(body, None, STRONG, HAIKU) == ("claude-fable-5-2", "not the strong model")


IMAGE = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": ""}}
USER = {"role": "user", "content": "Hi"}


@pytest.mark.parametrize(
    "more",
    [
        {"max_tokens": 200_000},
        {"temperature": 0.5},
        {"new_field": 1},
        {"thinking": {"type": "enabled", "budget_tokens": 1024}},
        {"thinking": {"type": "disabled"}},
        {"thinking": {"type": "adaptive", "display": "updates"}},
        {"tool_choice": {"type": "tool", "name": "Read"}},
        {"output_config": {"format": {}}},
        {"context_management": {"edits": [{"type": "clear_tool_uses_20250919"}]}},
        {"tools": [{"type": "web_search_20250305", "name": "web_search"}]},
        {"messages": [{"role": "user", "content": [IMAGE]}, *request()["messages"]]},
        {"messages": [USER | {"output_config": {"effort": "low"}}, *request()["messages"]]},
        {"messages": [USER | {"role": "other"}, *request()["messages"]]},
    ],
)
def test_a_request_the_cheap_model_may_refuse(more):
    assert route(request(**more), None, STRONG, HAIKU) == (STRONG, "the cheap model may refuse it")


def test_what_claude_code_normally_sends_is_accepted():
    more = {
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": "high"},
        "context_management": {"edits": [{"type": "clear_thinking_20251015", "keep": "all"}]},
        "metadata": {"user_id": "u"},
    }
    messages = [{"role": "system", "content": "Be short."}, *request()["messages"]]
    assert route(request(messages=messages, **more), None, STRONG, HAIKU).model == HAIKU


def last(**more) -> dict:
    body = request()
    body["messages"][-1]["content"][0] |= more
    return body


def test_an_error_or_extra_text_is_not_simple():
    extra = request()
    extra["messages"][-1]["content"].append({"type": "text", "text": "Now plan it."})
    for body in (last(is_error=True), last(tool_use_id="b"), extra):
        assert route(body, None, STRONG, HAIKU) == (STRONG, "not a simple step")


@pytest.mark.parametrize(
    "more",
    [
        {"messages": None},
        {"messages": [1, 2]},
        {"messages": [{}, {}]},
        {"max_tokens": "many"},
        {"max_tokens": None},
        {"thinking": 1},
        {"tools": 5},
        {"messages": last(content=[IMAGE])["messages"]},
        {"messages": last(content=7)["messages"]},
    ],
)
def test_a_strange_request_keeps_the_agents_model(more):
    assert route(request(**more), None, STRONG, HAIKU).model == STRONG


@pytest.mark.parametrize("body", [None, [], "x", {}, {"model": 1}])
def test_a_request_without_a_model_is_not_an_error(body):
    assert route(body, None, STRONG, HAIKU) == Route("", "strange request")


def test_the_rule_changes_nothing_and_always_answers_the_same():
    body = request()
    before = copy.deepcopy(body)
    assert route(body, None, STRONG, HAIKU) == route(body, None, STRONG, HAIKU)
    assert body == before


def test_the_reason_never_holds_text_from_the_request():
    body = request(chars=0)
    body["messages"][-1]["content"][0]["content"] = "SECRET-MARKER"
    body["messages"][0]["content"] = "SECRET-MARKER"
    assert "SECRET" not in route(body, None, STRONG, HAIKU).reason
