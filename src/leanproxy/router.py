"""The rule that picks the user's cheaper model for a simple step.

`docs/routing.md` has the same rule in words, with examples. It only answers which model: it never
changes the request, and it has no memory, clock or AI call.
"""

import json
from typing import Any, NamedTuple

from .prices import cost

LOOK_UP_TOOLS = {"Read", "Grep", "Glob", "LS"}  # they find things and change nothing
SIMPLE_CHARS = 4_000
OUTPUT_TOKENS = 300  # a guess: the next step of a simple step is mostly one short tool call

# Everything below is what the provider's documentation (read on 2026-12-27) says these models
# accept. Anything else could be refused, so such a request stays on the agent's model.
CHEAP_MODELS = {"claude-haiku-5-5", "claude-sonnet-5-6", "claude-sonnet-5-5"}
FIELDS = {"model", "messages", "system", "tools", "max_tokens", "stream", "metadata"}
FIELDS |= {"thinking", "tool_choice", "output_config", "context_management"}
MAX_OUTPUT = 128_000
BLOCKS = {"text", "tool_use", "tool_result", "thinking", "redacted_thinking"}
TOOL_FIELDS = {"name", "description", "input_schema", "cache_control", "type"}
KEEP_THINKING = {"edits": [{"type": "clear_thinking_20251015", "keep": "all"}]}


class Route(NamedTuple):
    model: str
    reason: str  # always one of the fixed texts below, never text from the request


def route(body: Any, last_model: str | None, strong: str, cheap: str) -> Route:
    """The model for this request. `last_model` is the one this conversation used last."""
    asked = body.get("model") if isinstance(body, dict) else None
    if not isinstance(asked, str):
        return Route("", "strange request")
    try:
        if asked != strong:
            return Route(asked, "not the strong model")
        if not simple(body["messages"]):
            return Route(asked, "not a simple step")
        if cheap not in CHEAP_MODELS or not accepted(body):
            return Route(asked, "the cheap model may refuse it")
        saving = switch_saving(body, strong, cheap)
        if saving is None:
            return Route(asked, "unknown price")
        if last_model == cheap:  # its discount is already paid for
            return Route(cheap, "simple step, already on the cheap model")
        if saving <= 0:
            return Route(asked, "the switch does not pay")
        return Route(cheap, "simple step, and the switch pays")
    except Exception:  # an unusual request must never stop the agent
        return Route(asked, "strange request")


def simple(messages: list[dict[str, Any]]) -> bool:
    """The agent only gets back a little text from tools that look things up."""
    if len(messages) < 2 or messages[-1]["role"] != "user" or messages[-2]["role"] != "assistant":
        return False
    before, results = messages[-2]["content"], messages[-1]["content"]
    if isinstance(before, str) or isinstance(results, str) or not results:
        return False
    tools = {block["id"]: block["name"] for block in before if block["type"] == "tool_use"}
    chars = 0
    for block in results:
        if block["type"] != "tool_result" or block.get("is_error"):
            return False
        if tools.get(block["tool_use_id"]) not in LOOK_UP_TOOLS:
            return False
        content = block.get("content") or ""
        chars += len(content) if isinstance(content, str) else sum(len(x["text"]) for x in content)
    return chars <= SIMPLE_CHARS


def accepted(body: dict[str, Any]) -> bool:
    """True if the documentation says that every cheap model takes this request."""
    thinking = body.get("thinking", {"type": "adaptive"})
    if (
        not body.keys() <= FIELDS
        or body["max_tokens"] > MAX_OUTPUT
        or thinking["type"] != "adaptive"
        or not thinking.keys() <= {"type", "display"}
        or thinking.get("display", "omitted") not in ("omitted", "summarized")
        or body.get("tool_choice", {"type": "auto"}) != {"type": "auto"}
        or not body.get("output_config", {}).keys() <= {"effort"}
        or body.get("context_management", KEEP_THINKING) != KEEP_THINKING
    ):
        return False
    for tool in body.get("tools", []):
        if not tool.keys() <= TOOL_FIELDS or tool.get("type", "custom") != "custom":
            return False
    for message in body["messages"]:
        if not message.keys() <= {"role", "content"}:
            return False
        if message["role"] not in ("user", "assistant", "system"):
            return False
        content = message["content"]
        for block in [] if isinstance(content, str) else content:
            if block["type"] not in BLOCKS:
                return False
            inner = block.get("content") or ""  # only a tool result has it
            if not isinstance(inner, str) and any(x["type"] != "text" for x in inner):
                return False
    return True


def switch_saving(body: dict[str, Any], strong: str, cheap: str) -> float | None:
    """US dollars saved by one step on the cheap model, or None if a price is unknown.

    Counts this step and the return to the strong model after it. The strong model has the old
    messages in its cache. The cheap model pays to write them all in its own.
    """
    text = json.dumps(body, ensure_ascii=False)
    new = len(json.dumps(body["messages"][-2:], ensure_ascii=False))
    old = len(text) - new
    cached = '"cache_control": {' in text
    hour = '"ttl": "1h"' in text

    def price(model: str, read: float, write: float, output: int) -> float | None:
        if not cached:
            return cost(model, int(read + write), 0, 0, 0, output)
        short, long = (0, int(write)) if hour else (int(write), 0)
        return cost(model, 0, int(read), short, long, output)

    # ponytail: characters are not tokens. 4 per token for the strong model and 3 for the cheap
    # one, so an error counts against the switch. Use the real counts of the last reply if routing
    # turns out to be worth it.
    o, n, out = old / 4, new / 4, OUTPUT_TOKENS
    stay = price(strong, o, n, out), price(strong, o + n, out, 0)
    switch = price(cheap, 0, (old + new) / 3, out), price(strong, o, n + out, 0)
    if None in stay or None in switch:
        return None
    return sum(x or 0 for x in stay) - sum(x or 0 for x in switch)
