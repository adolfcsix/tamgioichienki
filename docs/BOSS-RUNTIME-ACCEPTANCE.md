# BOSS-02C.5 — Runtime acceptance handoff

## Automated gates on GitHub

Upload the **contents** of `mmorpg-foundation/` (including `.github/`) to the repository root. In Actions, run **BOSS-02C runtime acceptance** for the candidate commit. Both independent jobs must be green for the same commit SHA. No production credentials are required: the database is a disposable PostgreSQL 16 service with runner-local dynamic port and test-only credentials. Never reuse these credentials outside CI. Godot is pinned to 4.4.1, JDK to major 21, and JDBC comes from the runner's Ubuntu package repository. Workflow and versions are proposed and have not yet been executed on GitHub.

Download both SHA-labelled log artifacts. Check Godot import, isolated boss state test, two-client smoke, PostgreSQL batch rollback/commit/replay, and account/item persistence regression. Failure, skipped or missing output is not acceptance. Do not mark release complete solely from a workflow badge or an earlier SHA. No external deployment or publishing is performed.

## Local Windows alternative (PowerShell)

Install JDK 21, Python 3, Godot 4, Docker Desktop (running), and PostgreSQL JDBC driver. Open the project root. Use a new disposable DB, not an existing game DB. If port 5432 is occupied, do not start the command or stop somebody else's database; use CI or adjust the isolated port and URL consistently.

```powershell
$project = 'mmorpg-boss-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$env:MMORPG_DB_PASSWORD = [guid]::NewGuid().ToString('N')
docker compose -p $project up -d --wait
if ($LASTEXITCODE -ne 0) { throw 'Disposable database startup failed' }
$env:MMORPG_DB_URL = 'jdbc:postgresql://127.0.0.1:5432/mmorpg'
$env:MMORPG_DB_USER = 'mmorpg'
$env:MMORPG_JDBC_JAR = 'C:\path\to\postgresql.jar'
python scripts/verify_boss_release.py --godot 'C:\path\to\Godot_v4.4.1-stable_win64_console.exe' --isolated-db
if ($LASTEXITCODE -ne 0) { throw 'Boss acceptance not passed' }
```

Use a fresh Compose project/database on each run. After saving evidence, `docker compose -p $project down` stops the isolated service but preserves its volume. Remove that volume manually only if it is verified disposable; no automatic deletion. The password generated above will not match a previous persistent volume's initialized credentials. Use a fresh unique project name if repeating. The wrapper now requires Godot, PostgreSQL Boss transaction checks and the full PostgreSQL persistence regression to succeed. Manual visual review is still separate.

## Manual visual acceptance (two real Godot clients, matching server/client build)

Use separate accounts or guest sessions. Enter Hẻm Gió, zone 2. Record video/screenshots with commit SHA and OS/Godot version. No manual check is marked complete here.

| ID | Scenario | Required result |
|---|---|---|
| V01 | Boss above 120 HP, one target | Directional warning and hit spark at contact; only intended victim takes damage. |
| V02 | Cross 120 HP during an existing cast | Existing cast completes with its original rules; subsequent cast uses phase 2. |
| V03 | Phase 2, two clients inside radius | Same warning origin, one damage event per eligible player, same visual direction and impact center. |
| V04 | Dodge outside radius or behind solid obstacle | No damage where the server excludes the target; effect not attached to moving Boss. |
| V05 | Second player joins during warning/recovery | Correct committed origin and remaining time; no replay of an expired effect. |
| V06 | Boss killed in windup, change zone | No phantom strike, no lingering Boss effect in new zone. |
| V07 | Kill Boss with two qualifying contributors | One reward allocation, one loot owner; reconnect does not double award. |
| V08 | Keyboard and touch; 640x360 and wider viewport | Warnings remain visible, controls responsive, no major clipping or visual stutter. |

## Release decision

Current status: **BLOCKED / CI NOT RUN / manual review NOT RUN**. Do not move to WORLD-02 implementation until both runtime jobs and visual checks are accepted. Existing server, client, assets and migrations are unchanged in this increment.
