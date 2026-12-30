"""Let Claude Code use a model that only understands OpenAI-style chat requests.

Only for free test runs on NVIDIA. Pictures and the model's private thinking are left out.
"""

import json
import uuid
from typing import Any

MAX_OUTPUT = 16_384  # Claude Code asks for more than many of these models allow
Json = dict[str, Any]


def text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", f"[{b.get('type')} left out]") for b in content or [])


def to_openai(body: Json) -> Json:
    messages: list[Json] = [{"role": "system", "content": text_of(body.get("system"))}]
    for message in body["messages"]:
        content = message["content"]
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        blocks = [b for b in blocks if b["type"] not in ("thinking", "redacted_thinking")]
        results = [b for b in blocks if b["type"] == "tool_result"]
        calls = [b for b in blocks if b["type"] == "tool_use"]
        words = text_of([b for b in blocks if b["type"] not in ("tool_result", "tool_use")])
        for b in results:  # these must come straight after the call they answer
            answer = text_of(b.get("content"))
            messages.append({"role": "tool", "tool_call_id": b["tool_use_id"], "content": answer})
        role = "assistant" if message["role"] == "assistant" else "user"
        if calls:
            tools = [
                {
                    "id": b["id"],
                    "type": "function",
                    "function": {"name": b["name"], "arguments": json.dumps(b["input"])},
                }
                for b in calls
            ]
            messages.append({"role": role, "content": words or None, "tool_calls": tools})
        elif words:
            messages.append({"role": role, "content": words})
    new: Json = {"model": body["model"], "messages": messages}
    new["max_tokens"] = min(body.get("max_tokens") or MAX_OUTPUT, MAX_OUTPUT)
    if body.get("tools"):
        new["tools"] = [
            {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t["input_schema"],
                },
            }
            for t in body["tools"]
        ]
    return new


def to_anthropic(reply: Json) -> Json:
    choice = reply["choices"][0]
    said, calls = choice["message"].get("content"), choice["message"].get("tool_calls") or []
    blocks: list[Json] = [{"type": "text", "text": said}] if said else []
    for call in calls:
        try:
            given = json.loads(call["function"]["arguments"])
        except ValueError:
            given = {}  # Claude Code tells the model what is missing
        name = call["function"]["name"]
        blocks.append({"type": "tool_use", "id": call["id"], "name": name, "input": given})
    stop = "max_tokens" if choice.get("finish_reason") == "length" else "end_turn"
    usage = reply.get("usage") or {}
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    counts = {}
    if "prompt_tokens" in usage and "completion_tokens" in usage:
        counts = {
            "input_tokens": usage["prompt_tokens"] - cached,
            "cache_read_input_tokens": cached,
            "output_tokens": usage["completion_tokens"],
        }
    return {
        "id": f"msg_{uuid.uuid4().hex}",  # Claude Code merges replies that share an id
        "type": "message",
        "role": "assistant",
        "model": reply.get("model"),
        "content": blocks or [{"type": "text", "text": "(empty reply)"}],
        "stop_reason": "tool_use" if calls else stop,
        "stop_sequence": None,
        "usage": counts,
    }


def to_stream(message: Json) -> bytes:
    """The same message as the events that Claude Code expects."""
    usage = message["usage"] or {"input_tokens": 0, "output_tokens": 0}
    start = {**message, "content": [], "stop_reason": None, "usage": usage}
    events: list[Json] = [{"type": "message_start", "message": start}]
    for i, block in enumerate(message["content"]):
        if block["type"] == "text":
            empty = {"type": "text", "text": ""}
            delta = {"type": "text_delta", "text": block["text"]}
        else:
            empty = {**block, "input": {}}
            delta = {"type": "input_json_delta", "partial_json": json.dumps(block["input"])}
        events += [
            {"type": "content_block_start", "index": i, "content_block": empty},
            {"type": "content_block_delta", "index": i, "delta": delta},
            {"type": "content_block_stop", "index": i},
        ]
    end = {"stop_reason": message["stop_reason"], "stop_sequence": None}
    events += [{"type": "message_delta", "delta": end, "usage": usage}, {"type": "message_stop"}]
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
