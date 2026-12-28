---
id: 1
type: story
title: "The rule that picks the cheaper model"
parent: epic-routing
covers: [E05-REQ-01, E05-REQ-02, E05-REQ-03, E05-REQ-04, E05-REQ-05, E05-REQ-06]
okrs: [OKR-1]
invariants: [INV-4, INV-6]
context: []
after: ["3.6", "2.1"]
refined: true
hitl: true
risk: high
---

# The rule that picks the cheaper model

**Story 5.1 · Owner: Dev B (Lilakhiz)** · Branch: `story/5.1-route-decision` · Planned: Week 6 (Jan 18-24)

## Description

One rule decides if a step is simple enough for the user's cheaper model, and if switching really saves money. Story 5.2 connects it to the proxy.

## Requirements

- **E05-REQ-01 — Simple step written down:** The project shall hold a written rule for what counts as a simple step, with examples from the benchmark runs.
- **E05-REQ-02 (OKR-1) — Simple step:** WHEN a step is simple and the switch pays, the rule shall answer with the user's cheaper model.
- **E05-REQ-03 — Planning step:** WHEN a step is not simple, the rule shall answer with the model the agent chose.
- **E05-REQ-04 — Must pay:** IF the expected saving is not larger than the lost cache discount, THEN the rule shall answer with the model used last.
- **E05-REQ-05 — Not sure:** IF the request, its price or its size is unknown, THEN the rule shall answer with the model the agent chose.
- **E05-REQ-06 — Safe switch:** IF the provider could refuse the request on the other model, THEN the rule shall answer with the model the agent chose.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Fail safe); `INV-6` (Routing must pay)
- Must not change: The request: the rule only answers which model, and changes nothing.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-01 | At least 20 real steps from the saved runs | Both developers agree with each answer | By hand, result in the PR |
| E05-REQ-02 | Simple steps from the examples | The cheaper model and a reason | Automated test |
| E05-REQ-03 | Planning steps from the examples | The agent's model and a reason | Automated test |
| E05-REQ-04 | Costs just below and just above the limit | No switch below, a switch above | Negative test |
| E05-REQ-05 | A model with no known price, and a strange request | The agent's model, no error | Negative test |
| E05-REQ-06 | A request with content the other model does not accept | The agent's model | Negative test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |
| INV-6 | A switch that saves less than the lost cache discount | No switch | Negative test |

Verify: Both developers read the written rule and its table of example steps, and agree with every answer in it.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-routing/epic-routing.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Answers OQ-1. Routing means: sending easy steps to a cheaper model.
- Why switching can cost money: the cheap repeat price belongs to one model. After a switch, the whole history is paid at full price once.
- Open question: some Claude models refuse a history that another model wrote. List the allowed switches from the provider's documentation before building.
- The rule is plain code with no memory, clock or AI call.
