---
id: 5
type: story
title: "Version 1.0.0 is out"
parent: epic-release
covers: [E07-REQ-16, E07-REQ-17, E07-REQ-18, E07-REQ-19]
okrs: []
invariants: [INV-3]
context: []
after: [3, 4]
refined: true
hitl: true
risk: high
---

# Version 1.0.0 is out

**Story 7.5 · Owner: Dev A (taneesha-516)** · Branch: `story/7.5-version-one` · Planned: Week 7 (Jan 25-31), by Jan 31

## Description

Version 1.0.0 is on PyPI and as a Docker image, and one line installs it on any computer.

## Requirements

- **E07-REQ-16 — On PyPI:** WHEN the tag `v1.0.0` is pushed and a person approves, GitHub shall publish version 1.0.0 to PyPI.
- **E07-REQ-17 — Docker image:** WHEN the tag `v1.0.0` is pushed, GitHub shall publish a Docker image with the same version.
- **E07-REQ-18 — One line:** WHEN a user runs `uvx leanproxy` on another computer, the command shall start version 1.0.0.
- **E07-REQ-19 — No known damage:** IF a known bug damages a request or a file, THEN version 1.0.0 shall not be published.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: Any code after the final run of story 7.2.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-16 | The tag | 1.0.0 is on PyPI | By hand, result in the PR |
| E07-REQ-17 | The tag | The image starts and answers on 127.0.0.1 | By hand, result in the PR |
| E07-REQ-18 | Another computer | One real reply through it | By hand, result in the PR |
| E07-REQ-19 | The list of open bugs | None of that kind, agreed by both | By hand, result in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: On another computer run `uvx leanproxy`, then the Docker line from the README; each gives one real reply.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-release/epic-release.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Assumption: the Docker image goes to GitHub's own image store, so no new account is needed.
- The Docker line in the README opens the port on 127.0.0.1 only.
- If OQ-3 says private, this story does not wait for 7.3.
