# CONTENT-01 / ART-09G.2X — Source-driven expansion

## Reference boundary
The supplied workbook is retained byte-for-byte in `docs/reference/ngoc_rong_game_data.xlsx`; its extracted values, ranges, 399 formula records and SHA-256 are in `nro_workbook.json`. Formula cell coordinates are one-based row:column. `expansion_matrix.json` maps every skill reference to an existing analogue, partial implementation or planned mechanic; remaining subject sheets are mapped by domain. This is NOT live balance configuration. The workbook explicitly labels numerical values as trial examples and its names as fallible reference knowledge. Do not import its sample power curve, damage, costs, probabilities or branded names into live gameplay wholesale.

## Implemented in this increment
- Merchant UI: seven icon cells, separate price labels, selected frame, quantity and confirmation, current equipment comparison including refinement and quality. Original gear art reused. Existing bag sale by UUID remains accessible.
- Server: purchase item 7 (existing refinement stone) for 8 gold/unit, original trial price selected for current economy; capacity 99, quantity 1–99, proximity and funds enforced; no stack resale of stones. Reuses persisted stones field; no migration. Existing six prices unchanged. Snapshot price vectors extend by one entry; old UI can still use prior entries. Existing combat values and IDs unchanged.
- New source contracts and test-only TCP harness; JDK 21 compilation and actual TCP purchase/rejection/resume. Full old shop integration script stopped after first PASS due to execution time limit; not marked complete. Godot unavailable; PostgreSQL not exercised. No claim of actual UI rendering or database persistence acceptance.

## Prioritized expansion backlog
1. Skill model: independent per-skill cooldowns, race-specific rank/unlock prerequisites, common server-authoritative target/effect validation, preserved legacy IDs. First add self-restoration and shield; then displacement/stun/charge/summon with bounded durations, boss rules, cleanup, reconnect and multi-client isolation. Add matching icon, animation, VFX only after each mechanic passes tests.
2. Character progression: prototype race resource differences and HP/KI potential upgrades in isolated balance tests; migrate persisted data only after acceptance. Do not directly adopt the 80-level curve.
3. World: develop original biome equivalents for workbook map roles, ecology, NPC dialogue and quests; map geometry and asset licenses checked before integration. Add group instance and boss mechanics with contribution and reward caps.
4. Gear/economy: tiered equipment, stat budget, set effects, costumes, storage and trading; atomic currency/item transfers, duplicate/replay protection. Evaluate upgrade failure policy before exceeding +3. No payment integration by default.
5. Collection/endgame: seven original relics, atomic summon/reward and lifecycle, repeatable quests and tournament rules. Establish load and persistence gates.

## Skill/source workflow
Reuse existing vendored PixelFX and Agent Sprite Forge with their LICENSE/NOTICE and prior asset provenance, keep atlas timing/anchors from Sprite Sheet Creator and evidence-based checkpoints from Claude Code Game Studios. Existing project docs record previous source review. This checkpoint checked public PixelFX and Agent Sprite Forge documentation, not every upstream skill or source file; no fresh upstream code/asset import, no native agent/skill installation, no proprietary NRO asset extraction. The public NRO forum is a design reference, not proof of exact numerical rules. Keep changes small, test actual outputs, no speculative dependencies.

## Evidence
`docs/evidence/content01/`: seven offline UI suites, three workbook/source contract checks, four Java ShopTest groups, focused TCP stone purchase, rejection and resume. `tcp-shop.log` is partial legacy integration output. `runtime.log` records missing Godot.
