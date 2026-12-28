---
id: 7
type: story
title: "Every shrinking method gets a keep or off decision"
parent: epic-proof
covers: [E03-REQ-38, E03-REQ-39, E03-REQ-40, E03-REQ-41, E03-REQ-42, E03-REQ-43]
okrs: [OKR-2, OKR-3]
invariants: [INV-3]
context: []
after: [6, "2.6"]
refined: true
hitl: true
risk: medium
---

# Every shrinking method gets a keep or off decision

**Story 3.7 · Owner: Dev B (Lilakhiz)** · Branch: `story/3.7-keep-or-off` · Planned: Week 5 (Jan 11-17)

## Description

The benchmark runs with one method switched off at a time, so we see what each method is worth. Each method then stays on or goes off, in writing.

## Requirements

- **E03-REQ-38 — One off at a time:** WHEN a developer names a method, the benchmark shall run the tasks with only that method switched off.
- **E03-REQ-39 (OKR-2) — Worth of a method:** The table shall show, for each method, how much more the tasks cost without it.
- **E03-REQ-40 (OKR-3) — Tasks broken by a method:** The table shall show, for each method, the tasks that pass only while that method is off.
- **E03-REQ-41 — Decision:** The project shall hold a written keep or off for every method: keep if it saves at least 2% and breaks no task.
- **E03-REQ-42 — Off means off:** WHILE a method is decided off, the proxy shall not apply it unless a user switches it on.
- **E03-REQ-43 — Next methods:** The decision shall name which of the methods 7, 8 and 9 to build, using the two biggest wastes from the report.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The methods themselves. This story only changes which ones are on by default.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-38 | A run with `paths` off | Every other method still works in that run | Automated test |
| E03-REQ-39 | Known saved runs | The difference worked out by hand | Automated test |
| E03-REQ-40 | Known saved runs | The right task names | Automated test |
| E03-REQ-41 | The finished table | One decision per method, agreed by both | By hand, result in the PR |
| E03-REQ-42 | A new proxy with no settings | The method is not applied | Automated test |
| E03-REQ-43 | The report of story 3.6 | A yes or no for each of the three | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Read one table: every method has its saving, its passes, and the word keep or off.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Method 7 keeps the important part of test output, 8 shortens error traces, 9 cuts the middle of long logs.
- Cheaper than the full run: only leanproxy runs again, once per task and method. Both developers agree the spending limit first.
- One run per task can fail by luck. Before a method is called harmful, run that task 3 times.
