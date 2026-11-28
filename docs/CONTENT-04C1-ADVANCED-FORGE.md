# CONTENT-04C.1 — Advanced refinement
Gameplay first; no art changes. Tier I cap +3, tier II +6, tier III +9. Legacy +1 through +3 remain guaranteed and retain costs. Source workbook `Nâng cấp` provides sample probabilities for +4 through +9 (40%, 40%, 40%, 15%, 15%, 5%); live gold and stone costs are original trial values adjusted to this project's economy. +10 through +12 deferred. No protection-stone item yet: every failed attempt retains rank and consumes the listed gold/stones.

| Target rank | Gold | Stones | Success % |
|---|---:|---:|---:|
| 1 | 5 | 0 | 100 |
| 2 | 10 | 1 | 100 |
| 3 | 15 | 2 | 100 |
| 4 | 25 | 3 | 40 |
| 5 | 35 | 4 | 40 |
| 6 | 45 | 5 | 40 |
| 7 | 60 | 6 | 15 |
| 8 | 75 | 7 | 15 |
| 9 | 90 | 8 | 5 |

One rank continues to contribute +1 primary attack or defense for worn gear. Secondary affixes unchanged. No migration: existing UUID refinement map and gold/stones persist together. Decode validates global cap; restore validates per-tier cap, including stored gear. Old three-part FORGE accepted only below rank 3. Higher ranks require snapshot's owner-only opaque forgeTicket. A paid attempt rotates it even on failure. Stale commands are rejected without debit; unsuccessful preconditions don't rotate. Fresh authenticated login creates a new ticket; guest resume retains the current ticket. RNG server-owned, command processed under Main.LOCK. Persist on either paid result before acknowledgement. Client confirmation displays probability, cost and protected-failure terms.

Validation: 59 Java test classes / 174 PASS groups including 600 exact roll boundary checks; 13 Python offline suites / 52 PASS groups; 3 real guest TCP cases using seeded +3 gear, production RNG, one success and two protected failures, single debit and resume. Isolated PostgreSQL gate added/compiled, not run; Godot gate not run (missing engine). No long load or economy simulation. Next 04C.2 equipment set effects and separate balance checks, then CONTENT-05. Armor penetration, +10–12 and dedicated protection material remain deferred.
