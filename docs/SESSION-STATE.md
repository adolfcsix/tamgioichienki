# Current checkpoint — BOSS-02C.4 (candidate, not accepted)
Base: MMORPG_Foundation_Boss_Cast_Presentation.zip


### BOSS-02C.4 — committed hit geometry and release gate
The radial sweep now evaluates distance and solid-terrain occlusion from the exact cast origin already sent to clients. A deterministic regression displaces the boss after windup, checks original victims and excludes a victim near the relocated sprite. The existing synthetic occlusion probe now exercises the production geometry helper directly. No changes to phase thresholds, damage, radius, cooldown, rewards, protocol, client, art or schema.
39 successful suites (35 Java, 3 TCP, 1 asset), 148 PASS groups; see `docs/evidence/boss02c4/`. Both real runtime gates were invoked but NOT RUN: missing Godot 4 and isolated PostgreSQL/JDBC. Run `python scripts/verify_boss_release.py --godot /path/to/godot --isolated-db` only after configuring `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, and `MMORPG_JDBC_JAR` for a disposable database. The wrapper returns nonzero unless both automated gates pass. Manual two-client review of phase transition, directional strike, radial warning, dodge, late join and death cleanup still required. No new model or skill added. WORLD-02 remains gated.

## Current checkpoint — BOSS-02C.6 / WORLD-02A preflight
Base: MMORPG_Foundation_Boss_Runtime_Acceptance.zip. Existing game source unchanged. Offline world baseline PASS (4 groups); release-policy tests PASS (4 mocked tests, not engine/database acceptance). Runtime wrapper returns 1 in this environment because tools/configuration are absent. Actual GitHub CI and manual visual review NOT RUN. Next: execute real gates, then WORLD-02A. The design-only world extension is in docs/WORLD-02A-PREFLIGHT.md.

## Current candidate — WORLD-02A
Base: MMORPG_Foundation_World_Preflight.zip. 15 maps, 30 map/zone keys, three frontier routes and migration 021 in development candidate. 100 Java + 9 TCP + 44 assets PASS groups. PostgreSQL test compiled, not executed. Godot and manual visual acceptance not run. BOSS-02C release remains unaccepted. See docs/WORLD-02A-CANDIDATE.md. No new assets, quest content or balance changes.

## Current candidate — ART-08A frontier scenery
Base: MMORPG_Foundation_Connection_Stability.zip. First environment art slice adds three far and three mid textures, 15 unique layout placements, and forest butterfly reuse. 16 maps unchanged. Server, SQL, old PNG and third-party source retained byte-for-byte; see evidence/art08a. Godot and PostgreSQL NOT RUN. Next ART-08B; do not promote to production.

## Current candidate — ART-09F.3 combat presentation
Base: MMORPG_Foundation_Combat_Reactions.zip. Local finisher pose hold and seven original synthesized SFX integrated; 15 offline suites / 103 PASS groups, evidence in docs/evidence/art09f3. Godot gate NOT RUN; Java/TCP/PostgreSQL not rerun. Next ART-09G; no production acceptance. See docs/ART-09F3-COMBAT-PRESENTATION.md.

## Latest candidate — CONTENT-02A
Base: MMORPG_Foundation_Content_Expansion_01.zip. Gameplay-first: support heal/shield/regen, three independent persisted cooldowns, migration 025, minimal support book and keyboard access. No art change. Java and guest TCP evidence in docs/evidence/content02a; isolated PostgreSQL and Godot NOT RUN. Next CONTENT-02B offensive cooldown/rank foundation, stun and displacement; see docs/CONTENT-02A-SUPPORT-FRAMEWORK.md. Do not promote to production before runtime acceptance.

## Latest candidate — CONTENT-05A
Base: MMORPG_Foundation_Content_Expansion_04C2.zip. 19 maps, 115 spawn rows; deep maps 16–18, server gated routes/terrain/profiles and migration 033 with replay guards. 61 Java classes / 180 PASS; 16 selected offline suites / 60 PASS; TCP 4 PASS groups. Godot and PostgreSQL NOT RUN. See docs/CONTENT-05A-DEEP-REGIONS.md. Gameplay-first, no new external art. Next CONTENT-05B.

## CONTENT-10A current checkpoint
Base CONTENT-09B2; changed `StoryCampaign.java`, `Main.java`, `AccountStore.java`, migration 038, `client/main.gd`, record fixture and new story tests. No art, combat stat or old unlock changes. Seven chapters per race with a new deep hunt and companion mastery milestone. Java 78/78, 226 PASS lines; TCP milestone catch-up, replay and resume 3/3 races (seeded fixture). Live hunt TCP, PostgreSQL and Godot remain unverified. Next CONTENT-10B according to ROADMAP; prioritize runtime gates and deeper quest objectives. See `docs/CONTENT-10A-STORY.md` and evidence.

## CONTENT-10B latest checkpoint
Base CONTENT-10A. Four post-campaign stages per race, migration 039, server-owned craft and eligible dungeon payout hooks, existing journal integration. 79/79 Java / 229 PASS, 6 trial TCP fixture groups + 3 ATTACK hunt groups. DB gate compiled, not run; Godot not run; network dungeon clear still pending. Next CONTENT-10B2, equipment and fresh boss milestones, no new art. See `docs/CONTENT-10B-STORY-TRIALS.md`.


### CONTENT-10E3 — Server capacity hardening (candidate)
Bounded admission, absolute login deadline, stale broadcast catch-up suppression and immutable price serialization cache. Default 64; experimental 128 local guest. 84 Java classes / 245 PASS lines; default 64 admission/movement, 64 combat and experimental 128 guest capacity passed. PostgreSQL/Godot, long 128 soak, DB-backed concurrency and broadcast latency spikes remain open. No gameplay, migration or art changes. See `docs/CONTENT-10E3-STABILITY.md`.

### CONTENT-10E7.2 — Local supervisor candidate
Base CONTENT-10E7. Optional POSIX supervisor, fresh atomic health heartbeat after successful tick and broadcast, bounded restart/backoff and graceful-stop escalation. No client, migration, gameplay or capacity change. See `docs/CONTENT-10E72-RECOVERY.md` and evidence. Next: real PostgreSQL recovery/restore, 30-minute mixed load, Godot, then CONTENT-10E8. Do not treat Guest recovery as durable persistence.

## Latest candidate — CONTENT-10E9
Base 10E8.4; isolate rejected socket close error; strict operational evidence gate and CI wiring. Java 94/94, 263 PASS; 128 Guest combat 15.14s functional PASS, strict gate FAIL due tick and broadcast peaks. 30-minute, PostgreSQL, Godot, remote CI NOT RUN. No scope expansion. See docs/CONTENT-10E9-STABILITY-ACCEPTANCE.md; do not declare production stable.

## Final Stability RC (base 10E9.5)
Scope frozen; no production changes. New 64-Guest sustained combat 60.17s strict gate PASS. Added unified local signoff runner and manual 64-account PostgreSQL 30-minute CI step. See `FINAL-STABILITY-RC.md` and `evidence/final-signoff/`. Real PostgreSQL/Godot, 30-minute workloads, target hardware, TLS and manual review remain blockers. Do not generate speculative optimization versions.

## Final Stability RC2
Scope frozen. Corrected release preflight (versions and read-only disposable DB probe), isolated Godot imports, separate test Compose stack and child assertion environment. Actual Java 95/95, 265 PASS; 64-Guest TCP combat 15.14s strict gate PASS. See `FINAL-STABILITY-RC2.md`. Real DB/Godot/30-minute workloads still not run. No further speculative versions; execute real release gates on suitable hardware.

## ART-10A (base Final Stability RC2)
Visual phase started locally; no server or SQL changes. Twelve regional PNG atlases regenerated and checked offline. See ART-10A-HERO-FORMS.md and evidence/art10a. Do not declare production acceptance. Next ART-10B.

## ART-10E3 — Equipment cosmetics
Base ART-10E2. One compact atlas and 12 pose layouts for race-specific chest accessories; existing +6/+9 inlay shimmer. 4,230 logical cells, 4,189 visible silhouette expansions. Ten offline suites passed; real Godot not available, Java/TCP not rerun (unchanged server). No independent costume inventory. Next ART-10F map and environment detail. See ART-10E3-COSMETIC-MANTLES.md.

## ART-10G2 — Advanced combat VFX
Base ART-10G. Three additive atlases (24 signature flight, 72 aura, 60 named boss slam cells); ten selected offline suites pass. No server, SQL, old assets or third-party source changes. Godot unavailable, Java/TCP not rerun. See ART-10G2-ADVANCED-COMBAT-VFX.md and evidence/art10g2. Next: finisher and boss phase presentation, then ART-10H.


## ART-10G3 — Cinematic combat polish
Confirmed combo finisher, six release sequences and ten named boss phase sequences. Client-only, with scope resets, visual culling and legacy fallback. See `docs/ART-10G3-CINEMATIC-COMBAT.md`. Eleven offline suites passed; real Godot gate not run. Next: ART-10H interface and controls.

## ART-10H — Combat HUD and touch polish
Base ART-10G3. Client-only; selected skill caption, HP/KI legibility, fixed aspect, context action ownership and duplicate-touch guard. 11 offline suites / 93 PASS output lines; Godot unavailable. No server/DB/assets changes. See ART-10H-INTERFACE.md and evidence/art10h. Next ART-10I audio, then ART-10J acceptance. No production signoff.

## ART-10I — audio candidate
Client audio expanded from 7 to 20 PCM WAV assets (9 cues + 4 ambient loops). Existing mute/level preference reused. Server and DB unchanged. Offline audio and regression evidence in `docs/evidence/art-10i/`; real Godot unavailable. Next ART-10J integrated acceptance, scope frozen.

## ART-10J — integrated release candidate
Base ART-10I. Scope frozen. Combined offline art gate now mandatory in unified release and CI, run in isolated source copy. Updated old render visibility assertions for ART-10G3 VFX culling and all 19 maps; shared readiness helper for selected TCP fixtures. Production Java/client/database/third-party files unchanged. See `docs/ART-10J-ACCEPTANCE.md` and evidence/art10j. Actual Godot, DB and long workloads still blocked or not run. Next: run actual engine and database gates, manual visual/touch review and target-hardware capacity before any public release.

## Playtest RC1 — acceptance hardening
Guest startup harness migrated, two DB startup readers corrected but not executed. 64 Guest combat 90.26s strict PASS and five selected Guest regression scenarios PASS. Production files unchanged. Scope frozen; actual Godot, PostgreSQL, 30-minute gates, manual review remain. See PLAYTEST-RC1.md.

## Playtest RC2

Resolved immediate reconnect token loss with retryable RESUME_PENDING; targeted TCP and Java regression evidence in docs/evidence/playtest2. See PLAYTEST-RC2.md. Godot, PostgreSQL and full endurance remain open.

## Playtest RC3

Bounded pending resume, three automatic retries after manual resume. All 97 Java classes and 128 Guest mixed load 60.01s strict PASS. Client runtime cases added but not executed. Scope frozen; actual Godot, PostgreSQL, 30-minute endurance, device acceptance and TLS remain open. See PLAYTEST-RC3.md.

## Playtest RC4

Scope frozen. 64 Guest combat 120.10s strict PASS; nine selected TCP regressions PASS. No production or test source changes. See PLAYTEST-RC4.md. Prioritize real Godot, isolated PostgreSQL, 30-minute workloads and manual device checks.

## Playtest RC5
Base RC4. Scope remains frozen. Godot acceptance user-data isolation and complete exact marker check added; 6 environment-policy and 4 sign-off-policy tests PASS, preflight BLOCKED for Godot and DB, actual Godot runner exits 2 (missing executable). No production code change. Next real Godot, isolated PostgreSQL, 30-minute loads and device acceptance. See PLAYTEST-RC5.md.

## RC6 local playtest launcher update
Scope frozen; production files unchanged. Disposable launcher `scripts/playtest_local.py` checks tools and local port, isolates inherited DB/heartbeat/JVM options, builds/imports in temporary directories and logs both child processes. Seven launcher checks (including real Java Guest startup/shutdown) passed locally. Real Godot/Windows launch, DB, full endurance and public transport remain unverified. See `PLAYTEST-LOCAL.md`.

### RC6 local launcher — two-client update
Scope frozen. Added optional `--clients 2` with isolated client copies, independent user directories/logs, owned process cleanup, and keep-server-until-both-close behavior. 10 launcher tests, 6 environment tests and 4 signoff tests passed; one real Java test uses two Guest TCP clients. Godot, Windows, PostgreSQL and 30-minute release gates remain unverified. No production code or assets changed.
