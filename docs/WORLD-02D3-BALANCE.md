# WORLD-02D.3 — Progression balance candidate

## Scope
The old frontier ecology differentiated HP, damage, respawn and AI but awarded the same currency for scouts, hunters and guards. This increment makes currency rewards role-based on the server, equally for all three races. No changes to mob HP, combat skills, race identity, quest payouts, loot, respawn, prices, map gates or SQL. Trial values, not production balance.

| Region/role | HP | Power | Potential | Gold |
|---|---:|---:|---:|---:|
| Beginner ordinary | 45 | 10 | 5 | 3 |
| Advanced ordinary | 75 | 15 | 8 | 5 |
| Advanced elite | 120 | 25 | 12 | 9 |
| Frontier scout | 75 | 15 | 8 | 5 |
| Frontier hunter | 85 | 19 | 10 | 6 |
| Frontier guard | 105 | 23 | 12 | 8 |
| Frontier elite | 120 | 30 | 16 | 11 |

Five-spawn clear (two scouts, one hunter, guard and elite) increases the currency yield from 85/44/29 to 102/54/35. This is a per-clear comparison, not farming yield per hour. Terrain, time to reach targets, death, gear, KI usage, respawn and race-specific skills affect real throughput. All three races have identical nominal currency per equivalent role but not necessarily identical real-world clear times. No tuning to damage/healing/cooldowns without representative playtests. Boss fixed contribution pool and quest claim values are unchanged.

## Currency cap and event
Ordinary mob reward increments clamp each field independently to Java/PostgreSQL signed INTEGER maximum (2,147,483,647). At cap, excess is discarded and kill/quest progress still advances. One-time quest claims retain their existing all-or-nothing limit policy. Currency mutations remain before persistence and success notification remains after successful persistence. Player and companion damage use the same kill path. `MOB_REWARD` reports actual increments for frontier kills or capped legacy kills; ordinary uncapped legacy events are unchanged. Use matched client/server. No migration.

## Verification
- `javac -encoding UTF-8 -d <build> server/src/*.java tests/*.java`; run every `*Test` class.
- `python tests/assets.py`; static checks, not Godot runtime.
- `python tests/combat_reward.py` (fixture seeds entry and low HP to exercise reward protocol and cap; no representative gameplay timing).
- `python tests/frontier_quests.py`, `python tests/frontier_boss.py` (regressions).
- Logs in `docs/evidence/world02d3/`.
- Real Godot and PostgreSQL runtime gates remain NOT RUN. Next: WORLD-02E multiplayer profiling/optimization on development candidate, and eventual real runtime/playtest approval before release.
