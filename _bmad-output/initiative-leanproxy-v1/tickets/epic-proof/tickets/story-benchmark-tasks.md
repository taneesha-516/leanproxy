---
id: 1
type: story
title: "20 benchmark tasks with automatic checks"
parent: epic-proof
covers: [E03-REQ-01, E03-REQ-02, E03-REQ-03, E03-REQ-04, E03-REQ-05, E03-REQ-06]
okrs: [OKR-3]
invariants: [INV-3]
context: []
after: []
refined: true
hitl: true
risk: high
---

# 20 benchmark tasks with automatic checks

**Story 3.1 · Owner: Dev B (Lilakhiz)** · Branch: `story/3.1-benchmark-tasks`

## Description

There are 20 small coding tasks, each with a check that decides pass or fail by itself. A person tries 5 of them by hand and confirms the check judged correctly.

## Requirements

- **E03-REQ-01 — Twenty tasks:** The benchmark shall hold 20 tasks: 8 bug fixes, 6 file edits and 6 log or test hunts.
- **E03-REQ-02 — Same start:** WHEN a task starts, the benchmark shall give the agent the same repository at the same commit.
- **E03-REQ-03 (OKR-3) — Automatic check:** WHEN an agent finishes a task, the task's check shall report pass or fail without a person.
- **E03-REQ-04 — Check can fail:** IF the task has not been solved, THEN its check shall report fail.
- **E03-REQ-05 — Check can pass:** WHEN a known correct solution is applied, the task's check shall report pass.
- **E03-REQ-06 — Safe check:** IF the agent edits or deletes the check's files, THEN the benchmark shall judge with the original files.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The savings floor check in the existing benchmark script.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-01 | List the tasks by kind | 8, 6 and 6 | Automated test |
| E03-REQ-02 | Prepare the same task twice | The two folders are identical | Automated test |
| E03-REQ-03 | Run each check | Exit code 0 for pass, anything else for fail, no questions asked | Automated test |
| E03-REQ-04 | Every task, untouched | All 20 report fail | Automated test |
| E03-REQ-05 | Every task with its saved solution | All 20 report pass | Automated test |
| E03-REQ-06 | The check's file is emptied, task unsolved | Still reports fail | Negative test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs or output | Automated test |

Verify: A person does 5 tasks by hand, at least one of each kind, and agrees with the check's answer every time.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev B (Lilakhiz).
- High risk because a wrong check makes every later result wrong.
- Decision: 2026-12-26, Dev B asked Claude to do the 5 hand tests, and Dev A can skip their 2. Claude also tried 6 wrong answers. One wrong fix passed `bug-lost-document`, so that check was made stricter.
- Decision: 2026-12-26, Dev B picked TinyDB (https://github.com/msiemens/tinydb, MIT licence), at commit 378f4af. It is public, small and fast to test.
- The agent must never see the saved solutions.
- The script that runs an agent on these tasks, and the cost and time numbers, come in Week 4.
