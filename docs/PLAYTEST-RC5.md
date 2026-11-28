# Playtest RC5 — isolated runtime acceptance

Base: Playtest RC4. Scope frozen. No changes to client, gameplay, Java server, database or third-party files. This is a release-tooling correction, not an engine or production sign-off.

## Corrections
- Godot subprocesses now get temporary HOME, USERPROFILE, XDG data/config/cache/state, APPDATA and LOCALAPPDATA roots, inside the same disposable directory as the source copy. Database/heartbeat variables are stripped. The goal is to avoid reading or overwriting a real player's `user://visual_preferences.cfg` during import or smoke. Linux/WSL is the supported full acceptance environment; actual engine handling of Windows user folders is not verified here.
- Two-client smoke now requires all 36 exact marker lines rather than 28 substring matches. Eight previously non-mandatory markers cover item mapping, native combat, wearable/cosmetic atlases, elite/growth atlases, warehouse and forge UI. Shipped default cosmetic configuration is required for this gate. This does not add new gameplay tests or prove that Godot emits the markers.

## Evidence
Six environment-policy tests and four final-signoff-policy tests pass; Python syntax checks pass. The new policy tests verify original preference sentinel unchanged and reject each of the 36 missing/substring-only markers. Actual `verify_runtime.py` exits 2 (missing Godot). Unified preflight exits 1 as designed; Java/art/Guest gates NOT_RUN and Godot/DB gates BLOCKED (no explicit disposable DB configuration). No new TCP or Java runs; retain historical RC3/RC4 evidence, since production code is unchanged. See `docs/evidence/playtest-rc5/`.

## Next: execute the real gates, not another short Guest run
On Linux/WSL with JDK 21 and Godot 4.4.1 (CI version), from project root:

```bash
python3 scripts/verify_runtime.py --godot /absolute/path/to/godot4
```

For manual Windows Guest trial follow `ART-10J-ACCEPTANCE.md`. Use an isolated local PostgreSQL 16 and JDBC with the instructions in `FINAL-STABILITY-RC2.md`; run the existing 30-minute gates with `final_signoff.py --execute --isolated-db`. Use a new log directory. CI workflows already define these gates, but were not run remotely. Do not substitute a mock policy PASS for a real Godot/DB PASS. Device FPS, visual/touch/audio review, target hardware and TLS remain outstanding. Default capacity 64, experimental 128.
