---
id: 2
type: story
title: "Repeated tool results become a pointer"
parent: epic-measure
covers: [E02-REQ-07, E02-REQ-08, E02-REQ-09]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-2, INV-4]
context: []
after: []
refined: true
hitl: false
risk: medium
---

# Repeated tool results become a pointer

**Story 2.2 · Owner: Dev B (Lilakhiz)** · Branch: `story/2.2-duplicate-pointer`

## Description

When the agent gets the same long tool result twice, the second copy is sent as one short line that points to the first.

## Requirements

- **E02-REQ-07 — Duplicate pointer:** WHEN a tool result of 500 or more characters repeats an earlier one in the request, the proxy shall send a one-line pointer.
- **E02-REQ-08 — Unclear pointer:** IF a pointer would also fit a different earlier result, THEN the proxy shall send the full text.
- **E02-REQ-09 — Deleted results:** IF the request lets the provider delete old tool results, THEN the proxy shall send the full text instead of a pointer.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history), `INV-2` (Exact files), `INV-4` (Fail safe)
- Must not change: The adapter call signature.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-07 | The same long result twice; a short one twice | Long: pointer. Short: full text | Automated test |
| E02-REQ-08 | Two different results with the same first and last line, then a repeat | Full text | Negative test |
| E02-REQ-09 | A repeat in a request that lets the provider clear tool results | Full text | Negative test |
| INV-1 | The same conversation sent again with one more turn | Every earlier message is byte-identical | Automated test in the cache-safety tests |
| INV-2 | A result from a tool in `LEAN_SKIP_TOOLS` | The result is sent unchanged | Automated test |
| INV-4 | A malformed or unexpected body | The request is forwarded unchanged, no error raised | Negative test |

Verify: Send a request with the same 1,000-character result twice; the second goes out as a one-line pointer and the first is unchanged.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev B (Lilakhiz).
- Already built, waiting for Dev A's review: https://github.com/taneesha-516/leanproxy/pull/7. Do not build it again.
- The rule in `AGENTS.md` that transforms hold no state needs new wording that both developers agree on.
