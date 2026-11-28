# CONTENT-10E8 — Operational acceptance (partial)

Scope: tests, CI and documentation only. Production Java (66 files), client (197 files) and migrations (42 files) byte-for-byte unchanged from 10E72. Default remains 64, experimental 128. No public deployment.

## Executed gates

Java 21 compile; 91/91 Java classes, 258 PASS lines. Python load summary unit check passed; both new scripts compile. 128 Guest TCP clients, 45.07 seconds, six rooms across three races. Initial legal training and positioning seeded once; actual mobs, attack cooldowns, respawns and rewards unchanged. 960 HIT acknowledgments, 240 ordinary kills, 98 distinct fighters with hits, 19,200/19,200 PONGs, 57,900 snapshots, exact per-character gold/potential/power from reward events. No snapshot gap above five seconds, no unexpected reader exit. This is not a boss endurance, authenticated DB, or full 128-active-hit benchmark. Two broadcast windows exceed 100 ms; tick execution max 20.782 ms, scheduler lateness max 124.746 ms. See raw logs and JSON under docs/evidence/content10e8. No latency SLO claimed.

## Run acceptance

From root (Java 21, Python 3):

```sh
mkdir -p runtime-evidence
python3 tests/sustained_combat.py --players 64 --seconds 60 --server-log runtime-evidence/combat64-server.log
python3 tests/sustained_combat.py --players 128 --seconds 1800 --server-log runtime-evidence/combat128-server.log
python3 tests/mixed_load.py --players 128 --seconds 1800 --server-log runtime-evidence/mixed128-server.log
```

The progression-acceptance workflow now includes a short active combat gate and two independent 30-minute manual jobs. The latter are not executed here. Retain logs and summary separately for each run; a functional pass is not a production latency SLO. The 15-second combat progress threshold and five-second snapshot stall threshold are fixture acceptance checks. Baseline 5-minute mixed Guest test from 10E62 remains historical evidence only.

## Backup drill

The PostgreSQL workflow installs client tools, runs existing persistence/failure/recovery gates and then runs `python3 tests/backup_restore_postgres.py --isolated-db`. The new drill requires exact loopback `mmorpg_test` DB/role, seeded account and character data, and no active writers. Creates a uniquely named fresh DB, never drops source, checks dump readability and checksum, restores in a single transaction, compares sorted digests of all public table rows and source unchanged, and removes only its temporary DB. No row contents or credentials printed; temporary dump removed. It verifies table contents, not sequence state, application login after restore, offsite retention, PITR or production RPO/RTO. In this environment only the missing-config refusal was tested; PostgreSQL/client tools/JDBC/Godot unavailable. Do not point at production.

## Remaining release gates

30-minute mixed and sustained combat; sustained boss/high intensity and DB-backed load; real PostgreSQL migrations, restore and crash recovery; Godot runtime; measured hardware/network capacity, long-term resources, operational latency target, full client journey. CI not executed remotely. No increase in approved capacity. Maintain production code until concrete failure evidence warrants changes.
