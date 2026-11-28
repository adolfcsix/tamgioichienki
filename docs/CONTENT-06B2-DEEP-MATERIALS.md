# CONTENT-06B.2 — Deep materials and crafting

Original trial balance, not official NRO statistics. Adds 12 stackable IDs 28–39, one per unique deep species; the duplicate scout spawn shares its species ID. All four stacks of a race cap at 99. The twelve counters use a single immutable state with strict decoding and a PostgreSQL migration. Existing players default to zero. Materials cannot be bought/sold, equipped, transferred, or stored in the warehouse yet.

| Role | Drop chance | Recipe |
| --- | ---: | --- |
| Scout | 35% | Both recipes, 2 units |
| Hunter | 45% | Stone, 1 unit |
| Guardian | 60% | Stone, 1 unit |
| Elite | 100% | Bean, 1 unit |

Independent server RNG roll after a confirmed kill; existing drops remain. Drops are room- and owner-scoped with existing range, expiry and capacity checks. Recipe STONE consumes 2 scout, 1 hunter, 1 guardian and 2 gold, grants 2 forge stones. Recipe BEAN consumes 2 scout and 1 elite, grants 3 recovery beans. Both require a living eligible player near their regional outpost. No ingredient mutation on failure. Success rotates a random ticket, commits the character in the existing optimistic write, then emits CRAFT_OK; a failed persistence closes the session. Ticket is session-local, preserved on resume and renewed on database restore. Snapshot exposes only the player's race materials. No new art.

Source-derived inventory: `docs/reference/live_inventory/item_dossier.tsv` (39 IDs, 89 quality rows). 65 Java test classes/192 PASS lines; three TCP race scenarios using fixture drops; actual elite kill and pickup tested in Java. Static client/source checks are not engine acceptance. PostgreSQL gate `DeepMaterialsPostgresGate --isolated-db` requires isolated credentials and JDBC. Godot and PostgreSQL not run here. Next: CONTENT-07 boss progression, then further recipe/material/quest diversity.
