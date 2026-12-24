---
type: epic
title: "Measure"
parent: initiative-leanproxy-v1
covers: [CAP-1, CAP-2]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-2, INV-3, INV-4]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-foundation]
refined: false
risk: medium
---

# Measure

## Description

/stats matches the provider's token numbers on 5 requests, duplicate pointer and path grouping work, and the Responses API and a first command line exist.

## Outcome

The two developers can rely on this: /stats matches the provider's token numbers on 5 requests, duplicate pointer and path grouping work, and the Responses API and a first command line exist.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | Not yet sliced |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | Not yet sliced |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.

## Done when

- `/stats` matches the provider's numbers on 5 requests.
- Duplicate pointer and path grouping pass the INV-1 cache-safety test.
- The Responses API and a first command line work.

## Boundaries

- Non-goal: lossy methods (E04) and model routing (E05).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
