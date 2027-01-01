---
id: 4
type: story
title: "/stats shows the delay the proxy adds"
parent: epic-proof
covers: [E03-REQ-22, E03-REQ-23, E03-REQ-24, E03-REQ-25]
okrs: [OKR-4]
invariants: [INV-3]
context: []
after: ["2.1"]
refined: true
hitl: false
risk: low
---

# /stats shows the delay the proxy adds

**Story 3.4 · Owner: Dev A (taneesha-516)** · Branch: `story/3.4-added-delay`

## Description

`/stats` shows how much time the proxy adds to a request, so we know that it does not slow the agent down.

## Requirements

- **E03-REQ-22 — Delay recorded:** WHEN the proxy forwards a request, it shall record the time between receiving and forwarding it.
- **E03-REQ-23 — Delay shown:** `/stats` shall show the p95 of the recorded delays.
- **E03-REQ-24 — No delays yet:** IF no request has been forwarded, THEN `/stats` shall show the delay as unknown, never as zero.
- **E03-REQ-25 (OKR-4) — Under 100 ms:** WHEN 100 large agent requests pass through, the p95 of the added delay shall be under 100 ms.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: What the proxy sends, and the token totals on `/stats`.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-22 | A shrinking step slowed by a known time | The recorded delay includes that time, not the provider's | Automated test |
| E03-REQ-23 | A known list of delays | The p95 worked out by hand | Automated test |
| E03-REQ-24 | A new proxy | "unknown" | Negative test |
| E03-REQ-25 | 100 requests built from the saved samples, with a fake provider | Under 100 ms; under 50 ms is good | By hand, number and machine in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Send 100 large saved requests through the proxy; `/stats` shows a delay under 100 ms for 95 of them.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-proof/epic-proof.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan and Measuring success

## Notes

- Decision: 2026-12-26, owner is Dev A (taneesha-516).
- p95 means: 95 of 100 requests were at or below this time.
- Needs story 2.1, because both change the same `/stats` code.
- The speed target is not checked in CI, because CI machines differ in speed.
- Costs nothing: it uses a fake provider.
