---
id: 4
type: story
title: "A stranger can install, connect and undo with the README"
parent: epic-release
covers: [E07-REQ-11, E07-REQ-12, E07-REQ-13, E07-REQ-14, E07-REQ-15]
okrs: [OKR-2]
invariants: [INV-3]
context: []
after: [2]
refined: true
hitl: true
risk: low
---

# A stranger can install, connect and undo with the README

**Story 7.4 · Owner: Dev A (taneesha-516)** · Branch: `story/7.4-readme` · Planned: Week 7 (Jan 25-31)

## Description

The README explains in a few steps how to install leanproxy, connect an agent and undo it. It shows the final numbers and where we lose.

## Requirements

- **E07-REQ-11 — Install and connect:** WHEN a friend follows only the README, they shall get a reply through leanproxy.
- **E07-REQ-12 — Undo:** WHEN a friend follows the undo steps, their agent shall work without leanproxy again.
- **E07-REQ-13 (OKR-2) — Same numbers:** The README shall show the same cost and pass numbers as the final report.
- **E07-REQ-14 — Honest part:** The README shall have a section that says where leanproxy loses.
- **E07-REQ-15 — Start a new chat:** The README shall tell users to start a new conversation after they change a setting or the version.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The numbers: they are copied from the final report, never rounded up.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-11 | A friend with no help | One real reply, and any unclear step noted | By hand, result in the PR |
| E07-REQ-12 | The undo steps | The agent answers with the proxy stopped | By hand, result in the PR |
| E07-REQ-13 | README and final report | Equal, number by number | By hand, result in the PR |
| E07-REQ-14 | Read the README | Every loss of the final report is covered | By hand, result in the PR |
| E07-REQ-15 | Read the README | The sentence is there | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: A friend uses only the README to install, connect, see savings and remove leanproxy again.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-release/epic-release.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Changing a setting in the middle of a conversation changes old messages. That costs more, and newer Claude models may refuse the request.
- Goes before 7.5, because PyPI shows the README of the version that is uploaded.
