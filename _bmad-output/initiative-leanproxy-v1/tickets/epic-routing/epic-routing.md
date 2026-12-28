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
refined: true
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
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | 5.1, 5.2, 5.3 |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | 5.3 |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.
- **INV-5 — Respect the user's model:** WHILE routing is off, the proxy shall forward the model the agent chose.
- **INV-6 — Routing must pay:** WHEN routing would switch models, the proxy shall switch only if the expected saving exceeds the lost cache discount.

## Requirements

- **E05-REQ-01 — Simple step written down:** The project shall hold a written rule for what counts as a simple step, with examples from the benchmark runs.
- **E05-REQ-02 (OKR-1) — Simple step:** WHEN a step is simple and the switch pays, the rule shall answer with the user's cheaper model.
- **E05-REQ-03 — Planning step:** WHEN a step is not simple, the rule shall answer with the model the agent chose.
- **E05-REQ-04 — Must pay:** IF the expected saving is not larger than the lost cache discount, THEN the rule shall answer with the model used last.
- **E05-REQ-05 — Not sure:** IF the request, its price or its size is unknown, THEN the rule shall answer with the model the agent chose.
- **E05-REQ-06 — Safe switch:** IF the provider could refuse the request on the other model, THEN the rule shall answer with the model the agent chose.
- **E05-REQ-07 — Off by default:** WHILE no model pair is set, the proxy shall forward the model the agent chose.
- **E05-REQ-08 — Only the name changes:** WHEN the rule picks another model, the proxy shall change only the model name in the request.
- **E05-REQ-09 — Half a pair:** IF only one of the two models is set, THEN the proxy shall refuse to start and name the missing setting.
- **E05-REQ-10 — Rule fails:** IF the rule fails, THEN the proxy shall forward the model the agent chose.
- **E05-REQ-11 (OKR-1) — Right price:** `/stats` shall count tokens and cost under the model that was really sent.
- **E05-REQ-12 (OKR-1) — Own line:** WHEN the routing runs end, the report shall show their cost as a separate setup.
- **E05-REQ-13 (OKR-3) — Passes with routing:** The report shall show the passing runs with routing next to those without it.
- **E05-REQ-14 — Keep or drop:** IF routing costs more, or passes more than 2 runs fewer out of 60, THEN v1 shall describe it as an experiment.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **5.1** | The rule that picks the cheaper model | Dev B (Lilakhiz) | E05-REQ-01 to E05-REQ-06 | INV-4, INV-6 | OKR-1 |
| **5.2** | Routing can be switched on in the proxy | Dev A (taneesha-516) | E05-REQ-07 to E05-REQ-11 | INV-1, INV-4, INV-5 | OKR-1 |
| **5.3** | Routing is measured as its own setup | Dev B (Lilakhiz) | E05-REQ-12 to E05-REQ-14 | INV-1, INV-5 | OKR-1, OKR-3 |

## Done when

- With routing off, the agent's model is forwarded (INV-5).
- With routing on, the model switches only when the saving beats the lost discount (INV-6).
- The benchmark reports routing as a separate setup.

## Boundaries

- Non-goal: choosing the model pair for the user; the user configures it.

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, build order: 5.1 (Dev B), 5.2 (Dev A), 5.3 (Dev B). Each needs the one before.
- The guide has no routing, so it has no week there. Week 6 is our pick. If Week 6 is too full, routing waits until after v1.
