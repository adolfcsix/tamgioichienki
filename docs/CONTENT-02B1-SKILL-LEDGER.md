# CONTENT-02B.1 — independent skill ledger (Development Candidate)

Base: Content Expansion 02A. Gameplay foundation before graphics/UI polish. Workbook retained unchanged. No new third-party assets.

## Implemented
- Offensive skill IDs 1 and 2 now have independent absolute ready timestamps; basic attack and shared 600ms action cadence remain unchanged. Active combo blocks other attacks as before. Legacy `skill_ready_at` stays a lower bound until its original deadline expires naturally. Legacy snapshot `skillReadyMs` is the maximum of both timers; matched clients read `boltReadyMs` and `signatureReadyMs` separately.
- Existing support unlock (quest >=2, signature rank >=1) remains the free first rank. Each of heal, shield and regeneration can independently advance to rank 3. No automatic spending. `TRAIN_SUPPORT|id|expectedRank` validates race, living NPC proximity, prerequisite, exact expected rank, cap, power and potential before mutation. Rank 1->2 costs 20 potential, requires 40 power; 2->3 costs 40 potential, requires 80 power. New values are trial balance, not official NRO stats.
- Rank 1/2/3 heal: 35/40/45 HP. Shield absorbs half post-defense damage, total cap 25/30/35 HP over 6s. Regen restores 24/29/34 HP and 25/28/31 KI before cost, capped as before. Costs and cooldowns unchanged. No active shield persistence.
- Migration 026 adds five constrained columns; existing users retain base support effect and existing cooldown. AccountStore SELECT, UPDATE, batch save and CharacterData projection updated together. Client support panel exposes simple upgrade buttons and snapshot rank/price, no new art.

## Gates
- `javac -encoding UTF-8 -d build server/src/*.java tests/*.java`, `java -cp build SkillLedgerTest`, `python tests/skill_ledger.py`. TCP test seeds progression/position in a fixture only, then uses production wire commands and actual socket resume. It is not proof of database durability.
- `java -cp "build:$MMORPG_JDBC_JAR" SkillLedgerPostgresGate --isolated-db` (Windows separator `;`), disposable DB with MMORPG_DB_URL/USER/PASSWORD; not run here. Back up existing DB before migration. Use matched server/client. Godot runtime remains pending.
- Evidence: docs/evidence/content02b1/. Legacy signature test revised to assert same-skill cooldown instead of the removed shared rule.

## Next
02B.2: explicit learning registry for new skills; Chói quang with bounded stun and boss immunity; Bước ảnh with server-owned bounded displacement and collision validation. Neither new mechanic implemented here. Continue 02C charged/piercing & combo, 02D summons/buffs, then character stats and equipment before art/UI.
