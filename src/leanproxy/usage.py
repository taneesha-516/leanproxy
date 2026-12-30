"""Read the provider's own token counts from a copy of a reply.

A reply we cannot read gives None ("unknown"), never zero and never an error: the agent already
has its bytes. Never log a reply or put one in an error message.
"""

import json
from dataclasses import dataclass
from typing import Any

RESPONSE_END = ("response.completed", "response.incomplete", "response.failed")
MAX_BUFFER = 16 * 1024 * 1024  # bytes; a larger reply (or line of a stream) counts as unknown


@dataclass(frozen=True)
class Usage:
    """Tokens of one reply. No token is in two fields, because each field has its own price."""

    model: str
    input_new: int
    cache_read: int
    cache_write_5m: int
    cache_write_1h: int
    output: int


class UsageReader:
    """Feed it every chunk of one reply, then ask for the result."""

    def __init__(self, streamed: bool) -> None:
        self._streamed = streamed
        self._buffer = bytearray()  # the whole reply, or the unfinished last line of a stream
        self._reply: dict[str, Any] = {"usage": {}}
        self._finished = False
        self._failed = False

    def feed(self, chunk: bytes) -> None:
        if self._failed:
            return
        self._buffer += chunk
        if self._streamed and b"\n" in chunk:
            *lines, self._buffer = self._buffer.split(b"\n")
            for line in lines:
                self._read_line(line)
        if len(self._buffer) > MAX_BUFFER:
            self._failed = True
            self._buffer.clear()

    def result(self) -> Usage | None:
        try:
            if self._streamed:
                self._read_line(self._buffer)
            else:
                self._reply = json.loads(self._buffer)
                self._finished = True
            # A stream that was cut off has not sent its last count yet.
            return _usage(self._reply) if self._finished and not self._failed else None
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            return None

    def _read_line(self, line: bytes | bytearray) -> None:
        """Keep the counts from one line of a stream. Later counts replace earlier ones."""
        if not line.startswith(b"data:"):
            return
        data = line[5:].strip()
        if data == b"[DONE]":  # the end of an OpenAI stream
            self._finished = True
        if b'"usage"' not in data and b'"message_stop"' not in data:
            return  # most lines: not worth parsing
        try:
            event = json.loads(data)
            kind = event.get("type")  # OpenAI chat chunks have none
            if kind == "message_stop":  # the end of a Claude stream
                self._finished = True
            if kind in RESPONSE_END:  # holds the whole reply
                self._reply = event["response"]
                self._finished = True
            if kind not in (None, "message_start", "message_delta"):
                return
            part = event["message"] if kind == "message_start" else event
            if kind:
                self._reply["type"] = "message"
            self._reply["model"] = part.get("model") or self._reply.get("model")
            counts = part.get("usage") or {}
            self._reply["usage"] |= {k: v for k, v in counts.items() if v is not None}
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            self._failed = True


def _usage(reply: dict[str, Any]) -> Usage | None:
    usage = reply["usage"]
    if reply.get("type") == "message":  # Claude: input_tokens leaves cached tokens out
        if any(step.get("type") != "message" for step in usage.get("iterations") or []):
            return None  # the totals leave out extra steps, such as summarising old turns
        written = usage.get("cache_creation_input_tokens") or 0
        # Without a split, a write is a 5-minute one: that is Claude's default.
        hour = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
        cached = usage.get("cache_read_input_tokens") or 0
        counts = (usage["input_tokens"], cached, written - hour, hour, usage["output_tokens"])
    elif str(reply.get("object")).startswith("response"):  # OpenAI: input_tokens includes cached
        cached = (usage.get("input_tokens_details") or {}).get("cached_tokens") or 0
        counts = (usage["input_tokens"] - cached, cached, 0, 0, usage["output_tokens"])
    else:  # OpenAI chat: prompt_tokens includes cached tokens
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        counts = (usage["prompt_tokens"] - cached, cached, 0, 0, usage["completion_tokens"])
    if any(type(count) is not int or count < 0 for count in counts):
        return None
    return Usage(str(reply.get("model")), *counts)
