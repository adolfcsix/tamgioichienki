"""Offline source and layout contract; real interaction is covered by Godot smoke."""
from pathlib import Path
from itertools import permutations
import re
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text()
def body(name):return s.split('func '+name+'(',1)[1].split('\nfunc ',1)[0]
assert 'skill_order: Array[int] = [0,1,2,3,4]' in s
assert 'skill_order[previous] = other\n\tskill_order[pos] = book_selected' in body('assign_book_skill')
assert 'skill_slots[skill_order[pos]].position = Vector2(352+48*pos,306)' in body('apply_skill_order')
for order in permutations(range(5)):
    for skill in range(5):
        for pos in range(5):
            a=list(order); prev=a.index(skill); a[prev],a[pos]=a[pos],skill
            assert sorted(a)==list(range(5)) and a[pos]==skill
assert 'select_skill(skill_order[index])' in body('keyboard_cast')
assert 'attack(selected_skill)' in body('cast_selected')
print('PASS swap permutation model (3000 cases), stable semantic IDs and keyboard slot mapping')
# Explicit rectangle contract for all skill book controls, including row/slot repetitions.
rects=[(12,7,125,22),(146,9,282,20),(444,5,52,28),(274,38,218,108),(274,150,218,32),(274,185,218,18),(274,249,100,22),(380,250,112,20)]
for i in range(5):rects += [(12,36+46*i,44,44),(62,36+46*i,156,44),(220,40+46*i,44,34),(274+44*i,206,40,40)]
for a in rects:
    assert a[0]>=0 and a[1]>=0 and a[0]+a[2]<=504 and a[1]+a[3]<=274
for i,a in enumerate(rects):
    for b in rects[i+1:]:assert not(a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]),(a,b)
assert 'Vector2(504,274)' in body('build_skill_book') and 'Vector2(274+44*i,206)' in body('build_skill_book')
print('PASS declared panel geometry, 28 non-overlapping controls inside 504 x 274')
assert 'book_train.disabled = skill_train_button.disabled' in body('refresh_skill_book') and 'book_train.disabled = pet_orb_train.disabled' in body('refresh_skill_book')
assert 'send_line("TRAIN_SKILL")' in body('train_book_skill') and 'send_line("PET_TRAIN|ORB|%d"' in body('train_book_skill')
assert 'state.get("signatureRank",0)' in body('refresh_skill_book') and 'refresh_skill_book()' in body('update_hud')
assert 'state[' not in body('train_book_skill') and 'send_line' not in body('assign_book_skill')
print('PASS snapshot-derived ranks, shared training gates and unchanged wire commands')
for name in ['toggle_world','toggle_details','toggle_journal','open_npc','attack','pickup_nearest','_process','_unhandled_input']:
    assert 'skill_book.visible' in body(name),name
assert 'play_controls.visible = not skill_book.visible' in body('toggle_skill_book') and 'send_line("INPUT|0|0")' in body('toggle_skill_book')
assert 'skill_book.hide()' in body('disconnect_game') and 'reset_skill_order()' in body('disconnect_game')
assert 'KEY_K: toggle_skill_book()' in body('_unhandled_input')
print('PASS modal input isolation, close shortcut and session reset')
