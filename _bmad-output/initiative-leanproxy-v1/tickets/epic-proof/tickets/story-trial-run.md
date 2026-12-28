---
id: 5
type: story
title: "Trial of 5 tasks and the price of the full run"
parent: epic-proof
covers: [E03-REQ-26, E03-REQ-27, E03-REQ-28, E03-REQ-29, E03-REQ-30]
okrs: [OKR-2, OKR-3]
invariants: [INV-3]
context: []
after: [2, 3]
refined: true
hitl: true
risk: high
---

# Trial of 5 tasks and the price of the full run

**Story 3.5 · Owner: Dev B (Lilakhiz)** · Branch: `story/3.5-trial-run`

## Description

A small trial runs 5 tasks on every setup and gives a price for the full run. Both people agree the trial's spending limit first, then say yes or no to the full price.

## Requirements

- **E03-REQ-26 — Trial:** WHEN a developer starts the trial, the benchmark shall run 5 tasks, at least one of each kind, on every compared setup.
- **E03-REQ-27 (OKR-2) — Trial table:** WHEN the trial ends, the benchmark shall show tokens, cost, passes and time for each setup.
- **E03-REQ-28 — Same again:** WHEN the same task runs twice on one setup, the benchmark shall show both results next to each other.
- **E03-REQ-29 — Full price:** WHEN the trial ends, the benchmark shall estimate the cost of 20 tasks, 3 times, on every compared setup.
- **E03-REQ-30 — Both say yes:** IF either developer has not agreed to the estimate in writing, THEN the full run shall not start.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The tasks and their checks. A check found to be wrong is fixed first, then the trial is run again.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-26 | Start the trial | 20 saved runs with 4 setups, 5 fewer for each rival not compared | By hand, results in the PR |
| E03-REQ-27 | The saved trial runs | One line per setup; its totals equal the saved runs | Automated test |
| E03-REQ-28 | One task, run twice on each setup | Both developers agree the two results make sense, or write down why not | By hand, results in the PR |
| E03-REQ-29 | Known trial costs | Equals the estimate worked out by hand | Automated test |
| E03-REQ-30 | The pull request | A written answer from both developers | By hand |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Both developers read the trial table and the full price, and write their yes or no in the pull request.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan and Measuring success

## Notes

- Decision: 2026-12-26, owner is Dev B (Lilakhiz).
- High risk because it spends real money and decides if we spend more. Extra check: compare the trial's total with the provider's own usage page.
- Dev A's part: agree the limit, check that the rivals run fairly, and answer the estimate.
- The full run has 240 runs: 20 tasks x 4 setups x 3 times. If it costs too much, the guide says to use a cheaper model or to run 2 times instead of 3.
- Every run is kept, also the bad ones. The trial is too small to claim that we beat a rival.
- The full run itself is Week 5.
- Open question: how much may the trial cost? Both developers agree the amount before the trial.
