---
id: 3
type: story
title: "`leanproxy show` brings hidden text back"
parent: epic-smart-cuts
covers: [E04-REQ-10, E04-REQ-11, E04-REQ-12, E04-REQ-13]
okrs: [OKR-3]
invariants: [INV-2, INV-3]
context: []
after: [2, "2.5"]
refined: true
hitl: false
risk: medium
---

# `leanproxy show` brings hidden text back

**Story 4.3 · Owner: Dev A (taneesha-516)** · Branch: `story/4.3-show-command` · Planned: Week 6 (Jan 18-24)

## Description

An agent or a person runs `leanproxy show <id>` and gets the full hidden text back.

## Requirements

- **E04-REQ-10 (OKR-3) — Full text back:** WHEN a user runs `leanproxy show <id>`, the command shall print the full hidden text, byte for byte.
- **E04-REQ-11 — Not found:** IF no copy has that id, THEN the command shall exit with an error that says the text is gone after 24 hours.
- **E04-REQ-12 — Bad id:** IF the id is not in the right form, THEN the command shall refuse it without reading any file.
- **E04-REQ-13 — Not hidden again:** WHEN a tool result comes from a `leanproxy show` command, the proxy shall send it unchanged.

## Invariants & Boundaries

- Binding invariants: `INV-2` (Exact files); `INV-3` (No secrets in logs)
- Must not change: The saved copies: this command only reads them.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-10 | A saved copy with emoji and Windows line ends | The same bytes, also on Windows | Automated test |
| E04-REQ-11 | An unknown id | Clear error, exit code not 0 | Negative test |
| E04-REQ-12 | `../../secret` | Refused, no file read | Negative test |
| E04-REQ-13 | The output of `leanproxy show` as a tool result | Unchanged | Automated test |
| INV-2 | A file-read tool result | It goes out unchanged | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |

Verify: Take an id from a shortened result, run the command, and compare: every byte is the same.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-smart-cuts/epic-smart-cuts.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev A (taneesha-516).
- Without the last rule the proxy would hide the text again, and the agent would never see it.
- Open question: `uvx` does not install the `leanproxy` command for good. Should the hint in the text say `uvx leanproxy show <id>`? Both developers decide before building.
