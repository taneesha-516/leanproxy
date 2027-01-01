# leanproxy

A proxy for Anthropic and OpenAI-compatible APIs that shrinks tool results before they are
sent, without breaking the provider's prompt cache.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
leanproxy                      # listens on 127.0.0.1:8787
```

Point a client at it. Your API key is passed through and not stored.

```bash
export ANTHROPIC_BASE_URL=http://127.0.0.1:8787
export OPENAI_BASE_URL=http://127.0.0.1:8787/v1
```

`GET /stats` shows estimated savings. Open `http://127.0.0.1:8787/dashboard` in a browser to see the
money spent and saved: it says "unknown" until `/stats` has `spent_usd` and `saved_usd_estimate`.
Each new request plays through the light bulb, the press and the engine. Before the first request the
page plays a demo with made-up numbers, and says so.
Send `x-leanproxy: off` to bypass one request.

| Variable | Default | Meaning |
| --- | --- | --- |
| `ANTHROPIC_UPSTREAM` | `https://api.anthropic.com` | Where Anthropic-format requests go |
| `OPENAI_UPSTREAM` | `https://api.openai.com` | Where other requests go (no `/v1`) |
| `LEAN_ENABLED` | `1` | `0` forwards everything unchanged |
| `LEAN_SKIP_TOOLS` | `Read,read_file,view` | Tools whose results must stay exact |
| `LEAN_DISABLE_METHODS` | empty | Shrinking methods to switch off, e.g. `json,paths`. Names: `json`, `noise`, `repeats`, `duplicate`, `paths` |
| `LEAN_ENABLE_METHODS` | empty | Hiding methods to switch on. Names: `tests`, `logs`, `traces`. See "Hiding methods" |
| `LEAN_HOST`, `LEAN_PORT` | `127.0.0.1`, `8787` | Listen address |

## Hiding methods

These are **off by default**, until paid benchmark runs show that they save money and break no task.
Do not use them yet: `leanproxy show`, which gives the agent the full text back, is story 4.3.

| Name | Hides | Always keeps |
| --- | --- | --- |
| `tests` | passing tests, if there is a summary | every failure, warning and the summary |
| `logs` | routine log lines | the first and last 20 lines, every line that looks like trouble |
| `traces` | library frames in Python and JavaScript traces | the message and your own code |

One note stands where the first hidden line was: `[leanproxy hid 60 lines; full text: leanproxy show
284c75c9e2b15a36]`. If fewer than 10 lines can go, or the output is unclear, nothing is hidden.

The full text is saved first, in `~/.leanproxy/store`, readable by your user only. It is deleted 24
hours after it was last sent, the next time leanproxy runs. Tool output can hold secrets, so treat
that folder as private. If a copy cannot be saved, the full text is sent. In Docker these methods
stay off, because the agent cannot reach the copies.

## Develop

```bash
ruff check . && ruff format --check . && mypy && pytest && python benchmarks/run.py
```

- Work on a branch, open a pull request, and get the other person's review.
- Protect `main` in GitHub settings: require a pull request and the `check` and `docker` jobs.
- Transforms must be pure functions; only `new_optimiser` remembers, and only within one
  request. `tests/test_cache_safety.py` guards this.

## Benchmark tasks

