---
id: 8
type: story
title: "The biggest problem the benchmark found is fixed"
parent: epic-proof
covers: [E03-REQ-44, E03-REQ-45, E03-REQ-46]
okrs: [OKR-4]
invariants: [INV-3]
context: []
after: [6]
refined: true
hitl: false
risk: medium
---

# The biggest problem the benchmark found is fixed

**Story 3.8 · Owner: Dev A (taneesha-516)** · Branch: `story/3.8-fix-top-problem` · Planned: Week 5 (Jan 11-17)

## Description

Dev A fixes the largest delay or bug that the full comparison showed, and the same tasks prove it is gone.

## Requirements

- **E03-REQ-44 — Problem gone:** WHEN the tasks that showed the problem run again, the problem shall not appear.
- **E03-REQ-45 (OKR-4) — Delay on real work:** WHILE real benchmark tasks run, the p95 of the added delay shall stay under 100 ms.
- **E03-REQ-46 — Stays fixed:** The project shall hold an automated test that fails if the problem comes back.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The adapter handover contract, and what earlier messages look like when sent.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-44 | The same tasks and setup | Before and after numbers, problem gone | By hand, result in the PR |
| E03-REQ-45 | The benchmark's largest requests | Under 100 ms; under 50 ms is good | By hand, result in the PR |
| E03-REQ-46 | The old code | The new test fails on it and passes on the fix | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Read the before and after numbers of the same tasks in the pull request.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- One problem only. Any other problem found becomes its own bug ticket.
- If the fix is in `transforms.py` (for example, remembering earlier results to save time), that is Dev B's file: agree first who changes it.
- If the report shows no bug and the delay is already under 50 ms, close this story with that written down.
