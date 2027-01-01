"""Run an AI agent on benchmark tasks and save tokens, cost, pass or fail, and time.

THIS SPENDS REAL MONEY. It needs your key in ANTHROPIC_API_KEY and a spending limit in dollars.

python benchmarks/bench.py --model <model> --limit <dollars> --setup <setup> <task>...

For free test runs on NVIDIA, put your key in NVIDIA_API_KEY, use --nvidia and leave out --limit.

Give more than one --setup or task to run them all. A setup is no-proxy, leanproxy (started for
you), or name=http://127.0.0.1:<port> for another proxy that is already running and sends its
requests to http://127.0.0.1:8790 (the meter). leanproxy-no-<method> is leanproxy with that one
shrinking method off, for example leanproxy-no-paths. leanproxy-with-<method> is leanproxy with
that one hiding method on: tests, logs or traces. For those, install leanproxy outside this
project too, or the agent cannot run `leanproxy show`.
leanproxy-routing is leanproxy that sends simple steps to the cheaper model you name with
--cheap.

Every setup ends at the meter: agent -> [proxy] -> meter -> provider. So tokens are counted in
the same way for all. Only the meter has the real key.

The limit covers every run in results.jsonl. The meter stops before the next request, so the
last request can go a little over it. The agent can run any command: this is not a sandbox.
"""

import argparse
import contextlib
import json
import math
import os
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from task_list import TASKS, Task
from tasks import ROOT, check, prepare
from translate import to_anthropic, to_openai, to_stream
from waste import tool_results

from leanproxy.hiding import HIDERS
from leanproxy.prices import cost
from leanproxy.router import CHEAP_MODELS
from leanproxy.transforms import METHODS

PROVIDER = "https://api.anthropic.com"
NVIDIA = "https://integrate.api.nvidia.com"  # free, with a limit on requests per minute
METER_PORT = 8790
RESULTS = ROOT / "benchmarks" / "results.jsonl"
TOOLS = "Bash,Read,Edit,Write,Glob,Grep"
ROUTING = "leanproxy-routing"
WITH = "leanproxy-with-"
LEANPROXY: dict[str, dict[str, str]] = {"leanproxy": {}, ROUTING: {}}  # setup -> extra settings
LEANPROXY |= {f"leanproxy-no-{name}": {"LEAN_DISABLE_METHODS": name} for name in METHODS}
LEANPROXY |= {f"{WITH}{name}": {"LEAN_ENABLE_METHODS": name} for name in HIDERS}
AGENT = ["claude", "-p", "--bare", "--no-session-persistence", "--strict-mcp-config"]
AGENT += ["--tools", TOOLS, "--allowedTools", TOOLS]
# The settings of story 5.2. No other code reads them yet.
STRONG_SETTING, CHEAP_SETTING = "LEAN_STRONG_MODEL", "LEAN_CHEAP_MODEL"
COUNTS = ("input_new", "cache_read", "cache_write_5m", "cache_write_1h", "output")
# The agent and the proxies get only these variables, so no key or token of yours.
KEEP_ENV = """SYSTEMROOT WINDIR SYSTEMDRIVE COMSPEC PATHEXT PROGRAMFILES PROGRAMFILES(X86)
PROGRAMDATA LANG LC_ALL""".split()
DROP_REQUEST = {"host", "content-length", "connection", "accept-encoding", "x-api-key"}
DROP_REQUEST |= {"authorization", "transfer-encoding"}
DROP_REPLY = {"content-length", "content-encoding", "connection", "transfer-encoding"}
DROP_REPLY |= {"keep-alive", "date", "server"}


