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
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | 3.2, 3.3, 3.5 |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | 3.1, 3.3, 3.5 |
| OKR-4 | Added delay, p95 | No proxy | Under 100 ms | Under 50 ms | Under 20 ms | Delay measurement | 3.4 |

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.

## Requirements

Weeks 3 and 4. The full run and its report get their requirements in Week 5.

- **E03-REQ-01 — Twenty tasks:** The benchmark shall hold 20 tasks: 8 bug fixes, 6 file edits and 6 log or test hunts.
- **E03-REQ-02 — Same start:** WHEN a task starts, the benchmark shall give the agent the same repository at the same commit.
- **E03-REQ-03 (OKR-3) — Automatic check:** WHEN an agent finishes a task, the task's check shall report pass or fail without a person.
- **E03-REQ-04 — Check can fail:** IF the task has not been solved, THEN its check shall report fail.
- **E03-REQ-05 — Check can pass:** WHEN a known correct solution is applied, the task's check shall report pass.
- **E03-REQ-06 — Safe check:** IF the agent edits or deletes the check's files, THEN the benchmark shall judge with the original files.
- **E03-REQ-07 — Rivals answer:** WHEN a developer follows a rival's written start steps, that rival shall return the provider's reply to a real request.
- **E03-REQ-08 — Versions written down:** The benchmark shall list each rival's exact version and every setting changed from its default.
- **E03-REQ-09 — Same model:** WHEN a request passes through any setup, the provider shall receive the same model name that the agent sent.
- **E03-REQ-10 — Not compared:** IF a rival cannot run under the same rules, THEN the benchmark shall list it as "not compared" with the reason.
- **E03-REQ-11 — One command:** WHEN a developer names a task and a setup, one command shall run the agent on that task through that setup.
- **E03-REQ-12 — Fair race:** The runner shall use the same model, prompt and starting files for every setup.
- **E03-REQ-13 — Clean cache:** The runner shall start each run without cached text from an earlier run.
- **E03-REQ-14 — Result saved:** WHEN a run ends, the runner shall save its tokens, cost, pass or fail, and time.
- **E03-REQ-15 (OKR-2) — Real cost:** The runner shall calculate cost from the provider's token counts for every request of the task, using the guide's formula.
- **E03-REQ-16 — Unknown cost:** IF any request has no readable token counts, THEN the runner shall save the cost as unknown, never as zero.
- **E03-REQ-17 — Failed run:** IF the agent crashes or runs out of time, THEN the runner shall save the run as a fail.
- **E03-REQ-18 — Limit needed:** IF no spending limit is set, THEN the runner shall refuse to start.
- **E03-REQ-19 — Limit reached:** WHEN total spending reaches the limit, the runner shall send no more requests.
- **E03-REQ-20 — Stop on unknown cost:** IF a run's cost is unknown, THEN the runner shall start no further run.
- **E03-REQ-21 — Hidden answers:** The runner shall give the agent only the task's folder and prompt.
- **E03-REQ-22 — Delay recorded:** WHEN the proxy forwards a request, it shall record the time between receiving and forwarding it.
- **E03-REQ-23 — Delay shown:** `/stats` shall show the p95 of the recorded delays.
- **E03-REQ-24 — No delays yet:** IF no request has been forwarded, THEN `/stats` shall show the delay as unknown, never as zero.
- **E03-REQ-25 (OKR-4) — Under 100 ms:** WHEN 100 large agent requests pass through, the p95 of the added delay shall be under 100 ms.
- **E03-REQ-26 — Trial:** WHEN a developer starts the trial, the benchmark shall run 5 tasks, at least one of each kind, on every compared setup.
- **E03-REQ-27 (OKR-2) — Trial table:** WHEN the trial ends, the benchmark shall show tokens, cost, passes and time for each setup.
- **E03-REQ-28 — Same again:** WHEN the same task runs twice on one setup, the benchmark shall show both results next to each other.
- **E03-REQ-29 — Full price:** WHEN the trial ends, the benchmark shall estimate the cost of 20 tasks, 3 times, on every compared setup.
- **E03-REQ-30 — Both say yes:** IF either developer has not agreed to the estimate in writing, THEN the full run shall not start.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **3.1** | 20 benchmark tasks with automatic checks | Dev B (Lilakhiz) | E03-REQ-01 to E03-REQ-06 | INV-3 | OKR-3 |
| **3.2** | Headroom and TokenLean run on our machines | Dev A (taneesha-516) | E03-REQ-07 to E03-REQ-10 | INV-3 | OKR-2 |
| **3.3** | One command runs a task and records the result | Dev B (Lilakhiz) | E03-REQ-11 to E03-REQ-21 | INV-3 | OKR-2, OKR-3 |
| **3.4** | /stats shows the delay the proxy adds | Dev A (taneesha-516) | E03-REQ-22 to E03-REQ-25 | INV-3 | OKR-4 |
| **3.5** | Trial of 5 tasks and the price of the full run | Dev B (Lilakhiz) | E03-REQ-26 to E03-REQ-30 | INV-3 | OKR-2, OKR-3 |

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
- Decision: 2026-12-26, Dev B asked for the Week 4 stories of both developers to be written together, split by owner as the guide does: two each. Small stories, so each has one owner and one branch.
- Decision: 2026-12-26, build order. Dev A: 3.2, then 3.4. Dev B: 3.3, then 3.5. The two lanes can run at the same time; 3.5 needs both 3.2 and 3.3.
- Decision: 2026-12-26, stories 3.2, 3.3 and 3.4 wait for story 2.1, because the guide says not to start Week 4 before the token counting is correct.
- Parked: the full run of 240, its report (OKR-2, OKR-3 out of 60) and the on/off report. Written as stories in Week 5, before that work starts.
