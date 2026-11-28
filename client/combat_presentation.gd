extends Node
# Local presentation only. Audio voices are bounded; hit-stop never pauses the scene or the simulation.
const HOLD_MS := 45
const CUES := ["melee","energy","finisher","hurt","transform","fusion","heal","leaf_cast","crystal_cast","leaf_fusion","crystal_fusion","boss_warning","boss_impact","pickup","reward","ui"]
const MAX_ACTIVE := 4
const CUE_INTERVAL_MS := 90
const AMBIENT := ["wind","forest","mine","hub"]
var ambient_streams: Dictionary = {}
var ambient_voice: AudioStreamPlayer
var ambient_key := ""
var last_cue: Dictionary = {}
var voices: Dictionary = {}
var sound_level := 2
var hold_until := -1
var held_remaining := 0.0

func _ready() -> void:
	for cue in CUES:
		var voice := AudioStreamPlayer.new()
		voice.stream = load("res://assets/audio/%s.wav" % cue)
		voice.max_polyphony = 1
		add_child(voice)
		voices[cue] = voice
	ambient_voice = AudioStreamPlayer.new()
	ambient_voice.max_polyphony = 1
	add_child(ambient_voice)
	for key in AMBIENT:
		var stream: AudioStreamWAV = load("res://assets/audio/ambient_%s.wav" % key).duplicate()
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0
		stream.loop_end = roundi(stream.get_length()*stream.mix_rate)
		ambient_streams[key] = stream
	set_level(sound_level)

func set_level(level: int) -> void:
	sound_level = clampi(level,0,2)
	for voice in voices.values():
		voice.volume_db = -18.0 if sound_level == 1 else -9.0
		if sound_level == 0: voice.stop()
	if ambient_voice != null:
		ambient_voice.volume_db = -23.0 if sound_level == 1 else -15.0
		if sound_level == 0: ambient_voice.stop()

func play_cue(cue: String) -> void:
	if sound_level == 0 or not voices.has(cue): return
	var now := Time.get_ticks_msec()
	if now-int(last_cue.get(cue,-CUE_INTERVAL_MS)) < CUE_INTERVAL_MS: return
	var voice: AudioStreamPlayer = voices[cue]
	if voice.playing: return
	if active_count() >= MAX_ACTIVE:
		if cue not in ["hurt","boss_warning","boss_impact"]: return
		# Critical local feedback may replace one decorative cue, never another warning.
		var freed := false
		for key in ["ui","pickup","reward","heal","melee","energy","leaf_cast","crystal_cast"]:
			if voices[key].playing:
				voices[key].stop()
				freed = true
				break
		if not freed: return
	last_cue[cue] = now
	voice.play()

func active_count() -> int:
	var count := 0
	for voice in voices.values():
		if voice.playing: count += 1
	return count

static func map_ambient(map_id: int) -> String:
	if map_id == 15: return "hub"
	if map_id in [0,1,6,9,12,16]: return "wind"
	if map_id in [2,3,7,10,13,17]: return "forest"
	if map_id in [4,5,8,11,14,18]: return "mine"
	return ""

func sync_ambient(map_id: int, audible: bool) -> void:
	if ambient_voice == null: return
	var key := map_ambient(map_id) if audible else ""
	if key != ambient_key:
		ambient_voice.stop()
		ambient_key = key
		ambient_voice.stream = ambient_streams.get(key,null)
	if sound_level == 0 or key.is_empty():
		ambient_voice.stop()
	elif not ambient_voice.playing:
		ambient_voice.play()

static func event_cue(event: String) -> String:
	if event == "ITEM_PICKED": return "pickup"
	if event in ["DUNGEON_REWARD","BOSS_REWARD","QUEST_REWARDED","REGIONAL_REWARDED","EXTRA_REWARDED","FRONTIER_QUEST_REWARDED","FRONTIER_BOSS_REWARDED"]: return "reward"
	return ""

static func boss_cue(previous: Dictionary, next: Dictionary) -> String:
	if not same_scope(previous,next): return ""
	var local_x := -10000.0
	for player in next.get("players",[]):
		if player.size() >= 7 and int(player[0]) == int(next.get("id",-1)) and int(player[6]) > 0:
			local_x = float(player[3])
			break
	var old_casts := {}
	for mob in previous.get("mobs",[]):
		if mob.size() >= 23 and int(mob[2]) > 0: old_casts[int(mob[0])] = mob
	var warning := false
	for mob in next.get("mobs",[]):
		if mob.size() < 23 or int(mob[2]) <= 0 or absf(float(mob[1])-local_x) > 280.0: continue
		var id := int(mob[0])
		if not old_casts.has(id): continue
		var old: Array = old_casts[id]
		var stage := int(mob[17])
		var same_cast := int(mob[14]) == int(old[14])
		if stage == 2 and (not same_cast or int(old[17]) != 2): return "boss_impact"
		if stage == 1 and (not same_cast or int(old[17]) != 1): warning = true
	return "boss_warning" if warning else ""


func clear_hold() -> void:
	hold_until = -1
	held_remaining = 0.0

func reset() -> void:
	clear_hold()
	for voice in voices.values(): voice.stop()
	last_cue.clear()
	sync_ambient(-1,false)

func hold(now: int, remaining: float) -> void:
	if remaining <= 0.0: return
	held_remaining = remaining
	hold_until = now+HOLD_MS

func pose_remaining(now: int, actual: float) -> float:
	if actual > 0.0 and hold_until >= 0 and now < hold_until: return held_remaining
	return actual

static func impact_cue(fx: Dictionary) -> String:
	if int(fx.get("combo",0)) == 3: return "finisher"
	if int(fx.get("skill",0)) == 2:
		var race := int(fx.get("race",0))
		var fused := bool(fx.get("fusion_technique",false))
		if race == 1: return "leaf_fusion" if fused else "leaf_cast"
		if race == 2: return "crystal_fusion" if fused else "crystal_cast"
	return "melee" if int(fx.get("skill",0)) == 0 else "energy"

static func same_scope(previous: Dictionary, next: Dictionary) -> bool:
	return not previous.is_empty() and previous.get("id") == next.get("id") and previous.get("map") == next.get("map") and previous.get("zone") == next.get("zone") and previous.get("dungeon",{}).get("id",0) == next.get("dungeon",{}).get("id",0)

static func local_form(snapshot: Dictionary) -> int:
	for p in snapshot.get("players",[]):
		if int(p[0]) == int(snapshot.get("id",-1)) and int(p[6]) > 0:
			return 2 if p.size() > 9 and bool(p[9]) else (1 if p.size() > 8 and bool(p[8]) else 0)
	return 0

func sync(previous: Dictionary, next: Dictionary, audible: bool) -> void:
	if not same_scope(previous,next):
		reset()
		sync_ambient(int(next.get("map",-1)),audible)
		return
	sync_ambient(int(next.get("map",-1)),audible)
	var old_hp := int(previous.get("hp",0))
	var hp := int(next.get("hp",0))
	if hp <= 0: clear_hold()
	if not audible: return
	play_cue(boss_cue(previous,next))
	if old_hp > 0 and hp < old_hp: play_cue("hurt")
	var form := local_form(next)
	if old_hp > 0 and hp > 0 and form > 0 and form != local_form(previous): play_cue("fusion" if form == 2 else "transform")
