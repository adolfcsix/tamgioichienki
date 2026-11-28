# CONTENT-04B.2 — Gloves and additive PvE loot
Original trial balance, gameplay first. No art changes. IDs 24 (universal tier II, power 60, +7 attack, 40 gold), 25–27 (race tier III, power 160, +10/+10/+11 attack, 95 gold). Legacy ID 2 remains in its UUID inventory. Advanced gloves are UUID gear in the existing 12-piece equipment bag, with slot 2; all wear routes and restore reject a legacy/advanced double equip. Refine, quality, sale and vault use the existing UUID path. No schema migration; legacy stack count and `gloveEquipped` still describe ID 2 only. Appearance bit zero unchanged. Client shop and comparison include the new entries and reuse glove icon.

Extra loot (one item at most, uniform selection among 5 slots, based on owner power after confirmed reward):
- Starting zones unchanged.
- Advanced normal mob: power >=60, 8% chance of common tier II.
- Advanced elite: power >=60, 25% chance of rare tier II; frontier elite at power >=160 upgrades the first 15 percentage points to rare tier III.
- Boss: power >=160, 50% chance of exceptional tier III; goes to the top eligible contributor using existing ownership. Current boss is in map 9 only, including eligible visitors. All guaranteed old drops retained, subject to existing room cap and TTL.
- Tier III item race is reward owner's race, not the map's race. Existing owner-only pickup, persisted UUID allocation, room limit, expiry and replay prevention apply. No client-controlled loot RNG. No pity counter, separate loot persistence, or penetration implementation.

Validation: 58 Java test classes / 171 PASS groups; 12 Python offline suites / 49 PASS; 3 TCP guest scenarios using deterministic seeded loot (not live boss death); real Java command and deterministic spawn path cover owner, quality and duplicate pickup. No PostgreSQL restart, Godot runtime or long load test in this increment. See docs/evidence/content04b2. Next: CONTENT-04C refinement and set bonuses; armor penetration remains backlog. No visual redesign.
