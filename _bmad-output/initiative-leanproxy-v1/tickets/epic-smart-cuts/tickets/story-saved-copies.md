---
id: 2
type: story
title: "Hidden text is saved for 24 hours"
parent: epic-smart-cuts
covers: [E04-REQ-05, E04-REQ-06, E04-REQ-07, E04-REQ-08, E04-REQ-09]
okrs: [OKR-3]
invariants: [INV-3, INV-4]
context: []
after: ["3.7"]
refined: true
hitl: false
risk: high
---

# Hidden text is saved for 24 hours

**Story 4.2 · Owner: Dev B (Lilakhiz)** · Branch: `story/4.2-saved-copies` · Planned: Week 6 (Jan 18-24)

## Description

Before a method hides text, the full text is saved on the user's own computer and deleted after 24 hours. Story 4.3 reads these copies.

## Requirements

- **E04-REQ-05 (OKR-3) — Exact copy:** WHEN a method hides text, the store shall hold the full text, byte for byte.
- **E04-REQ-06 — Same name each time:** The store shall name a copy by its content, so that the same text always gets the same id.
- **E04-REQ-07 — Cannot save:** IF the copy cannot be saved, THEN the proxy shall send the full text.
- **E04-REQ-08 — Deleted after 24 hours:** WHEN a copy has not been sent again for 24 hours, the store shall delete it.
- **E04-REQ-09 — Private folder:** The store shall keep copies in the user's own home folder, readable only by that user.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs); `INV-4` (Fail safe)
- Must not change: The shrinking methods that lose nothing: they save no copies.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-05 | Texts with emoji, Windows line ends and broken characters | The same bytes come back | Automated test |
| E04-REQ-06 | The same text saved twice, also after a restart | One id, one file | Automated test |
| E04-REQ-07 | A folder that cannot be written | Full text sent, no error | Negative test |
| E04-REQ-08 | A copy dated 25 hours ago and one dated 23 hours ago | Only the older one is deleted | Automated test |
| E04-REQ-09 | A saved copy | Right folder and right permission | Automated test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs, saved results or output | Automated test |
| INV-4 | Unexpected data in the request | The request goes out unchanged, with no error | Negative test |

Verify: Save a text, read it back and compare: every byte is the same. Move its date back 25 hours and it is deleted.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-smart-cuts/epic-smart-cuts.md, section Requirements
- prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-27, owner is Dev B (Lilakhiz).
- Build only if story 3.7 says yes to method 7, 8 or 9. If not, drop 4.2 to 4.5 and write down why.
- Assumption: folder `~/.leanproxy/store/`, id of 16 characters from the text's SHA-256, as in Dev A's draft design (AD-11).
- The clock is used only to delete copies, never inside a shrinking method. That keeps the cache-safety rule.
- Copies hold real tool output, so they never go into logs or into the project folder.
