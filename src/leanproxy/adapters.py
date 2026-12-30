"""Find tool results in each API format and rewrite only those.

User text, system prompts, tool definitions and model output are never touched.
This module is the contract between the gateway (Dev A) and the optimiser (Dev B).

The transform may remember earlier results, so call it once per result, in message order,
and pass a new one for every request.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass
from typing import Any

Transform = Callable[[str], str]


@dataclass
class Savings:
    chars_before: int = 0
    chars_after: int = 0


def _rewrite_content(
    content: Any, transform: Transform, savings: Savings, text_type: str = "text"
) -> Any:
    """Content is either a string or a list of typed parts."""
    if isinstance(content, str):
        new = transform(content)
        savings.chars_before += len(content)
        savings.chars_after += len(new)
        return new
    if isinstance(content, list):
        return [
            {**part, "text": _rewrite_content(part["text"], transform, savings)}
            if isinstance(part, dict)
            and part.get("type") == text_type
            and isinstance(part.get("text"), str)
            else part
            for part in content
        ]
    return content


def _dicts(value: Any) -> list[dict[str, Any]]:
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def rewrite_anthropic(
    body: dict[str, Any], transform: Transform, skip_tools: Collection[str]
) -> Savings:
    """Rewrite tool_result blocks of a Messages API request in place."""
    savings = Savings()
    names: dict[str, str] = {}
    for message in _dicts(body.get("messages")):
        for block in _dicts(message.get("content")):
            if block.get("type") == "tool_use":
                names[str(block.get("id"))] = str(block.get("name"))
            elif block.get("type") == "tool_result" and "content" in block:
                if names.get(str(block.get("tool_use_id"))) in skip_tools:
                    # Not rewritten, but shown to the transform so its pointers stay unambiguous.
                    _rewrite_content(block["content"], transform, Savings())
                    continue
                block["content"] = _rewrite_content(block["content"], transform, savings)
    return savings


def rewrite_openai(
    body: dict[str, Any], transform: Transform, skip_tools: Collection[str]
) -> Savings:
    """Rewrite role=tool messages of a Chat Completions request in place."""
    savings = Savings()
    names: dict[str, str] = {}
    for message in _dicts(body.get("messages")):
        for call in _dicts(message.get("tool_calls")):
            function = call.get("function")
            if isinstance(function, dict):
                names[str(call.get("id"))] = str(function.get("name"))
        if message.get("role") == "tool" and "content" in message:
            if names.get(str(message.get("tool_call_id"))) in skip_tools:
                # Not rewritten, but shown to the transform so its pointers stay unambiguous.
                _rewrite_content(message["content"], transform, Savings())
                continue
            message["content"] = _rewrite_content(message["content"], transform, savings)
    return savings


def rewrite_responses(
    body: dict[str, Any], transform: Transform, skip_tools: Collection[str]
) -> Savings:
    """Rewrite the function and custom tool outputs of a Responses API request in place."""
    savings = Savings()
    names: dict[str, str] = {}
    for item in _dicts(body.get("input")):
        kind = item.get("type")
        if kind in ("function_call", "custom_tool_call"):
            names[str(item.get("call_id"))] = str(item.get("name"))
        elif kind in ("function_call_output", "custom_tool_call_output") and "output" in item:
            # A request that continues an earlier one by id may not name the tool. The result
            # could then be a file read, so it is treated like one.
            name = names.get(str(item.get("call_id")))
            if name is None or name in skip_tools:
                # Not rewritten, but shown to the transform so its pointers stay unambiguous.
                _rewrite_content(item["output"], transform, Savings(), "input_text")
                continue
            item["output"] = _rewrite_content(item["output"], transform, savings, "input_text")
    return savings
