# CONTENT-09B — advanced fusion

Development candidate, gameplay-first. Tier I unchanged. Tier II requires quest >=5, owner power >=240, signature rank >=2, following living companion level >=8, legal combat map, nearby unobstructed companion, enough owner/pet KI, no conflicting form, combo, cast or cooldown.

| Race | Name | Owner KI | Pet KI | Base attack | Base guard | Duration ms | Cooldown ms |
|---|---|---:|---:|---:|---:|---:|---:|
| Nhân | Võ Tâm Hợp Nhất | 50 | 20 | 14 | 0 | 20000 | 75000 |
| Lục | Mộc Linh Hợp Nhất | 45 | 18 | 11 | 3 | 22000 | 75000 |
| Tinh | Tinh Hạch Hợp Nhất | 55 | 22 | 16 | 0 | 16000 | 80000 |

Attack adds level minus 8 (bounded 0–2), worn bracer rank (0–6, half bracer attack), and racial aptitude attack evaluated for companion signature (Nhân +2, Tinh +3). Guard adds floor(worn guard rank/2) and Lục aptitude +2. Maximum attacks 24/19/27, guards 3/8/3. Pet commands blocked during fusion; no free HP/KI recovery, active form ends on zone transition/death/disconnect, costs and shared cooldown remain durable. No new SQL schema or graphics. All values provisional.

Evidence `docs/evidence/content09b`: compiled all sources/tests, 76 Java test classes (220 PASS lines), 10 offline suites (39 PASS lines), 4 advanced guest TCP cases, 4 legacy fusion TCP cases. Test fixture initializes eligible character/companion and positioning; real commands drive combat. 363 eligible profiles exported in `docs/reference/live_inventory/advanced_fusion.tsv`. Runtime and PostgreSQL gates report NOT RUN, missing environment. Prior Hard dungeon TCP remains open. No claim of production acceptance or exclusive fused skills. Next CONTENT-10A story quests.

## CONTENT-09B2 — exclusive fusion techniques

| Race | Technique | Owner KI | Base damage | Range | Heal cap |
|---|---|---:|---:|---:|---:|
| Nhân | Song Tâm Chấn | 16 | 44 | 100 | 0 |
| Lục | Mộc Linh Hồi Kích | 14 | 32 | 145 | 14 |
| Tinh | Tinh Hạch Xuyên Phá | 22 | 50 | 230 | 0 |

Damage = base + 2 × disciple orb mastery (0–2) + owner training attack + worn owner attack + active tier-II fusion attack; no direct critical multiplier or combo multiplier. Once per tier-II activation, with normal attack interval, target room/range/terrain validation, no cast during another combo or offensive cast. Skill consumes only additional owner KI; it cannot extend the form. Lục healing is limited to missing HP. Active skill-use flag is transient, reset at cancellation/next activation; existing shared cooldown and KI debits remain durable. Tier I has no new skill. The signature slot temporarily becomes the exclusive technique during tier II, then restores its normal behavior. Existing racial FX are reused, not new art.

Current verification in `docs/evidence/content09b2`: all 77 Java test classes (221 PASS lines), three new guest TCP cases, four advanced fusion TCP cases, two offline contract checks. Legacy TCP printed three passing checks before runner timeout; natural expiry verified in Java but fourth legacy TCP case not re-completed. Godot client runtime, PostgreSQL and prior hard-dungeon TCP gate not run. New values are provisional; no production acceptance claim.
