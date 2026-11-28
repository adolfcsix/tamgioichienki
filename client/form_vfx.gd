extends RefCounted
# Cosmetic snapshot transition tracker. No network commands or gameplay authority.
const RELEASE_MS := 600
var releases: Dictionary = {}

static func form_of(p: Array) -> int:
	return 2 if p.size() > 9 and bool(p[9]) else (1 if p.size() > 8 and bool(p[8]) else 0)

func sync(previous: Dictionary, next: Dictionary, now: int) -> void:
	if previous.get("id") != next.get("id") or previous.get("map",-1) != next.get("map",-1) or previous.get("zone",-1) != next.get("zone",-1) or previous.get("dungeon",{}).get("id",0) != next.get("dungeon",{}).get("id",0):
		releases.clear()
		return
	var old_players := {}
	for p in previous.get("players",[]): old_players[int(p[0])] = p
	var seen := {}
	for p in next.get("players",[]):
		var id := int(p[0])
		seen[id] = true
		var form := form_of(p)
		if not old_players.has(id) or int(p[6]) <= 0 or form == 0:
			releases.erase(id)
			continue
		var old: Array = old_players[id]
		if int(old[6]) <= 0:
			releases.erase(id)
			continue
		if form != form_of(old):
			releases[id] = {"form":form,"start":now}
		elif frame(id,form,now) < 0:
			releases.erase(id)
	for id in releases.keys():
		if not seen.has(id): releases.erase(id)

func frame(id: int, form: int, now: int) -> int:
	if not releases.has(id): return -1
	var entry: Dictionary = releases[id]
	var elapsed := now-int(entry["start"])
	if form != int(entry["form"]) or elapsed < 0 or elapsed >= RELEASE_MS: return -1
	return mini(7,int(elapsed*8.0/RELEASE_MS))