def read_counts(reply: bytes, streamed: bool) -> dict[str, int] | None:
    """The provider's token counts, or None if we cannot be sure of the price."""
    try:
        if streamed:
            lines = [x[5:] for x in reply.decode().splitlines() if x.startswith("data:")]
            events = [json.loads(x) for x in lines]
            if not any(e["type"] == "message_stop" for e in events):
                return None  # cut off, so the last count is missing
            usage: dict[str, Any] = {}
            for event in events:
                part = event["message"] if event["type"] == "message_start" else event
                new = part.get("usage") or {}
                usage |= {k: v for k, v in new.items() if v is not None}
        else:
            usage = json.loads(reply)["usage"]
        split = usage.get("cache_creation") or {}
        counts = {
            "input_new": usage["input_tokens"],
            "cache_read": usage.get("cache_read_input_tokens") or 0,
            "cache_write_5m": split.get("ephemeral_5m_input_tokens") or 0,
            "cache_write_1h": split.get("ephemeral_1h_input_tokens") or 0,
            "output": usage["output_tokens"],
        }
        if any(type(n) is not int or n < 0 for n in counts.values()):
            return None
        written = counts["cache_write_5m"] + counts["cache_write_1h"]
        extra_price = (
            written != (usage.get("cache_creation_input_tokens") or 0)
            or usage.get("speed") == "fast"
            or usage.get("inference_geo") == "us"
            or any((usage.get("server_tool_use") or {}).values())
            or any(i.get("type") != "message" for i in usage.get("iterations") or [])
        )
        return None if extra_price else counts
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def mark(body: dict[str, Any], run_id: str) -> None:
    """Put a line that is new for each run before the first cached text.

    The provider reuses cached text only if everything before it is the same, so no run can
    read what an earlier run cached.
    """
    system = body.get("system") or []
    blocks = [{"type": "text", "text": system}] if isinstance(system, str) else list(system)
    first = next((i for i, block in enumerate(blocks) if "cache_control" in block), len(blocks))
    blocks.insert(first, {"type": "text", "text": f"Benchmark run {run_id}"})
    body["system"] = blocks


@dataclass
class Run:
    id: str = field(default_factory=lambda: secrets.token_hex(8))
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    cheap: str = ""  # the only other model this run may use: just for routing
    requests: int = 0
    cheap_requests: int = 0
    counts: dict[str, int] = field(default_factory=lambda: dict.fromkeys(COUNTS, 0))
    cost: float | None = 0.0
    notes: list[str] = field(default_factory=list)
    results: dict[str, tuple[str, int]] = field(default_factory=dict)  # each tool result once

    def tool_chars(self) -> dict[str, int]:
        total: Counter[str] = Counter()
        for kind, chars in self.results.values():
            total[kind] += chars
        return dict(total)

    def note(self, text: str) -> None:
        if text not in self.notes:
            self.notes.append(text)

    def add(self, counts: dict[str, int]) -> None:
        if self.requests == 1 and counts["cache_read"]:
            self.note("old cache")
        for name, n in counts.items():
            self.counts[name] += n


class Meter(ThreadingHTTPServer):
    """Stands just before the provider: adds the key, counts tokens and stops at the limit."""

    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # on Windows it would let two meters share the port

    def __init__(self, port: int, provider: str, key: str, model: str, limit: float, spent: float):
        super().__init__(("127.0.0.1", port), MeterHandler)
        self.provider, self.key, self.model = provider, key, model
        self.limit, self.spent = limit, spent
        self.free = provider == NVIDIA
        self.run: Run | None = None
        # ponytail: one request at a time, so at most one can go over the limit. Reserve money
        # per request instead if an agent ever needs parallel requests.
        self.lock = threading.Lock()
        self.client = httpx.Client(timeout=httpx.Timeout(600, connect=10))

    def begin(self, cheap: str = "") -> Run:
        with self.lock:
            self.run = Run(cheap=cheap)
            return self.run

    def end(self) -> None:
        with self.lock:  # waits for a request that is still being answered: it costs money
            self.run = None

    def handle_error(self, request: Any, client_address: Any) -> None:
        """The default prints a traceback. A client that hangs up is normal here."""


