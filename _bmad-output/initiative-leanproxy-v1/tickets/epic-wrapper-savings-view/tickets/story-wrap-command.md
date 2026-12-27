---
id: 2
type: story
title: "One command starts the agent with savings on screen"
parent: epic-wrapper-savings-view
covers: [E06-REQ-05, E06-REQ-06, E06-REQ-07, E06-REQ-08, E06-REQ-09, E06-REQ-10]
okrs: []
invariants: [INV-3, INV-7]
context: []
after: [1, "2.5"]
refined: true
hitl: false
risk: medium
---

# One command starts the agent with savings on screen

**Story 6.2 · Owner: Dev A (taneesha-516)** · Branch: `story/6.2-wrap-command` · Planned: Week 6 (Jan 18-24)

## Description

`leanproxy wrap claude` starts the proxy and Claude Code together, shows the savings under the command line, and stops the proxy at the end.

## Requirements

- **E06-REQ-05 — One command:** WHEN a user runs `leanproxy wrap claude`, the command shall start a proxy and then Claude Code connected to it.
- **E06-REQ-06 — Two at once:** WHEN two wrapped agents run together, each shall use its own proxy.
- **E06-REQ-07 — Clean end:** WHEN the agent ends or crashes, the command shall stop its proxy and return the agent's exit code.
- **E06-REQ-08 — Savings line:** WHILE a wrapped Claude Code runs, its status line shall show the money spent and saved.
- **E06-REQ-09 — Own status line kept:** IF the user already has a status line, THEN the command shall leave it as it is.
- **E06-REQ-10 — Unknown agent:** IF the agent is not supported or not installed, THEN the command shall exit with an error that says which agents work.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs); `INV-7` (Local only)
- Must not change: The user's own Claude Code settings files.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E06-REQ-05 | `leanproxy wrap claude` | Claude Code answers and `/stats` counts the request | By hand, result in the PR |
| E06-REQ-06 | Two wraps at the same time | Two ports, totals not mixed | Automated test |
| E06-REQ-07 | A normal end, a crash, and Ctrl+C | No proxy left, same exit code | Automated test |
| E06-REQ-08 | One question asked | The same numbers as `/stats` | By hand, result in the PR |
| E06-REQ-09 | A settings file with a status line | File and line unchanged | Negative test |
| E06-REQ-10 | `leanproxy wrap nothing` | Clear error, exit code not 0 | Negative test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |
| INV-7 | Look at the address the proxy listens on | 127.0.0.1 only | Automated test |

Verify: Run `leanproxy wrap claude`, ask one question, see the savings line, then quit: no proxy is left running.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-wrapper-savings-view/epic-wrapper-savings-view.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- A wrapper is a command that starts another program for you with the right settings.
- Assumption: v1 supports Claude Code only. Others connect by address, as the README explains.
- Plain `claude` still runs without the proxy, unless the user makes a shortcut. The product plan accepts this.
