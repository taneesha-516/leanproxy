---
id: 1
type: story
title: "Trial version 0.9.0 is safe and installs anywhere"
parent: epic-release
covers: [E07-REQ-01, E07-REQ-02, E07-REQ-03]
okrs: []
invariants: [INV-3]
context: []
after: ["2.4", "2.5", "3.8", "4.1"]
refined: true
hitl: true
risk: high
---

# Trial version 0.9.0 is safe and installs anywhere

**Story 7.1 · Owner: Dev A (taneesha-516)** · Branch: `story/7.1-trial-release` · Planned: end of Week 6 (Jan 18-24)

## Description

Version 0.9.0 is on PyPI after a check that no key or message text ever reaches a log. It installs on a computer that never had it.

## Requirements

- **E07-REQ-01 — Secrets check:** The proxy shall write no message text and no API key to any log, error message or saved file, except the saved copies.
- **E07-REQ-02 — Trial version out:** WHEN the tag `v0.9.0` is pushed and a person approves, GitHub shall publish version 0.9.0 to PyPI.
- **E07-REQ-03 — Fresh computer:** WHEN a user runs `uvx leanproxy@0.9.0` on a computer that never had leanproxy, the command shall start the proxy.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: The release steps in GitHub: a person still approves the upload.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-01 | Normal, failing and broken requests with a fake key and marker text | Neither is found anywhere | Automated test |
| E07-REQ-02 | The tag | 0.9.0 is on PyPI | By hand, result in the PR |
| E07-REQ-03 | Another computer | One real reply through the proxy | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: On another computer, run `uvx leanproxy@0.9.0` and get one real reply through it.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-release/epic-release.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- A version number on PyPI can never be used again, so check the files before approving.
- Goes out with whatever is merged by Jan 24. Unfinished smart cuts, routing or dashboard do not hold it back.
- Dev B's part: be the person with the other computer.
