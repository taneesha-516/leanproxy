---
id: 3
type: story
title: "Anyone can run our benchmark again"
parent: epic-release
covers: [E07-REQ-08, E07-REQ-09, E07-REQ-10]
okrs: [OKR-2]
invariants: [INV-3]
context: []
after: [2]
refined: false
hitl: true
risk: medium
---

# Anyone can run our benchmark again

**Story 7.3 · Owner: Dev B (Lilakhiz)** · Branch: `story/7.3-open-benchmark` · Planned: Week 7 (Jan 25-31)

## Description

The tasks, the script and the results are ready for other people, with short steps to run them.

## Requirements

- **E07-REQ-08 — Steps that work:** WHEN a stranger follows the written steps, the benchmark shall run one task and save its result.
- **E07-REQ-09 (OKR-2) — Same totals:** WHEN a stranger runs the report command on the published results, it shall show the published totals.
- **E07-REQ-10 — Nothing private:** The published files shall hold no key, email address, message text or path from our own computers.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The tasks and the results: they are published as they were run.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-08 | A person who did not write it | One saved result, no help needed | By hand, result in the PR |
| E07-REQ-09 | The published results | The same totals | Automated test |
| E07-REQ-10 | Search all published files | Nothing found | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Someone who did not write it follows the steps and gets a result for one task.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-release/epic-release.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Open question (OQ-3): public benchmark, or private proof that we only show to some people? Akhilesh decides before this story starts. The guide expects it to be public.
- Not ready to build until OQ-3 has an answer.
