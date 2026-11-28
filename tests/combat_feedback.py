"""Static wiring and offline numeric contract; actual execution belongs to Godot smoke."""
from pathlib import Path
import math
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text();f=(root/'client/combat_feedback.gd').read_text()
assert 'MAX_SHAKE := 3.0' in f and 'SHAKE_MS := 180' in f and 'LOSS_MS := 700' in f
for strength in [0,1.6,2.5,3,9]:
    for age in range(181):
        offset=math.sin(age*math.tau/72)*min(strength,3)*(1-age/180) if age<180 else 0
        assert abs(offset)<=3
        for cam in [0,1,400,799,800]: assert 0<=max(0,min(cam+offset,800))<=800
print('PASS numeric shake bound and camera edge clamp model')
assert 'int(fx.get("actor",-1)) != player_id' in f and 'int(fx.get("damage",0)) <= 0' in f
assert 'old_age <= delay and new_age > delay' in f and 'new_age > 0.85' in f
assert '"actor":actor' in s and '"actor":int(parts[1])' in s
assert 'CombatFeedback.local_impact(effects[i],int(state.get("id",0))' in s
print('PASS static local-only confirmed FX and delayed impact gate')
assert 'previous.get("id") != next.get("id")' in f and 'previous.get("zone") != next.get("zone")' in f
assert 'combat_feedback.reset()' in s.split('func disconnect_game()',1)[1].split('func send_line',1)[0]
assert s.index('combat_feedback.sync(state,data,')<s.index('state = data')
assert 'hp_loss = old_hp-new_hp' in f and 'new_hp > old_hp' in f
print('PASS static snapshot loss and session/map cleanup contract')
assert 'draw_string_outline(ThemeDB.fallback_font,label_pos,damage_label' in s
assert 'preferences.set_value("visual", "combat_shake", combat_shake)' in s and 'preferences.load("user://visual_preferences.cfg")' in s.split('func save_visual_preferences()',1)[1].split('func build_world_panel',1)[0]
assert 'not world_panel.visible and visuals.has' in s and 'send_line' not in f and 'time_scale' not in f
assert 'combat_feedback_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS static labels, independent preference, modal guard and runtime gate')
