# CONTENT-07B.1 — Party foundation

Scope: authoritative ephemeral party lifecycle, minimal Godot control panel. No private dungeon yet. Uses existing session lock and room identity. No change to combat, loot, progression, account schema, or art.

- Maximum four connected members. Explicit create; only leader can invite, kick or transfer. Membership can span public rooms after acceptance, but invitation and acceptance require both players alive and in the same public map/zone. Cross-race membership is possible in the neutral hub. No private-home invitations.
- One pending invitation per recipient, 30 seconds, server-generated random ticket. Bound to recipient and current group/leader. Consume once, reject stale/wrong tickets; pending invitations revoked on leader change, full group or disband. Decline/leave allowed while dead. Disconnect removes membership immediately (including resume); oldest remaining member succeeds leader. No persistent party records.
- Snapshot only exposes own roster, member HP/maxHP and map/zone, and own pending invitation. No public list of private parties. Existing public room snapshot still supplies invite candidate IDs.
- Client menu: Tổ đội; select player from dropdown, create, leave, invite, kick, transfer, accept or decline. Menu ! indicates pending invitation. No redesign of combat controls; movement and combat input blocked while panel open.
- Party membership does not grant map access, teleport, reward eligibility or immunity. Existing contribution and loot rules remain intact. No party-wide healing or private instance yet.

Acceptance evidence: `docs/evidence/content07b1/` contains 67 Java test classes (198 PASS lines), two TCP scenarios with six concurrent initial clients, nine static/offline suites (43 PASS lines). Godot smoke is registered but not executed (binary absent). PostgreSQL not tested; no migration needed. Next: CONTENT-07B.2 isolated dungeon room identity and lifecycle, followed by waves and rewards. All design constants trial balance, not official NRO values.
