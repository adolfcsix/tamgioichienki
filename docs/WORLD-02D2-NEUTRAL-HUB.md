# WORLD-02D.2 — Thành Hòa Ước (development candidate)

Map 15 is a shared neutral meeting place, unlocked at tutorial quest stage 5. The left gate in each home village leads to the same room, zone 1; the right gate returns each character to their own village and original zone. No client-supplied destination. Arrival points avoid immediate portal loops. The hub is a public meeting room, not a private home. Existing 0–14 identities and 30 historical room keys are unchanged; one new usable room (15,1) is added.

The server excludes the hub from combat room creation, mob targeting and drops; ATTACK and PET_ATTACK are rejected, combo and companion assist are canceled/guarded, transformations and fusion are unavailable, and ZONE is rejected. The common hit path is guarded too. No PvP, new trade, chat, party or guild features are claimed. The sứ giả at x=720 responds to HUB_INFO only at living ground-near distance; no rewards or quest progress. The client displays the safe HUD, world guide status, NPC and gates using existing assets. Art is provisional (reused village background and field props, existing NPC sprite).

The hub is intentionally session-only, with resume preserving the live visit for the existing resume period. CharacterData stores the own village, x=90 and pre-visit zone, never map 15. Cold login returns there. No migration or SQL changes; this avoids enlarging the unverified PostgreSQL map constraint. Java record roundtrip is verified, not a real DB login. Existing gameplay, quests, rewards, PNG and third-party dependencies unchanged. Matching client/server required.

## Acceptance
- Java: 43 test classes, 123 PASS groups. See evidence logs.
- Assets/static: 44 PASS groups.
- TCP: neutral hub, world navigation and frontier boss: 6 PASS groups across 3 suites. Hub test harness seeds quest eligibility and starting location; tests real sockets, not a full tutorial playthrough.
- 47 executed suites / 173 PASS groups. Other historical TCP suites not rerun.
- Godot 4 and PostgreSQL/JDBC not installed; runtime and manual visual acceptance NOT RUN. CI includes the new hub TCP regression and the Godot smoke includes its locked status. CI not run here. Verify safe city rendering, NPC proximity and gate labels on real Godot before release.

Next WORLD-02D.3: compare progression and reward curves across the three races, validate travel/quest continuity, then WORLD-02E multiplayer stability. Do not promote to production before all runtime gates are satisfied.
