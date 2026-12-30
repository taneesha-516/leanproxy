"""HTTP gateway: optimise the request, forward it, stream the response back."""

import json
import os
from collections.abc import AsyncIterator, Callable, Collection
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse

from leanproxy.adapters import rewrite_anthropic, rewrite_openai, rewrite_responses
from leanproxy.hiding import HIDERS, hide
from leanproxy.store import Store
from leanproxy.transforms import METHODS, new_optimiser
from leanproxy.usage import UsageReader

DROP_REQUEST = {"host", "content-length", "connection", "accept-encoding", "x-leanproxy"}
DROP_RESPONSE = {"content-length", "connection", "transfer-encoding", "keep-alive"}
REWRITERS = {
    "v1/messages": rewrite_anthropic,
    "v1/chat/completions": rewrite_openai,
    "v1/responses": rewrite_responses,
}
FREE = {"v1/messages/count_tokens", "v1/responses/input_tokens"}  # these only count tokens
USAGE_FIELDS = ("input_new", "cache_read", "cache_write_5m", "cache_write_1h", "output")


def _skip_tools_from_env() -> frozenset[str]:
    raw = os.getenv("LEAN_SKIP_TOOLS", "Read,read_file,view")
    return frozenset(name.strip() for name in raw.split(",") if name.strip())


def _methods_from_env(variable: str, valid: Collection[str]) -> frozenset[str]:
    names = {name.strip() for name in os.getenv(variable, "").split(",")} - {""}
    if unknown := sorted(names - set(valid)):
        # Stop here: a typo that is quietly ignored would spoil a benchmark run.
        raise SystemExit(
            f"{variable} has unknown names: {', '.join(unknown)}. Valid names: {', '.join(valid)}"
        )
    return frozenset(names)


def _disabled_methods_from_env() -> frozenset[str]:
    return _methods_from_env("LEAN_DISABLE_METHODS", METHODS)


def _hiding_methods_from_env() -> frozenset[str]:
    names = _methods_from_env("LEAN_ENABLE_METHODS", HIDERS)
    # In a container the agent cannot reach the saved copies, so nothing may be hidden.
    return frozenset() if os.getenv("LEAN_DOCKER") else names


@dataclass
class Config:
    anthropic_upstream: str = field(
        default_factory=lambda: os.getenv("ANTHROPIC_UPSTREAM", "https://api.anthropic.com")
    )
    openai_upstream: str = field(
        default_factory=lambda: os.getenv("OPENAI_UPSTREAM", "https://api.openai.com")
    )
    enabled: bool = field(default_factory=lambda: os.getenv("LEAN_ENABLED", "1") != "0")
    skip_tools: Collection[str] = field(default_factory=_skip_tools_from_env)
    disabled_methods: Collection[str] = field(default_factory=_disabled_methods_from_env)
    hiding_methods: Collection[str] = field(default_factory=_hiding_methods_from_env)


def _new_shortener(config: Config) -> Callable[[str], str]:
    """Hide lines, but only from a text whose full copy is saved."""
    if not config.hiding_methods:
        return lambda text: text
    store = Store()

    # ponytail: the adapters show file reads to the optimiser too, so a file that looks like a log
    # gets a copy although it is sent in full. The copy is private and gone after 24 hours.
    def shorten(text: str) -> str:
        short = hide(text, config.hiding_methods)
        return short if len(short) < len(text) and store.save(text) else text

    return shorten


def _shrink(
    raw: bytes, path: str, config: Config, stats: dict[str, int], shorten: Callable[[str], str]
) -> bytes:
    """Return a smaller request body, or the original bytes if anything is unexpected."""
    rewrite = REWRITERS.get(path)
    if rewrite is None:
        return raw
    try:
        body: Any = json.loads(raw)
        if not isinstance(body, dict):
            return raw
        optimiser = new_optimiser(body, config.disabled_methods, shorten)
        savings = rewrite(body, optimiser, config.skip_tools)
        if savings.chars_after >= savings.chars_before:
            return raw
        # ASCII escapes, so a lone surrogate in one message cannot make this raise and
        # send older messages unshrunk.
        encoded = json.dumps(body, separators=(",", ":")).encode()
    except (ValueError, RecursionError):
        return raw
    stats["tool_chars_before"] += savings.chars_before
    stats["tool_chars_after"] += savings.chars_after
    return encoded


def _count(reader: UsageReader, stats: dict[str, int]) -> None:
    usage = reader.result()
    if usage is None:
        stats["usage_unknown"] += 1
        return
    for name in USAGE_FIELDS:
        stats[name] += getattr(usage, name)


def create_app(config: Config | None = None, client: httpx.AsyncClient | None = None) -> FastAPI:
    config = config or Config()
    http = client or httpx.AsyncClient(timeout=httpx.Timeout(600, connect=10))
    shorten = _new_shortener(config)
    stats = {"requests": 0, "tool_chars_before": 0, "tool_chars_after": 0}
    stats |= dict.fromkeys((*USAGE_FIELDS, "usage_unknown"), 0)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await http.aclose()

    app = FastAPI(title="leanproxy", lifespan=lifespan)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/stats")
    async def read_stats() -> dict[str, int]:
        saved = stats["tool_chars_before"] - stats["tool_chars_after"]
        # Rough estimate only. The token counts in `stats` are the provider's own numbers.
        return {**stats, "estimated_tokens_saved": saved // 4}

    @app.get("/dashboard")
    async def dashboard() -> FileResponse:
        return FileResponse(Path(__file__).with_name("dashboard.html"))

    @app.api_route("/v1/{rest:path}", methods=["GET", "POST", "DELETE"])
    async def proxy(rest: str, request: Request) -> Response:
        path = f"v1/{rest}"
        anthropic = "anthropic-version" in request.headers or rest.startswith("messages")
        base = config.anthropic_upstream if anthropic else config.openai_upstream

        body = await request.body()
        stats["requests"] += 1
        opted_out = request.headers.get("x-leanproxy", "").lower() == "off"
        if request.method == "POST" and config.enabled and not opted_out:
            body = _shrink(body, path, config, stats, shorten)

        headers = [(k, v) for k, v in request.headers.items() if k not in DROP_REQUEST]
        headers.append(("accept-encoding", "identity"))
        url = f"{base.rstrip('/')}/{path}"
        if request.url.query:
            url += f"?{request.url.query}"

        upstream_request = http.build_request(request.method, url, headers=headers, content=body)
        try:
            upstream = await http.send(upstream_request, stream=True)
        except httpx.HTTPError as error:
            message = f"leanproxy could not reach upstream: {type(error).__name__}"
            return JSONResponse({"error": {"message": message}}, status_code=502)

        billed = request.method == "POST" and path not in FREE
        reader = UsageReader("event-stream" in upstream.headers.get("content-type", ""))

        async def relay() -> AsyncIterator[bytes]:
            try:
                async for chunk in upstream.aiter_raw():
                    try:
                        yield chunk
                    finally:  # also when the agent hangs up right after its last chunk
                        if billed:
                            reader.feed(chunk)
            finally:
                if billed:
                    _count(reader, stats)
                await upstream.aclose()

        response = StreamingResponse(relay(), status_code=upstream.status_code)
        response.raw_headers = [
            (k.lower(), v)
            for k, v in upstream.headers.raw
            if k.decode("latin-1").lower() not in DROP_RESPONSE
        ]
        return response

    return app
