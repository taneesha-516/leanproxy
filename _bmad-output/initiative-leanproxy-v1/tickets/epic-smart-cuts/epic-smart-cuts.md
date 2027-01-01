---
type: epic
title: "Smart cuts"
parent: initiative-leanproxy-v1
covers: [CAP-1, CAP-7]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-3, INV-4]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure, epic-proof]
refined: true
risk: high
---

# Smart cuts

## Description

The cache marker and the lossy methods 7 to 9 work, and hidden text can be recovered with the show command.

## Outcome

The two developers can rely on this: The cache marker and the lossy methods 7 to 9 work, and hidden text can be recovered with the show command.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | 4.1, 4.4, 4.5 |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | 4.2, 4.3, 4.4, 4.5 |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.

## Requirements

- **E04-REQ-01 — Marker added:** WHEN a Claude request holds no cache marker anywhere, the proxy shall add one at the top level of the request.
- **E04-REQ-02 — Marker respected:** IF a request already holds a cache marker, THEN the proxy shall add none.
- **E04-REQ-03 (OKR-1) — More from cache:** WHEN a long request without a marker is sent twice, the provider shall report more cached tokens than without the proxy.
- **E04-REQ-04 — Marker switch:** WHILE `cache-marker` is listed in `LEAN_DISABLE_METHODS`, the proxy shall add no marker.
- **E04-REQ-05 (OKR-3) — Exact copy:** WHEN a method hides text, the store shall hold the full text, byte for byte.
- **E04-REQ-06 — Same name each time:** The store shall name a copy by its content, so that the same text always gets the same id.
- **E04-REQ-07 — Cannot save:** IF the copy cannot be saved, THEN the proxy shall send the full text.
- **E04-REQ-08 — Deleted after 24 hours:** WHEN a copy has not been sent again for 24 hours, the store shall delete it.
- **E04-REQ-09 — Private folder:** The store shall keep copies in the user's own home folder, readable only by that user.
- **E04-REQ-10 (OKR-3) — Full text back:** WHEN a user runs `leanproxy show <id>`, the command shall print the full hidden text, byte for byte.
- **E04-REQ-11 — Not found:** IF no copy has that id, THEN the command shall exit with an error that says the text is gone after 24 hours.
- **E04-REQ-12 — Bad id:** IF the id is not in the right form, THEN the command shall refuse it without reading any file.
- **E04-REQ-13 — Not hidden again:** WHEN a tool result comes from a `leanproxy show` command, the proxy shall send it unchanged.
- **E04-REQ-14 — Test output:** WHEN a tool result is long test output, the proxy shall keep every failure and the summary and hide the passing lines.
- **E04-REQ-15 — Long log:** WHEN a tool result is a long log, the proxy shall keep its start, its end and every error line and hide the rest.
- **E04-REQ-16 — Way back:** WHEN the proxy hides text, it shall leave one line with the number of hidden lines and the command that shows them.
- **E04-REQ-17 — Not in Docker:** WHILE the proxy runs in Docker, these methods shall stay off.
- **E04-REQ-18 (OKR-1) — Worth it:** IF a method saves less than 2% on the 20 tasks, THEN it shall stay off by default.
- **E04-REQ-19 (OKR-3) — Nothing breaks:** WHILE a method is on by default, no benchmark task shall fail that passed without it.
- **E04-REQ-20 — Trace shortened:** WHEN a tool result holds a long Python or JavaScript trace, the proxy shall keep the error message and the lines from the user's code.
- **E04-REQ-21 — Rest comes back:** WHEN the proxy hides trace lines, it shall leave one line with the command that shows them.
- **E04-REQ-22 — Unknown trace:** IF the proxy does not recognise the trace, THEN it shall send it unchanged.
- **E04-REQ-23 (OKR-1) — Worth it:** IF this method saves less than 2% on the 20 tasks, THEN it shall stay off by default.
- **E04-REQ-24 (OKR-3) — Nothing breaks:** WHILE this method is on by default, no benchmark task shall fail that passed without it.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **4.1** | Requests without a cache marker get one | Dev A (taneesha-516) | E04-REQ-01 to E04-REQ-04 | INV-1, INV-3, INV-4 | OKR-1 |
| **4.2** | Hidden text is saved for 24 hours | Dev B (Lilakhiz) | E04-REQ-05 to E04-REQ-09 | INV-3, INV-4 | OKR-3 |
| **4.3** | `leanproxy show` brings hidden text back | Dev A (taneesha-516) | E04-REQ-10 to E04-REQ-13 | INV-2, INV-3 | OKR-3 |
| **4.4** | Long test output and logs are cut to what matters | Dev B (Lilakhiz) | E04-REQ-14 to E04-REQ-19 | INV-1, INV-2, INV-4 | OKR-1, OKR-3 |
| **4.5** | Long error traces are shortened | Dev B (Lilakhiz) | E04-REQ-20 to E04-REQ-24 | INV-1, INV-2, INV-4 | OKR-1, OKR-3 |

## Done when

- Methods 7 to 9 pass the INV-1 cache-safety test.
- `leanproxy show` returns the full hidden text for 24 hours.
- The benchmark shows no extra failed runs beyond the OKR-3 Passable band.

## Boundaries

- Non-goal: rewriting file reads (INV-2).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, build order. Dev A: 4.1, then 4.3. Dev B: 4.2, then 4.4, then 4.5.
- Decision: 2026-12-27, 4.1 is planned in Week 5, as the guide says. BMad's board lists it as waiting on E03, but it needs only the token counts and the method switches.
- Decision: 2026-12-27, 4.2 to 4.5 are built only if the benchmark (3.7) supports method 7, 8 or 9. Cut order: 4.5, then 4.4, then 4.1.
- The security check of the logs moved to story 7.1, where the first wide release happens.
