# CONTENT-10E9.5 — Final stability sign-off candidate

Base: CONTENT-10E9.4. Scope frozen. This is a **local development release candidate**, not a production sign-off. Default 64 users; 128 remains experimental. No gameplay, network protocol, Java production, client or SQL changes. No TLS; game listener remains loopback-only.

## What changed
- Added `tests/account_load_postgres.py`: disposable real account-mode acceptance (64 default, 128 experimental). Fresh accounts, all three races, registration paced in pairs to respect two auth slots, keepalive for early logins, no SQL fixture or injected resources. Actual TCP tutorial/side quest, harvest, buy/sell, alternating zone writes with PING, exact ledger for each account, graceful shutdown while clients online, fresh login to verify every ledger, repeated reward rejected. Measures P99 PING and maximum snapshot gap during workload and tick/broadcast budgets over the first process. Requires explicitly opted-in loopback database `mmorpg_test` and role `mmorpg_test`, JDBC jar, password. Creates unique test accounts, leaves them in disposable DB. No secret/account credentials printed by the script. Do not point it at real player data.
- Added policy regression and separate Guest-only TCP action smoke. The latter replaces authentication only inside the test, does not prove PostgreSQL persistence. Added real 64-account 60-second gate to PostgreSQL CI and Guest smoke/policy to progression CI. CI not executed remotely.

## Evidence in this package
- All 95 Java test classes passed, 265 PASS lines (`java.log`).
- Guest 128 mixed load 60.42 seconds: 14336/14336 PONG; 1472 buys + 1472 sells; 77312 snapshots; exact balances; 12 HIT events (not sustained combat); tick max 15.456 ms, broadcast max 63.471 ms, P99 PING 21.856 ms, max snapshot gap 154.270 ms. Strict 60-second gate PASS.
- Guest action smoke: six characters across three races, 18 zone writes, six buys and six sells, 18/18 PONG, exact ledger (Guest only; no restart verification).
- Account safety and ledger regression PASS; real account gate invocation NOT RUN (missing PostgreSQL and JDBC). Godot missing. See `docs/evidence/content10e95/`.

## Run the remaining gates (same code revision and target environment)
1. On disposable PostgreSQL, configure `MMORPG_DB_URL=jdbc:postgresql://127.0.0.1:5432/mmorpg_test`, `MMORPG_DB_USER=mmorpg_test`, `MMORPG_DB_PASSWORD`, `MMORPG_JDBC_JAR`. `python3 tests/account_load_postgres.py --isolated-db --players 64 --seconds 60 --logs runtime-evidence/account-load`. Run with `--seconds 1800` for sustained account writes, and 128 only as an experimental additional test. Run existing PostgreSQL restart/failure/backup restore jobs. Neither Guest smoke nor policy tests substitute for this.
2. Run `progression-acceptance.yml` manual 30-minute matrix; all four strict gates on the same revision. Test 64 on target hardware before considering production; 128 is not the supported default.
3. Run `boss-runtime-acceptance.yml` real Godot and PostgreSQL jobs, including manual two-client review. Verify backup and restore into an isolated database. No production data.
4. Review public transport security before changing the loopback binding. No plaintext credentials over public networks; current client/server do not implement TLS. Database writes remain synchronous under the simulation lock. These are explicit deployment blockers, not accepted risks.

Do not add new gameplay or increase default capacity to compensate for missing evidence. No further speculative optimization is required unless a gate exposes a real failure. A local Guest pass is not approval for public production.
