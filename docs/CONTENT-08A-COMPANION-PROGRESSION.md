# CONTENT-08A — Companion progression
Development candidate, not a release acceptance.

## Scope and decisions
Reuse the existing single companion per character, its race inherited from the owner, FOLLOW/REST, two bound equipment slots, manual attacks, opt-in assist and home recovery. Do not create duplicate pet systems. Raise cap from level 5 / XP12 to level 10 / XP47; increasing thresholds and 1/2/3 XP for ordinary/elite/boss finishing hits are trial balance. Owner kill rewards unchanged. Levels 1–5 retain prior stats. Later levels add 5 HP, 4 KI and 2 attack per level (attack increases by 2 at every level). Level-up preserves current HP and spends attack KI normally; home recovery restores current caps. No new item/map/art or extra race-specific behavior. Failed/expired dungeon hits cannot spend KI or grant XP. Existing fusion and gear thresholds unchanged.

The Java state validates exact resource caps. Migration 036 replaces legacy checks with matching caps; migration 017 is guarded against replay once migration 036 exists. No new persisted columns, so old XP and vitals stay intact. See generated `reference/live_inventory/companion_progression.tsv`.

## Evidence
- 72 Java test classes / 212 PASS lines (`evidence/content08a/java.log`); 48 valid XP states and overflow rejection, recovery and restore for all races, expired-room rejection.
- 4 static suites / 16 PASS lines (`offline.log`); not rendered UI tests.
- 2 new TCP groups (`tcp.log`): fixture initializes XP16 and a weakened mob; actual attack, level-up, resume, movement and home recovery use socket commands. 2 legacy TCP groups (`legacy_tcp.log`).
- `CompanionProgressionPostgresGate` compiles but was not executed against PostgreSQL; no isolated DB credentials. `scripts/verify_runtime.py` reports missing Godot 4. Prior Hard dungeon gate not rerun.

## Next
CONTENT-08B: race-specific skill identity, equipment depth and defensive behavior. Recruitment/aptitude choices, separate skill trees and cosmetic work are not included in this increment.
