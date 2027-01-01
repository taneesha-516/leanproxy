---
id: 2
type: story
title: "The final benchmark and where we lose"
parent: epic-release
covers: [E07-REQ-04, E07-REQ-05, E07-REQ-06, E07-REQ-07]
okrs: [OKR-2]
invariants: [INV-3]
context: []
after: [1, "3.7", "5.3"]
refined: true
hitl: true
risk: high
---

# The final benchmark and where we lose

**Story 7.2 · Owner: Dev B (Lilakhiz)** · Branch: `story/7.2-final-numbers` · Planned: Week 7 (Jan 25-31)

## Description

The full benchmark runs once more on the final code, and one report shows the final numbers and the cases where leanproxy does worse.

## Requirements

- **E07-REQ-04 — Final run:** The final report shall come from one full run on the exact code that becomes version 1.0.0.
- **E07-REQ-05 (OKR-2) — Final comparison:** The final report shall show cost and passes for every compared setup on the same tasks.
- **E07-REQ-06 — Where we lose:** The final report shall list every task where leanproxy cost more or passed less than another setup.
- **E07-REQ-07 — All runs kept:** The final report shall count every run, including the failed ones.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The code: no new features after the final run starts.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-04 | The saved runs | Each run names the code version, and it is the released one | By hand, result in the PR |
| E07-REQ-05 | The saved runs | Totals equal the saved runs | Automated test |
| E07-REQ-06 | Known saved runs with one loss | The loss is listed | Automated test |
| E07-REQ-07 | Known saved runs with one failure | The failure is counted | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Run the report command on the saved final runs; every number equals the one in the report.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-release/epic-release.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Uses the same command and report as story 3.6. Both developers agree the spending limit first.
- If routing was cut, this story does not wait for 5.3.
- If a bug fix changes the code after this run, the run must be done again.
