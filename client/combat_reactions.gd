extends RefCounted
# Snapshot-driven presentation only; never changes simulated position or timers.
const DEATH_MS := 500
const HURT_MS := 180
var deaths: Dictionary = {}
var hurts: Dictionary = {}

func reset() -> void:
	deaths.clear()
	hurts.clear()

func sync(previous: Dictionary, next: Dictionary, now: int) -> void:
	if previous.is_empty() or previous.get("id") != next.get("id") or previous.get("map") != next.get("map") or previous.get("zone") != next.get("zone"):
		reset()
		return
	var old_mobs := {}
	for m in previous.get("mobs",[]):
		old_mobs[int(m[0])] = int(m[2])
	var active_deaths := {}
	for m in next.get("mobs",[]):
		var id := int(m[0])
		if int(m[2]) > 0: continue
		if m.size() > 5 and int(m[5]) != 4: continue
		if int(old_mobs.get(id,0)) > 0:
			active_deaths[id] = now
		elif deaths.has(id) and now-int(deaths[id]) < DEATH_MS:
			active_deaths[id] = deaths[id]
	deaths = active_deaths
	var old_players := {}
	for p in previous.get("players",[]):
		old_players[int(p[0])] = int(p[6])
	var active_hurts := {}
	for p in next.get("players",[]):
		var id := int(p[0])
		var hp := int(p[6])
		var old_hp := int(old_players.get(id,0))
		if hp <= 0 or old_hp <= 0 or hp > old_hp: continue
		if hp < old_hp:
			active_hurts[id] = now
		elif hurts.has(id) and now-int(hurts[id]) < HURT_MS:
			active_hurts[id] = hurts[id]
	hurts = active_hurts

func death_frame(id: int, now: int) -> int:
	if not deaths.has(id): return -1
	var age := now-int(deaths[id])
	if age < 0 or age >= DEATH_MS: return -1
	return 10 if age < 180 else 11

func death_alpha(id: int, now: int) -> float:
	if death_frame(id,now) < 0: return 0.0
	return clampf((DEATH_MS-float(now-int(deaths[id])))/200.0,0.0,1.0)

func hurt_offset(id: int, now: int) -> float:
	if not hurts.has(id): return 0.0
	var age := now-int(hurts[id])
	if age < 0 or age >= HURT_MS: return 0.0
	return 2.0*sin(PI*float(age)/HURT_MS)