20 small coding tasks on [TinyDB](https://github.com/msiemens/tinydb), each with an automatic
check. To try one by hand:

```bash
python benchmarks/tasks.py list
python benchmarks/tasks.py prepare bug-not-query ../try-1   # prints what to do
python benchmarks/tasks.py check bug-not-query ../try-1     # PASS or FAIL
```

The solutions are in `benchmarks/task_list.py`: do not read it first, and never show it to an
agent. A check runs the code it is given, so only check code you trust.

## Benchmark runs

**This spends real money.** It needs Claude Code, your key in `ANTHROPIC_API_KEY` and a limit in
US dollars. Both developers agree the model and the limit first.

```bash
python benchmarks/bench.py --model <model> --limit 1 --setup no-proxy --setup leanproxy bug-not-query
python benchmarks/trial.py --model <model> --limit 5 --setup no-proxy --setup leanproxy  # 5 tasks
python benchmarks/trial.py    # only show the table and the price of the full run, free
```

Each run is saved in `benchmarks/results.jsonl`. The limit covers all runs in that file. The last
request can go a little over it, so also set a limit on the provider's website. If a cost is
unknown, no new run starts until you write the real cost in the file.

For free test runs on NVIDIA, put your key in `NVIDIA_API_KEY` and use `--nvidia` without a limit:

```bash
python benchmarks/bench.py --nvidia --model qwen/qwen4-35b-a3b --setup no-proxy bug-not-query
```

These runs show tokens and passes. Their cost is always zero, so they say nothing about cost.

The full comparison runs all 20 tasks 3 times on every setup:

```bash
python benchmarks/full.py --model <model> --limit <dollars> --setup no-proxy --setup leanproxy
python benchmarks/full.py --methods --model <model> --limit <dollars>  # one method off at a time
python benchmarks/full.py --hiding --model <model> --limit <dollars>   # one hiding method on at a time
python benchmarks/full.py    # only show the report, free
```

If it stops, run the same command again: saved runs are skipped. Use `--rounds 2` to pay less.
After a change in leanproxy, add `--since 2027-01-11` to both commands, or old runs count too.
`--methods` and `--hiding` compare with the `leanproxy` runs of the first command. They run each task
once, so a small difference can be luck. `--hiding` has to wait for `leanproxy show` (story 4.3), and
leanproxy must also be installed outside this folder, because the agent cannot see this folder.

Routing (easy steps go to a cheaper model) is measured as its own setup, after the first command:

```bash
python benchmarks/full.py --model <model> --cheap <model> --limit <dollars> --setup leanproxy-routing
```

The report shows it on its own line and says if it is worth using. It cannot run yet: leanproxy
only has the rule ([docs/routing.md](docs/routing.md)), and nothing calls it.

To let other people check the final results, write them to `benchmarks/published.jsonl` and
`published.txt`. The command stops if a line may hold a key, an email address, message text or a
path from your computer. Look at both files before you commit them.

```bash
python benchmarks/full.py --publish --since <first day of the final run>
```

The steps for those people are in [docs/run-our-benchmark.md](docs/run-our-benchmark.md).

To compare another proxy, start it with `http://127.0.0.1:8790` as its provider address, then add
`--setup name=http://127.0.0.1:<its port>`. The agent can run any command on your computer: this
is not a sandbox. It may not have pytest.

## Current limits (v0)

- Only tool results in `/v1/messages` and `/v1/chat/completions` are rewritten. Other paths,
  including `/v1/responses`, pass through unchanged.
- An agent that reads a file through a shell command (`cat config.json`) gets the shrunk text,
  so a later exact-match edit of that file can fail. Add the shell tool to `LEAN_SKIP_TOOLS`
  if you see this.
- A tool result of 500+ characters that repeats an earlier one in the same request is replaced
  by a pointer: `[same text as the earlier tool output starting '...' and ending '...']`. If
  that description would fit two different results, the full text is sent. The pointer is off for requests that let the provider delete old results
  (`context_management` with anything but `clear_thinking`). Switching that setting during a
  conversation changes how earlier repeats are sent, which costs one cache miss.
- Neighbouring search hits in the same file (`path:12:text`) are sent as one `path:` line followed
  by `12:text` lines. Hits whose path contains a space are left as they are.
- If an agent removes or summarises old turns but keeps later ones, a pointer in a kept turn
  turns back into the full text. That changes a kept turn, which newer Claude models may reject.
- Every hidden line in one tool result is counted in one note, at the place of the first one.
- Savings on `/stats` are a characters/4 estimate, not billed tokens.
- There is no access control. Do not expose the port to a network.
