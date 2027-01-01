---
id: 1
type: story
title: "Requests without a cache marker get one"
parent: epic-smart-cuts
covers: [E04-REQ-01, E04-REQ-02, E04-REQ-03, E04-REQ-04]
okrs: [OKR-1]
invariants: [INV-1, INV-3, INV-4]
context: []
after: ["2.1", "2.6"]
refined: true
hitl: true
risk: medium
---

# Requests without a cache marker get one

**Story 4.1 · Owner: Dev A (taneesha-516)** · Branch: `story/4.1-cache-marker` · Planned: Week 5 (Jan 11-17)

## Description

If an agent forgot to ask Claude for the cheap repeat price, the proxy asks for it.

## Requirements

- **E04-REQ-01 — Marker added:** WHEN a Claude request holds no cache marker anywhere, the proxy shall add one at the top level of the request.
- **E04-REQ-02 — Marker respected:** IF a request already holds a cache marker, THEN the proxy shall add none.
- **E04-REQ-03 (OKR-1) — More from cache:** WHEN a long request without a marker is sent twice, the provider shall report more cached tokens than without the proxy.
- **E04-REQ-04 — Marker switch:** WHILE `cache-marker` is listed in `LEAN_DISABLE_METHODS`, the proxy shall add no marker.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history); `INV-3` (No secrets in logs); `INV-4` (Fail safe)
- Must not change: Requests that already have a marker, and every OpenAI request.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-01 | A request with no marker | One marker at the top level, nothing else changed | Automated test |
| E04-REQ-02 | Markers in the system text, a tool, and a message | No added marker in all three | Negative test |
| E04-REQ-03 | Two real requests, with and without the proxy | Cached tokens rise and never fall | By hand, result in the PR |
| E04-REQ-04 | The switch set | No marker | Automated test |
| INV-1 | The same request sent again with new messages added | Every earlier message goes out exactly as before | Cache-safety test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |

Verify: Send the same long request twice without a marker; the second reply reports cached tokens.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-smart-cuts/epic-smart-cuts.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- This is method 6 of the guide. A cache marker tells Claude to remember the text so that sending it again costs less.
- Claude Code sets its own markers, so this helps mostly other tools.
- Assumption: the marker goes at the top level, as in Dev A's draft design (AD-10). Check the provider's documentation before building.
