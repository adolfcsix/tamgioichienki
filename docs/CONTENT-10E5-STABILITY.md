# CONTENT-10E5 — PostgreSQL transaction containment

Scope: bounded JDBC calls and fail-closed account sessions; no gameplay, wire format, migration or player-cap changes. Default 64 players, experimental 128 remains unchanged.

## Runtime policy

- Connection defaults: 5 s connect, 3 s socket, 1 s cancel-signal timeout, TCP keepalive. URL options may override driver defaults; after connection the JDBC network timeout is set to 3 s. Runtime prepared statements have 2 s query timeout, PostgreSQL session statement_timeout 2 s, lock_timeout 750 ms, idle_in_transaction_session_timeout 10 s. Session settings apply after migration. These are per-operation safeguards, not a hard upper bound on a whole transaction or game tick.
- Registration and multi-character payout share one explicit transaction helper. Only a locally detected optimistic version conflict is recoverable after successful rollback and reset. Unexpected SQL/runtime errors conservatively fence the repository. If rollback fails, never switch auto-commit back on. If COMMIT fails or its response is lost, never retry or replay the payout.
- While fenced, new reads/writes and login/resume are refused. On the next tick or command, authenticated sessions are closed without a second save; suspended account tokens are invalidated. Existing advisory lock behavior remains, no auto reconnect and no guest fallback. This intentionally sacrifices service availability for durable data integrity. A committed transaction with a lost acknowledgment may be present after restart; uncommitted actions and unsaved movement may be lost. No promise of zero data loss.
- Synchronous persistence still runs under the simulation lock. A slow query or multi-row transaction can delay ticks for seconds. Full asynchronous isolation, recovery without restart, high-availability DB, durable transaction receipts and load with real DB are not implemented.

## Recovery runbook

1. Check database connectivity, locks, disk, and PostgreSQL logs. Do not start a second game instance against the same DB or bypass the advisory lock.
2. Stop the fenced game server. Keep the existing database volume; never run `docker compose down -v` against live data. Inspect ambiguous transactions via persisted character state, version and DB logs; do not blindly replay rewards.
3. Once the DB is healthy, start the game server normally with configured credentials. It must reacquire advisory ownership before accepting authenticated users. Old resume tokens are invalid; players must log in again and reload committed state.
4. Run the lock/failure and progression gates on a separate disposable DB before production rollout. A real DB outage drill, commit-response-loss drill, prolonged real DB load and Godot smoke remain required.

## Acceptance evidence

- Java 21: production and test compilation succeeded; 87 Java test classes executed successfully (86 in regression + DatabaseFenceTest separately), 252 PASS lines total. The 5 new PASS groups are deterministic fault injection, not PostgreSQL integration.
- `DbSafetyTest`: normal transaction, timeout setting, conflict rollback/retry of a new transaction, failed rollback without auto-commit restoration, ambiguous commit with no replay, reset and query failures.
- `DatabaseFenceTest`: injected JDBC write timeout using actual AccountStore/Main paths; two live account sessions evicted, suspended token invalidated, new login/resume refused, only one attempted write. The mock does not emulate PostgreSQL locking or commit durability.
- Guest TCP Boss regression: 64 connections, 1,920 PONG, ten eligible payouts, no duplicated payout, 15.06 seconds; observed broadcast max 174.774 ms. Not a DB workload, not a performance improvement claim.
- `tests/database_failure_postgres.py --isolated-db`: NOT RUN (credentials/JDBC/service absent). New real PostgreSQL gate exercises row-lock timeout, session eviction and restart/reload. Added to existing postgres CI job; CI not executed here. Godot not run.
- Evidence: `docs/evidence/content10e5/`.

## Next: CONTENT-10E6

Longer mixed-activity load, allocation/GC profiling, latency budgets, authenticated PostgreSQL load and outage drills; evaluate removing persistence I/O from the simulation lock only with an ordered, bounded, durable acknowledgment design. No capacity increase before measured acceptance.
