---
type: epic
title: "Foundation"
parent: initiative-leanproxy-v1
covers: [CAP-5]
okrs: []
invariants: [INV-3, INV-4, INV-7]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: []
refined: true
risk: low
---

# Foundation

## Description

CI is green, a real request passes through the proxy, uvx leanproxy starts, and the Claude Desktop test has an answer.

## Outcome

The two developers can rely on this: CI is green, a real request passes through the proxy, uvx leanproxy starts, and the Claude Desktop test has an answer.

## OKRs

None owned.

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.
- **INV-7 — Local only:** The proxy shall listen on 127.0.0.1 only.

## Requirements

- **E01-REQ-01 — Broken test blocks:** IF a test fails, THEN GitHub shall block the pull request from merging.
- **E01-REQ-02 — Real request:** WHEN an agent sends a real request through the proxy, the agent shall receive the provider's reply.
- **E01-REQ-03 — Starts from PyPI:** WHEN a user runs `uvx leanproxy`, the command shall start the proxy.
- **E01-REQ-04 — Desktop answer:** The project shall hold a written yes or no on whether Claude Desktop can use the proxy, with the steps tried.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **1.7** | Claude Desktop has an answer and the base is confirmed | Dev A (taneesha-516) | E01-REQ-01 to E01-REQ-04 | INV-3, INV-4, INV-7 | None |

## Done when

- CI is green on main and a broken test blocks a pull request.
- A real Claude request passes through the proxy.
- `uvx leanproxy` starts from PyPI.
- The Claude Desktop test (OQ-4) has a written yes or no.

## Boundaries

- Non-goal: new shrinking methods (E02).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, one closing story covers what is left. The proxy, CI and the first PyPI version were built before stories were used.
