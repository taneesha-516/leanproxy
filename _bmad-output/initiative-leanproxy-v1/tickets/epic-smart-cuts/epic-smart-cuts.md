---
type: epic
title: "Smart cuts"
parent: initiative-leanproxy-v1
covers: [CAP-1, CAP-7]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-3, INV-4]
sources: [_bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md]
companions: []
after: [epic-proof]
refined: false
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
| OKR-1 | Input cost saving vs no proxy | No proxy | 15% | 30% | 40%+ | Benchmark | Not yet sliced |
| OKR-3 | Passing runs out of 60 | No proxy | At most 2 fewer than no proxy | At most 1 fewer | Same or more | Benchmark | Not yet sliced |

## Invariants

- **INV-1 — Stable history:** The proxy shall send every earlier message exactly as it sent it before.
- **INV-2 — Exact files:** The proxy shall leave file-read tool results unchanged.
- **INV-3 — No secrets in logs:** The proxy shall not write message text or API keys to any log.
- **INV-4 — Fail safe:** IF the proxy meets unexpected data, THEN the proxy shall forward the request unchanged.

## Done when

- Methods 7 to 9 pass the INV-1 cache-safety test.
- `leanproxy show` returns the full hidden text for 24 hours.
- The benchmark shows no extra failed runs beyond the OKR-3 Passable band.

## Boundaries

- Non-goal: rewriting file reads (INV-2).

## References

- [parent — _bmad-output/initiative-leanproxy-v1/initiative-leanproxy-v1.md, section Capabilities]
- [prd — _bmad-output/initiative-leanproxy-v1/prd-leanproxy-v1/prd-leanproxy-v1.md, section Epic map]
