---
type: epic
title: "Measure"
parent: initiative-leanproxy-v1
covers: [CAP-1, CAP-2]
okrs: [OKR-1, OKR-2]
invariants: [INV-1, INV-2, INV-3, INV-4]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-foundation]
refined: true
risk: medium
---

# Measure

## Description

/stats matches the provider's token numbers on 5 requests, duplicate pointer and path grouping work, and the Responses API and a first command line exist.

## Outcome

The two developers can rely on this: /stats matches the provider's token numbers on 5 requests, duplicate pointer and path grouping work, and the Responses API and a first command line exist.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6 |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | 2.1, 2.2, 2.3, 2.4, 2.6 |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.

## Requirements

- **E02-REQ-01 — Count tokens:** WHEN a reply carries token counts, `/stats` shall add them to separate input, cached and output totals.
- **E02-REQ-02 — Streamed replies:** WHEN a streamed reply ends, `/stats` shall include the token counts from that stream.
- **E02-REQ-03 — Unknown counts:** IF a reply carries no readable token counts, THEN `/stats` shall count that request as unknown, never as zero.
- **E02-REQ-04 — Reply untouched:** The proxy shall relay each reply chunk unchanged, before counting its tokens.
- **E02-REQ-05 — No added option:** The proxy shall forward streamed OpenAI requests without adding an option that asks for token counts.
- **E02-REQ-06 (OKR-1) — Real numbers:** WHEN 5 real requests finish, `/stats` shall show the same token totals as the provider reports for them.
- **E02-REQ-07 — Duplicate pointer:** WHEN a tool result of 500 or more characters repeats an earlier one in the request, the proxy shall send a one-line pointer.
- **E02-REQ-08 — Unclear pointer:** IF a pointer would also fit a different earlier result, THEN the proxy shall send the full text.
- **E02-REQ-09 — Deleted results:** IF the request lets the provider delete old tool results, THEN the proxy shall send the full text instead of a pointer.
- **E02-REQ-10 — Path grouping:** WHEN neighbouring search-result lines name the same file, the proxy shall write the path once above those lines.
- **E02-REQ-11 — Nothing lost:** The proxy shall keep every path, line number and matched text of a grouped result, in the original order.
- **E02-REQ-12 — Other lines:** IF a line does not start with a path and a line number, THEN the proxy shall keep that line as it is.
- **E02-REQ-13 — No gain:** IF grouping does not make a result shorter, THEN the proxy shall send that result ungrouped.
- **E02-REQ-14 — Responses API:** WHEN a `/v1/responses` request holds tool results, the proxy shall shrink them with the same methods as the other two formats.
- **E02-REQ-15 — Unnamed tool:** IF a `/v1/responses` request does not name the tool behind a result, THEN the proxy shall leave that result unchanged.
- **E02-REQ-16 (OKR-1) — Responses counts:** WHEN a `/v1/responses` reply carries token counts, `/stats` shall add them to the same totals.
- **E02-REQ-17 — Start command:** WHEN a user runs `leanproxy` with no options or settings, the command shall start the proxy on 127.0.0.1:8787.
- **E02-REQ-18 — Port option:** WHEN a user adds `--port`, the command shall use that port.
- **E02-REQ-19 — Stats command:** WHEN a user runs `leanproxy stats`, the command shall print the totals of the running proxy.
- **E02-REQ-20 — Proxy not running:** IF no proxy answers, THEN `leanproxy stats` shall exit with an error that names the address it tried.
- **E02-REQ-21 — Port taken:** IF the port is already in use, THEN `leanproxy` shall exit with an error that names the port.
- **E02-REQ-22 — Method off:** WHILE a method is listed in `LEAN_DISABLE_METHODS`, the proxy shall not apply that method.
- **E02-REQ-23 — Others stay on:** WHILE one method is off, the proxy shall apply every other method.
- **E02-REQ-24 — Wrong name:** IF `LEAN_DISABLE_METHODS` holds an unknown name, THEN `leanproxy` shall refuse to start and list the valid names.
- **E02-REQ-25 — Fixed at start:** The proxy shall read `LEAN_DISABLE_METHODS` once, at start.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **2.1** | /stats shows real token counts | Dev A (taneesha-516) | E02-REQ-01 to E02-REQ-06 | INV-3, INV-4 | OKR-1, OKR-2 |
| **2.2** | Repeated tool results become a pointer | Dev B (Lilakhiz) | E02-REQ-07 to E02-REQ-09 | INV-1, INV-2, INV-4 | OKR-1, OKR-2 |
| **2.3** | Search results name each file once | Dev B (Lilakhiz) | E02-REQ-10 to E02-REQ-13 | INV-1, INV-2, INV-4 | OKR-1, OKR-2 |
| **2.4** | The Responses API is shrunk and counted | Dev A (taneesha-516) | E02-REQ-14 to E02-REQ-16 | INV-1, INV-2, INV-4 | OKR-1, OKR-2 |
| **2.5** | Start the proxy and see savings from the terminal | Dev A (taneesha-516) | E02-REQ-17 to E02-REQ-21 | INV-3 | OKR-1 |
| **2.6** | Each shrinking method can be switched off | Dev B (Lilakhiz) | E02-REQ-22 to E02-REQ-25 | INV-1, INV-4 | OKR-1, OKR-2 |

## Done when

- `/stats` matches the provider's numbers on 5 requests.
- Duplicate pointer and path grouping pass the INV-1 cache-safety test.
- The Responses API and a first command line work.

## Boundaries

- Non-goal: lossy methods (E04) and model routing (E05).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-26, Dev B asked for the Week 3 stories of both developers to be written together, split by owner. Six small stories instead of two or three big ones, so each has one owner and one branch, as the guide asks.
- Decision: 2026-12-26, build order. Dev A: 2.1, then 2.4 and 2.5. Dev B: 2.2 (built), 2.3, 2.6, then 3.1. The two lanes can run at the same time.
- Decision: 2026-12-26, Dev A agreed to the split and to 2.6 moving to Dev B (told to Dev B directly; their approval on the pull request is still to come).
- The guide and Dev A's draft design (https://github.com/taneesha-516/leanproxy/pull/6) call the Responses API and command line "story 2.3". Here they are 2.4 and 2.5.
- Parked: OKR-2 (cost against Headroom and TokenLean) is measured in E03. The stories here only make that comparison possible.
- BMad's board lists these stories as waiting on E01, because E01 is not marked done. The proxy and CI they build on are already on `main`.
