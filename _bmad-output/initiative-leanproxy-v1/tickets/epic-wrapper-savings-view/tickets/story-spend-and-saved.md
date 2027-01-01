---
id: 1
type: story
title: "/stats shows money spent and saved"
parent: epic-wrapper-savings-view
covers: [E06-REQ-01, E06-REQ-02, E06-REQ-03, E06-REQ-04]
okrs: []
invariants: [INV-3]
context: []
after: ["2.1", "3.3"]
refined: true
hitl: false
risk: medium
---

# /stats shows money spent and saved

**Story 6.1 · Owner: Dev A (taneesha-516)** · Branch: `story/6.1-spend-and-saved` · Planned: Week 5 (Jan 11-17)

## Description

`/stats` shows what the user spent and an estimate of what leanproxy saved, in dollars. Stories 6.2 and 6.3 show these numbers.

## Requirements

- **E06-REQ-01 — Spent:** WHEN a reply carries token counts, `/stats` shall add its cost to the money spent.
- **E06-REQ-02 — Saved:** `/stats` shall show the money saved as an estimate, using the same price that the rest of that request paid.
- **E06-REQ-03 — Marked as estimate:** `/stats` shall mark the money saved as an estimate.
- **E06-REQ-04 — Unknown price:** IF a model has no known price, THEN `/stats` shall count that request as unknown, never as zero.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The token totals already on `/stats`.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E06-REQ-01 | Known replies for both providers | The cost worked out by hand | Automated test |
| E06-REQ-02 | A request with mostly cached tokens | The estimate worked out by hand | Automated test |
| E06-REQ-03 | Read `/stats` | The word estimate is there | Automated test |
| E06-REQ-04 | A model that is not in the price list | Shown as unknown | Negative test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Send known requests; spent and saved equal the numbers worked out by hand.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-wrapper-savings-view/epic-wrapper-savings-view.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Uses the price list `prices.py` that already exists from story 3.3, so the benchmark and `/stats` always agree.
- Answers OQ-5. Assumption: the formula of Dev A's draft design (AD-8). Dev B still has to agree to it.
- Contract for 6.3: both developers agree the field names in this pull request.
