---
id: 5
type: story
title: "Start the proxy and see savings from the terminal"
parent: epic-measure
covers: [E02-REQ-17, E02-REQ-18, E02-REQ-19, E02-REQ-20, E02-REQ-21]
okrs: [OKR-1]
invariants: [INV-3]
context: []
after: [1]
refined: true
hitl: false
risk: low
---

# Start the proxy and see savings from the terminal

**Story 2.5 · Owner: Dev A (taneesha-516)** · Branch: `story/2.5-command-line`

## Description

A user starts the proxy with `leanproxy`, picks a port with `--port`, and sees the totals with `leanproxy stats`.

## Requirements

- **E02-REQ-17 — Start command:** WHEN a user runs `leanproxy` with no options or settings, the command shall start the proxy on 127.0.0.1:8787.
- **E02-REQ-18 — Port option:** WHEN a user adds `--port`, the command shall use that port.
- **E02-REQ-19 — Stats command:** WHEN a user runs `leanproxy stats`, the command shall print the totals of the running proxy.
- **E02-REQ-20 — Proxy not running:** IF no proxy answers, THEN `leanproxy stats` shall exit with an error that names the address it tried.
- **E02-REQ-21 — Port taken:** IF the port is already in use, THEN `leanproxy` shall exit with an error that names the port.

## Invariants & Boundaries

- Binding invariants: `INV-3` (No secrets in logs)
- Must not change: `LEAN_HOST` and `LEAN_PORT` keep working, and the default address stays local.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-17 | `leanproxy`, no options or settings | Answers on 127.0.0.1:8787 | Automated test |
| E02-REQ-18 | `--port 9000` on both commands | Both use port 9000 | Automated test |
| E02-REQ-19 | `leanproxy stats` with a running proxy | The same numbers as `/stats` | Automated test |
| E02-REQ-20 | `leanproxy stats` with no proxy | Error with the address, exit code not 0 | Negative test |
| E02-REQ-21 | Start twice on one port | Second start: error with the port, exit code not 0 | Negative test |
| INV-3 | A request with a fake key and a marker text | Neither appears in logs or output | Automated test |

Verify: Start `leanproxy --port 9000`, then run `leanproxy stats --port 9000` in a second terminal and see the totals.

## References

- parent — _bmad-output/initiative-leanproxy-v1/tickets/epic-measure/epic-measure.md, section Requirements
- guide — docs/build-guide.pdf, weekly plan

## Notes

- Decision: 2026-12-26, owner is Dev A (taneesha-516).
- `leanproxy` with no options already starts the proxy today; this story adds the rest.
- Assumption: `--port` wins over `LEAN_PORT` when both are set.
- Waits for the token counts so `leanproxy stats` prints real numbers.
