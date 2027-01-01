---
id: 3
type: story
title: "A small local page shows spent and saved"
parent: epic-wrapper-savings-view
covers: [E06-REQ-11, E06-REQ-12, E06-REQ-13, E06-REQ-14, E06-REQ-15]
okrs: []
invariants: [INV-3, INV-7]
context: []
after: [1]
refined: true
hitl: false
risk: low
---

# A small local page shows spent and saved

**Story 6.3 · Owner: Dev B (Lilakhiz)** · Branch: `story/6.3-dashboard` · Planned: Week 6 (Jan 18-24)

## Description

A user opens a page on their own computer and sees two numbers: money spent and money saved.

## Requirements

- **E06-REQ-11 — Two numbers:** WHEN a user opens the page, it shall show the money spent and the money saved, and nothing else.
- **E06-REQ-12 — Fresh:** WHILE the page is open, it shall show new numbers within 5 seconds.
- **E06-REQ-13 — Marked as estimate:** The page shall mark the money saved as an estimate.
- **E06-REQ-14 — Proxy stopped:** IF the proxy stops answering, THEN the page shall say so instead of showing old numbers as new.
- **E06-REQ-15 — Nothing from outside:** The page shall load nothing from the internet.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs); `INV-7` (Local only)
- Must not change: `/stats`. The page only reads it and works out nothing itself.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E06-REQ-11 | Open the page after known requests | The same two numbers as `/stats` | Automated test |
| E06-REQ-12 | Send one more request | The numbers change without a reload | By hand, result in the PR |
| E06-REQ-13 | Look at the page | The word estimate is there | Automated test |
| E06-REQ-14 | Stop the proxy with the page open | A clear message | By hand, result in the PR |
| E06-REQ-15 | Open the page without internet | It looks the same | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |
| INV-7 | Look at the address the proxy listens on | 127.0.0.1 only | Automated test |

Verify: Open the page while an agent works: both numbers match `/stats` and change by themselves.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-wrapper-savings-view/epic-wrapper-savings-view.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- One HTML file with no extra tools. Good on a phone-size and a wide window, light and dark.
- The address of the page is one small change in `app.py`, Dev A's file: Dev A reviews it.
- Second in the cut order: drop this story if we are behind.
- Can start early with made-up numbers once the field names of 6.1 are agreed.
