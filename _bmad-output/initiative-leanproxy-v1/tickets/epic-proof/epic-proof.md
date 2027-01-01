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
refined: true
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
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | 3.2, 3.3, 3.5, 3.6, 3.7 |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | 3.1, 3.3, 3.5, 3.6, 3.7 |
| OKR-4 | Added delay, p95 | No proxy | Under 100 ms | Under 50 ms | Under 20 ms | Delay measurement | 3.4, 3.6, 3.8 |

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.

## Requirements

Weeks 3, 4 and 5.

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
- **E03-REQ-31 — Full run:** WHEN both developers have agreed to the price, the benchmark shall run 20 tasks 3 times on every compared setup.
- **E03-REQ-32 — Carry on:** WHEN a stopped full run is started again, the benchmark shall run only the runs that are not saved yet.
- **E03-REQ-33 (OKR-2) — Cost report:** WHEN the full run ends, the report shall show the cost of each setup next to the others.
- **E03-REQ-34 (OKR-3) — Pass report:** The report shall show the passing runs of each setup as a count out of its runs, for example 57 of 60.
- **E03-REQ-35 (OKR-4) — Delay report:** The report shall show the p95 of the delay that leanproxy added.
- **E03-REQ-36 — Unknown cost shown:** IF a run's cost is unknown, THEN the report shall list that run as unknown and leave it out of the cost totals.
- **E03-REQ-37 — Biggest waste:** The report shall name the two kinds of tool result that still use the most tokens.
- **E03-REQ-38 — One off at a time:** WHEN a developer names a method, the benchmark shall run the tasks with only that method switched off.
- **E03-REQ-39 (OKR-2) — Worth of a method:** The table shall show, for each method, how much more the tasks cost without it.
- **E03-REQ-40 (OKR-3) — Tasks broken by a method:** The table shall show, for each method, the tasks that pass only while that method is off.
- **E03-REQ-41 — Decision:** The project shall hold a written keep or off for every method: keep if it saves at least 2% and breaks no task.
- **E03-REQ-42 — Off means off:** WHILE a method is decided off, the proxy shall not apply it unless a user switches it on.
- **E03-REQ-43 — Next methods:** The decision shall name which of the methods 7, 8 and 9 to build, using the two biggest wastes from the report.
- **E03-REQ-44 — Problem gone:** WHEN the tasks that showed the problem run again, the problem shall not appear.
- **E03-REQ-45 (OKR-4) — Delay on real work:** WHILE real benchmark tasks run, the p95 of the added delay shall stay under 100 ms.
- **E03-REQ-46 — Stays fixed:** The project shall hold an automated test that fails if the problem comes back.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **3.1** | 20 benchmark tasks with automatic checks | Dev B (Lilakhiz) | E03-REQ-01 to E03-REQ-06 | INV-3 | OKR-3 |
| **3.2** | Headroom and TokenLean run on our machines | Dev A (taneesha-516) | E03-REQ-07 to E03-REQ-10 | INV-3 | OKR-2 |
| **3.3** | One command runs a task and records the result | Dev B (Lilakhiz) | E03-REQ-11 to E03-REQ-21 | INV-3 | OKR-2, OKR-3 |
| **3.4** | /stats shows the delay the proxy adds | Dev A (taneesha-516) | E03-REQ-22 to E03-REQ-25 | INV-3 | OKR-4 |
| **3.5** | Trial of 5 tasks and the price of the full run | Dev B (Lilakhiz) | E03-REQ-26 to E03-REQ-30 | INV-3 | OKR-2, OKR-3 |
| **3.6** | The full comparison and its report | Dev B (Lilakhiz) | E03-REQ-31 to E03-REQ-37 | INV-3 | OKR-2, OKR-3, OKR-4 |
| **3.7** | Every shrinking method gets a keep or off decision | Dev B (Lilakhiz) | E03-REQ-38 to E03-REQ-43 | INV-3 | OKR-2, OKR-3 |
| **3.8** | The biggest problem the benchmark found is fixed | Dev A (taneesha-516) | E03-REQ-44 to E03-REQ-46 | INV-3 | OKR-4 |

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
- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, the parked Week 5 work is now stories 3.6 (full comparison), 3.7 (keep or off) and 3.8 (fix the biggest problem). This replaces the Parked line above.
- Decision: 2026-12-27, build order in Week 5: 3.6 first, then 3.7 (Dev B) and 3.8 (Dev A) at the same time.
