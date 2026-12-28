---
type: epic
title: "Wrapper and savings view"
parent: initiative-leanproxy-v1
covers: [CAP-5, CAP-6]
okrs: []
invariants: [INV-3, INV-7]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure, epic-proof]
refined: true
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

## Requirements

- **E06-REQ-01 — Spent:** WHEN a reply carries token counts, `/stats` shall add its cost to the money spent.
- **E06-REQ-02 — Saved:** `/stats` shall show the money saved as an estimate, using the same price that the rest of that request paid.
- **E06-REQ-03 — Marked as estimate:** `/stats` shall mark the money saved as an estimate.
- **E06-REQ-04 — Unknown price:** IF a model has no known price, THEN `/stats` shall count that request as unknown, never as zero.
- **E06-REQ-05 — One command:** WHEN a user runs `leanproxy wrap claude`, the command shall start a proxy and then Claude Code connected to it.
- **E06-REQ-06 — Two at once:** WHEN two wrapped agents run together, each shall use its own proxy.
- **E06-REQ-07 — Clean end:** WHEN the agent ends or crashes, the command shall stop its proxy and return the agent's exit code.
- **E06-REQ-08 — Savings line:** WHILE a wrapped Claude Code runs, its status line shall show the money spent and saved.
- **E06-REQ-09 — Own status line kept:** IF the user already has a status line, THEN the command shall leave it as it is.
- **E06-REQ-10 — Unknown agent:** IF the agent is not supported or not installed, THEN the command shall exit with an error that says which agents work.
- **E06-REQ-11 — Two numbers:** WHEN a user opens the page, it shall show the money spent and the money saved, and nothing else.
- **E06-REQ-12 — Fresh:** WHILE the page is open, it shall show new numbers within 5 seconds.
- **E06-REQ-13 — Marked as estimate:** The page shall mark the money saved as an estimate.
- **E06-REQ-14 — Proxy stopped:** IF the proxy stops answering, THEN the page shall say so instead of showing old numbers as new.
- **E06-REQ-15 — Nothing from outside:** The page shall load nothing from the internet.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **6.1** | /stats shows money spent and saved | Dev A (taneesha-516) | E06-REQ-01 to E06-REQ-04 | INV-3 | None |
| **6.2** | One command starts the agent with savings on screen | Dev A (taneesha-516) | E06-REQ-05 to E06-REQ-10 | INV-3, INV-7 | None |
| **6.3** | A small local page shows spent and saved | Dev B (Lilakhiz) | E06-REQ-11 to E06-REQ-15 | INV-3, INV-7 | None |

## Done when

- `leanproxy wrap <agent>` starts the proxy and the agent.
- Savings show under the command line.
- A local dashboard shows spend and saved, and nothing else.

## Boundaries

- Non-goal: Claude Desktop unless the E01 test works; any hosted or team dashboard.

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, build order: 6.1 (Dev A), then 6.2 (Dev A) and 6.3 (Dev B) at the same time.
- The guide has no wrapper or dashboard, so they have no week there. Weeks 5 and 6 are our pick. The dashboard is second in the cut order.
- No separate screen design was made: the page shows two numbers. Ask for one before 6.3 if you want it.