class MeterHandler(BaseHTTPRequestHandler):
    server: Meter

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def refuse(self, status: int, message: str) -> None:
        error = {"type": "error", "error": {"type": "benchmark_error", "message": message}}
        self.answer(status, {"content-type": "application/json"}, json.dumps(error).encode())

    def answer(self, status: int, headers: dict[str, str], data: bytes = b"") -> None:
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        self.refuse(404, "The meter only forwards messages.")

    def do_POST(self) -> None:
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        with self.server.lock:
            self.forward(raw)

    def forward(self, raw: bytes) -> None:
        meter, run = self.server, self.server.run
        bearer = self.headers.get("authorization", "").removeprefix("Bearer ")
        given = self.headers.get("x-api-key") or bearer
        if run is None or not secrets.compare_digest(given.encode(), run.token.encode()):
            return self.refuse(401, "This request does not belong to the current run.")
        path = urlsplit(self.path).path
        if path not in ("/v1/messages", "/v1/messages/count_tokens"):
            return self.refuse(404, "The meter only forwards messages.")
        try:
            body = json.loads(raw)
            model = body["model"]
            mark(body, run.id)
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.refuse(400, "The meter cannot read this request.")
        if model != meter.model and (not run.cheap or model != run.cheap):
            run.note("other model")
            return self.refuse(403, "Every setup must use the chosen model.")
        if run.cost is None:
            return self.refuse(403, "The cost of this run is unknown.")
        if meter.spent >= meter.limit:
            run.note("limit")
            return self.refuse(403, "The spending limit is reached.")

        run.results |= tool_results(body)
        if meter.free:
            return self.forward_free(run, path, body)

        headers = {k: v for k, v in self.headers.items() if k.lower() not in DROP_REQUEST}
        headers |= {"x-api-key": meter.key, "accept-encoding": "identity"}
        url = meter.provider + self.path
        content = json.dumps(body).encode()
        if path != "/v1/messages":  # counting tokens is free
            try:
                reply = meter.client.post(url, content=content, headers=headers)
            except httpx.HTTPError:
                return self.refuse(502, "The provider did not answer.")
            return self.answer(reply.status_code, self.reply_headers(reply), reply.content)

        run.requests += 1
        run.cheap_requests += model == run.cheap
        before, run.cost = run.cost, None  # unknown until we have read the counts
        started, received = False, bytearray()
        try:
            with meter.client.stream("POST", url, content=content, headers=headers) as reply:
                if reply.status_code != 200:  # the provider does not charge for errors
                    run.cost = before
                with contextlib.suppress(OSError):
                    started = True
                    self.answer(reply.status_code, self.reply_headers(reply))
                for chunk in reply.iter_bytes():
                    received += chunk
                    with contextlib.suppress(OSError):  # agent gone: still read the counts
                        self.wfile.write(chunk)
        except (httpx.ConnectError, httpx.ConnectTimeout):  # never sent, so free
            run.cost = before
            return self.refuse(502, "The provider cannot be reached.")
        except httpx.HTTPError:
            return None if started else self.refuse(502, "The provider did not answer.")
        if reply.status_code != 200:
            return None
        streamed = "event-stream" in reply.headers.get("content-type", "")
        counts = read_counts(bytes(received), streamed)
        price = None if counts is None else cost(model, **counts)
        if counts is None or price is None:
            return None
        run.add(counts)
        run.cost = before + price
        meter.spent += price

    def forward_free(self, run: Run, path: str, body: dict[str, Any]) -> None:
        """NVIDIA's models only take OpenAI-style requests. The cost stays zero."""
        if path != "/v1/messages":
            return self.refuse(404, "This provider cannot count tokens.")
        run.requests += 1
        url = self.server.provider + "/v1/chat/completions"
        headers = {"authorization": f"Bearer {self.server.key}"}
        try:
            reply = self.server.client.post(url, json=to_openai(body), headers=headers)
        except httpx.HTTPError:
            return self.refuse(502, "The provider did not answer.")
        except (KeyError, TypeError, AttributeError):
            return self.refuse(400, "The meter cannot translate this request.")
        if reply.status_code != 200:
            run.note(f"provider error {reply.status_code}")
            return self.refuse(reply.status_code, "The provider refused the request.")
        try:
            message = to_anthropic(reply.json())
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            run.note("no counts")
            return self.refuse(502, "The meter cannot read the provider's reply.")
        counts = read_counts(json.dumps(message).encode(), streamed=False)
        if counts is None:
            run.note("no counts")
        else:
            run.add(counts)
        if body.get("stream"):
            return self.answer(200, {"content-type": "text/event-stream"}, to_stream(message))
        self.answer(200, {"content-type": "application/json"}, json.dumps(message).encode())

    @staticmethod
    def reply_headers(reply: httpx.Response) -> dict[str, str]:
        return {k: v for k, v in reply.headers.items() if k.lower() not in DROP_REPLY}


