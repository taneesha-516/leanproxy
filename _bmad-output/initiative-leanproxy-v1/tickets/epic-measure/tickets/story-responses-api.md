---
id: 4
type: story
title: "The Responses API is shrunk and counted"
parent: epic-measure
covers: [E02-REQ-14, E02-REQ-15, E02-REQ-16]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-2, INV-4]
context: []
after: [1, 2]
refined: true
hitl: false
risk: high
---

# The Responses API is shrunk and counted

**Story 2.4 · Owner: Dev A (taneesha-516)** · Branch: `story/2.4-responses-api`

## Description

Agents that use OpenAI's newer `/v1/responses` format get the same savings and the same token counts as the other two formats.

## Requirements

- **E02-REQ-14 — Responses API:** WHEN a `/v1/responses` request holds tool results, the proxy shall shrink them with the same methods as the other two formats.
- **E02-REQ-15 — Unnamed tool:** IF a `/v1/responses` request does not name the tool behind a result, THEN the proxy shall leave that result unchanged.
- **E02-REQ-16 (OKR-1) — Responses counts:** WHEN a `/v1/responses` reply carries token counts, `/stats` shall add them to the same totals.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history), `INV-2` (Exact files), `INV-4` (Fail safe)
- Must not change: The two existing adapters and the shared adapter call signature.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-14 | The same results in all three formats, as plain text and as a list of parts | The same shrunk text in each | Automated test |
| E02-REQ-15 | A result whose tool call is not in the request | That result is unchanged | Negative test |
| E02-REQ-16 | A normal and a streamed reply with known counts | Totals grow by exactly those counts | Automated test |
| INV-1 | The same conversation sent again with one more turn | Every earlier message is byte-identical | Automated test in the cache-safety tests |
| INV-2 | A result from a tool in `LEAN_SKIP_TOOLS` | The result is sent unchanged | Automated test |
| INV-4 | A malformed or unexpected body | The request is forwarded unchanged, no error raised | Negative test |

Verify: Send the same tool results in all three formats; each comes out equally short, and `/stats` counts all three.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev A (taneesha-516).
- High risk because a mistake here can change a file read. Extra check: run one real file-edit task through this format before merging.
- The unnamed-tool rule exists because this format can continue an earlier conversation by id. The tool call is then missing from the request, so the proxy cannot tell a file read from anything else.
- Text parts have a different type name here (`input_text`) than in the other formats (`text`).
- Waits for the duplicate pointer, which changes what adapters pass to the shrinker, and for the token counts.
