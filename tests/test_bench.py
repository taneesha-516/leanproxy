"""The benchmark runner, with a pretend provider and a pretend agent. Nothing here costs money."""

import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import bench
import full
import pytest
from publish import private
from task_list import TASKS

from leanproxy.prices import cost

MODEL = "claude-haiku-4-5"  # $1 in, $5 out per million tokens
KEY = "sk-real-key-for-test"
MARKER = "MARKER-text-of-a-message"
USAGE = {
    "input_tokens": 100_000,
    "cache_read_input_tokens": 0,
    "cache_creation_input_tokens": 300_000,
    "cache_creation": {"ephemeral_5m_input_tokens": 200_000, "ephemeral_1h_input_tokens": 100_000},
    "output_tokens": 10_000,
}
# By hand: 0.1 new + 0.2 x 1.25 written for 5 min + 0.1 x 2 written for 1 hour + 0.01 x $5 out
PRICE = 0.1 + 0.25 + 0.2 + 0.05

# Arguments: how many requests to send, then what to do. It tells the provider all it can see.
AGENT = r"""
import json, os, sys, time, urllib.request
from pathlib import Path
times, action, model = int(sys.argv[1]), sys.argv[2], sys.argv[-1]
seen = {
    "prompt": sys.stdin.read(),
    "files": {p.as_posix(): p.read_bytes().decode("latin-1")
              for p in sorted(Path().rglob("*")) if p.is_file()},
    "env": dict(os.environ),
    "args": sys.argv[1:],
}
print(os.environ["ANTHROPIC_API_KEY"])
for _ in range(times):
    body = {"model": model, "stream": action != "plain", "max_tokens": 9,
            "system": [{"type": "text", "text": "You are an agent",
                        "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": json.dumps(seen) + "MARKER"},
                {"role": "assistant", "content": [{"type": "tool_use", "id": "a", "name": "Bash",
                    "input": {}}]},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "a",
                    "content": "src/a.py:1:MARKER\nsrc/a.py:2:MARKER"}]}]}
    request = urllib.request.Request(
        os.environ["ANTHROPIC_BASE_URL"] + "/v1/messages?beta=true",
        json.dumps(body).encode(),
        {"content-type": "application/json", "anthropic-version": "2023-06-01",
         "x-api-key": os.environ["ANTHROPIC_API_KEY"]})
    if action == "hang-up":
        import socket
        from urllib.parse import urlsplit
        where = urlsplit(os.environ["ANTHROPIC_BASE_URL"])
        data = request.data
        head = "POST /v1/messages HTTP/1.1\r\ncontent-length: %d\r\nx-api-key: %s\r\n\r\n"
        with socket.create_connection((where.hostname, where.port)) as s:
            s.sendall((head % (len(data), os.environ["ANTHROPIC_API_KEY"])).encode() + data)
        time.sleep(60)
    urllib.request.urlopen(request).read()
if action == "crash":
    sys.exit(3)
if action == "sleep":
    time.sleep(60)
Path("ANSWER.txt").write_text(sys.argv[3])
""".replace("MARKER", MARKER)


def stream(usage: dict) -> bytes:
    start = {**usage, "output_tokens": 1}
    events = [
        {"type": "message_start", "message": {"usage": start}},
        {"type": "message_delta", "usage": {"output_tokens": usage["output_tokens"]}},
        {"type": "message_stop"},
    ]
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.seen.append((dict(self.headers), body))
        time.sleep(self.server.delay)
        status, reply = self.server.reply
        self.send_response(status)
        streamed = reply.startswith(b"event")
        self.send_header("content-type", "text/event-stream" if streamed else "application/json")
        self.end_headers()
        self.wfile.write(reply)


