# CONTENT-10A — Racial story campaign (development candidate)

Base: CONTENT-09B2. Seven chapters per race, 21 localized titles and lore entries, seven shared progression rules; no new maps, gear, combat mechanics, external art, or changes to old unlock conditions. The campaign is an ordered layer over the existing tutorial, regional, frontier and expedition quests. Existing progress counts toward the corresponding milestones; the new hunt requires fresh kills after chapter 5 is reported. The new hunt is not a world boss kill.

| Chapter | Objective | Additional gold / potential |
|---|---|---|
| 1 | Complete tutorial (quest 5) | 0 / 0 |
| 2 | Signature rank 1+, recruit companion, reach companion level 3 | 8 / 4 |
| 3 | Claim regional quest | 0 / 0 |
| 4 | Finish both frontier chapters | 0 / 0 |
| 5 | Claim ancient guardian expedition quest | 0 / 0 |
| 6 | Unlock racial deep region (power 160), kill 2 guardians and 1 elite there | 20 / 10 |
| 7 | Power 240, signature rank 2, companion level 8, bracer +4 and orb rank 1 | 12 / 6 |

Additional rewards cap: 40 gold / 20 potential per character, separate from the unchanged old rewards. Values provisional. Chapter 7 documents advanced fusion preparation; actual activation retains its existing requirements, and the campaign does not require or grant a new fusion skill.

- Q journal opens tutorial before tutorial completion and campaign afterwards. Cycle pages with the existing top-right tab. Campaign shows the current chapter, race-specific text, objective counts, status, reward, and report action. Report at the home mentor x=210. No new HUD overlays or asset files.
- `STORY|CLAIM|expectedChapter`: exact expected zero-based chapter (0–6); server checks living character, home mentor, current milestone and reward overflow; repeated requests with stale chapter cannot claim twice. Chapter 7 is terminal. Snapshot `story` carries current chapter, total, guards, elites, title, lore, goal, gold, potential, ready, near. No client-supplied kills or rewards. New hunt only receives confirmed ordinary world kills from the existing hit path, matching racial deep map and guardian/elite role; dungeon and boss paths excluded. Objective counts cap at 2/1, clear on chapter completion.
- Migration 038 adds default-zero fields and constrained state. Existing players keep all old progress. Reward and chapter share the existing optimistic versioned character write; failure closes session using existing persistence failure policy. Guest state survives resume only, not process restart. Backup DB before migration.
- Evidence: `docs/evidence/content10a/`: 78/78 Java test classes, 226 PASS lines; three TCP fixture race cases for ordered report, stale replay, hunt incomplete and resume. Java tests validate hunt filters/caps and character record roundtrip. TCP uses preseeded old quest/companion state; it does not test full fresh-character progression or the hunt via real network combat. PostgreSQL migration/write/restart and Godot runtime/layout not run. Outstanding older hard-dungeon TCP and basic fusion full TCP regression remain open.

Next: CONTENT-10B quest depth: real network hunt verification, DB persistence gate, race-specific multi-objective chapters, deeper boss and dungeon narrative progression, targeted reward balance; no broad art overhaul yet. Do not treat this candidate as release accepted.
