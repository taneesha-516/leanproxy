---
id: 2
type: story
title: "Routing can be switched on in the proxy"
parent: epic-routing
covers: [E05-REQ-07, E05-REQ-08, E05-REQ-09, E05-REQ-10, E05-REQ-11]
okrs: [OKR-1]
invariants: [INV-1, INV-4, INV-5]
context: []
after: [1, "3.3"]
refined: true
hitl: false
risk: high
---

# Routing can be switched on in the proxy

**Story 5.2 · Owner: Dev A (taneesha-516)** · Branch: `story/5.2-route-in-gateway` · Planned: Week 6 (Jan 18-24)

## Description

A user names a strong and a cheap model, and the proxy sends simple steps to the cheap one. With no setting, nothing changes.

## Requirements

- **E05-REQ-07 — Off by default:** WHILE no model pair is set, the proxy shall forward the model the agent chose.
- **E05-REQ-08 — Only the name changes:** WHEN the rule picks another model, the proxy shall change only the model name in the request.
- **E05-REQ-09 — Half a pair:** IF only one of the two models is set, THEN the proxy shall refuse to start and name the missing setting.
- **E05-REQ-10 — Rule fails:** IF the rule fails, THEN the proxy shall forward the model the agent chose.
- **E05-REQ-11 (OKR-1) — Right price:** `/stats` shall count tokens and cost under the model that was really sent.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history); `INV-4` (Fail safe); `INV-5` (Respect the user's model)
- Must not change: Everything in the request except the model name.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-07 | A new proxy with no settings | The agent's model | Automated test |
| E05-REQ-08 | A request that gets switched | All else is the same | Automated test |
| E05-REQ-09 | One model set | Clear error, exit code not 0 | Negative test |
| E05-REQ-10 | A rule that raises an error | The agent's model, no error for the agent | Negative test |
| E05-REQ-11 | A switched request | Counted under the cheaper model | Automated test |
| INV-1 | The same request sent again with new messages added | Every earlier message goes out exactly as before | Cache-safety test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |
| INV-5 | Routing off | The provider gets the model the agent chose | Automated test |

Verify: Start with no setting: the agent's model is used. Name two models: `/stats` shows requests on both.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-routing/epic-routing.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Dev B writes the rule (5.1); Dev A adds the one call to it. This was agreed when the epics were split.
- To know the last model, the proxy keeps a short code for each conversation, never its text.
- The proxy holds no model pair of its own: the user must name both.
