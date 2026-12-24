---
type: epic
title: "Wrapper and savings view"
parent: initiative-leanproxy-v1
covers: [CAP-5, CAP-6]
okrs: []
invariants: [INV-3, INV-7]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure]
refined: false
risk: medium
---

# Wrapper and savings view

## Description

leanproxy wrap starts an agent with the proxy, and savings show under the command line and on a local dashboard.

## Outcome

The two developers can rely on this: leanproxy wrap starts an agent with the proxy, and savings show under the command line and on a local dashboard.

## OKRs

None owned.

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-7 — Local only:** The proxy shall listen on 127.0.0.1 only.

## Done when

- `leanproxy wrap <agent>` starts the proxy and the agent.
- Savings show under the command line.
- A local dashboard shows spend and saved, and nothing else.

## Boundaries

- Non-goal: Claude Desktop unless the E01 test works; any hosted or team dashboard.

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
