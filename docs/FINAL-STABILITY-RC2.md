# Final Stability RC2 — reproducible local acceptance

Base: Final Stability RC. Frozen production scope, loopback only. Default 64, experimental 128. No production Java, client, migrations or gameplay changes. Fixes the release tooling rather than introducing speculative performance changes.

## Changes
- Verify actual java/javac 21 and Godot 4 executable versions. PostgreSQL preflight (explicit `--isolated-db` only) uses psql with read-only transactions, a bounded timeout and disposable database identity; requires PostgreSQL 16 and CREATEDB or superuser for the restore drill. Does not validate JDBC connectivity until real gates run.
- Godot import and smoke tests use an isolated temporary copy of `client/`, so generated UID/import files cannot change the source fingerprint. Original project is left untouched; the temporary copy is deleted afterwards.
- Dedicated `compose.acceptance.yaml` uses port 55432 and separate volume, not the ordinary game database. A fresh test password is required. No default secrets. No automatic deletion of volumes.
- Remove PYTHONOPTIMIZE from child test environments so Python assertion-based gates cannot accidentally be disabled. Include both Compose files in the source fingerprint and run release-policy tests in the unified gate and CI.

## Actual evidence in this release
- Compile Java 21: PASS; all 95 Java test classes rerun, 265 PASS lines.
- 64-Guest TCP combat, 15.14s: 288 hits, 72 kills, 64 fighters with hits, 3456/3456 PONG, 9664 snapshots, exact reward ledger. Strict gate PASS: max tick 4.000 ms, max broadcast 19.506 ms, P99 PING 86.855 ms, max snapshot gap 117.103 ms. No budget overruns. See `evidence/final-rc2/`.
- Seven policy tests passed (four existing signoff tests, three new environment tests). Mocked DB and Godot in those tests; not evidence of real engine or DB behavior.
- PostgreSQL, JDBC, Docker and Godot unavailable here; 30-minute workloads and remote CI NOT RUN. Prior 60-second and five-minute results remain historical evidence only.

## Run on Linux/WSL
Install JDK 21, Python 3, Godot 4, PostgreSQL 16 client tools and PostgreSQL JDBC jar. Docker is optional if an isolated local PostgreSQL 16 instance already exists. Run from the project root. Use a unique new test password, not any actual game/production password. Do not expose either database on public interfaces.

```bash
read -rsp 'Disposable DB password: ' MMORPG_DB_PASSWORD; echo
export MMORPG_DB_PASSWORD
docker compose -p mmorpg-acceptance -f compose.acceptance.yaml up -d --wait
export MMORPG_DB_URL=jdbc:postgresql://127.0.0.1:55432/mmorpg_test
export MMORPG_DB_USER=mmorpg_test
export MMORPG_JDBC_JAR=/absolute/path/to/postgresql.jar
python3 scripts/final_signoff.py --isolated-db --godot /absolute/path/to/godot4 --logs runtime-evidence/preflight-rc2
```

Preflight intentionally returns nonzero. Inspect `signoff.json`: NOT_RUN = prerequisite available but gate not executed; BLOCKED = prerequisite unavailable. Fix missing tools before running. Use fresh evidence directories for each attempt. Run the complete suite (five 30-minute workloads plus other tests):

```bash
python3 scripts/final_signoff.py --execute --isolated-db --godot /absolute/path/to/godot4 --logs runtime-evidence/full-rc2
```

Stop the test database when done (retains its test volume):

```bash
docker compose -p mmorpg-acceptance -f compose.acceptance.yaml stop
```

Docker configuration and commands have not been executed in this environment. Existing local databases must never be reused for acceptance. Use Linux/WSL for POSIX supervisor/recovery tests. If a real gate fails, fix the concrete failure and rerun on a new evidence directory. No production approval until the long endurance gates, real DB/restore, real Godot, manual two-client visual/touch review, representative hardware and TLS/security are addressed.
