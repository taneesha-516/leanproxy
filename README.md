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

`GET /stats` shows estimated savings and the token counts from the provider's replies: `input_new`,
`cache_read`, `cache_write_5m`, `cache_write_1h` and `output`. No token is counted twice.
`usage_unknown` is the number of replies without readable counts. That includes errors, and streamed
OpenAI replies unless your app sets `stream_options: {"include_usage": true}`.
Send `x-leanproxy: off` to bypass one request.

| Variable | Default | Meaning |
| --- | --- | --- |
| `ANTHROPIC_UPSTREAM` | `https://api.anthropic.com` | Where Anthropic-format requests go |
| `OPENAI_UPSTREAM` | `https://api.openai.com` | Where other requests go (no `/v1`) |
| `LEAN_ENABLED` | `1` | `0` forwards everything unchanged |
| `LEAN_SKIP_TOOLS` | `Read,read_file,view` | Tools whose results must stay exact |
| `LEAN_DISABLE_METHODS` | empty | Shrinking methods to switch off, e.g. `json,paths`. Names: `json`, `noise`, `repeats`, `duplicate`, `paths` |
| `LEAN_HOST`, `LEAN_PORT` | `127.0.0.1`, `8787` | Listen address |

## Develop

```bash
ruff check . && ruff format --check . && mypy && pytest && python benchmarks/run.py
```

- Work on a branch, open a pull request, and get the other person's review.
- Protect `main` in GitHub settings: require a pull request and the `check` and `docker` jobs.
- Transforms must be pure functions; only `new_optimiser` remembers, and only within one
  request. `tests/test_cache_safety.py` guards this.

## Current limits (v0)

- Only tool results in `/v1/messages`, `/v1/chat/completions` and `/v1/responses` are rewritten.
  Other paths pass through unchanged.
- In `/v1/responses` only function and custom tool outputs are rewritten, and only if the request
  names the tool. A request that continues an earlier one with `previous_response_id` often does not.
- An agent that reads a file through a shell command (`cat config.json`) gets the shrunk text,
  so a later exact-match edit of that file can fail. Add the shell tool to `LEAN_SKIP_TOOLS`
  if you see this.
- A tool result of 500+ characters that repeats an earlier one in the same request is replaced
  by a pointer: `[same text as the earlier tool output starting '...' and ending '...']`. If
  that description would fit two different results, the full text is sent. The pointer is off for
  requests that let the provider delete old results (`context_management` with anything but
  `clear_thinking`, or `truncation: "auto"`). Switching that setting during a conversation changes
  how earlier repeats are sent, which costs one cache miss.
- Neighbouring search hits in the same file (`path:12:text`) are sent as one `path:` line followed
  by `12:text` lines. Hits whose path contains a space are left as they are.
- If an agent removes or summarises old turns but keeps later ones, a pointer in a kept turn
  turns back into the full text. That changes a kept turn, which newer Claude models may reject.
- The savings on `/stats` are a characters/4 estimate, not billed tokens.
- There is no access control. Do not expose the port to a network.
