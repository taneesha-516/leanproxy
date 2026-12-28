---
id: 2
type: story
title: "Headroom and TokenLean run on our machines"
parent: epic-proof
covers: [E03-REQ-07, E03-REQ-08, E03-REQ-09, E03-REQ-10]
okrs: [OKR-2]
invariants: [INV-3]
context: []
after: ["2.1"]
refined: true
hitl: true
risk: medium
---

# Headroom and TokenLean run on our machines

**Story 3.2 · Owner: Dev A (taneesha-516)** · Branch: `story/3.2-rival-setups`

## Description

Headroom and TokenLean both run locally, with their versions written down and model switching off. A person starts them with their own API key.

## Requirements

- **E03-REQ-07 — Rivals answer:** WHEN a developer follows a rival's written start steps, that rival shall return the provider's reply to a real request.
- **E03-REQ-08 — Versions written down:** The benchmark shall list each rival's exact version and every setting changed from its default.
- **E03-REQ-09 — Same model:** WHEN a request passes through any setup, the provider shall receive the same model name that the agent sent.
- **E03-REQ-10 — Not compared:** IF a rival cannot run under the same rules, THEN the benchmark shall list it as "not compared" with the reason.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: Our own proxy code. Rivals are started and set up, never edited. Each one listens on 127.0.0.1 only.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-07 | Follow the steps on a clean start | One real reply through each rival | By hand, results in the PR |
| E03-REQ-08 | Read the list | A fixed version for each rival; each change has a reason | By hand, by the other developer |
| E03-REQ-09 | One request through each of the 4 setups | The provider's own usage page shows the one agreed model | By hand, results in the PR |
| E03-REQ-10 | A rival that is marked as not runnable | "Not compared" and the reason, no cost number | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: The other developer follows the written steps and gets one real reply through each rival, or reads why it is not compared.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan and Measuring success

## Notes

- Decision: 2026-12-26, owner is Dev A (taneesha-516).
- Needs story 2.1, because the guide says not to start Week 4 before the token counting is correct. It does not wait for the runner (3.3).
- The guide says to keep default settings and write down any change. Turning model switching off is such a change.
- Assumption: Headroom's anonymous usage reporting is switched off, and that change is written down. The guide says it is on by default.
- Rivals are other people's programs: install them from their official pages, at the written version.
