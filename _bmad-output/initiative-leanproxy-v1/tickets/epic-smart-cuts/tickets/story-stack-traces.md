---
id: 5
type: story
title: "Long error traces are shortened"
parent: epic-smart-cuts
covers: [E04-REQ-20, E04-REQ-21, E04-REQ-22, E04-REQ-23, E04-REQ-24]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4]
context: []
after: [4]
refined: true
hitl: false
risk: medium
---

# Long error traces are shortened

**Story 4.5 · Owner: Dev B (Lilakhiz)** · Branch: `story/4.5-stack-traces` · Planned: Week 6 (Jan 18-24), only if time is left

## Description

A long error trace keeps its message and the lines from the user's own code. The library lines are hidden behind an id.

## Requirements

- **E04-REQ-20 — Trace shortened:** WHEN a tool result holds a long Python or JavaScript trace, the proxy shall keep the error message and the lines from the user's code.
- **E04-REQ-21 — Rest comes back:** WHEN the proxy hides trace lines, it shall leave one line with the command that shows them.
- **E04-REQ-22 — Unknown trace:** IF the proxy does not recognise the trace, THEN it shall send it unchanged.
- **E04-REQ-23 (OKR-1) — Worth it:** IF this method saves less than 2% on the 20 tasks, THEN it shall stay off by default.
- **E04-REQ-24 (OKR-3) — Nothing breaks:** WHILE this method is on by default, no benchmark task shall fail that passed without it.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history); `INV-2` (Exact files); `INV-4` (Fail safe)
- Must not change: Short traces, and languages we do not recognise.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-20 | Real traces in both languages | Message and own files still there | Automated test |
| E04-REQ-21 | A cut trace | The command returns the full trace | Automated test |
| E04-REQ-22 | A trace in another language | Unchanged | Negative test |
| E04-REQ-23 | The 20 tasks with and without it | A written keep or off | By hand, result in the PR |
| E04-REQ-24 | The 8 bug-fix tasks at least | Same passes as without it | By hand, result in the PR |
| INV-1 | The same request sent again with new messages added | Every earlier message goes out exactly as before | Cache-safety test |
| INV-2 | A file-read tool result | It goes out unchanged | Automated test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |

Verify: Shorten a real 60-line trace: the message and the user's own files are still there, and `leanproxy show` returns the rest.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-smart-cuts/epic-smart-cuts.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Method 8 of the guide, and the first of the smart cuts to drop if we are behind.
