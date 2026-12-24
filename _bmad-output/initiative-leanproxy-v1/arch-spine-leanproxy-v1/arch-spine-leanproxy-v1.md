---
title: "leanproxy v1 — Architecture Spine"
template: arch-spine
label: "Architecture Spine"
version: 1.0.0
status: draft
created: 2026-12-24
updated: 2026-12-24
sources:
  - _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md
  - docs/build-guide.pdf
  - src/leanproxy/
  - https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks
  - https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/change-tools-or-instructions
  - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
---

# leanproxy v1 — Architecture Spine

## Table of Contents

- [Context and inherited invariants](#context-and-inherited-invariants)
- [Design paradigm and boundaries](#design-paradigm-and-boundaries)
- [AI and probabilistic boundaries](#ai-and-probabilistic-boundaries)
- [Invariants and decisions](#invariants-and-decisions)
- [Consistency conventions](#consistency-conventions)
- [Stack](#stack)
- [Structural seed and operations](#structural-seed-and-operations)
- [Contract index](#contract-index)
- [Capability map](#capability-map)
- [Gaps in the code today](#gaps-in-the-code-today)
- [Explicitly deferred decisions](#explicitly-deferred-decisions)
- [Open questions](#open-questions)
- [Assumptions](#assumptions)

## Context and inherited invariants

Driving document: [Initiative PRD](../prd-leanproxy-v1/prd-leanproxy-v1.md). Its invariants INV-1 to INV-7 and shared nouns apply here unchanged. The targets that shape this design:

| Target | Passable | Good |
| --- | --- | --- |
| Input cost saving (OKR-1) | 15% | 30% |
| Passing runs out of 60 (OKR-3) | At most 2 fewer | At most 1 fewer |
| Added delay, p95 (OKR-4) | Under 100 ms | Under 50 ms |

**Stable history (INV-1) is stricter than the build guide says.** The guide says a changed old message costs one cache miss. On current Claude models it can also fail the request. Claude's thinking blocks record what came before them, and the API compares that on every request. If an earlier message changed, Claude Opus 5.6, Sonnet 5.6 and Fable 5.2 return a 400 error; Opus 5.5, Sonnet 5.5 and Haiku 5.5 may return one ([prefix checks](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks), read 2026-12-24). The proxy is safe only when it rewrites a tool result the same way every time. AD-2 to AD-5 exist for this reason.

## Design paradigm and boundaries

A single local process built as a pipeline: gateway, adapter, optimiser. Each request carries the full history, so the proxy keeps no conversation text between requests, except the memo (AD-5) and stored copies (AD-11).

```mermaid
flowchart LR
  agent[Agent] --> app[app.py gateway]
  cli[cli.py] --> app
  app --> adapters[adapters.py]
  app --> optimiser["transforms.py optimiser"]
  app --> router[router.py]
  app --> usage[usage.py]
  app --> dash[dashboard page]
  optimiser --> store[store.py]
  cli --> store
  usage --> prices[prices.py]
  router --> prices
  bench[benchmarks/] --> prices
  app --> upstream[Claude or OpenAI]
```

Arrows show who calls whom. `adapters.py` receives the optimiser as an argument and imports nothing from the package.

| Module | Owner | Holds | Must not |
| --- | --- | --- | --- |
| `app.py` | Dev A | HTTP, forwarding, streaming, in-memory totals | Contain shrinking logic |
| `adapters.py` | Dev A | Where tool results sit in each API format | Import other package modules |
| `usage.py` | Dev A | Reads token counts from replies | Change or delay a reply |
| `prices.py` | Dev A | The one price table and cost formula | Call the network |
| `cli.py` | Dev A | `leanproxy`, `stats`, `show`, `wrap` | Handle requests |
| `transforms.py` | Dev B | Methods and the optimiser that chains them | Use a clock or random numbers |
| `store.py` | Dev B | Stored copies on disk | Be called from `adapters.py` |
| `router.py` | Dev B | The routing decision | Edit the request |
| Dashboard page | Dev B | Shows `/stats` | Compute its own numbers |

## AI and probabilistic boundaries

leanproxy never calls an AI model itself. Shrinking, counting, pricing and routing are ordinary fixed code. The user configures the model pair for routing; code holds no default pair. Tool results are untrusted text: the proxy shortens them and never follows instructions in them. The benchmark is the quality gate for anything lossy (AD-12).

## Invariants and decisions

### AD-1 — Adapters take a plain text function `[ADOPTED]`

- **Binds:** E02, E04
- **Prevents:** the two halves of the project depending on each other's internals.
- **Rule:** Each adapter keeps the signature `rewrite_<format>(body, transform, skip_tools) -> Savings`. The Responses API adapter is `rewrite_responses`. The adapter calls `transform` on each tool-result text in the order the texts appear in the request.

### AD-2 — One new optimiser for each request

- **Binds:** E02, E04
- **Prevents:** the duplicate pointer needing shared memory, or a changed adapter signature.
- **Rule:** The gateway calls `new_optimiser() -> Transform` once per request. Each single method stays a pure `str -> str` function. Only the optimiser may remember, and only the tool-result texts it has already received in the same request. A duplicate pointer refers only to one of those texts.
- **Why:** "Same as the result above" cannot be decided from one text alone. The outcome still depends only on this result and the ones before it, which is the guide's rule.

### AD-3 — A failure affects one tool result, not the whole request

- **Binds:** all
- **Prevents:** one bad new message making the proxy resend old messages in full, which breaks INV-1.
- **Rule:** If a method raises any exception on a text, the optimiser returns that text unchanged and continues. The gateway forwards the original bytes only when the body is not a JSON object or when no text became shorter. Encoding the rewritten body must not fail on any text that `json.loads` accepted.
- **Why:** Fail safe (INV-4) and stable history (INV-1) conflict if the fallback covers the whole request.

### AD-4 — Shrinking settings are fixed for a whole conversation

- **Binds:** E02, E04, E06
- **Prevents:** a changed setting altering history that has already been sent.
- **Rule:** The proxy reads its settings once, at start. The dashboard and `/stats` cannot change them. A client that sends `x-leanproxy: off` sends it on every request of that conversation. The README tells users to start a new conversation after they turn the proxy on or off, change a method switch or `LEAN_SKIP_TOOLS`, or upgrade.
- **Why:** The proxy does not hide a 400 error or retry, because the caller's history would still hold the mismatch.

### AD-5 — Results of pure methods are remembered

- **Binds:** E02, E03, E04
- **Prevents:** missing OKR-4, because an agent resends its whole history on every step.
- **Rule:** The optimiser keeps a size-limited in-memory memo from text to shrunk text, for the pure methods only. A memo miss must give the same output as a memo hit. The memo is never written to disk.
- **Why:** Measured on Dev A's laptop with made-up tool results (40 runs each, shrinking step only):

| Tool results in the request | Request size | p95 today | p95 with a memo |
| --- | --- | --- | --- |
| 20 | 144 KB | 10 ms | 3 ms |
| 100 | 727 KB | 59 ms | 17 ms |
| 300 | 2.2 MB | 173 ms | 44 ms |

Without a memo, 100 results miss Good and 300 miss Passable. E03 repeats this on real traffic.

### AD-6 — One usage record, with cached tokens kept separate

- **Binds:** E02, E03, E05, E06
- **Prevents:** counting cached tokens twice. Claude's `input_tokens` leaves cached tokens out; OpenAI's prompt count includes them.
- **Rule:** `usage.py` turns every reply into the same fields: `model`, `input_new`, `cache_read`, `cache_write_5m`, `cache_write_1h`, `output`. The four input fields never overlap. If the reply has no usage, the record is `unknown`, never zero. `usage.py` reads a copy of the bytes, and the agent receives the original bytes without delay. The proxy never adds a usage option to an OpenAI request.

### AD-7 — One price table and one cost formula

- **Binds:** E02, E03, E05, E06
- **Prevents:** `/stats`, routing and the benchmark reporting different costs for the same request.
- **Rule:** `prices.py` holds prices per model, the date they were read, and one `cost(usage)` function using the guide's formula. All other code calls that function. A price can depend on prompt length (Claude Haiku 5.5 changes above 100,000 tokens). A model missing from the table has cost `unknown`.

### AD-8 — "Cost without the proxy" is a labelled estimate

- **Binds:** E02, E06
- **Prevents:** the status line and dashboard claiming savings that were never measured. Settles OQ-5.
- **Rule:** For each request: `saved tokens = characters removed / 4`, and `saved cost = saved tokens x (input cost of this request / input tokens of this request)`. `cost without = actual cost + saved cost`. Every display marks it as an estimate. Only the benchmark supports a published claim.
- **Why:** Most resent text is billed at the cheap cached price. Using the full input price would overstate the saving by up to 20 times on Claude Opus 5.6.

### AD-9 — The router decides, the gateway acts

- **Binds:** E05
- **Prevents:** routing logic spreading into the gateway, and model changes that cost more than they save (INV-6).
- **Rule:** `router.py` exposes one pure function that takes the request, the model used last in this conversation, and the settings, and returns a route decision (model and reason). The gateway changes only the `model` field and stays within the same provider. The gateway remembers the last model in memory under a hash that identifies the conversation, never its text. If the router fails or does not recognise the request, the gateway keeps the agent's model. Usage and cost always use the model that was sent.

### AD-10 — The cache marker is one top-level field

- **Binds:** E04
- **Prevents:** edits to old messages, and 400 errors from too many cache markers.
- **Rule:** For Claude requests with no `cache_control` anywhere, the gateway adds `"cache_control": {"type": "ephemeral"}` at the top level of the body. It adds nothing in any other case.
- **Why:** Claude then moves the marker forward by itself, and markers do not count as a change to history.

### AD-11 — Stored copies are named by their content

- **Binds:** E04
- **Prevents:** ids that change between requests, and pointers to text that has been deleted.
- **Rule:** The id is the first 16 hex characters of the text's SHA-256. The optimiser saves the full text before it returns the short version. If no copy exists and saving fails, it returns the full text. Each time the text is sent again, its 24 hours restart. Copies live in `~/.leanproxy/store/`, readable only by the user. Both `store.py` and `leanproxy show` use this path.
- **Why:** A four-character id, as in the guide's example, would collide too easily.

### AD-12 — Lossy methods must earn their place

- **Binds:** E03, E04
- **Prevents:** hidden text that the agent cannot get back.
- **Rule:** Methods 7 to 9 are off until the benchmark shows a saving of at least 2% with no broken task. They stay off in Docker, where the agent cannot reach the store. The adapter skips a tool result when the command that produced it contains `leanproxy show`.

### AD-13 — One proxy per wrapped agent

- **Binds:** E06
- **Prevents:** two sessions mixing their savings, or fighting over port 8787.
- **Rule:** `leanproxy wrap <agent>` starts its own proxy on a free port, points the agent at it, and stops it when the agent exits. Totals live in memory, so `/stats` covers one session. The status line and the dashboard read only `/stats`, and that same proxy serves the dashboard.

### AD-14 — Local only `[ADOPTED]`

- **Binds:** all
- **Prevents:** other machines using the proxy or reading its numbers.
- **Rule:** The proxy listens on 127.0.0.1. The one exception is inside Docker, where the user publishes the port to 127.0.0.1. `/stats` and the dashboard return numbers and model names only, and send no cross-origin (CORS) headers.

## Consistency conventions

| Concern | Convention |
| --- | --- |
| Settings | Environment variables starting `LEAN_`, read once at start. `LEAN_DISABLE_METHODS` takes a comma-separated list |
| Method names | `json`, `noise`, `repeats`, `duplicate`, `paths`, `cache-marker`, `tests`, `traces`, `logs`. The same names appear in settings, `/stats` and the benchmark |
| Markers left in text | Square brackets, one line, fixed wording, for example `[previous line repeated 79 more times]` |
| Logs | Counts, model names, status codes and exception class names. Never message text, keys, headers or exception messages |
| Headers and unknown fields | Forwarded as sent, including `anthropic-beta`. Unknown content types stay unchanged |
| Errors | The provider's errors reach the agent unchanged. The proxy's own error is a 502 with `{"error": {"message": ...}}` |
| Money | US dollars. `unknown` shows as "unknown", never as 0 |
| Benchmark folder | `benchmarks/`, as in the repository. The guide and PRD call it `bench/` |

## Stack

Latest versions read from PyPI on 2026-12-24. `pyproject.toml` sets minimum versions only, so `uvx leanproxy` installs the newest release of each.

| Name | Minimum in `pyproject.toml` | Latest |
| --- | --- | --- |
| Python | 3.11 | CI runs 3.11 and 3.13 |
| FastAPI | 0.115 | 0.168.4 |
| uvicorn | 0.30 | 0.58.0 |
| httpx | 0.27 | 0.29.0 |
| pytest (dev) | 8 | 9.2.0 |
| ruff (dev) | 0.6 | 0.17.8 |
| mypy (dev) | 1.11 | 2.5.0 |

v1 adds no runtime dependency. The command line uses `argparse`, and the dashboard is one HTML page with no build step.

## Structural seed and operations

```text
src/leanproxy/
  app.py  adapters.py  usage.py  prices.py  cli.py      Dev A
  transforms.py  store.py  router.py  dashboard.html    Dev B
benchmarks/                                             Dev B
tests/
```

- **Where it runs:** the user's own computer, from PyPI or the Docker image. No server, database or telemetry.
- **Release:** a `v*` tag builds the package, and a person approves the PyPI upload.
- **Checks before merge:** ruff, mypy, pytest with the cache-safety test, and the sample savings check. No CI job calls a paid API.
- **Spending:** only the benchmark spends money. Both developers agree a limit before each run.
- **Measuring the targets:** the benchmark measures OKR-1 to OKR-3. The gateway records the time it adds before forwarding, and `/stats` shows the p95 for OKR-4.

```mermaid
erDiagram
  REQUEST ||--o{ TOOL_RESULT : contains
  REQUEST ||--o| USAGE_RECORD : "is billed as"
  REQUEST ||--o| ROUTE_DECISION : "may get"
  REQUEST ||--|| SAVINGS_RECORD : "adds to"
  TOOL_RESULT ||--o| STORED_COPY : "may keep"
```

## Contract index

| Contract | Status | Owning epic | Where |
| --- | --- | --- | --- |
| `rewrite_<format>(body, transform, skip_tools) -> Savings` | Live for 2 of 3 formats | E02 | [adapters.py](../../../src/leanproxy/adapters.py) |
| `new_optimiser() -> Transform` | To build | E02 | `transforms.py` |
| Usage record and `/stats` fields | To build | E02 | `usage.py` |
| `cost(usage)` | To build | E02 | `prices.py` |
| Store path and id | To build | E04 | `store.py` |
| Route decision | To build | E05 | `router.py` |

Both developers approve any change to a contract in this table.

## Capability map

| Epic | Capability | Lives in | Governed by |
| --- | --- | --- | --- |
| E01 | Install and run (CAP-5, start) | `__main__.py`, workflows | AD-14 |
| E02 | Shrink, count tokens (CAP-1, CAP-2) | `adapters.py`, `transforms.py`, `usage.py`, `prices.py`, `cli.py` | AD-1 to AD-8 |
| E03 | Proof (CAP-4) | `benchmarks/` | AD-5, AD-6, AD-7, AD-12 |
| E04 | Smart cuts, recover text (CAP-1, CAP-7) | `transforms.py`, `store.py`, `cli.py` | AD-2 to AD-5, AD-10 to AD-12 |
| E05 | Routing (CAP-3) | `router.py`, one call in `app.py` | AD-6, AD-7, AD-9 |
| E06 | Wrapper and savings view (CAP-5, CAP-6) | `cli.py`, dashboard page | AD-4, AD-6 to AD-8, AD-13, AD-14 |
| E07 | Release (CAP-8) | `release.yml`, README | AD-4, AD-8, AD-14 |

## Gaps in the code today

Found while checking the code against this document. None is fixed by this document.

| Gap | Breaks | Fix | Owner |
| --- | --- | --- | --- |
| One new tool result with a broken character (a lone surrogate) makes `_shrink` in `app.py` forward the whole request unshrunk, so old results change. Reproduced: an old result went out as 53 characters, then as 749 | AD-3, INV-1 | Encode with `ensure_ascii=True`, and add the case to the cache-safety tests | Dev A |
| `_shrink` catches only `ValueError` and `RecursionError`. Any other error in a method returns a 500 to the agent | AD-3, INV-4 | Catch per text in the optimiser | Both |
| No memo | AD-5, OKR-4 | Add it with `new_optimiser` | Dev B |
| The README does not say to start a new conversation after switching the proxy on or off | AD-4 | One line in the README | Dev A |
| `AGENTS.md` says transforms hold no state, which rules out the duplicate pointer | AD-2 | Reword once both developers agree AD-2 | Both |

## Explicitly deferred decisions

| Decision | Owner | Revisit when |
| --- | --- | --- |
| Which content types of the Responses API to shrink | E02, Dev A | Story 2.3 starts |
| Memo size | E02, Dev B | The memo is built |
| Running the shrinking step outside the event loop | E03, Dev A | Real p95 is above 50 ms with the memo |
| What counts as a simple step (OQ-1), and how to identify a conversation | E05, Dev B | Benchmark data exists |
| Which model switches are allowed. Some Claude models cannot read another model's thinking, and some reject `role: "system"` messages | E05, Dev B | Before `router.py` is written |
| How the status line works with a user's existing one | E06, Dev A | E06 starts |

## Open questions

- **Duplicate pointer and server-side clearing:** Claude can delete old tool results on its side (`context_management`). A pointer could then refer to text that is gone. Should the pointer switch off for those requests? Dev B, before story 2.2 merges.
- **Lifetime totals:** AD-13 gives totals for one session. The PRD says a user can see "total spend" at any time. Is one session enough for v1? Both, before E06.
- **`leanproxy show` with `uvx`:** `uvx` does not put `leanproxy` on the user's path, so the hint in the text may fail. Should the hint say `uvx leanproxy show <id>`? Both, before E04.
- **Claude Desktop (OQ-4):** can it use the proxy at all? Dev A, in E01 or E02.
- **Public or private benchmark (OQ-3):** both, before E07.

## Assumptions

Not in the PRD, the guide or the code. Each needs a yes from both developers before this document becomes final.

1. `prices.py` is a new file, and Dev A owns it.
2. The setting name `LEAN_DISABLE_METHODS` and the method names in the conventions table.
3. The savings formula in AD-8.
4. One proxy per wrapped agent, with no totals kept after it stops (AD-13).
5. A stored copy's 24 hours restart each time it is sent (AD-11).
