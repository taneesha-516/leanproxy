---
id: 1
type: story
title: "/stats shows real token counts"
parent: epic-measure
covers: [E02-REQ-01, E02-REQ-02, E02-REQ-03, E02-REQ-04, E02-REQ-05, E02-REQ-06]
okrs: [OKR-1, OKR-2]
invariants: [INV-3, INV-4]
context: []
after: []
refined: true
hitl: true
risk: medium
---

# /stats shows real token counts

**Story 2.1 · Owner: Dev A (taneesha-516)** · Branch: `story/2.1-real-token-counts`

## Description

`/stats` shows the input, cached and output tokens the provider really charged for, instead of a guess. A person with their own API key sends the 5 real requests.

## Requirements

- **E02-REQ-01 — Count tokens:** WHEN a reply carries token counts, `/stats` shall add them to separate input, cached and output totals.
- **E02-REQ-02 — Streamed replies:** WHEN a streamed reply ends, `/stats` shall include the token counts from that stream.
- **E02-REQ-03 — Unknown counts:** IF a reply carries no readable token counts, THEN `/stats` shall count that request as unknown, never as zero.
- **E02-REQ-04 — Reply untouched:** The proxy shall relay each reply chunk unchanged, before counting its tokens.
- **E02-REQ-05 — No added option:** The proxy shall forward streamed OpenAI requests without adding an option that asks for token counts.
- **E02-REQ-06 (OKR-1) — Real numbers:** WHEN 5 real requests finish, `/stats` shall show the same token totals as the provider reports for them.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs), `INV-4` (Fail safe)
- Must not change: The existing estimated saving on `/stats` stays, still labelled an estimate.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-01 | A normal reply with known counts, in each format | The three totals grow by exactly those counts | Automated test |
| E02-REQ-02 | A streamed reply split at awkward points | Same totals as the unsplit reply | Automated test |
| E02-REQ-03 | A reply with no counts, and one with broken counts | Unknown goes up by 1, totals do not change | Negative test |
| E02-REQ-04 | A slow streamed reply | Each chunk arrives before the next is produced, bytes equal | Automated test |
| E02-REQ-05 | A streamed OpenAI request without the usage option | The upstream receives no such option | Automated test |
| E02-REQ-06 | 5 real requests, at least 1 streamed and 1 cached | `/stats` equals the provider's numbers | By hand, results in the PR |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs or output | Automated test |
| INV-4 | A malformed or unexpected body | The request is forwarded unchanged, no error raised | Negative test |

Verify: After 5 real requests, the totals on `/stats` equal the provider's own numbers for those requests.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev A (taneesha-516).
- Left over from Week 2. The guide says not to start Week 4 before this counting is correct.
- Assumption: cache reads and cache writes are kept as separate numbers, because they have different prices. Dev A's draft design says the same (AD-6, https://github.com/taneesha-516/leanproxy/pull/6, not approved yet).
