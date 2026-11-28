# CONTENT-07B.4B — bound dungeon seals and daily payout allowance
Development candidate. Normal and Hard share three rewarded completions per character per Vietnam calendar day (Asia/Ho_Chi_Minh). Count is consumed at final completion only for living connected members satisfying the existing effective-damage threshold. Failed, abandoned and ineligible runs do not consume allowance. Exhausted members can participate for practice but receive no currency, stones, gear or seals. Eligible contributors still share the fixed pool; this does not impose an account-wide or IP-based restriction. Clock rollback does not restore allowance. Guest characters are ephemeral (logout/new guest can reset progress); registered characters persist via optimistic character updates and the existing batch transaction.

## Bound item
ID 40 — Ấn Hòa Ước, a bound token held in the dedicated dungeon ledger, not a tradable inventory/drop item. Hard completion grants one to each eligible rewarded member, capped at 99; Normal grants none. Exchange three for three forge stones at the hub guide (alive, near guide, outside instance, stone capacity available). No gold charge, no sale, no transfer, no warehouse. Each successful exchange rotates the private ticket and saves the new ledger and stones together. The quota does not block exchange. Full seal stock skips surplus seals without blocking other rewards. Hard gear award policy otherwise unchanged.

## Persistence
`035_dungeon_rewards.sql` adds `dungeon_rewards` with default `0,0,0` (day, claims, seals). Java validates the decoded record. Existing migration files and deep-material stack encoding are unchanged. The ledger is saved in the existing character update and dungeon batch transaction. No separate claim command. Uncertain batch commits consume the run and close affected sessions, as before.

## Acceptance
- Java: all 71 Test classes, 209 PASS lines; repeated real hit loop covers four same-day runs and next-day reset, strict encoding, range and capacity checks, duplicate exchange.
- Offline: six suites, 26 PASS lines; generated item dossier 40 IDs / 90 rows (including dedicated token).
- Guest TCP: Normal three PASS groups; exchange two PASS groups with fixture-preloaded claims/seals. Hard TCP attempt reached wave 3 but did not complete before execution timeout; not accepted. Java Hard simulation verifies reward logic. See evidence directory.
- Godot and PostgreSQL not run in this environment; dedicated PostgreSQL gate `tests/DungeonRewardsPostgresGate.java --isolated-db` requires disposable database and JDBC classpath. No full load/economy or support-contribution acceptance. No new art.
