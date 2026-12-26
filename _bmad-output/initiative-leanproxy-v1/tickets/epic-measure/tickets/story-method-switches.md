---
id: 6
type: story
title: "Each shrinking method can be switched off"
parent: epic-measure
covers: [E02-REQ-22, E02-REQ-23, E02-REQ-24, E02-REQ-25]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-4]
context: []
after: [3]
refined: true
hitl: false
risk: low
---

# Each shrinking method can be switched off

**Story 2.6 · Owner: Dev B (Lilakhiz)** · Branch: `story/2.6-method-switches`

## Description

A user can switch off any one shrinking method, so the benchmark can later show what each method really saves.

## Requirements

- **E02-REQ-22 — Method off:** WHILE a method is listed in `LEAN_DISABLE_METHODS`, the proxy shall not apply that method.
- **E02-REQ-23 — Others stay on:** WHILE one method is off, the proxy shall apply every other method.
- **E02-REQ-24 — Wrong name:** IF `LEAN_DISABLE_METHODS` holds an unknown name, THEN `leanproxy` shall refuse to start and list the valid names.
- **E02-REQ-25 — Fixed at start:** The proxy shall read `LEAN_DISABLE_METHODS` once, at start.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Stable history), `INV-4` (Fail safe)
- Must not change: With the setting empty, output is the same as before this story. `LEAN_ENABLED=0` still switches everything off.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-22 | Each method off in turn, with text that method shortens | That text is not shortened by it | Automated test per method |
| E02-REQ-23 | One method off, text for the others | The others still shorten theirs | Automated test |
| E02-REQ-24 | `LEAN_DISABLE_METHODS=pathz` | Does not start; error lists the valid names | Negative test |
| E02-REQ-25 | The setting changes while the proxy runs | Output does not change | Automated test |
| INV-1 | The same conversation sent again with one more turn | Every earlier message is byte-identical | Automated test in the cache-safety tests |
| INV-4 | A malformed or unexpected body | The request is forwarded unchanged, no error raised | Negative test |

Verify: Start the proxy with `LEAN_DISABLE_METHODS=paths`; search results keep their paths while JSON is still shrunk.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Assumption: owner is Dev B (Lilakhiz), until Dev A agrees.
- Open question: the guide gives this story to Dev A. It is with Dev B to even out the work. Does Dev A agree? Dev A answers in the pull request that adds these stories.
- Assumption: the setting name and the method names `json`, `noise`, `repeats`, `duplicate`, `paths` come from Dev A's draft design (https://github.com/taneesha-516/leanproxy/pull/6, not approved yet).
- Assumption: a wrong name stops the start. A typo that is quietly ignored would spoil a benchmark run.
- Reading the setting touches a gateway file, which Dev A owns, so Dev A reviews that part.
- Waits for path grouping so all five methods get a switch at once.
