"""Static client/server integration; not a Godot runtime check."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text();server=(root/'server/src/Main.java').read_text()
for key in ['petAssistMode','petSignature','PET_GUARD_ON','PET_SIGNATURE_LOCKED']:
    assert key in s and (key in server or key in (root/'server/src/CompanionAssist.java').read_text() or key in (root/'server/src/CompanionCombat.java').read_text())
assert 'PET_ASSIST|%d' in s and 'Đệ tử: Bảo vệ' in s and 'pet_label.text += "\\n%s · %s"' in s
assert 'CompanionAssist.skill(p,target,now)' in server and 'CompanionSignature.spend(p,now,earned)' in server
assert 'skill==0?-1:-2' in server
print('PASS stance control, snapshot, skill visibility and shared attack presentation contracts')
