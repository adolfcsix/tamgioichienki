# CONTENT-07B.4A — Dungeon difficulty and gear reward

Development candidate. Extends existing 07B.3 instance lifecycle without adding maps, item IDs, SQL schema or art. All numbers below are original trial balance, not official source game stats.

| Field | Normal | Hard |
|---|---:|---:|
| Minimum power (each member) | 160 | 240 |
| Duration (seconds) | 180 | 240 |
| Ordinary mob HP/damage | 75/10 | 120/16 |
| Elite HP/damage | 120/14 | 192/22 |
| Boss HP | 300 | 480 |
| Total effective enemy HP | 720 | 1152 |
| Minimum contribution | 75 | 120 |
| Power pool | 70 | 105 |
| Potential pool | 35 | 55 |
| Gold pool | 30 | 45 |
| Stones per eligible member (capped) | 1 | 2 |
| Additional gear | None | One rare racial tier III piece |

Hard boss: Thạch Tâm Hộ Chủ - Cuồng Nộ. P1 >65% HP: range 65, damage 25, windup 650ms, interval 1600ms, single target. P2 >30% HP: 85, 32, 800ms, 1800ms, area. P3 <=30% HP: 105, 41, 650ms, 1450ms, area. Existing committed cast behavior remains unchanged. Normal values and public encounters preserved. Both difficulties use the same three waves and instance map template.

Hard reward: highest effective damage among eligible surviving participants, ties by lower runtime player ID. Select least-owned racial tier III catalog item across bag and warehouse, ties by lower type ID. If top player has full gear bag, skip gear with explicit event; currency and stones unaffected, no rerouting or queue. New UUID, rare quality, unworn. Persist in the same existing batch as currency; consumed run cannot grant a second reward. This is a new guaranteed source of existing gear, not an exclusive item identity. No new trade, claim, daily lockout, healer credit or persistent run. Repeat runs remain possible; economy requires playtesting.

Protocol: `DUNGEON|START_HARD` alongside legacy `START`. No client-supplied stats or room ID. `canStartHard` outside; `difficulty` NORMAL/HARD inside; per-difficulty `minimumDamage` and duration. `DUNGEON_GEAR|itemId` or `DUNGEON_GEAR_FULL` after ordinary reward event. Existing snapshot gear/qualities authoritative. Party panel geometry remains 440x300; hard control enabled only by server snapshot.

Evidence: `docs/evidence/content07b4a/`. Unit tests assert atomic admission, simultaneous difficulty isolation, waves, boss, fixed pool, eligibility, gear uniqueness, bag capacity, no repeated payout and encoded state. TCP fixtures seed legal stats, then exercise production commands. Godot runtime and PostgreSQL batch transaction unverified in this environment. Exclusive item definitions, repeat-entry balancing and support credit remain next work.
