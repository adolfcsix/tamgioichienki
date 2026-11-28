# CONTENT-10E7 — Shutdown and recovery

## Scope
No gameplay, protocol, client or database migration changes. Default 64 players; 128 remains experimental.

On JVM SIGTERM/normal listener exit, the server stops admission, closes the listener, stops future periodic work without interrupting a running JDBC call, and waits for the simulation lock. Commands, tick and broadcast check the stop flag. In-flight operations already inside the lock can finish. Authentication already in progress cannot publish a new session after the stop flag. A single batch transaction checkpoints active authenticated characters with optimistic version checks. Disconnected players use the existing disconnect checkpoint; Guest and suspended sessions are not written again. If a batch fails, it is not replayed; affected in-memory state is discarded. All peers and pending queues are closed, suspended tokens cleared, and the owned JDBC connection closed. The JVM hook and normal exit share an idempotent shutdown routine. Logs distinguish `SHUTDOWN_COMPLETE checkpoint=OK` and `checkpoint=FAILED`; OK in Guest mode does not imply durable data.

## Recovery limitations and operating procedure
- Stop on Linux with SIGTERM (or JVM-supported normal shutdown). Do not use SIGKILL for planned maintenance. Allow the hook to finish and check logs before restarting. No hard end-to-end shutdown deadline is imposed; active JDBC work and the final batch can delay shutdown. No automatic process supervisor or automatic DB reconnect is introduced.
- If the checkpoint fails, do not replay the batch. Restore DB availability, verify the prior process is gone and the advisory lock is released, restart, and have players log in again. Last committed database state is authoritative; a failed checkpoint may lose recent uncommitted movement/HP/KI. An uncertain COMMIT must be inspected, not repeated.
- SIGKILL/power loss bypasses the shutdown hook. Existing committed transaction guarantees apply, but transient world state (mobs, parties, instances, drops, Guest progress, and resume tokens) is not durable. No guarantee of zero data loss or global exactly-once semantics across crashes is claimed.
- PostgreSQL actual outage/restart, Godot, 30-minute load, and automatic operational recovery remain open.

## Evidence
Java 21: 90/90 test classes, 257 PASS lines. ShutdownRecoveryTest uses a fault-injected JDBC driver: successful two-account batch, lost COMMIT response, optimistic version conflict, no duplicate saves, closed listener/clock/DB and cleared sessions. This is not a real PostgreSQL test.

TCP `python3 tests/shutdown_recovery.py`: 64 logged-in Guest clients and eight pending sockets; SIGTERM, one shutdown, EOF, restart same port, old token rejection. `python3 tests/combat_load.py`: 64 guest clients, 1920 PONG, 10 eligible Boss rewards, no duplicates. Broadcast peak 146.305 ms; not production acceptance.

New gate `python3 tests/shutdown_postgres.py --isolated-db`: SIGKILL after acknowledged quest reward, restart, stale token and replay rejection, SIGTERM final position checkpoint. Not run locally (no DB credentials/driver). Workflows updated but not run remotely. See `docs/evidence/content10e7/`.
