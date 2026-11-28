# CONTENT-04B.1 — Secondary equipment attributes
Gameplay-first increment, original trial balance informed by the reference workbook, not official NRO stats. No art, drop table, glove, or set redesign.

| Slot | Tier II | Tier III | Rare / exceptional additional secondary bonus |
|---|---:|---:|---:|
| Shirt | 12 HP | 24 HP | 4 / 6 HP |
| Trousers | 10 KI | 20 KI | 4 / 6 KI |
| Shoes | 6 HP | 12 HP | 4 / 6 HP |
| Radar | 2% critical | 4% critical | 2 / 3 percentage points |

Only worn tier II/III items contribute; tier I unchanged. Quality bonuses use existing UUID metadata. Refinement still modifies primary stats only. Cap bonus HP 48, KI 26, critical 7 percentage points; total critical capped at 30%, current achievable 27% for Tinh. Equipping raises caps without refilling; removal clamps excess before persistence. Recovery, respawn and direct attack use shared server calculations. No changes to skill critical exclusions. Restore decodes inventory and quality before exact cap validation. Catalog includes common secondary attribute values; snapshot includes aggregate `equipmentAffixes`; existing `statTraining.criticalChance` is total. Minimal item descriptions display quality-adjusted attributes. No new item IDs.

Migration 032 enforces training plus hard gear envelope; exact cap derived from validated gear on server. Historical migration 030 is guarded because AccountStore replays migrations on startup: re-applying training-only limits would reject valid gear-boosted persisted resources. Use paired server/client, backup DB before upgrade. PostgreSQL restart test supplied but not run. No actual PostgreSQL or Godot engine available.

Evidence: Java 21 compiled all sources and 57 test classes; 168 PASS lines. 11 prior offline suites (47 PASS) and new static contract (2 PASS); 3 guest TCP scenarios across races (buy, equip, recover, resume, remove, re-equip). Guest resume is in-memory, not a database restart. See docs/evidence/content04b. New tests: EquipmentAffixesTest, EquipmentAffixesPostgresGate --isolated-db, tests/equipment_affixes.py, tests/equipment_affix_contracts.py. Next 04B.2: glove tier progression, eligible PvE loot and further quality/affix diversity. Penetration and set bonuses not yet implemented.
