# Local Guest playtest — RC6 launcher update (scope frozen)

This is RC6 with a disposable local launcher, not a new gameplay build or release approval. The manual Windows instructions required a user to unset database/heartbeat variables and launch/stop two processes separately. The new Python entry point automates that flow, with a fresh log directory and isolated temporary client/build/user-data directories. It does not alter the source, existing save/config files, DB credentials or existing server. It uses the existing loopback-only port 19190 and normal default capacity 64. No account persistence in Guest mode.

## Windows playtest

Install Python 3.10+ (3.12 recommended), JDK 21, and Godot 4 Standard (4.4.1 is the CI target). Extract the archive to its own folder. Open PowerShell in `mmorpg-foundation` and run, replacing the Godot path with your actual executable:

```powershell
python scripts/playtest_local.py --godot "C:\Godot\Godot_v4.4.1-stable_win64.exe" --logs runtime-evidence/local-01
```

If Godot is already on PATH, `--godot` can be omitted. The launcher checks JDK/Godot versions and that port 19190 is free, compiles Java and imports Godot in a temporary copy, starts the Guest server, waits for its readiness line, and opens the game window. Choose Guest and a temporary character name. Play normally, then close the window to stop the owned processes. Ctrl+C also stops the owned processes; on Windows process termination is not a durable DB checkpoint, and Guest data is intentionally temporary. No PostgreSQL, JDBC, or Docker required for Guest trial.

Use a new evidence directory for each run (`local-02`, etc.). Keep `compile.log`, `import.log`, `server.log`, and `client.log` (only created for steps reached). If port is occupied, stop your own server manually; the launcher never attempts to attach to it or kill it. If an error occurs, send the relevant log. Inspect client errors and report actual play experience; exit code zero is not signoff. The launcher defaults to one client; use `--clients 2` for two interactive windows. Two-client headless verification remains the separate `verify_runtime.py` gate. Temporary user settings are deleted at exit.

## Scope and acceptance

No production source, client assets, schema or protocol changes. The launcher removes inherited MMORPG database and heartbeat variables and JVM option injection variables; Godot is run with the existing isolated environment helper. Tested on Linux with JDK 21: seven tests, six policy checks plus actual Guest server startup, local TCP connection and clean shutdown with an untouched sentinel heartbeat. Godot executable unavailable: the import/window flow, GUI lifecycle and native Windows operation have NOT been tested. Missing-tool rejection is not a runtime pass.

The complete Godot, PostgreSQL 16/JDBC/restore, four 30-minute Guest workloads and one 30-minute account workload remain open. For full acceptance follow `FINAL-STABILITY-RC2.md`, `ART-10J-ACCEPTANCE.md`, and `PLAYTEST-RC5.md`; TLS and target-device manual review are still required before public release. Do not use a production DB. This local launcher does not approve production.

## Two-client manual playtest

```powershell
python scripts/playtest_local.py --godot "C:\Godot\Godot_v4.4.1-stable_win64.exe" --clients 2 --logs runtime-evidence/local-duo-01
```

The two windows use one loopback Guest server and separate temporary projects and user data roots. Use different names, the same race, and the same zone initially. Arrange the windows manually if needed. Closing one window normally keeps the other session and server running; close both to finish. If a process fails or Ctrl+C is pressed, all processes launched by the tool are stopped. Logs include `compile.log`, `server.log`, `import-1.log`, `import-2.log`, `client-1.log`, and `client-2.log`. The launcher checks both client logs at session end. It does not claim a GUI pass.

Record manual observations (pass/fail/not tested, with log names or screenshots) for:

- Both clients see the other character move in the same map and zone.
- Switching zones hides the other player; returning restores visibility.
- Party invitation, acceptance, departure and leadership operate correctly.
- Movement, skills, equipment, effects and HP are displayed consistently on both windows.
- Close one window and continue playing in the other; close the remaining window and confirm the server ends.

Use a fresh log directory on each run. Guest characters are disposable; this procedure does not test durable account data.

Update evidence: 10 launcher tests (9 policy/mocked cases and one real Java two-client TCP test), 6 environment policy tests, and 4 signoff policy tests passed on Linux. The real test verifies distinct player IDs, shared map snapshots, zone separation, continued PONG after the other socket closes, and owned shutdown. Godot and Windows execution remain untested. The environment helper now removes case-insensitive duplicates of database/heartbeat and user-directory variables before setting isolated paths.
