---
id: 3
type: story
title: "Routing is measured as its own setup"
parent: epic-routing
covers: [E05-REQ-12, E05-REQ-13, E05-REQ-14]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-5]
context: []
after: [2, "3.6"]
refined: true
hitl: true
risk: medium
---

# Routing is measured as its own setup

**Story 5.3 · Owner: Dev B (Lilakhiz)** · Branch: `story/5.3-route-benchmark` · Planned: Week 6 (Jan 18-24) into Week 7 (Jan 25-31)

## Description

The benchmark runs the 20 tasks with routing on and shows it as a separate line, so its saving is never mixed with the shrinking.

## Requirements

- **E05-REQ-12 (OKR-1) — Own line:** WHEN the routing runs end, the report shall show their cost as a separate setup.
- **E05-REQ-13 (OKR-3) — Passes with routing:** The report shall show the passing runs with routing next to those without it.
- **E05-REQ-14 — Keep or drop:** IF routing costs more, or passes more than 2 runs fewer out of 60, THEN v1 shall describe it as an experiment.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history); `INV-5` (Respect the user's model)
- Must not change: The results of the other setups.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-12 | Known saved runs | A separate line with the right totals | Automated test |
| E05-REQ-13 | Known saved runs | The raw counts side by side | Automated test |
| E05-REQ-14 | The finished report | A written decision by both | By hand, result in the PR |
| INV-1 | The same request sent again with new messages added | Every earlier message goes out exactly as before | Cache-safety test |
| INV-5 | Routing off | The provider gets the model the agent chose | Automated test |

Verify: Read the report: routing has its own line with cost and passes next to leanproxy without routing.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-routing/epic-routing.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- 60 more runs. Both developers agree the spending limit first.
- Routing stays off by default whatever the result.
