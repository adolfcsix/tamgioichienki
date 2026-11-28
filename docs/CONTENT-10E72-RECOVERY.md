# CONTENT-10E7.2 — Local watchdog and bounded recovery

No gameplay, protocol, client or database migration change. Keep 64 default, 128 experimental. This is an optional Linux/WSL POSIX supervisor, not a distributed cluster or a production deployment.

## Start (from repository root)

```sh
mkdir -p server/build
javac -encoding UTF-8 -d server/build server/src/*.java
python3 scripts/supervise_server.py -- java -cp server/build Main 19190
```

For an account server configure `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, and `MMORPG_JDBC_JAR` securely as documented in README; replace classpath with `"server/build:$MMORPG_JDBC_JAR"`. Never unset DB settings merely to get a successful restart. Run the direct Java process on native Windows as before; the watchdog is POSIX-only. Listener remains loopback-only.

The watchdog gives every JVM a new private heartbeat path. Heartbeats are published atomically no more than once per second when recent tick and broadcast have completed successfully; DB_FENCED is reported separately. A healthy heartbeat is a simulation liveness signal, not a live DB query or proof of persistence. A failure to write the heartbeat eventually triggers recovery. The heartbeat runs on the scheduler, so slow local disk I/O can affect simulation; use a local filesystem supporting atomic rename. No health endpoint or new network port.

Defaults: 30s startup deadline, 20s heartbeat staleness threshold, 60s graceful shutdown grace, at most 3 restarts per supervisor invocation, exponential delay 2/4/8 seconds capped at 30s. Tune for measured hardware and database shutdown times. On an unexpected exit, stale heartbeat or fenced database, stop the old process first, then restart from committed data; never replay a command or ambiguous transaction. If graceful stop exceeds the grace, SIGKILL is attempted; uncommitted state may be lost. OS-level uninterruptible I/O can still prevent process exit. On intentional SIGINT/SIGTERM to supervisor, do not restart. `STOPPED` means the supervisor stopped the process, not proof of successful checkpoint; inspect `SHUTDOWN_COMPLETE checkpoint=OK` and DB verification. If the supervisor itself is forcibly killed, a detached JVM may survive; use a service manager with cgroup/process-tree control and ensure the old JVM is gone before relaunch. The restart budget does not reset automatically. Exhaustion requires operator intervention. Do not start a second writer against the same database.

## Backup/restore drill (not run locally)

Use PostgreSQL client tools matching server major version. Configure libpq connection using PGHOST, PGPORT, PGUSER, PGDATABASE, and a protected password file, not a password in shell history. Stop admissions and terminate the supervisor normally; inspect the checkpoint result. Use a secure backup location with adequate space and restricted permissions. Do not overwrite the only copy or restore over a live database. Example on POSIX:

```sh
umask 077
mkdir -p backups
backup="backups/mmorpg-$(date -u +%Y%m%dT%H%M%SZ).dump"
pg_dump --format=custom --file="$backup" && pg_restore --list "$backup" > "$backup.list" && sha256sum "$backup" > "$backup.sha256"
```

Copy the dump and checksum to a separate secure storage location; list and checksum checks alone are NOT restore tests. Restore only to a newly created empty isolated database, after checking that the destination is not the live database:

```sh
sha256sum -c "$backup.sha256"
# Choose a fresh isolated name and create it with the intended test owner first.
pg_restore --exit-on-error --single-transaction --no-owner --no-privileges --dbname=mmorpg_restore_test "$backup"
psql --dbname=mmorpg_restore_test -v ON_ERROR_STOP=1 -c 'SELECT count(*) FROM characters;'
```

Verify account and character counts, sample UUID inventories, gold, quest state, achievements and version against the backup-time records. Start the isolated game server, validate login and persistence using disposable credentials, then stop it. Run `tests/shutdown_postgres.py --isolated-db` and the existing real database gates separately. Never use a production dump with public/shared test systems. No backup retention automation or point-in-time recovery is configured; RPO/RTO remain unmeasured. No actual DB, dump, restore, or Godot execution in this environment.

## Evidence
See `docs/evidence/content10e72/`. CI adds the supervisor recovery test. Previous 5-minute 128-Guest evidence remains historical; 30-minute sustained load and PostgreSQL-backed load remain open. The supervisor is not proof of high availability.

Local Java: 91/91 test classes, 258 PASS lines. Supervisor: 3 PASS groups (Guest JVM SIGKILL/restart with 64 concurrent logins and PONG; stalled fake worker and bounded forced stop; simulated DB fence). First attempt at concurrent-login test failed; after moving stale-token probe after the 64 concurrent login wave and keeping 64 sessions open through a barrier, rerun passed. Cause of initial rejection was not independently isolated. See evidence logs. PostgreSQL, pg_dump, pg_restore and Godot are unavailable locally.
