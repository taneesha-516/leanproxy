---
title: "leanproxy v1 — Initiative PRD"
template: prd
label: "Initiative PRD"
version: 1.5.0
status: final
created: 2026-12-19
updated: 2026-12-20
sources: [docs/build-guide.pdf, docs/build-guide.txt, src/leanproxy/, README.md]
mode: freeform
---

# leanproxy v1 — Initiative PRD

## Table of Contents

- [Problem and users](#problem-and-users)
- [OKRs](#okrs)
- [Scope and non-goals](#scope-and-non-goals)
- [Invariants](#invariants)
- [Shared nouns and seams](#shared-nouns-and-seams)
- [Journeys](#journeys)
- [Capabilities Matrix](#capabilities-matrix)
- [Epic map](#epic-map)
- [Deferred decisions and risks](#deferred-decisions-and-risks)


## Problem and users
Reader: Dev A, Dev B, architect and coding agents. Built on `docs/build-guide.pdf` and the v0 starter code in `src/leanproxy/`.

AI coding agents re-send their whole history on every step, including long command outputs. That waste raises the input bill. **leanproxy** is a local proxy that shrinks tool results before they reach Claude or OpenAI, without breaking the provider's prompt cache. Users: developers running coding agents such as Claude Code or Codex on their own machine. This is a new product; the starter code is a first sketch. The first judge is a potential employer. No existing users to keep working. Team or hosted use is wanted later, not in v1.

## OKRs
User's goal: show a potential employer that leanproxy beats Headroom and TokenLean on cost without worse results. A public benchmark is unsure. The user agreed the four targets below.

| ID | Measure | Passable | Good | Excellent |
| --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | 15% | 30% | 40%+ |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Not worse than either | Lower than both | Lower than both and equal pass count |
| OKR-3 | Passing runs out of 60 | At most 2 fewer than no proxy | At most 1 fewer | Same or more |
| OKR-4 | Added delay, p95 | Under 100 ms | Under 50 ms | Under 20 ms |

## Scope and non-goals
In v1: shrinking tool results in outgoing requests (guide methods); model routing (user's call, not in the guide). Routing must be switchable off on its own.

Never in v1: re-using old answers, and changing what the user typed (from the guide; user confirmed the set).

Added to v1 by the user from the journey (the guide excluded a dashboard): one-command wrapper, local-only dashboard, savings line in the CLI. Dashboard must stay local and small. User confirmed: a simple, good-looking local dashboard (spend, saved, nothing else). Cut order if behind: Claude Desktop first (user's call).

Later (user-confirmed): team or hosted use, and shrinking the AI's reply. Not in v1; it would change history the agent sends back and risks the cache.

## Invariants
From the user's rules in the build guide and the routing choices made today. Confirmed by the user.

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.
- **INV-5 — Respect the user's model:** WHILE routing is off, the proxy shall forward the model the agent chose.
- **INV-6 — Routing must pay:** WHEN routing would switch a conversation to another model, the proxy shall switch only if the expected saving exceeds the lost cache discount.
- **INV-7 — Local only:** The proxy shall listen on 127.0.0.1 only.

## Shared nouns and seams
Confirmed by the user.

| Noun | What it is | Record held by |
| --- | --- | --- |
| Request | One call from the agent to the AI company | The agent; the proxy only passes it on |
| Tool result | Output of an action, inside a request | The request |
| Method | One shrinking trick: text in, shorter text out | `transforms.py` |
| Savings record | Estimated and later real token counts, with and without the proxy | The proxy, in memory |
| Route decision | Which model a request goes to, and why | The proxy |
| Stored copy | Full text hidden by a lossy method, kept 24 h | Local disk |
| Benchmark task | One of 20 repeatable coding tasks with a pass/fail check | `bench/` |

Seams: Anthropic and OpenAI APIs (we forward and read replies); the agent harness such as Claude Code (it connects by base URL; status line shows savings); PyPI and GitHub (release); Claude Desktop (unknown, OQ-4).

## Journeys
In the user's words, structured. Confirmed by the user.

**UJ-1 — First hour with leanproxy** (a developer using a coding agent)
1. Installs with one small command (`pip install leanproxy` or similar). Install is quick.
2. Starts the agent through a wrapper (`leanproxy wrap claude`) that starts the proxy automatically. Plain `claude` alone needs a shell alias (user accepted).
3. Works as usual; the proxy shrinks tool results and, when routing is on, picks the model.
4. Sees below the CLI text box what the session would have cost without the proxy and what was saved. Shown through the agent's status line (user accepted).
5. Opens a local web dashboard at any time to see total spend and savings.
6. Wants the same for Claude Desktop. Only promised if a quick test (spike) shows it works (OQ-4).

Works with any agent harness, not only Claude.

## Capabilities Matrix
Confirmed by the user.

| ID | Capability | Owning Epics | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | Shrink tool results | E02, E04 | OKR-1, OKR-3 |
| CAP-2 | Count real tokens | E02 | OKR-1, OKR-2 |
| CAP-3 | Route to a cheaper or stronger model | E05 | OKR-1, OKR-3 |
| CAP-4 | Prove it against rivals | E03 | OKR-2, OKR-3, OKR-4 |
| CAP-5 | Install and wrap an agent in one command | E01, E06 | none (adoption) |
| CAP-6 | Show savings (CLI line and dashboard) | E06 | none (visibility) |
| CAP-7 | Recover hidden text | E04 | OKR-3 |
| CAP-8 | Publish v1.0 | E07 | all |

## Epic map
Confirmed by the user.

### E01: Foundation
Owners: Dev A leads (repo, CI, first real request, Desktop test). Dev B: BMad setup, this PRD, 10 real tool-output samples.

Owns CAP-5 (start). Repo, CI, a real request through the proxy, and the Claude Desktop test (OQ-4). Done when CI is green and `uvx leanproxy` starts.

### E02: Measure
Owners: Dev A real token counts, Responses API, command line. Dev B duplicate pointer and path grouping.

Owns CAP-1, CAP-2. Real token counts, duplicate pointer, path grouping, the Responses API and a first command line. Done when `/stats` matches the AI company's numbers on 5 requests.

### E03: Proof
Owners: Dev B benchmark runner, 20 tasks, ablation and report. Dev A gets TokenLean and Headroom running and measures delay.

Owns CAP-4. Benchmark runner, 20 tasks, Headroom and TokenLean runs, on/off comparison. Done when one command runs a task on every setup. Needs E02.

### E04: Smart cuts
Owners: Dev A cache marker and `show` command. Dev B `store.py` and methods 7 to 9.

Owns CAP-1, CAP-7. Cache marker, store and `show` command, lossy methods 7 to 9. Needs E03.

### E05: Routing
Owners: Dev B writes the routing decision logic (`router.py`, pure) and defines "simple versus planning" (OQ-1), tuned on benchmark data. Dev A adds the one call to it in the gateway. Not in the guide (user confirmed, to even the load).

Owns CAP-3. User-configured model pair, cheaper model for simple steps, switch only when it pays. Off by default. Needs E02 and E03.

### E06: Wrapper and savings view
Owners: Dev A wrapper and status line. Dev B dashboard page, reading Dev A's `/stats` numbers (user confirmed, to even the load). Not in the guide.

Owns CAP-5, CAP-6. `leanproxy wrap <agent>`, savings line under the CLI box, simple local dashboard. Needs E02 for real numbers.

### E07: Release
Owners: Dev A publish and README. Dev B final benchmark, published tasks and "where we lose".

Owns CAP-8. Publish 1.0, README with real numbers and a "where we lose" section.

First epic: E01. Cut order: Claude Desktop first, then the guide's order.

## Deferred decisions and risks
| ID | Question | Settled by | Needed |
| --- | --- | --- | --- |
| OQ-1 | What counts as a "simple follow-up step" versus "planning"? User: figure it out. | Routing epic, with benchmark data | Before routing is built |
| OQ-2 | Which cheaper and stronger model pair does routing use? Decided: the user configures it. | Decided | Done |
| OQ-3 | Public benchmark or private proof? | User | Before the release epic |
| OQ-4 | Can Claude Desktop be pointed at the proxy at all? | Spike in E01 or E02 | Before it is promised |
| OQ-6 | Has Dev A agreed to model routing in v1? Decided: yes, Dev A confirmed. | Decided | Done |
| OQ-5 | "Spend without the proxy" is an estimate until real token counts exist. How is it computed? | Measure epic | Before the dashboard |

Risks to the whole:

| Risk | What is being done |
| --- | --- |
| Too much scope for 7 weeks and two people | Cut order: Claude Desktop, dashboard, then the guide's order. Never cut the cache test, benchmark or release |
| Routing breaks the cache discount | INV-6, off by default, tested as a separate benchmark setup |
| Rivals cannot be run fairly | Report "not compared" with the reason |
| Savings fall below 15% on real traffic | Aim at the largest output types; publish the real number |
| Benchmark costs real money | Spending limit before any run; trial first (guide, week 4) |
