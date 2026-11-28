# Playtest RC6 — Connection resilience and economy regression evidence

Base: RC5. No production, asset, database, or existing test changes. All original files are byte-identical. Evidence-only package.

## Executed
- JDK 21 compilation of server and Java tests succeeded.
- `python tests/connection_soak.py --players 64 --seconds 65 --server-log ...`: exit 0. Real TCP Guest sessions, using SlowReaderHarness to reduce the slow peer socket buffer to 4096 bytes. Paused reader disconnected by watchdog and recovered the same identity at 5.29s. Six additional reconnects with token rotation/replay rejection, 3900/3900 PONGs, expired token rejected and old name released. Actual duration 65.19s. Clean shutdown; 14 telemetry windows, max tick 5.638 ms, max broadcast 14.670 ms, zero budget overruns. This is a functional soak, not a strict latency gate or 30-minute production test.
- Six TCP regressions executed using one compiled build and independent local server processes: boss_contribution, stat_training, stone_shop, field_daily_contracts, forge_materials, item_quality. All exited 0. Tests use fixture-seeded prerequisites where indicated in their source. Concurrent executions are functional tests only, not latency benchmarks.
- Raw logs and machine-readable results: `docs/evidence/playtest-rc6/`.

## Remaining release gates
Godot, PostgreSQL/JDBC, 30-minute workloads, physical-device review and TLS remain unverified or incomplete. Follow RC5 and ART-10J acceptance instructions. No public release approval. Default 64 players; 128 experimental. No more code changes without a reproducible defect or actual acceptance result.
