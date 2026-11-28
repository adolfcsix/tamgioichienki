extends RefCounted
# Presentation only; track confirmed increases for a continuous living boss.
const DURATION_MS := 600
var releases: Dictionary = {}

func reset() -> void:
	releases.clear()

func sync(previous: Dictionary, next: Dictionary, now: int) -> void:
	if previous.is_empty() or previous.get("id") != next.get("id") or previous.get("map") != next.get("map") or previous.get("zone") != next.get("zone") or previous.get("dungeon",{}).get("id",0) != next.get("dungeon",{}).get("id",0):
		reset()
		return
	var old_mobs := {}
	for m in previous.get("mobs",[]):
		if m.size() >= 25: old_mobs[int(m[0])] = m
	var active := {}
	for m in next.get("mobs",[]):
		if m.size() < 25 or int(m[2]) <= 0: continue
		var id := int(m[0])
		if not old_mobs.has(id): continue
		var old: Array = old_mobs[id]
		var phase := int(m[8])
		if int(old[2]) <= 0 or str(old[23]) != str(m[23]) or phase < 2 or phase > 3: continue
		if phase > int(old[8]):
			active[id] = {"phase":phase,"start":now}
		elif phase == int(old[8]) and frame(id,phase,now) >= 0:
			active[id] = releases[id]
	releases = active

func frame(id: int, phase: int, now: int) -> int:
	if not releases.has(id): return -1
	var entry: Dictionary = releases[id]
	var elapsed := now-int(entry["start"])
	if phase != int(entry["phase"]) or elapsed < 0 or elapsed >= DURATION_MS: return -1
	return mini(7,int(elapsed*8.0/DURATION_MS))
