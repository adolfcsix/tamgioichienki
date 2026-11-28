# CONTENT-10B — Post-campaign expeditions (development candidate)
Base: CONTENT-10A. Preserve all seven original chapters and unlock rules. The journal's existing campaign page transitions to four post-campaign objectives upon completion; no new overlay or asset.

| Stage | Objective | Completion |
|---|---|---|
| 1 | Deliver two common and one hunter material from the character's deep region | Field outpost; consumes exact stacks |
| 2 | Craft a stone recipe after delivery | Existing recipe: 2 common, 1 hunter, 1 guardian, 2 gold -> 2 stones |
| 3 | Earn an eligible payout in normal or hard Hòa Ước | Existing contribution, survival and daily quota checks; no reward for practice runs |
| 4 | Report to the hub guide | One-time 12 gold / 6 potential |

Twelve localized stage titles and dialogue lines across the three races. Material turn-in and final reward require the correct living character and NPC proximity. Craft and dungeon milestones advance only on the corresponding successful server action, before its durable write; no client command can credit the action stages. `STORY_TRIAL|CLAIM|expectedStage` uses zero-based expected stage, and stale requests cannot consume material or reward twice. `storyTrials` snapshot exposes progress, objective and NPC state. Migration 039 adds a separate 0–4 stage with cross-check against completed campaign. No prior migrations changed. Total additional campaign + expedition reward is capped at 52 gold / 26 potential before costs; balance is provisional. No new difficulty, combat values or equipment IDs. Existing players at chapter 7 can start immediately; earlier crafting and dungeon clears do not count retroactively.

Evidence `docs/evidence/content10b/`: 79/79 standalone Java tests, 229 PASS lines. New trial test exercises real dungeon hit/payout, denies capped player and tests claims/crafting/restore for all three races. TCP: 6 trial fixture groups (owned pickups, crafting, delivery, resume, final claim with seeded dungeon completion), 3 real ATTACK hunt groups (seeded low HP/positions, wrong-role rejection, guard/elite, resume, zone switch). These are not a full playthrough or real network dungeon clear. PostgreSQL opt-in gate compiled but NOT RUN (credentials/JDBC missing); Godot unavailable. Run `python tests/story_trials_postgres.py --isolated-db` only with disposable DB and documented environment. Old hard dungeon TCP and basic fusion full TCP regression remain open. Candidate not release accepted.

Next: CONTENT-10B2 — extend quest chains with actual equipment upgrade milestone and fresh boss contribution, verify network dungeon payout, real database restart and Godot journal. No broad art changes until gameplay and release gates are accepted.
