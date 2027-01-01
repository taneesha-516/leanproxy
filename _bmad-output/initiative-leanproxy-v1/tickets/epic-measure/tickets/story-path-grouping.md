---
id: 3
type: story
title: "Search results name each file once"
parent: epic-measure
covers: [E02-REQ-10, E02-REQ-11, E02-REQ-12, E02-REQ-13]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-2, INV-4]
context: []
after: [2]
refined: true
hitl: false
risk: medium
---

# Search results name each file once

**Story 2.3 · Owner: Dev B (Lilakhiz)** · Branch: `story/2.3-path-grouping`

## Description

Search results repeat the file path on every line. The proxy writes each path once and lists its lines underneath, with nothing lost.

## Requirements

- **E02-REQ-10 — Path grouping:** WHEN neighbouring search-result lines name the same file, the proxy shall write the path once above those lines.
- **E02-REQ-11 — Nothing lost:** The proxy shall keep every path, line number and matched text of a grouped result, in the original order.
- **E02-REQ-12 — Other lines:** IF a line does not start with a path and a line number, THEN the proxy shall keep that line as it is.
- **E02-REQ-13 — No gain:** IF grouping does not make a result shorter, THEN the proxy shall send that result ungrouped.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history), `INV-2` (Exact files), `INV-4` (Fail safe)
- Must not change: The output of the other methods on text without search results.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-10 | Three matches in one file, two in another | Two path lines, five match lines | Automated test |
| E02-REQ-11 | The grep sample, plus Windows paths with a drive letter | The original text can be rebuilt exactly | Round-trip test |
| E02-REQ-12 | Matches mixed with headings, blank lines and a clock time such as 10:42:07 | Those lines are unchanged | Automated test |
| E02-REQ-13 | One match in each of five files | Text is unchanged | Automated test |
| INV-1 | The same conversation sent again with one more turn | Every earlier message is byte-identical | Automated test in the cache-safety tests |
| INV-2 | A result from a tool in `LEAN_SKIP_TOOLS` | The result is sent unchanged | Automated test |
| INV-4 | A malformed or unexpected body | The request is forwarded unchanged, no error raised | Negative test |

Verify: Run the grep sample through the shrinker: it gets shorter, and rebuilding the original lines from it gives back the same text.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev B (Lilakhiz).
- This is method 5 in the guide. Waits for the duplicate pointer because both change the shrinker.
- Windows paths matter: `C:\x\a.py:3:text` has a colon in the path itself. Our grep sample uses backslash paths.
