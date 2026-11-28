# WORLD-02D.1 — World navigation (development candidate)

Tap the current map name in the HUD to open the world guide; keyboard M or Escape closes it. The guide shows 12 public maps in three race-specific rows (village → training → advanced → frontier), your own private home, and the shared Hộ Vệ Cổ Thạch expedition in Hẻm Gió, zone 2. Access statuses are current, open, locked, other race or expedition-only. Open means prerequisites are met, not that the map has already been visited. There is no persisted discovery history. Read-only guidance does not pause the multiplayer world.

The server includes an additive `worldNavigation` object in each existing `S|` snapshot. `access` is a 15-element array indexed by stable map ID (0 foreign, 1 locked, 2 open, 3 conditional expedition). `left`/`right` are null or `{map,locked,near}`. Home is listed only for the current race; private homes remain session-only. `expedition`, `expeditionNear` and `returnNear` represent the existing expedition rules, not a new permission. The server and the actual `PORTAL` command now share `WorldRegions.gate` and `nearGate`. No client-supplied destination, arbitrary fast travel or new command. In-world gate art and captions use the same snapshot projection; older snapshots retain legacy gate drawing. Existing races, balance, 15 map IDs, quests, Boss, rewards, private checkpoints, assets and SQL are unchanged. Use matching server/client versions for the guide.

## Acceptance evidence
- 42 Java test classes, 120 PASS groups (three new navigation groups).
- `python tests/assets.py`: 44 PASS groups.
- `python tests/world_navigation.py`: 2 PASS groups; locked gate, three race routes, rejection of injected foreign target, return guidance. Uses seeded prerequisites, not a full playthrough.
- `python tests/frontier_boss.py`: 2 PASS groups; existing shared Boss expedition, contribution, resume and one-time claim.
- 45 executed suites, 168 PASS lines in this increment; other historical TCP suites not rerun.
- `python scripts/verify_runtime.py`: NOT RUN (Godot 4 missing). Real two-client smoke now includes navigation panel/modal isolation. Verify layout, label fit, touch targets, Escape/M, movement stops and locked routes on real Godot.
- PostgreSQL: NOT RUN; no schema or persistence changes this increment. Prior runtime/release gate remains open.

Next WORLD-02D.2: design and implement a shared neutral meeting area, with server-enforced safe combat and zone access, while preserving race-specific progression and home privacy. Do not release to production until runtime and visual acceptance pass.