def code_version() -> str:
    """A fingerprint of src/leanproxy. It stays the same after a merge or a change in the docs.

    To compare with a release: git rev-parse --short=12 v1.0.0:src/leanproxy
    """

    def git(*args: str) -> str:
        command = ["git", "-C", str(ROOT), *args]
        return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()

    try:
        changed = git("status", "--porcelain", "--", "src/leanproxy")
        return git("rev-parse", "--short=12", "HEAD:src/leanproxy") + "-changed" * bool(changed)
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def load() -> list[dict[str, Any]]:
    """All saved runs. The last line of a run wins: the first one only says that it started."""
    if not RESULTS.exists():
        return []
    try:
        rows = [json.loads(x) for x in RESULTS.read_text(encoding="utf-8").splitlines() if x]
        return list({row["id"]: row for row in rows}.values())
    except (ValueError, KeyError, TypeError):
        raise SystemExit(f"{RESULTS} is damaged, so the money spent is unknown.") from None


def save(row: dict[str, Any]) -> None:
    with RESULTS.open("a", encoding="utf-8") as file:
        file.write(json.dumps(row) + "\n")


def spent_so_far() -> float:
    total = 0.0
    for row in load():
        dollars = row.get("cost")
        if type(dollars) not in (int, float) or not 0 <= dollars < math.inf:
            raise SystemExit(
                f"The cost of run {row['id']} is unknown, so no new run starts. Look it up on the "
                f"provider's usage page and write it in {RESULTS}."
            )
        total += dollars
    return total


