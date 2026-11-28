# CONTENT-10E6.2 — Connection admission and measured mixed-load acceptance

## Scope
Default capacity remains 64; 128 is experimental. No gameplay, wire, client, migration or persistence design changes. Isolate a per-connection socket configuration failure so it cannot escape the listener loop. A genuine listening-socket failure still terminates the process and must be addressed by operational supervision; this is not automatic server recovery.

## Changes and repeatable gates
- `Main.prepareAcceptedSocket`: catches an IOException while enabling TCP_NODELAY, closes only the affected socket and resumes accepting clients. `SocketAdmissionFailureTest` uses deterministic simulated SocketException and a healthy socket; it is not a proof that every OS-level accept failure is survivable.
- `tests/mixed_load.py`: records per-request PING/PONG round-trip samples, nearest-rank P50/P95/P99, maximum RTT, maximum inter-snapshot gap, and minimum snapshots over clients. It rejects unsolicited PONG, reader exit, 5s snapshot stagnation, inaccurate currency/items, and server exception traces. The 5s liveness threshold is a functional test ceiling, not an acceptable production latency target. A test-only harness seeds initial player state; all subsequent commands use real loopback TCP, no PostgreSQL or Godot. Movement and hit checks prove some live combat and movement, not continuous combat by every participant. Shop zone transitions checked; fighters may return to home after death.
- `tests/summarize_load.py`: aggregates complete five-second server windows, scheduler duration/lateness, heap and GC pause logs; reports functional pass separately from budget violations. It omits incomplete final window and samples heap rather than measuring all allocations. Its own test checks weighted aggregation, incomplete evidence, percentile and error handling. CI manual five-minute job also uploads the JSON summary.

## Run
```
mkdir -p runtime-evidence
python3 tests/mixed_load.py --players 128 --seconds 300 --server-log runtime-evidence/mixed-server.log | tee runtime-evidence/mixed.log
python3 tests/summarize_load.py runtime-evidence/mixed-server.log runtime-evidence/mixed.log
```
Use `set -o pipefail` when running via a shell pipeline. For a longer isolated guest test choose `--seconds 1800`. Run on target hardware with no competing benchmarks. Real authenticated load and fault recovery require a disposable PostgreSQL service and JDBC driver; Godot runtime remains separate. Remote CI is not executed here.

## Local acceptance (measured)
- Java 21 compilation and 89/89 test classes, 254 PASS lines. Python summary/percentile test passed. Socket setup failure simulated; no real OS accept fault injected.
- 20.44s mixed test: 128 clients, 4,864/4,864 PONG, 512 buys + 512 sells, 26,193 snapshots, 12 HIT messages, exact shop balances; P99 RTT 36.906 ms.
- Full 300.19s mixed Guest gate: exit 0; 128 clients, 71,168/71,168 PONG, 7,168 buys + 7,168 sells, 384,256 snapshots, minimum 3,002 per peer, 12 HIT messages; exact balances. RTT P50 2.418 ms, P95 5.068 ms, P99 25.792 ms, max 74.384 ms; max inter-snapshot gap 154.625 ms. No server exception traces. Combat was limited (12 hit messages); not sustained combat with all 128 players.
- 59 complete metric windows / 295.99s: 5,921 ticks, max 12.506ms, zero tick execution >50ms, three scheduler-late periods; 2,961 broadcast scheduler calls, one skipped and one >100ms (max 179.816ms). Weighted mean broadcast 4.902ms. Functional load gate passed; strict latency budget not fully satisfied.
- Sampled heap peak 59,450,448 bytes; 528 GC pauses totaling 811.761ms, max 10.222ms, post-GC heap max 11 MiB and last 9 MiB. 12 manual process samples from elapsed 72–291s: RSS 219,384–220,132 KiB, 158 OS threads; CPU percentage is lifetime average, not peak. No evidence of sustained heap growth in this workload, not a leak-free guarantee.
- Compared to original 10E6 archive: only Main.java changed among 65 server source files; 42 DB and 197 client files unchanged. No new dependencies or migrations.
- Raw logs, exit statuses, summaries and process samples under `docs/evidence/content10e62/`. 30-minute or longer, sustained crowded combat, DB-backed mixed workload, real DB fault recovery, Godot and remote CI remain open. Default capacity stays 64. Next: CONTENT-10E7 recovery under process/DB failure; retain remaining performance and integration gates for 10E8.
