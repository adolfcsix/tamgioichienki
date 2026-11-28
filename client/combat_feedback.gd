extends RefCounted
# Presentation only: no gameplay, network messages, critical-hit inference or time-scale changes.
const SHAKE_MS := 180
const LOSS_MS := 700
const MAX_SHAKE := 3.0
var shake_start := -1
var shake_strength := 0.0
var loss_start := -1
var hp_loss := 0

func reset() -> void:
	shake_start = -1
	shake_strength = 0.0
	loss_start = -1
	hp_loss = 0

func impact(now: int, strength: float) -> void:
	shake_strength = clampf(maxf(absf(offset(now)),strength),0.0,MAX_SHAKE)
	shake_start = now

func offset(now: int) -> float:
	var age := now-shake_start
	if shake_start < 0 or age < 0 or age >= SHAKE_MS: return 0.0
	return sin(float(age)*TAU/72.0)*shake_strength*(1.0-float(age)/SHAKE_MS)

func sync(previous: Dictionary, next: Dictionary, now: int, shake_enabled: bool) -> void:
	if not previous.has("hp") or not next.has("hp") or previous.get("id") != next.get("id") or previous.get("map") != next.get("map") or previous.get("zone") != next.get("zone"):
		reset()
		return
	var old_hp := int(previous["hp"])
	var new_hp := int(next["hp"])
	if old_hp <= 0 or new_hp > old_hp:
		loss_start = -1
		hp_loss = 0
		return
	if new_hp >= old_hp: return
	hp_loss = old_hp-new_hp
	loss_start = now
	if shake_enabled: impact(now,2.5)

func loss_alpha(now: int) -> float:
	var age := now-loss_start
	if loss_start < 0 or age < 0 or age >= LOSS_MS: return 0.0
	return 1.0-float(age)/LOSS_MS

static func local_impact(fx: Dictionary, player_id: int, old_age: float, new_age: float) -> bool:
	if player_id <= 0 or int(fx.get("actor",-1)) != player_id or int(fx.get("damage",0)) <= 0 or new_age > 0.85: return false
	var skill := int(fx.get("skill",0))
	var delay := 0.16 if skill == 1 or skill == 4 or (skill == 2 and int(fx.get("race",0)) != 0) else 0.0
	return old_age <= delay and new_age > delay
