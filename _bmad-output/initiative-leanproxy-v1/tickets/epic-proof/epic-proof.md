---
type: epic
title: "Proof"
parent: initiative-leanproxy-v1
covers: [CAP-4]
okrs: [OKR-2, OKR-3, OKR-4]
invariants: [INV-3]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure]
refined: false
risk: high
---

# Proof

## Description

One command runs a benchmark task on every setup, including Headroom and TokenLean, and reports cost, passes and delay.

## Outcome

The two developers can rely on this: One command runs a benchmark task on every setup, including Headroom and TokenLean, and reports cost, passes and delay.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | Week 4 stories |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | 3.1 |
| OKR-4 | Added delay, p95 | No proxy | Under 100 ms | Under 50 ms | Under 20 ms | Delay measurement | Week 4 stories |

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.

## Requirements

Only the Week 3 part. The runner, rival setups and report get their requirements in Week 4.

- **E03-REQ-01 — Twenty tasks:** The benchmark shall hold 20 tasks: 8 bug fixes, 6 file edits and 6 log or test hunts.
- **E03-REQ-02 — Same start:** WHEN a task starts, the benchmark shall give the agent the same repository at the same commit.
- **E03-REQ-03 (OKR-3) — Automatic check:** WHEN an agent finishes a task, the task's check shall report pass or fail without a person.
- **E03-REQ-04 — Check can fail:** IF the task has not been solved, THEN its check shall report fail.
- **E03-REQ-05 — Check can pass:** WHEN a known correct solution is applied, the task's check shall report pass.
- **E03-REQ-06 — Safe check:** IF the agent edits or deletes the check's files, THEN the benchmark shall judge with the original files.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **3.1** | 20 benchmark tasks with automatic checks | Dev B (Lilakhiz) | E03-REQ-01 to E03-REQ-06 | INV-3 | OKR-3 |

## Done when

- One command runs a benchmark task on every setup.
- A report shows cost, passing runs out of 60 and p95 delay (OKR-3, OKR-4).
- Headroom and TokenLean results are shown, or marked not compared with the reason.

## Boundaries

- Non-goal: publishing the results (E07).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-26, story 3.1 is planned in Week 3, as the guide says, although this epic comes after E02. Writing the tasks does not need the token counts; running them for cost does.
- Parked: the benchmark runner, Headroom and TokenLean setups, cost, delay (OKR-4) and the on/off report. Written as stories in Week 4, before that work starts.
