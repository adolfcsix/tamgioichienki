# CONTENT-02C — Advanced offensive skills (development candidate)

Base: 02B2. Workbook reference: Namếc/Makankosappo and Xayda/Cadić liên hoàn chưởng. All numbers are local trial balance, not official NRO values. No new visual or audio assets. The exact workbook and reference JSON remain unchanged.

* Xuyên linh (10, Lục giới): 28 KI, 230px, 48 base damage, 700ms charge, 9s cooldown. Single target; no piercing through terrain or multiple enemies yet.
* Tinh liên kích (11, Tinh giới): 32 KI, 190px, 54 total base damage, 300ms windup, three hits 250ms apart, 10s cooldown. Integer damage splits without loss. Stops on target death, invalid range/LOS or room/target life change; never retargets.
* Learn at mentor/trainer: quest >=2, signature >=1, power >=80, 40 potential, race-specific, rank one. No duplicate charge. Server reserves KI and cooldown at cast acceptance, persists before ack; interruption does not refund. Damage is locked at acceptance, reuses Main.hit for rewards. Both require stationary grounded player and clear line of sight; movement/jump, loss of HP from mobs, death, room travel, and disconnect cancel. No global time stop; other players remain independent. No PvP. No new skill ranks.
* Migration 028 adds learned mask and independent absolute cooldowns. The pending cast is ephemeral; never resumed. Minimal client reuses advanced page and key 7, ordinary energy FX envelope; unique animation and hotbar work deferred. Use matched client/server.
* Run `javac -encoding UTF-8 -d build server/src/*.java tests/*.java`, `java -cp build OffensiveSkillsTest`, `python tests/offensive_skills.py`. Optional isolated PostgreSQL gate: `java -cp build:<JDBC_JAR> OffensiveSkillsPostgresGate --isolated-db`. Logs in evidence/content02c. Godot and PostgreSQL acceptance remain separate.
* Next CONTENT-02D: bounded summon lifecycle and HP-cost damage buff; no cosmetic expansion until gameplay framework is complete.
