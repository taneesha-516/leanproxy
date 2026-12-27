---
id: 7
type: story
title: "Claude Desktop has an answer and the base is confirmed"
parent: epic-foundation
covers: [E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04]
okrs: []
invariants: [INV-3, INV-4, INV-7]
context: []
after: []
refined: true
hitl: true
risk: low
---

# Claude Desktop has an answer and the base is confirmed

**Story 1.7 · Owner: Dev A (taneesha-516)** · Branch: `story/1.7-foundation-checks` · Planned: Week 5 (Jan 11-17), or any free hour before

## Description

We know if Claude Desktop can use the proxy, and that the published package starts and passes on a real request.

## Requirements

- **E01-REQ-01 — Broken test blocks:** IF a test fails, THEN GitHub shall block the pull request from merging.
- **E01-REQ-02 — Real request:** WHEN an agent sends a real request through the proxy, the agent shall receive the provider's reply.
- **E01-REQ-03 — Starts from PyPI:** WHEN a user runs `uvx leanproxy`, the command shall start the proxy.
- **E01-REQ-04 — Desktop answer:** The project shall hold a written yes or no on whether Claude Desktop can use the proxy, with the steps tried.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs); `INV-4` (Fail safe); `INV-7` (Local only)
- Must not change: The proxy's code. This story only checks and writes down.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E01-REQ-01 | The closed test pull request 1, and the settings of `main` | `check` and `docker` are required and a red one blocks the merge | By hand, result in the PR |
| E01-REQ-02 | One question asked in Claude Code | A normal answer, and `/stats` counts the request | By hand, result in the PR |
| E01-REQ-03 | `uvx leanproxy` outside the project folder | It answers on 127.0.0.1:8787 | By hand, result in the PR |
| E01-REQ-04 | At most half a day of trying | Yes or no, with the steps, in this epic's Notes | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |
| INV-7 | Look at the address the proxy listens on | 127.0.0.1 only | Automated test |

Verify: Read the written yes or no for Claude Desktop, then run `uvx leanproxy` and get one real reply through it.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-foundation/epic-foundation.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Version 0.1.0 of leanproxy has been on PyPI since 2026-12-16 (checked 2026-12-27), so no story is needed for a first release.
- Answers OQ-4. If the answer is no, Claude Desktop is out of v1; it is first in the cut order anyway.
- Numbers 1.1 to 1.6 are skipped because planning branches already use them.
