# CONTENT-10E2 — Progression stability and bounded economy

Scope: acceptance-only checkpoint on 10E; no new gameplay, art, balance or schema changes. All 63 Java production files, 9 client GDScript files and 42 migration files (114 total) compared byte-for-byte with 10E. Existing production source remains unchanged.

## New and expanded gates

- `tests/EconomyLedgerTest.java`: deterministic 30 Vietnam-calendar-day ledger for each race; validates one field contract payout per day, 180 gold and 90 potential over 30 days, replay rejection, three daily dungeon reward allowances, 90 bound Hard seals over 30 days, achievement cap, material and gold cost for two stones, single-use craft ticket, negative glove buy/sell spread and saturation at integer cap. Checks catalogue buy prices exceed sale prices; this is not a simulated player market or a TCP test of 90 dungeon clears. No balancing numbers changed.
- `tests/quest_inventory.py`: extends the unseeded Nhân tutorial through first campaign claim, replay, next chapter's unmet prerequisite, title selection and recruitment. Uses production Main, movement, inventory and quest commands, no fixture. Does not cover the entire campaign or the other two races from creation.
- `tests/connection_soak.py --seconds 90`: existing slow-reader/reconnect harness, longer than the earlier 15-second combat load. Guest sessions only; not a production DB soak or SLA.
- CI `progression-acceptance.yml`: adds unseeded tutorial and the 90-second soak (including server metrics), retains the rest of the regression. Not run remotely.

## Executed results

- Java 21: 83/83 test classes, 244 PASS lines (not assertion count), exit 0.
- Economy ledger: 4 PASS lines, exit 0 within full Java suite.
- Fresh Nhân TCP tutorial and first campaign claim/recruitment: four PASS groups, exit 0.
- Guest connection soak: 90.39 seconds, 64 live sessions at end, 8 reconnects, 5,412/5,412 PONGs, blocked TCP write watchdog and recovery after 5.20s, expired token and replay rejected, exit 0. Maximum broadcast 120.535 ms across 18 logged metric windows, 1 over-budget broadcasts. Not a performance SLA; load and fresh tutorial overlapped locally.
- Evidence files and exit statuses: `docs/evidence/content10e2/`.

## Economy review

| Source or sink | Bound / rule |
|---|---|
| Campaign chapter rewards | 40 gold / 20 potential once |
| Post-campaign rewards | 20 gold / 10 potential once |
| Daily quests + field contracts | 18 gold / 9 potential per character per Vietnam day |
| Dungeon normal | 30 gold / 35 potential / 70 power pool per rewarded party run |
| Dungeon Hard | 45 gold / 55 potential / 105 power pool per rewarded party run |
| Daily dungeon payout allowance | 3 combined normal/Hard per character; Hard seal cap 99 |
| Craft STONE | 2 first material + 1 second + 1 third + 2 gold -> 2 stones |
| Seal exchange | 3 bound seals -> 3 stones; bag cap, one-use ticket |
| Field express route | 10 gold outbound |
| Glove shop | 12 buy / 5 sell; no direct buy/sell arbitrage |

Repeatable world mobs and bosses are outside the daily quest cap. No claim of economy-wide inflation control: playtime, drop distribution, farming throughput, advancement speed and production concurrency remain unmeasured. Economy gate is a deterministic ledger/price test, not actual gameplay simulation.

## Remaining blockers

- Godot 4 and PostgreSQL server/JDBC absent locally. Attempted `apt-get update` under a 12-second timeout: repositories did not respond successfully. No external runtime was installed. Existing real-runtime CI gates remain ready but unexecuted here or on GitHub.
- Fresh-account playthrough from chapter II through all remaining chapters and all races, DB-backed restart, desktop/mobile Godot, long production soak and economy playtesting remain open. Do not mark full release accepted.