@pytest.fixture
def provider(monkeypatch, tmp_path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
    server.seen, server.reply, server.delay = [], (200, stream(USAGE)), 0
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(bench, "PROVIDER", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(bench, "METER_PORT", 0)
    monkeypatch.setattr(bench, "RESULTS", tmp_path / "results.jsonl")
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    monkeypatch.setenv("GITHUB_TOKEN", "another-secret")
    yield server
    server.shutdown()
    server.server_close()


@pytest.fixture
def run(provider, monkeypatch):
    def start(*tasks, setups=("no-proxy",), requests=1, action="stream", limit="100", seconds="60"):
        answer = TASKS[tasks[0]].answer
        agent = [sys.executable, "-c", AGENT, str(requests), action, answer]
        monkeypatch.setattr(bench, "AGENT", agent)
        options = [x for setup in setups for x in ("--setup", setup)]
        options += ["--model", MODEL, "--limit", limit, "--seconds", seconds]
        return bench.main([*options, *tasks]), bench.load()

    return start


HUNT = "hunt-slowest-module"


def seen_by_agent(body: dict) -> dict:
    return json.loads(body["messages"][0]["content"].removesuffix(MARKER))


def test_cost_matches_the_sum_done_by_hand():
    million = 1_000_000
    assert cost("claude-opus-5-6", million, 0, 0, 0, 0) == 4
    assert cost("claude-opus-5-6", 0, million, 0, 0, 0) == pytest.approx(0.20)
    assert cost("claude-opus-5-6", 0, 0, million, 0, 0) == 5
    assert cost("claude-opus-5-6", 0, 0, 0, million, 0) == 8
    assert cost("claude-opus-5-6", 0, 0, 0, 0, million) == 20
    assert cost("claude-haiku-4-5-20251001", million, 0, 0, 0, 0) == 1
    assert cost("a-model-we-do-not-know", 1, 0, 0, 0, 0) is None


def test_a_long_prompt_costs_more_on_haiku_5_5():
    assert cost("claude-haiku-5-5", 50_000, 50_000, 0, 0, 0) == pytest.approx(0.0055)
    assert cost("claude-haiku-5-5", 50_000, 50_001, 0, 0, 0) == pytest.approx(0.0275, rel=1e-4)


def test_a_run_saves_tokens_cost_pass_and_time(run):
    code, [row] = run(HUNT, requests=2)
    assert code == 0
    assert row["cost"] == pytest.approx(2 * PRICE)
    assert (row["passed"], row["requests"], row["note"]) == (True, 2, "")
    assert (row["input_new"], row["cache_read"], row["output"]) == (200_000, 0, 20_000)
    assert (row["cache_write_5m"], row["cache_write_1h"]) == (400_000, 200_000)
    assert row["seconds"] > 0
    assert row["code"] == bench.code_version()
    assert private(json.dumps(row)) == []


def test_a_reply_that_is_not_a_stream_is_counted_too(run, provider):
    provider.reply = (200, json.dumps({"usage": USAGE}).encode())
    assert run(HUNT, action="plain")[1][0]["cost"] == pytest.approx(PRICE)


def test_every_setup_gets_the_same_start_and_its_own_route(run, provider, monkeypatch):
    routes = []
    real = bench.address

    def spy(setup, meter_url, home, *models):
        routes.append((setup, meter_url))
        return real(setup, meter_url, home)

    monkeypatch.setattr(bench, "address", spy)
    code, rows = run(HUNT, setups=("no-proxy", "leanproxy"))
    assert code == 0 and [r["passed"] for r in rows] == [True, True]
    direct, proxied = (seen_by_agent(body) for _, body in provider.seen)
    assert direct["env"]["ANTHROPIC_BASE_URL"] == routes[0][1]
    assert proxied["env"]["ANTHROPIC_BASE_URL"] != routes[1][1]  # leanproxy's own port
    for name in ("prompt", "files", "args"):
        assert direct[name] == proxied[name]
    assert direct["env"].keys() == proxied["env"].keys()
    assert direct["prompt"] == TASKS[HUNT].prompt


def test_the_agent_sees_no_solution_and_no_key(run, provider):
    run("bug-not-query")
    task = TASKS["bug-not-query"]
    seen = seen_by_agent(provider.seen[0][1])
    assert task.setup[0][1] not in seen["files"][task.setup[0][0]]  # the good line
    assert not any("ANSWER" in name or "test_task" in name for name in seen["files"])
    everything = json.dumps(seen)
    assert KEY not in everything and "another-secret" not in everything
    path = [Path(p) for p in seen["env"]["PATH"].split(";" if sys.platform == "win32" else ":")]
    assert not any(bench.ROOT in (p, *p.parents) for p in path)
    assert provider.seen[0][0]["x-api-key"] == KEY  # only the provider gets it


def test_no_run_can_read_what_an_earlier_run_cached(run, provider):
    run(HUNT, HUNT, requests=2)
    starts = []
    for _, body in provider.seen:
        blocks = body["system"]
        end = next(i for i, block in enumerate(blocks) if "cache_control" in block)
        starts.append(json.dumps(blocks[: end + 1]))
    assert starts[0] == starts[1] != starts[2] == starts[3]


def test_text_cached_by_an_earlier_run_is_reported(run, provider):
    provider.reply = (200, stream({**USAGE, "cache_read_input_tokens": 5}))
    assert run(HUNT)[1][0]["note"] == "old cache"


@pytest.mark.parametrize(
    "reply",
    [
        stream(USAGE).replace(b"usage", b"other"),
        stream(USAGE).replace(b"message_stop", b"ping"),  # cut off
        stream({**USAGE, "speed": "fast"}),  # another price
        stream({**USAGE, "cache_creation": None}),  # 5 minutes or 1 hour?
        b"not json",
    ],
)
def test_an_unknown_cost_is_never_zero_and_stops_everything(run, provider, reply):
    provider.reply = (200, reply)
    code, rows = run(HUNT, HUNT, HUNT)
    assert code == 1 and [r["cost"] for r in rows] == [None]
    with pytest.raises(SystemExit, match="is unknown"):
        run(HUNT)
    assert len(provider.seen) == 1


def test_an_error_from_the_provider_costs_nothing(run, provider):
    provider.reply = (429, b'{"type":"error"}')
    _, [row] = run(HUNT)
    assert (row["cost"], row["passed"], row["note"]) == (0, False, "crash")


@pytest.mark.parametrize(("action", "note"), [("crash", "crash"), ("sleep", "timeout")])
def test_a_crash_and_a_timeout_are_fails_with_their_cost(run, action, note):
    _, [row] = run(HUNT, action=action, seconds="5")
    assert (row["passed"], row["note"]) == (False, note)
    assert row["cost"] == pytest.approx(PRICE)


def test_a_request_the_agent_gave_up_on_is_still_paid_for(run, provider):
    provider.delay = 9  # longer than the agent waits
    _, [row] = run(HUNT, action="hang-up", seconds="6")
    assert row["note"] == "timeout" and row["cost"] == pytest.approx(PRICE)


@pytest.mark.parametrize("limit", [None, "lots", "nan", "inf", "0", "-1"])
def test_no_real_limit_means_no_start(provider, limit):
    options = ["--model", MODEL, "--setup", "no-proxy", HUNT]
    with pytest.raises(SystemExit) as error:
        bench.main([*options, "--limit", limit] if limit else options)
    assert error.value.code == 2 and provider.seen == []


def test_the_limit_stops_a_run_in_the_middle_and_counts_all_runs(run, provider):
    run(HUNT)  # an earlier command: its cost counts too
    limit = str(2.5 * PRICE)
    code, rows = run(HUNT, HUNT, requests=9, limit=limit)
    assert code == 1 and len(provider.seen) == 3
    assert [r["note"] for r in rows] == ["", "crash, limit"]
    assert not rows[1]["passed"]
    assert sum(r["cost"] for r in rows) == pytest.approx(3 * PRICE)


def test_a_killed_runner_leaves_an_unknown_cost(run):
    bench.save({"id": "x", "cost": None})
    with pytest.raises(SystemExit, match="is unknown"):
        run(HUNT)


def test_another_model_or_a_stranger_is_refused(provider):
    meter = bench.Meter(0, bench.PROVIDER, KEY, MODEL, 9, 0)
    threading.Thread(target=meter.serve_forever, daemon=True).start()
    token = meter.begin().token
    url = f"http://127.0.0.1:{meter.server_port}/v1/messages"
    try:
        for given, model, status in ((token, "claude-opus-5-6", 403), ("no", MODEL, 401)):
            reply = bench.httpx.post(url, json={"model": model}, headers={"x-api-key": given})
            assert reply.status_code == status
    finally:
        meter.shutdown()
        meter.server_close()
    assert provider.seen == []


CHEAP = "claude-haiku-5-5"


def test_routing_may_use_the_cheap_model_and_pays_its_price(provider):
    meter = bench.Meter(0, bench.PROVIDER, KEY, "claude-opus-5-6", 9, 0)
    threading.Thread(target=meter.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{meter.server_port}/v1/messages"

    def ask(run, model):
        return bench.httpx.post(url, json={"model": model}, headers={"x-api-key": run.token})

    provider.reply = 200, stream({"input_tokens": 50_000, "output_tokens": 1_000})
    try:
        routed = meter.begin(CHEAP)
        answers = [ask(routed, m).status_code for m in ("claude-opus-5-6", CHEAP, MODEL, "", None)]
        assert answers == [200, 200, 403, 403, 403]
        assert (routed.requests, routed.cheap_requests) == (2, 1)
        # By hand: 0.05 x $4 + 0.001 x $20 on Opus, 0.05 x $0.10 + 0.001 x $0.50 on Haiku
        assert routed.cost == pytest.approx(0.22 + 0.0055)
        assert ask(meter.begin(), CHEAP).status_code == 403  # no other setup may use it
    finally:
        meter.shutdown()
        meter.server_close()


def test_only_the_routing_setup_gets_the_two_models(monkeypatch, tmp_path):
    seen = {}

    def start(command, env, **more):
        seen.update(env)
        raise OSError

    monkeypatch.setattr(bench.subprocess, "Popen", start)
    for setup in ("leanproxy", bench.ROUTING):
        seen.clear()
        with pytest.raises(OSError), bench.address(setup, "http://x", tmp_path, "strong", "cheap"):
            pass
        pair = (seen.get("LEAN_STRONG_MODEL"), seen.get("LEAN_CHEAP_MODEL"))
        assert pair == (("strong", "cheap") if setup == bench.ROUTING else (None, None))


def test_routing_runs_are_saved_with_their_cheap_model(run, provider, monkeypatch):
    with pytest.raises(SystemExit):
        run(HUNT, setups=(bench.ROUTING,))  # no --cheap
    monkeypatch.setattr(bench, "routing_is_built", lambda: True)
    real = bench.main
    monkeypatch.setattr(bench, "main", lambda args: real(["--cheap", CHEAP, *args]))
    _, rows = run(HUNT, setups=("leanproxy", bench.ROUTING))
    assert [row.get("cheap_model") for row in rows] == [None, CHEAP]
    assert [row.get("cheap_requests") for row in rows] == [None, 0]
    monkeypatch.setattr(bench, "routing_is_built", lambda: False)
    with pytest.raises(SystemExit):
        run(HUNT, setups=(bench.ROUTING,))
    assert len(provider.seen) == 2


def test_no_secret_is_saved_or_shown(run, capfd):
    run(HUNT, setups=("no-proxy", "leanproxy"), action="crash")
    shown = "".join(capfd.readouterr()) + bench.RESULTS.read_text(encoding="utf-8")
    assert HUNT in shown
    assert KEY not in shown and MARKER not in shown


@pytest.mark.parametrize("setup", ["headroom", "x=http://example.com:80", "x=https://127.0.0.1:1"])
def test_a_setup_must_be_on_this_computer(provider, setup):
    with pytest.raises(SystemExit):
        bench.main(["--model", MODEL, "--limit", "1", "--setup", setup, HUNT])


def test_a_stopped_full_run_carries_on_without_doubles(run, provider, monkeypatch):
    monkeypatch.setattr(full, "TASKS", {HUNT: TASKS[HUNT]})
    run(HUNT)  # sets the pretend agent, and is one saved run
    command = ["--model", MODEL, "--setup", "no-proxy", "--setup", "leanproxy", "--limit"]
    assert full.main([*command, str(2.5 * PRICE)]) == 1  # stops at the limit
    assert len(bench.load()) == 3
    assert full.main([*command, "100"]) == 0
    assert full.main([*command, "100"]) == 0  # nothing left to do
    rows = bench.load()
    assert sorted(r["setup"] for r in rows) == ["leanproxy"] * 3 + ["no-proxy"] * 3
    assert len({r["id"] for r in rows}) == len(provider.seen) == 6


def test_one_method_can_be_off_while_the_others_work(run):
    _, rows = run(HUNT, setups=("no-proxy", "leanproxy", "leanproxy-no-paths", "leanproxy-no-json"))
    plain, normal, no_paths, no_json = (r["tool_chars"]["other command"] for r in rows)
    assert plain == no_paths > normal == no_json


def test_the_delay_is_read_from_stats_or_unknown(monkeypatch):
    def stats(value):
        reply = bench.httpx.Response(200, json=value)
        monkeypatch.setattr(bench.httpx, "get", lambda url, timeout: reply)
        return bench.read_delay("http://x")

    assert stats({"added_delay_p95_ms": 12.5}) == 12.5
    assert stats({"added_delay_p95_ms": "unknown"}) is None
    assert stats({}) is None


def test_a_hiding_setup_needs_leanproxy_where_the_agent_can_run_it(run, provider, monkeypatch):
    setups = ("leanproxy-with-tests",)
    real = bench.shutil.which
    found = []
    monkeypatch.setattr(
        bench.shutil,
        "which",
        lambda name, **k: found and "x" if name == "leanproxy" else real(name),
    )
    with pytest.raises(SystemExit):
        run(HUNT, setups=setups)
    assert not provider.seen
    found.append(1)
    code, [row] = run(HUNT, setups=setups)
    assert (code, row["setup"], row["passed"]) == (0, "leanproxy-with-tests", True)
