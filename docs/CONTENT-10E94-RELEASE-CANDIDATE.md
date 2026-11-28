# CONTENT-10E9.4 — Release candidate verification

Base 10E9.3. Scope frozen, 64 default / 128 experimental, not production-approved. No gameplay, wire protocol, database schema or client changes. The only Java production edit is diagnostic window sequencing in LoopMetrics.

## Changes
- Diagnostic windows carry monotonically increasing `seq` beginning at 1. Strict gate requires contiguous ordered windows and correctly ordered final markers. Old logs without sequence remain readable by the summary tool but cannot pass the new gate.
- Reject malformed, negative, nonfinite, duplicate numeric fields, fractional or inconsistent timing counts, impossible timing averages, inconsistent latency distributions, snapshot totals and combat ledgers. These are evidence consistency checks, not cryptographic attestation.
- Both workload clients measure the trailing snapshot gap. Mixed test strips inherited health-file path and kills/reaps the test JVM on shutdown timeout, failing rather than accepting incomplete logs.
- CI now applies strict operation gate to the regular 64-player active combat test and manual 128-player five-minute mixed run, in addition to the existing 30-minute matrix. No threshold relaxation.

## Local evidence (Java 21, loopback Guest)
- 95/95 Java test classes, 265 PASS lines. Gate regression passed, including 12 additional malformed/duplicate/inconsistent cases. YAML parses.
- Sustained combat 64: 15.17 s, all 64 landed hits, 288 hits/72 kills, 3456/3456 PONG, 9728 snapshots, exact rewards. Tick max 2.601 ms, broadcast max 30.764 ms, P99 72.319 ms, snapshot gap 132.340 ms. Strict gate PASS.
- Mixed 128: 15.07 s, 3584/3584 PONG, 384 buys + 384 sells, 12 HIT messages, 19328 snapshots, exact balances. Tick max 20.399 ms, broadcast max 36.552 ms, P99 15.264 ms, snapshot gap 145.124 ms. Strict gate PASS.
- These separate short workloads are not an endurance comparison or a proof of production stability. See raw logs and JSON under docs/evidence/content10e94/.

## Remaining release blockers — do not promote
1. Run `.github/workflows/progression-acceptance.yml` manual 30-minute matrix (both workloads, 64/128) on the same commit. All four strict gates must pass; no inference from old logs.
2. Run `.github/workflows/boss-runtime-acceptance.yml` actual Godot and disposable PostgreSQL gates (including backup/restore and restart). Neither binary nor JDBC driver is available in this local environment. Account-mode sustained DB load still needs verification; Guest load cannot substitute.
3. Measure target hardware, validate recovery, verify public transport security (no TLS in current raw protocol), and manually review client gameplay. Server remains loopback-only. No assurance of leak-free multi-hour operation.

Do not expand gameplay or raise default capacity on the basis of this candidate.
