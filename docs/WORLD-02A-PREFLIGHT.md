# WORLD-02A — baseline and expansion design (not implemented)

Status: preflight verified offline. Runtime BOSS-02C acceptance remains blocked. No new public maps or changes to the existing save format in this package.

## Existing map IDs (never renumber)

| Race index | Village | Beginner combat | Private home (session only) | Advanced combat |
|---|---|---|---|---|
| 0 | 0 Làng Gió | 1 Đồng Cỏ | 6 Nhà Gió | 9 Hẻm Gió |
| 1 | 2 Làng Rêu | 3 Rừng Rêu | 7 Nhà Rêu | 10 Rừng Linh Mộc |
| 2 | 4 Làng Đá | 5 Thung Lũng | 8 Nhà Đá | 11 Vực Tinh Thạch |

Existing public route: village right -> beginner; beginner left -> village; beginner right -> advanced if quest >= 5; advanced left -> beginner. Zone 1/2 is preserved. Home is isolated per player, persisted as the public return point. Boss remains map 9, zone 2, ID 6. Existing width 1440, ground 280.

## Proposed first expansion slice (requires runtime acceptance first)

Reserve IDs 12, 13, 14 for a second advanced destination per race (working names Cao Nguyên Gió, Rừng Cổ Mộc, Hang Tinh Thạch). Names, reward balance, gate conditions and art remain design proposals; do not persist these IDs until server, client and database are integrated. First route should be explicit and bidirectional, not inferred from ID parity. Retain zone and prohibit client-specified destination IDs. Avoid entry spawns inside portals or solid geometry. Do not alter Boss encounter placement.

| Dependency | Source to update together |
|---|---|
| Explicit race, map kind and routes | server/src/WorldRegions.java; PrivateHome.java; existing uses of map arithmetic |
| Terrain, spawn and combat rooms | server/src/WorldTerrain.java; Main.java; MobBrain.java; existing mob/drop/progression logic |
| Client rendering, names, NPC and gate affordances | client/main.gd: MAP_NAMES, advanced classification, theme_id, mob atlas and name lookup |
| Persistence | database/migrations/010_advanced_regions.sql establishes existing public constraint; create a new additive migration for new IDs and gate predicates, never rewrite deployed migration |
| Asset sourcing | docs/ASSET-REGISTRY.csv and pinned third_party sources; inspect actual license and visual suitability before import |

## Acceptance for the first playable slice

- Existing 12 IDs, both zones, Boss and private-home behavior unchanged; all existing baseline and combat regressions pass.
- Each proposed map has distinct, bounded terrain and safe entry/return spawn; locked users cannot enter by direct protocol or resume.
- New region is isolated by map+zone and preserves player/companion state, cancels transient combat states as appropriate.
- New public checkpoint round-trips in real PostgreSQL without changing existing account records; private IDs remain session-only.
- Matching Godot/server builds render correct art, gate labels, navigation and collision; real two-client visual checks pass.

Run `python scripts/verify_world_baseline.py` before changes and again after expanding (extend the assertions without changing the existing 12-ID prefix contract). The current exact-list assertion is intentionally a preflight baseline, not a future catalog validator. It does not claim a real database or Godot test. Do not use its success to waive BOSS-02C acceptance.
