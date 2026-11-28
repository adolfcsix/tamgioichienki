# WORLD-02B — Frontier ecology (development candidate)

Based on `MMORPG_Foundation_Frontier_Development_Candidate.zip`. The existing five mob IDs per room are retained, with four server-owned roles on maps 12–14 only. Each of the three maps has two separate zones. The numbers are trial balance, not production tuning.

| Role | IDs | HP | Damage | Aggro px | Chase px/tick | Windup ms | Recovery/cooldown ms | Respawn ms | Platform climb |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Scout | 1, 3 | 75 | 10 | 38 | 1.7 | 350 | 1200 | 6000 | yes |
| Hunter | 2 | 85 | 11 | 62 | 2.3 | 300 | 1100 | 6500 | yes |
| Guard | 4 | 105 | 13 | 34 | 1.1 | 550 | 1550 | 8000 | no |
| Elite | 5 | 120 | 14 | 55 | 1.5 | 500 | 1500 | 12000 | yes |

Each region has distinct displayed species names and an informational guide at x=160. Interact using NPC when alive, within 48 px and in the matching region. This is an informational interaction only; no NPC mutation, shop, new quest, reward or DB record. The additive `frontierEcology` snapshot object provides names, roles and guide proximity. Existing mob array layout, boss cast fields and all map IDs remain unchanged. Existing race-specific reward/loot rules and geometry remain unchanged; no migration. Existing original wind sprite, adapted MIT PixelFX frog and MIT Agent Sprite Forge crystal slime, and existing elite atlases are reused with role-specific cadence/tint and guard display scale. The guide uses the existing native idle atlas. No new model or upstream import is claimed. All original PNGs and third-party source/license files remain unchanged.

## Evidence
- `docs/evidence/world02b/java.log`: 38 Java test suites, 103 PASS lines, including profile, aggro, timing, dodge, reset and guide range checks.
- `assets.log`: 44 PASS lines; existing asset/static checks only, not a Godot render.
- `tcp-frontier.log`: 4 PASS lines, including real snapshot profile and proximity across three races and two zones. Quest progression seeded by test-only harness.
- `tcp-boss-sweep.log`, `tcp-boss-contribution.log`: 3 PASS lines each.
- Godot 4, PostgreSQL/JDBC and manual visual checks NOT RUN. No promotion to production. BOSS-02C runtime acceptance remains outstanding. Verify the new guide layout and role tints, combat timings and NPC behavior in Godot before release.

Next development candidate: WORLD-02C quest chains and lore, with server-side progression and reward idempotency; retain this milestone independently. Do not apply migrations to production before all release gates pass.
