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
refined: false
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
