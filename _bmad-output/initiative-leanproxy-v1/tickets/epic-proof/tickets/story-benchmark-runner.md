---
id: 3
type: story
title: "One command runs a task and records the result"
parent: epic-proof
covers: [E03-REQ-11, E03-REQ-12, E03-REQ-13, E03-REQ-14, E03-REQ-15, E03-REQ-16, E03-REQ-17, E03-REQ-18, E03-REQ-19, E03-REQ-20, E03-REQ-21]
okrs: [OKR-2, OKR-3]
invariants: [INV-3]
context: []
after: [1, "2.1"]
refined: true
hitl: true
risk: high
---

# One command runs a task and records the result

**Story 3.3 · Owner: Dev B (Lilakhiz)** · Branch: `story/3.3-benchmark-runner`

## Description

One command runs an AI agent on a task through a chosen setup, then saves tokens, cost, pass or fail, and time. It refuses to run without a spending limit; a person supplies the API key and the limit.

## Requirements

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

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The savings floor check in the existing benchmark script. CI never calls a paid API.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-11 | The same task with each setup name, using a fake provider | The requests arrive through the chosen setup | Automated test, then 2 real runs by hand |
| E03-REQ-12 | Compare what each setup receives at the start | No difference except the address | Automated test |
| E03-REQ-13 | The same task run twice in a row | The first request of run 2 reads nothing that run 1 cached | Automated test, then 2 real runs by hand |
| E03-REQ-14 | A finished run | One saved result with all four | Automated test |
| E03-REQ-15 | Known counts with new, cache write, cache read and output tokens | Equals the cost worked out by hand | Automated test |
| E03-REQ-16 | One reply without counts | Cost is "unknown" | Negative test |
| E03-REQ-17 | An agent that crashes; an agent that never ends | Both saved as fail, with the cost so far | Negative test |
| E03-REQ-18 | No limit; a limit that is not a number | An error, and no request sent | Negative test |
| E03-REQ-19 | A limit that is reached in the middle of a run | No request after that point; the saved total covers all runs | Negative test |
| E03-REQ-20 | Three planned runs, the first with unknown cost | Runs 2 and 3 do not start | Negative test |
| E03-REQ-21 | Look through the agent's folder and prompt | No saved solution and no check's answer | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: With a small limit set, run one task with no proxy and once through leanproxy; both save a full result. Remove the limit and the command refuses to start.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan and Measuring success

## Notes

- Decision: 2026-12-26, owner is Dev B (Lilakhiz).
- High risk because a wrong cost makes every comparison wrong, and because it spends real money. Extra check: compare one real run's cost with the provider's own usage page.
- Needs story 2.1, because the guide says not to start Week 4 before the token counting is correct.
- Does not wait for story 3.2. A rival is added by its address, so both developers can work at the same time.
- The existing benchmark script keeps its name, so the runner needs another one. The guide calls it `bench/run.py`; this repository uses `benchmarks/`.
- Clean cache: the guide allows a 5-minute wait. That is up to 20 hours of waiting over 240 runs, and too short for 1-hour caches. A different first line in each run may do the same job.
- Assumption: this story also adds the price table, because no Week 3 story has it. Dev A's draft design gives that file to Dev A (AD-7, https://github.com/taneesha-516/leanproxy/pull/6, not approved yet), so Dev A reviews it.
- Token counts must be read the same way for all 4 setups, so not only from leanproxy's `/stats`.
- Open question: which AI agent and which cheaper model run the tasks? Both developers choose before the first real run.
