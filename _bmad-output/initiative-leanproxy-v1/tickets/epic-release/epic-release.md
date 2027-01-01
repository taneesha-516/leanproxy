---
type: epic
title: "Release"
parent: initiative-leanproxy-v1
covers: [CAP-8]
okrs: [OKR-2]
invariants: [INV-3]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-measure, epic-proof, epic-smart-cuts, epic-routing, epic-wrapper-savings-view]
refined: false
risk: medium
---

# Release

## Description

Version 1.0 is published with measured numbers, published tasks and a where-we-lose section.

## Outcome

The two developers can rely on this: Version 1.0 is published with measured numbers, published tasks and a where-we-lose section.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-2 | Cost vs Headroom and TokenLean, same tasks | Rivals | Not worse than either | Lower than both | Lower than both and equal pass count | Benchmark | 7.2, 7.3, 7.4 |

## Invariants

- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.

## Requirements

- **E07-REQ-01 — Secrets check:** The proxy shall write no message text and no API key to any log, error message or saved file, except the saved copies.
- **E07-REQ-02 — Trial version out:** WHEN the tag `v0.9.0` is pushed and a person approves, GitHub shall publish version 0.9.0 to PyPI.
- **E07-REQ-03 — Fresh computer:** WHEN a user runs `uvx leanproxy@0.9.0` on a computer that never had leanproxy, the command shall start the proxy.
- **E07-REQ-04 — Final run:** The final report shall come from one full run on the exact code that becomes version 1.0.0.
- **E07-REQ-05 (OKR-2) — Final comparison:** The final report shall show cost and passes for every compared setup on the same tasks.
- **E07-REQ-06 — Where we lose:** The final report shall list every task where leanproxy cost more or passed less than another setup.
- **E07-REQ-07 — All runs kept:** The final report shall count every run, including the failed ones.
- **E07-REQ-08 — Steps that work:** WHEN a stranger follows the written steps, the benchmark shall run one task and save its result.
- **E07-REQ-09 (OKR-2) — Same totals:** WHEN a stranger runs the report command on the published results, it shall show the published totals.
- **E07-REQ-10 — Nothing private:** The published files shall hold no key, email address, message text or path from our own computers.
- **E07-REQ-11 — Install and connect:** WHEN a friend follows only the README, they shall get a reply through leanproxy.
- **E07-REQ-12 — Undo:** WHEN a friend follows the undo steps, their agent shall work without leanproxy again.
- **E07-REQ-13 (OKR-2) — Same numbers:** The README shall show the same cost and pass numbers as the final report.
- **E07-REQ-14 — Honest part:** The README shall have a section that says where leanproxy loses.
- **E07-REQ-15 — Start a new chat:** The README shall tell users to start a new conversation after they change a setting or the version.
- **E07-REQ-16 — On PyPI:** WHEN the tag `v1.0.0` is pushed and a person approves, GitHub shall publish version 1.0.0 to PyPI.
- **E07-REQ-17 — Docker image:** WHEN the tag `v1.0.0` is pushed, GitHub shall publish a Docker image with the same version.
- **E07-REQ-18 — One line:** WHEN a user runs `uvx leanproxy` on another computer, the command shall start version 1.0.0.
- **E07-REQ-19 — No known damage:** IF a known bug damages a request or a file, THEN version 1.0.0 shall not be published.

## Story Coverage Matrix

| Story | What | Owner | Requirements | Invariants | OKRs |
| --- | --- | --- | --- | --- | --- |
| **7.1** | Trial version 0.9.0 is safe and installs anywhere | Dev A (taneesha-516) | E07-REQ-01 to E07-REQ-03 | INV-3 | None |
| **7.2** | The final benchmark and where we lose | Dev B (Lilakhiz) | E07-REQ-04 to E07-REQ-07 | INV-3 | OKR-2 |
| **7.3** | Anyone can run our benchmark again | Dev B (Lilakhiz) | E07-REQ-08 to E07-REQ-10 | INV-3 | OKR-2 |
| **7.4** | A stranger can install, connect and undo with the README | Dev A (taneesha-516) | E07-REQ-11 to E07-REQ-15 | INV-3 | OKR-2 |
| **7.5** | Version 1.0.0 is out | Dev A (taneesha-516) | E07-REQ-16 to E07-REQ-19 | INV-3 | None |

## Done when

- Version 1.0 is on PyPI.
- The README shows measured numbers, the published tasks and a "where we lose" section.

## Boundaries

- Non-goal: new features.

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]

## Notes

- Decision: 2026-12-27, Dev B asked for the stories of all remaining work to be written now, split by owner as the product plan says. Dev A's agreement is still to come, on the pull request.
- Decision: 2026-12-27, build order: 7.1 (Dev A), 7.2 and 7.3 (Dev B), 7.4 and 7.5 (Dev A). 7.3 and 7.4 can run at the same time.
- Decision: 2026-12-27, no new features in Week 7, as the guide says.
- BMad's board lists 7.1 as waiting on E03 to E06. It goes out at the end of Week 6 with whatever is finished.
- Open question (OQ-3): is the benchmark public or a private proof? Akhilesh decides. This epic stays `refined: false` until then.
