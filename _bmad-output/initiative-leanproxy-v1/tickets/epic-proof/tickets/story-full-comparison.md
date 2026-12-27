---
id: 6
type: story
title: "The full comparison and its report"
parent: epic-proof
covers: [E03-REQ-31, E03-REQ-32, E03-REQ-33, E03-REQ-34, E03-REQ-35, E03-REQ-36, E03-REQ-37]
okrs: [OKR-2, OKR-3, OKR-4]
invariants: [INV-3]
context: []
after: [4, 5]
refined: true
hitl: true
risk: high
---

# The full comparison and its report

**Story 3.6 · Owner: Dev B (Lilakhiz)** · Branch: `story/3.6-full-comparison` · Planned: Week 5 (Jan 11-17), report by Jan 13

## Description

All 20 tasks run 3 times on every setup, and one report shows cost, passes and delay. It names the two biggest leftovers of wasted tokens.

## Requirements

- **E03-REQ-31 — Full run:** WHEN both developers have agreed to the price, the benchmark shall run 20 tasks 3 times on every compared setup.
- **E03-REQ-32 — Carry on:** WHEN a stopped full run is started again, the benchmark shall run only the runs that are not saved yet.
- **E03-REQ-33 (OKR-2) — Cost report:** WHEN the full run ends, the report shall show the cost of each setup next to the others.
- **E03-REQ-34 (OKR-3) — Pass report:** The report shall show the passing runs of each setup as a count out of its runs, for example 57 of 60.
- **E03-REQ-35 (OKR-4) — Delay report:** The report shall show the p95 of the delay that leanproxy added.
- **E03-REQ-36 — Unknown cost shown:** IF a run's cost is unknown, THEN the report shall list that run as unknown and leave it out of the cost totals.
- **E03-REQ-37 — Biggest waste:** The report shall name the two kinds of tool result that still use the most tokens.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The tasks, their checks, and any saved run. Bad runs are kept too.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-31 | Start the full run | 240 saved runs with 4 setups; 60 fewer for each rival not compared | By hand, result in the PR |
| E03-REQ-32 | Stop halfway, then start again | No run is saved twice and none is missing | Automated test |
| E03-REQ-33 | Known saved runs | Totals equal the ones worked out by hand | Automated test |
| E03-REQ-34 | Known saved runs | The raw counts, not only a percentage | Automated test |
| E03-REQ-35 | Known delays | The p95 worked out by hand | Automated test |
| E03-REQ-36 | One saved run with unknown cost | Listed as unknown, never counted as zero | Negative test |
| E03-REQ-37 | The saved runs | Two named kinds with their token counts | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Both developers read the report and find the same totals when they run the report command on the saved runs.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Needs the written yes from both developers (story 3.5).
- If 240 runs cost too much, the guide says to use a cheaper model or to run 2 times instead of 3. Then passes are out of 40, and the report says so.
- Open question: which model does the full run use? A free NVIDIA model is fine for practice, but it cannot prove what a Claude or OpenAI user saves. Both developers decide in story 3.5.
- The saved runs must hold no message text, only counts.
