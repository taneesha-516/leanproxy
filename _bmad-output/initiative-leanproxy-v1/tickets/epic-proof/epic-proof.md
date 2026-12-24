---
type: epic
title: "Proof"
parent: initiative-leanproxy-v1
covers: [CAP-4]
okrs: [OKR-2, OKR-3, OKR-4]
invariants: [INV-3]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure]
refined: false
risk: high
---

# Proof

## Description

One command runs a benchmark task on every setup, including Headroom and TokenLean, and reports cost, passes and delay.

## Outcome

The two developers can rely on this: One command runs a benchmark task on every setup, including Headroom and TokenLean, and reports cost, passes and delay.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | Not yet sliced |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | Not yet sliced |
| OKR-4 | Added delay, p95 | No proxy | Under 100 ms | Under 50 ms | Under 20 ms | Delay measurement | Not yet sliced |

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.

## Done when

- One command runs a benchmark task on every setup.
- A report shows cost, passing runs out of 60 and p95 delay (OKR-3, OKR-4).
- Headroom and TokenLean results are shown, or marked not compared with the reason.

## Boundaries

- Non-goal: publishing the results (E07).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
