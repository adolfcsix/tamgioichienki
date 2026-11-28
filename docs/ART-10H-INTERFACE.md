# ART-10H — Combat HUD and touch polish

Base: ART-10G3. Client-only. Keep the existing classic movement pad, separate select/cast controls, bag, NPC and skill book. No gameplay, server, asset, wire or migration changes.

- Explicit 640×360 16:9 stretch/keep; landscape orientation preference. Non-16:9 displays can letterbox. No new responsive layout or swipe-mode implementation in this pass.
- HP/KI values bounded to [0,max], outlined centered text, measured font size reduced down to 8 if necessary, bounded width; existing HP feedback and route strip retained. Name/power/gold, quest and hotbar badge labels clip and ellipsize within existing rectangles.
- Selected skill name and snapshot-derived readiness/status shown on non-interactive 218×21 plate above hotbar, with existing cast button and selected icon. Status text is explicit; color is redundant. Existing cooldowns and semantic skill IDs unchanged. No speculative cooldown timer.
- Context actions (pickup, NPC, menu) use existing touch ownership; 44 logical pixel height. A second touch on an owned action and an action disabled on press are captured as blocked, so they cannot trigger a second release action. Existing keyboard/mouse controls and modal/reset paths retained.
- Reference: Meta Astryx accessibility checklist and design conventions (https://github.com/meta/astryx/wiki/Accessibility-Checklist, https://github.com/meta/astryx/wiki/Design-Conventions). Applied explicit non-color-only status, bounded labels, and measured caption contrast. Astryx is a React/StyleX library; no incompatible web dependency or source imported into Godot. This is not an accessibility certification.

## Evidence

`docs/evidence/art10h/offline.log`: 11 selected Python suites, 93 PASS output lines; 7 modeled viewport dimensions, 10 action rectangles at least 44 logical px, caption contrast 12.73:1 and 9.95:1 against opaque panel. These are static/source/model tests, not actual rendered results. New cases in existing Godot action and movement smoke suites (already registered in verify_runtime); added static gates to existing CI workflow, not executed remotely.

`docs/evidence/art10h/godot.log`: NOT RUN (Godot executable absent). Actual GUI rendering, text metrics, aspect mapping, physical touch input, FPS and phone orientation remain unverified. Java/TCP not rerun because server unchanged. PostgreSQL and release acceptance still open. Prior default 64, experimental 128 unchanged. No public production sign-off.

Next ART-10I: audio and ambience, followed by ART-10J integrated acceptance. Avoid extra UI versions unless actual defects surface; full mobile interaction/runtime review remains part of acceptance.
