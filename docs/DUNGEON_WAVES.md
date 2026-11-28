# Hòa Ước — Dungeon encounter dossier (CONTENT-07B.3)

Trial balance; original content, not official Ngọc Rồng Online data. The instance reuses map 9 terrain and existing sprites; no new public map or artwork.

- Entry: party leader; 2–4 living connected members near Hòa Ước guide; quest >= 5; power >= 160; 180 seconds; 16 concurrent instances.
- Wave 1: three ordinary mobs, IDs 1–3, spawn X 360/600/860, 75 HP each, damage 10 each. No respawn or intermediate rewards.
- Wave 2: ordinary mob ID 4 at X 360 (75 HP, damage 10), elite ID 5 at X 860 (120 HP, damage 14). Existing advanced-map AI; no unique guard AI yet.
- Wave 3: Thạch Tâm Hộ Chủ, ID 6 at X 600, 300 HP, 100 px aggro and leash. A sealed guardian core protecting the trial. Uses instance-only boss profile, stun immunity and locked warning geometry.

| Phase | HP | Range px | Damage | Windup ms | Interval ms | Attack |
|---|---|---:|---:|---:|---:|---|
| I | >65% | 55 | 18 | 650 | 1600 | Single |
| II | >30% to 65% | 75 | 23 | 800 | 1800 | Area |
| III | <=30% | 90 | 29 | 650 | 1450 | Area |

Total effective damage available: 720 HP. Completion requires all enemies dead and evaluation before deadline. Only living, connected participants still in this run with at least 75 effective damage qualify. Effective damage excludes overkill, includes companion/skill strikes through Main.hit. No healing/assist-only contribution yet. No public kill/quest credit or loot. Fixed pool 70 power, 35 potential, 30 gold; split by qualifying damage, largest remainder, ties by player ID. Each qualifying member additionally receives one refinement stone if below cap 99. Overflow is discarded; no other loot. Final completion is consumed before payout; authenticated beneficiaries use existing transactional saveBatch. Uncertain commit closes affected sessions without replay. Guest resume retains state only in memory. No daily lockout or durable run state; intended repeatable trial, economic balance still requires playtesting. Timeout, death, leave and disconnect retain prior room-exit policy; no rejoin.

Tests: DungeonWavesTest, tests/dungeon_waves.py, tests/dungeon.py, prior Java regression and static client checks. Evidence in docs/evidence/content07b3. Godot and PostgreSQL unavailable in this environment, no production acceptance claimed.