def clean_env(home: Path) -> dict[str, str]:
    """An empty home folder, and nothing that points to this project (it has the solutions)."""
    paths = [Path(p) for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    outside = [str(p) for p in paths if ROOT not in (p, *p.parents)]
    # First, because Windows has a fake `python` in PATH that only opens the Microsoft Store.
    outside.insert(0, sys.base_prefix if os.name == "nt" else f"{sys.base_prefix}/bin")
    env = {k: v for k, v in os.environ.items() if k.upper() in KEEP_ENV}
    env |= dict.fromkeys(("HOME", "USERPROFILE", "TEMP", "TMP", "TMPDIR"), str(home))
    return env | {"PATH": os.pathsep.join(outside)}


def wait_open(url: str, seconds: float) -> None:
    where, end = urlsplit(url), time.monotonic() + seconds
    while True:
        try:
            socket.create_connection((where.hostname or "", where.port or 80), 1).close()
            return
        except OSError:
            if time.monotonic() > end:
                raise SystemExit(f"Nothing is running at {url}.") from None
            time.sleep(0.1)


@contextlib.contextmanager
def address(
    setup: str, meter_url: str, home: Path, strong: str = "", cheap: str = ""
) -> Iterator[str]:
    """Where the agent sends its requests in this setup."""
    if setup == "no-proxy":
        yield meter_url
    elif setup in LEANPROXY:
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        env = clean_env(home) | {"LEAN_PORT": str(port), "ANTHROPIC_UPSTREAM": meter_url}
        env |= LEANPROXY[setup]
        if setup == ROUTING:
            env |= {STRONG_SETTING: strong, CHEAP_SETTING: cheap}
        command = [sys.executable, "-m", "leanproxy"]
        quiet = subprocess.DEVNULL
        proxy = subprocess.Popen(command, env=env, stdin=quiet, stdout=quiet, stderr=quiet)
        try:
            wait_open(f"http://127.0.0.1:{port}", 30)
            yield f"http://127.0.0.1:{port}"
        finally:
            kill(proxy)
    else:
        url = setup.partition("=")[2]
        wait_open(url, 0)
        yield url


def read_delay(url: str) -> float | None:
    """The p95 of the delay leanproxy added, or None while /stats does not show it."""
    try:
        delay = httpx.get(f"{url}/stats", timeout=5).json().get("added_delay_p95_ms")
    except (httpx.HTTPError, ValueError, AttributeError):
        return None
    return delay if type(delay) in (int, float) else None


def kill(process: subprocess.Popen[bytes]) -> None:
    """Stop a program and everything it started."""
    if os.name == "nt":
        command = ["taskkill", "/T", "/F", "/PID", str(process.pid)]
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        with contextlib.suppress(ProcessLookupError):
            if os.getpgid(process.pid) == process.pid:
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
    process.wait()


def run_agent(prompt: str, model: str, folder: Path, env: dict[str, str], seconds: float) -> str:
    """Return what went wrong, or nothing. The agent's own words are never saved or shown."""
    command = [shutil.which(AGENT[0]) or AGENT[0], *AGENT[1:], "--model", model]
    quiet = subprocess.DEVNULL
    agent = subprocess.Popen(
        command,
        cwd=folder,
        env=env,
        stdin=subprocess.PIPE,
        stdout=quiet,
        stderr=quiet,
        start_new_session=True,
    )
    try:
        agent.communicate(prompt.encode(), timeout=seconds)
    except subprocess.TimeoutExpired:
        return "timeout"
    finally:
        if agent.poll() is None:
            kill(agent)
    return "crash" if agent.returncode else ""


def run_task(
    task: Task, setup: str, meter: Meter, seconds: float, cheap: str = ""
) -> dict[str, Any]:
    cheap = cheap if setup == ROUTING else ""
    run = meter.begin(cheap)
    row: dict[str, Any] = {
        "id": run.id,
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "task": task.name,
        "setup": setup.partition("=")[0],
        "model": meter.model,
        "cost": 0.0 if meter.free else None,
        "passed": False,
        "note": "never finished",
        "code": code_version(),
    }
    if cheap:
        row["cheap_model"] = cheap
    save(row)  # if this program is killed, the cost stays unknown and no new run starts
    began = time.monotonic()
    took = 0.0
    problem = "runner error"
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            folder, home = Path(temp) / "work", Path(temp) / "home"
            home.mkdir()
            prepare(task, folder)
            meter_url = f"http://127.0.0.1:{meter.server_port}"
            with address(setup, meter_url, home, meter.model, cheap) as url:
                env = clean_env(home) | {
                    "ANTHROPIC_BASE_URL": url,
                    "ANTHROPIC_API_KEY": run.token,
                    "ANTHROPIC_SMALL_FAST_MODEL": meter.model,
                    "ANTHROPIC_DEFAULT_HAIKU_MODEL": meter.model,
                    "CLAUDE_CONFIG_DIR": str(home / "claude"),
                    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
                }
                began = time.monotonic()
                try:
                    problem = run_agent(task.prompt, meter.model, folder, env, seconds)
                finally:
                    took = time.monotonic() - began
                    meter.end()
                if setup in LEANPROXY:
                    row["delay_p95_ms"] = read_delay(url)
            if not problem and run.requests == 0:
                problem = "no requests"
            if not problem and "limit" not in run.notes:
                row["passed"] = check(task, folder)[0]
    finally:
        meter.end()
        notes = ", ".join([problem] * bool(problem) + run.notes)
        row |= {"cost": run.cost, "seconds": round(took, 1), "requests": run.requests}
        if cheap:
            row["cheap_requests"] = run.cheap_requests
        row |= {**run.counts, "tool_chars": run.tool_chars(), "note": notes}
        save(row)
    return row


def dollars(text: str) -> float:
    value = float(text)
    if not 0 < value < math.inf:
        raise ValueError
    return value


def routing_is_built() -> bool:
    """Without this check, runs before story 5.2 would cost money and never use a cheap model."""
    code = "".join(x.read_text(encoding="utf-8") for x in (ROOT / "src").rglob("*.py"))
    return STRONG_SETTING in code and CHEAP_SETTING in code


def setup_name(text: str) -> str:
    local = re.fullmatch(r"[a-z][a-z0-9-]*=http://(127\.0\.0\.1|localhost):\d{1,5}", text)
    if text != "no-proxy" and text not in LEANPROXY and not local:
        raise ValueError
    return text


def main(
    args: list[str], done: Callable[[str], Counter[tuple[str, str]]] = lambda model: Counter()
) -> int:
    """`done` tells for a model how often each (task, setup) is saved: those are skipped."""
    formatter = argparse.RawDescriptionHelpFormatter
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=formatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--limit", type=dollars, help="US dollars, for all runs")
    parser.add_argument("--nvidia", action="store_true", help="free test runs: needs no --limit")
    parser.add_argument("--setup", required=True, action="append", type=setup_name)
    parser.add_argument("--cheap", choices=sorted(CHEAP_MODELS), help=f"for {ROUTING}")
    parser.add_argument("--seconds", default=900, type=dollars, help="time for one run")
    parser.add_argument("task", nargs="+", choices=TASKS, metavar="task")
    options = parser.parse_args(args)
    free = options.nvidia
    if options.limit is None and not free:
        parser.error("--limit is required: these runs cost money")
    key_name = "NVIDIA_API_KEY" if free else "ANTHROPIC_API_KEY"
    key = os.environ.get(key_name)
    if not key:
        parser.error(f"set {key_name} first")
    if not free and cost(options.model, 0, 0, 0, 0, 0) is None:
        parser.error(f"src/leanproxy/prices.py has no price for {options.model}")
    if ROUTING in options.setup:
        if free or not options.cheap or options.cheap == options.model:
            parser.error(f"{ROUTING} needs --cheap <another model>, and cannot use --nvidia")
        if not routing_is_built():
            parser.error("leanproxy cannot route yet: story 5.2 comes first")
    if not shutil.which(AGENT[0]):
        parser.error(f"{AGENT[0]} is not installed")
    hides = any(setup.startswith(WITH) for setup in options.setup)
    if hides and not shutil.which("leanproxy", path=clean_env(ROOT)["PATH"]):
        parser.error("install leanproxy outside this project: the agent needs `leanproxy show`")
    provider, limit = (NVIDIA, math.inf) if free else (PROVIDER, options.limit)
    spent = 0.0 if free else spent_so_far()
    skip = done(options.model)
    try:
        meter = Meter(METER_PORT, provider, key, options.model, limit, spent)
    except OSError:
        parser.error(f"port {METER_PORT} is in use: is another benchmark running?")
    threading.Thread(target=meter.serve_forever, daemon=True).start()
    try:
        for name in options.task:
            for setup in options.setup:
                pair = (name, setup.partition("=")[0])
                if skip[pair] > 0:
                    skip[pair] -= 1
                    continue
                if meter.spent >= meter.limit:
                    print(f"Stopped: ${meter.spent:.4f} of ${meter.limit:.2f} is spent.")
                    return 1
                row = run_task(TASKS[name], setup, meter, options.seconds, options.cheap)
                price = "unknown" if row["cost"] is None else f"${row['cost']:.4f}"
                result = "PASS" if row["passed"] else "FAIL"
                print(name, row["setup"], result, price, f"{row['seconds']}s", row["note"])
                if row["cost"] is None:
                    print("Stopped: the cost of this run is unknown.")
                    return 1
    finally:
        meter.shutdown()
        meter.server_close()
        meter.client.close()
    if not free:
        print(f"Spent on all saved runs: ${meter.spent:.4f} of ${meter.limit:.2f}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
