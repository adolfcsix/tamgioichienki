# CONTENT-02A — support-skill foundation (Development Candidate)

Base: Content Expansion 01. User priority: gameplay/server/data before costumes, VFX and UI polish. Source: workbook Kỹ năng rows 5,7,12 (Trị thương, Khiên năng lượng, Tái tạo năng lượng); original trial balance adapted to current 100 HP/KI, not canonical NRO values.

| ID | Race | Skill | Cost KI | Cooldown | Effect |
|---|---|---|---:|---:|---|
| 5 | Human | Hồi sinh lực | 20 | 15s | +35 HP capped at 100, self only |
| 6 | Human | Hộ quang | 20 | 30s | 6s shield, absorbs floor(50% of post-defense damage), cumulative cap 25 |
| 7 | Green | Tái tạo năng lượng | 10 | 20s | +24 HP and +25 KI after cost, capped; net +15 KI at most |

Unlock is derived from quest>=2 and signatureRank>=1, only in own combat maps. No target supplied by client. Reject invalid race/ID, safe area, dead, active combo, insufficient KI, cooldown, shared 600ms action cadence; reject full HP heal/full HP+KI regen. Existing attack IDs 0–2 and pet commands unchanged; their legacy cooldown remains shared. Shield expires, cancels at death, transfer, disconnect; cooldown persists. No cross-player healing, PvP or individual learned rank yet. Cast spends KI and saves character before success; shield consumption is transient and not persisted. Existing mob-hit path applies shield after armor; companion splash unchanged. All three new cooldowns persisted by migration 025 and optimistic versioned UPDATE, including batch save. Schema/DB execution still needs isolated runtime gate.

## Next mechanics, in dependency order
- 02B: independent offensive cooldown migration (preserve legacy lock on upgraded accounts until original timer elapsed); per-skill learning/rank registry, immutable definitions, snapshot availability. Then add Chói quang (bounded stun: boss immune; cancel pending ordinary attack and reset timing; no repeated indefinite chain) and Bước ảnh (bounded distance, validated terrain, no arbitrary coordinates or cross-room movement). All mechanics must reject stale/invalid requests with no resource cost.
- 02C: Xuyên linh (charged single target, server-owned origin, range/LOS revalidation, cancellation on death/map/disconnect, reward through shared hit path), Tinh liên kích (fixed total and ordered hits; reuse CombatCombo). Preserve kill credit and no double payout.
- 02D: Bộc lực (bounded HP cost, never reduces below 1 HP; exclusive buff policy), Linh mầm (one summon/owner, capped lifetime, room isolation and bounded AI, owner kill credit). Extend form system only after CONTENT-03 character-stat data model; avoid conflicting max HP/KI and client display.
- After mechanisms and runtime gates: reuse existing licensed art/animations and improve UX/hotbar assignment. No new external art imported in this increment.

## Evidence and commands
Java: compile server/src/*.java and tests/*.java with JDK21 UTF-8, run SupportSkillsTest. TCP: `python tests/support_skills.py` (test fixtures seed progression and resources, guest session protocol; actual TCP). PostgreSQL: run `java -cp "build:$MMORPG_JDBC_JAR" SupportSkillsPostgresGate --isolated-db` (Windows separator `;`); configure MMORPG_DB_URL/USER/PASSWORD for disposable DB only. Gate not executed here. `python scripts/verify_runtime.py` requires Godot 4. Back up DB before migration; use matching client/server. Evidence in docs/evidence/content02a/.
