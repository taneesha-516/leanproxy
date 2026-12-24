---
type: initiative
title: "leanproxy v1"
parent: ""
okrs: [OKR-1, OKR-2, OKR-3, OKR-4]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, docs/build-guide.pdf]
companions: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
risk: high
---

# leanproxy v1

## Description

leanproxy v1 is released: a local proxy that shrinks tool results for coding agents without breaking the provider's prompt cache, with published proof of the saving.

## Outcome

Developers running coding agents pay at least 15% less for input (target 30%) with about the same task pass rate.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Children |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | E02, E04, E05 |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | E03, E07 |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | E03, E04, E05 |
| OKR-4 | Added delay, p95 | No proxy | Under 100 ms | Under 50 ms | Under 20 ms | Delay measurement | E03 |

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | Shrink tool results | E02, E04 | OKR-1, OKR-3 |
| CAP-2 | Count real tokens | E02 | OKR-1, OKR-2 |
| CAP-3 | Route to a cheaper or stronger model | E05 | OKR-1, OKR-3 |
| CAP-4 | Prove it against rivals | E03 | OKR-2, OKR-3, OKR-4 |
| CAP-5 | Install and wrap an agent in one command | E01, E06 | none (adoption) |
| CAP-6 | Show savings (CLI line and dashboard) | E06 | none (visibility) |
| CAP-7 | Recover hidden text | E04 | OKR-3 |
| CAP-8 | Publish v1.0 | E07 | all |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.
- **INV-5 — Respect the user's model:** WHILE routing is off, the proxy shall forward the model the agent chose.
- **INV-6 — Routing must pay:** WHEN routing would switch models, the proxy shall switch only if the expected saving exceeds the lost cache discount.
- **INV-7 — Local only:** The proxy shall listen on 127.0.0.1 only.

## Done when

- The benchmark shows OKR-1 and OKR-3 at Passable or better, with INV-1 and INV-2 tests passing.
- The benchmark reports OKR-2 against Headroom and TokenLean, or states "not compared" with the reason.
- Measured added delay at p95 is under 100 ms (OKR-4).
- Version 1.0 is on PyPI and the README shows measured numbers and a "where we lose" section.

## Boundaries

- Non-goal: team or hosted use (later, not v1).
- Non-goal: shrinking the AI's reply (later).
- Non-goal: re-using old answers, or changing what the user typed.
- Touch point: Anthropic and OpenAI APIs — requests forwarded, replies read; owner: E01, E02.
- Touch point: agent harness such as Claude Code — base URL and status line; owner: E06.
- Touch point: Claude Desktop — only promised if the E01 test works; owner: E01.
- Touch point: PyPI and GitHub — release; owner: E07.

## References

- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
- [guide — docs/build-guide.pdf]

## Notes

- Decision: 2026-12-24 — seven epics E01 to E07 as in the PRD, replacing the guide's five (M0 to M4).
- Decision: 2026-12-24 — cut order if behind: Claude Desktop, then the dashboard, then the guide's order. Never cut the cache test, benchmark or release.
- Open question: OQ-1, what counts as a simple step versus planning (E05).
- Open question: OQ-3, public benchmark or private proof (needed before E07).
- Open question: OQ-4, can Claude Desktop use the proxy (E01 or E02).
- Open question: OQ-5, how "spend without the proxy" is computed (E02).
