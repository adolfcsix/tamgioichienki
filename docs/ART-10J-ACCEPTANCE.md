# ART-10J — Integrated art release candidate (scope frozen)

Base: ART-10I. This is a local test candidate, NOT a production release. All production Java, database migrations, client files and third-party source files are unchanged. Changes are limited to acceptance tooling, regression tests, CI configuration and documentation.

## Acceptance procedure

On Linux/WSL with JDK 21, Python 3 and Pillow, from the project root:

```bash
python3 -m pip install Pillow
python3 scripts/verify_art_release.py --logs runtime-evidence/art-10j
python3 scripts/final_signoff.py --logs runtime-evidence/preflight-10j
```

Use a new logs directory for each invocation. The offline runner executes an explicit suite on a disposable copy, requires a zero exit and PASS marker from each child, and checks that regenerated assets match the packaged assets byte-for-byte. It does not certify the engine. The unified sign-off preflight intentionally returns nonzero; inspect the JSON for BLOCKED vs NOT_RUN. The offline gate is now mandatory in the unified sign-off and Godot CI workflow. Full DB and endurance configuration is in `FINAL-STABILITY-RC2.md`; use a disposable DB, never an existing game database. Full signoff requires Linux/WSL for POSIX supervisor tests.

## Local play trial (Windows)

1. Extract into a new directory. Install JDK 21 and Godot 4 Standard (CI is configured for 4.4.1). Verify both Java commands report version 21.
2. Open PowerShell in the project directory, then run:

```powershell
New-Item -ItemType Directory -Force server/build | Out-Null
javac -encoding UTF-8 -d server/build (Get-ChildItem server/src/*.java).FullName
if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
java -cp server/build Main
```

3. In Godot import `client/project.godot`, open it and press F5. Select local Guest trial; use unique names for two clients. Keep the server terminal open. Stop with Ctrl+C when done. No DB or JDBC is needed for Guest mode. Do not set MMORPG_DB_* or use an existing account environment for a Guest trial. Guest progress is in RAM, not durable storage.

## Manual acceptance still required

- Login, race selection, two simultaneous clients; map/zone changes and reconnect.
- Verify landscape HUD at different window sizes and real multi-touch on mobile; no accidental duplicate or stuck actions.
- Inspect all 19 maps, race/form portraits, companion growth and wearable overlays while moving, jumping and casting. Inspect boss/dungeon phase and warning readability, culling and death cleanup.
- Hear combat cues, boss warning, pickups and ambient changes; test mute, focus loss and disconnect. Check no repeated loops or stuck sound.
- Measure actual FPS, frame time, GPU memory and touch responsiveness on target hardware. Headless tests cannot certify these.
- Run actual Godot import/smoke, PostgreSQL 16/JDBC account and backup/restore tests, four 30-minute Guest workloads and one 30-minute account workload. Retain same source fingerprint. CI is configured, not executed here. TLS and public transport remain unresolved; server binds loopback only.

Keep default capacity 64; 128 is an experimental Guest limit, not production capacity. No new gameplay or cosmetic inventory in this checkpoint. If a runtime gate fails, repair that concrete issue and rerun; do not expand the scope.

## Evidence for this exact candidate

Java 97/97, 267 PASS lines; isolated art 36/36, 190 PASS lines, all packaged assets reproduced byte-for-byte; four selected TCP suites, 13 PASS lines. 64 Guest sustained combat 15.03s and experimental 128 Guest mixed 15.16s both pass their strict short-run gates. All 86 literal client file references resolve. See `evidence/art10j/summary.json` and individual logs. Initial failed test evidence retained in `art-initial/`; TCP startup and VFX static checks corrected without production changes. Real Godot/PostgreSQL not run; 30-minute workloads not run.
