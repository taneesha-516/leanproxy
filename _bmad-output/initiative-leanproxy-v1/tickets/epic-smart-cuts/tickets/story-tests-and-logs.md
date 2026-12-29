---
id: 4
type: story
title: "Long test output and logs are cut to what matters"
parent: epic-smart-cuts
covers: [E04-REQ-14, E04-REQ-15, E04-REQ-16, E04-REQ-17, E04-REQ-18, E04-REQ-19]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4]
context: []
after: [2, 3, "3.7"]
refined: true
hitl: false
risk: high
---

# Long test output and logs are cut to what matters

**Story 4.4 · Owner: Dev B (Lilakhiz)** · Branch: `story/4.4-tests-and-logs` · Planned: Week 6 (Jan 18-24)

## Description

Long test output keeps its failures and summary, and long logs keep their start, end and errors. The rest is hidden behind an id that `leanproxy show` opens.

## Requirements

- **E04-REQ-14 — Test output:** WHEN a tool result is long test output, the proxy shall keep every failure and the summary and hide the passing lines.
- **E04-REQ-15 — Long log:** WHEN a tool result is a long log, the proxy shall keep its start, its end and every error line and hide the rest.
- **E04-REQ-16 — Way back:** WHEN the proxy hides text, it shall leave one line with the number of hidden lines and the command that shows them.
- **E04-REQ-17 — Not in Docker:** WHILE the proxy runs in Docker, these methods shall stay off.
- **E04-REQ-18 (OKR-1) — Worth it:** IF a method saves less than 2% on the 20 tasks, THEN it shall stay off by default.
- **E04-REQ-19 (OKR-3) — Nothing breaks:** WHILE a method is on by default, no benchmark task shall fail that passed without it.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history); `INV-2` (Exact files); `INV-4` (Fail safe)
- Must not change: File-read results, short results, and results whose kind is not clear.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-14 | Real test output from the samples | All failures and the summary are still there | Automated test |
| E04-REQ-15 | A long log with an error in the middle | The error line is still there | Automated test |
| E04-REQ-16 | Any cut result | The line is there and its command returns the full text | Automated test |
| E04-REQ-17 | The Docker image | No text hidden | Automated test |
| E04-REQ-18 | The 20 tasks with and without it | A written keep or off for each | By hand, result in the PR |
| E04-REQ-19 | The 20 tasks, the 6 file-edit tasks twice | Same passes as without it | By hand, result in the PR |
| INV-1 | The same request sent again with new messages added | Every earlier message goes out exactly as before | Cache-safety test |
| INV-2 | A file-read tool result | It goes out unchanged | Automated test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |

Verify: Run the 20 tasks with both methods on: at least 2% cheaper, and no task fails that passed before.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-smart-cuts/epic-smart-cuts.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Methods 7 and 9 of the guide. Build only the ones that story 3.7 said yes to.
- These methods can lose something, so they start switched off and must earn their place.
- In Docker the agent cannot reach the saved copies, so hidden text could not come back.
