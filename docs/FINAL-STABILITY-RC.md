# Final Stability RC — scope frozen

Base: CONTENT-10E9.5. No production Java, Godot client, gameplay, protocol or SQL changes. Default 64, 128 experimental. Keep loopback binding. Not approved for production.

## New evidence
- Actual local 64-Guest sustained combat: 60.17 seconds, 64/64 fighters with hits, 1056 hits, 264 kills, 13760/13760 PONG, 38467 snapshots, exact reward ledger. Strict operation gate PASS: tick max 3.022 ms, broadcast max 11.053 ms, P99 16.097 ms, max snapshot gap 140.230 ms, no budget overruns. See `docs/evidence/final-signoff/combat64*`.
- Four new Python sign-off policy tests passed (mocked subprocess outcomes; not runtime evidence). Existing operation and account policy regressions passed. Java 95/95, 265 PASS and 128-Guest mixed 60-second results are inherited from 10E9.5; Java unchanged, not rerun in this turn.
- PostgreSQL, JDBC and Godot unavailable here. New preflight returns nonzero and marks missing prerequisites BLOCKED, remaining workloads NOT_RUN. No actual 30-minute run or remote workflow execution.

## One local entry point
From the project root, first run (new evidence directory required):

```
python scripts/final_signoff.py --logs runtime-evidence/preflight
```

Preflight deliberately returns 1 (not an acceptance run), writes `signoff.json`, does not run workloads or write any database. Install JDK 21, Python 3, Godot 4, PostgreSQL 16, PostgreSQL JDBC and command-line utilities as described in README. Use a disposable DB named `mmorpg_test`, role `mmorpg_test`, and configure the four `MMORPG_DB_*`/`MMORPG_JDBC_JAR` variables per `docs/CONTENT-10E95-FINAL-SIGNOFF.md`. The restore drill needs the disposable role to be able to create its isolated restore database. Never use real player data. Stop existing local server first. On Linux/WSL run:

```
python scripts/final_signoff.py --execute --isolated-db --godot /path/to/godot4 --logs runtime-evidence/full-signoff
```

Runs sequentially, including four 30-minute Guest runs and one 30-minute account-mode run, so total time is over 2.5 hours. Each run has separate logs, source fingerprint before/after and an incomplete marker until all gates finish. A nonzero child exit or unavailable prerequisite blocks acceptance. The runner does not implement public TLS or replace human review, and always leaves `production_approved` false. POSIX recovery gate is blocked on native Windows; use Linux/WSL for it. Run on representative target hardware. A CI workflow-dispatch now also includes 64-account 30-minute endurance after the short account and restore gates. CI still needs to be run by the repository owner; no remote run claimed.

## Release blockers
30-minute Guest workloads, real PostgreSQL account load/restart/backup/restore, real Godot headless plus manual two-client review, target hardware capacity validation, TLS/public transport security. No additional speculative optimization or feature work. Fix only proven failures; do not claim production acceptance until resolved.
