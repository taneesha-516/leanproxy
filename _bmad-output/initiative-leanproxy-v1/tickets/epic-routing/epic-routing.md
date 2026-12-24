---
type: epic
title: "Routing"
parent: initiative-leanproxy-v1
covers: [CAP-3]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-4, INV-5, INV-6]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure, epic-proof]
refined: false
risk: high
---

# Routing

## Description

With routing on, a user-chosen cheaper model handles simple steps and switches only when it pays; routing is off by default.

## Outcome

The two developers can rely on this: With routing on, a user-chosen cheaper model handles simple steps and switches only when it pays; routing is off by default.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | Not yet sliced |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | Not yet sliced |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.
- **INV-5 — Respect the user's model:** WHILE routing is off, the proxy shall forward the model the agent chose.
- **INV-6 — Routing must pay:** WHEN routing would switch models, the proxy shall switch only if the expected saving exceeds the lost cache discount.

## Done when

- With routing off, the agent's model is forwarded (INV-5).
- With routing on, the model switches only when the saving beats the lost discount (INV-6).
- The benchmark reports routing as a separate setup.

## Boundaries

- Non-goal: choosing the model pair for the user; the user configures it.

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
