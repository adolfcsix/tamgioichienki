# ART-09G.2U — Classic Character Menu

## Scope
NRO-inspired tab navigation and inventory equipment shortcuts. Preserve the existing 640×360 viewport, combat hotbar, movement controller, item atlas, server messages and gating rules. No new game data or external copyrighted assets.

## Interaction
- Menu → Nhân vật (I): open Hành trang by default. Close with Đóng/I/Escape.
- Hành trang: existing paginated 15-cell inventory and item actions. Five equipped slots (glove, shirt, trousers, shoes, radar) reflect current snapshot; clicking a worn slot selects its actual item and page. Empty slots are disabled; shortcuts hidden in warehouse mode.
- Tu luyện: separated stats, potential, form controls, signature skill information and learn/upgrade. Existing server eligibility retained.
- Đệ tử: stats, follow/rest, recover, assist, bracer/orb training; opens an exclusive gear subpage with return button.
- Forge/keeper/merchant routes open inventory directly. Keeper switches to warehouse; changing page or closing details clears warehouse mode and pending disposal.
- Opening details still stops movement and hides combat controls. Closing restores controls. Disconnect resets page.

## Evidence
21 offline suites, 133 PASS groups, no failed suites. Geometry checks are declared coordinate checks, not font or engine measurements. The runtime smoke now exercises page exclusivity, equipped selection, warehouse reset and reopening. `scripts/verify_runtime.py` returns 2 because Godot 4 is unavailable in this environment. Java/TCP/PostgreSQL were not rerun: unchanged. No real device/touch or Godot visual acceptance. Development Candidate.
