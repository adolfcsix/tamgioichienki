extends SceneTree
const Presentation = preload("res://combat_presentation.gd")

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var p := Presentation.new()
	root.add_child(p)
	var ok := p.voices.size() == 16 and p.ambient_streams.size() == 4
	for voice in p.voices.values():
		ok = ok and voice.stream is AudioStreamWAV and voice.max_polyphony == 1
	p.set_level(0)
	p.play_cue("melee")
	ok = ok and not p.voices["melee"].playing
	p.hold(100,0.4)
	ok = ok and is_equal_approx(p.pose_remaining(144,0.35),0.4)
	ok = ok and is_equal_approx(p.pose_remaining(145,0.35),0.35)
	ok = ok and p.pose_remaining(110,0.0) == 0.0
	p.sync({"id":1,"map":2,"zone":1},{"id":1,"map":2,"zone":2},true)
	ok = ok and p.hold_until == -1
	ok = ok and Presentation.impact_cue({"combo":3,"skill":0}) == "finisher"
	ok = ok and Presentation.impact_cue({"skill":1}) == "energy"
	for map_id in range(19):
		ok = ok and not Presentation.map_ambient(map_id).is_empty()
	ok = ok and Presentation.map_ambient(-1).is_empty()
	ok = ok and Presentation.impact_cue({"skill":2,"race":1,"fusion_technique":true}) == "leaf_fusion"
	ok = ok and Presentation.impact_cue({"skill":2,"race":2}) == "crystal_cast"
	ok = ok and Presentation.event_cue("ITEM_PICKED") == "pickup" and Presentation.event_cue("BAG_FULL").is_empty()
	var old := {"id":1,"map":16,"zone":1,"players":[[1,"hero",0,100,0,0,50]],"mobs":[]}
	var mob := []
	mob.resize(25)
	mob.fill(0)
	mob[0] = 42
	mob[1] = 120
	mob[2] = 100
	mob[14] = 7
	old["mobs"] = [mob]
	var next := old.duplicate(true)
	next["mobs"][0][17] = 1
	ok = ok and Presentation.boss_cue(old,next) == "boss_warning"
	ok = ok and Presentation.boss_cue(next,next).is_empty()
	var impact := next.duplicate(true)
	impact["mobs"][0][17] = 2
	ok = ok and Presentation.boss_cue(next,impact) == "boss_impact"
	impact["players"][0][3] = 700
	ok = ok and Presentation.boss_cue(next,impact).is_empty()
	impact["players"][0][3] = 100
	impact["dungeon"] = {"id":99}
	ok = ok and Presentation.boss_cue(next,impact).is_empty()
	p.set_level(2)
	p.sync_ambient(16,true)
	var loop_stream := p.ambient_voice.stream as AudioStreamWAV
	ok = ok and p.ambient_key == "wind" and loop_stream != null and loop_stream.loop_mode == AudioStreamWAV.LOOP_FORWARD
	for cue in ["ui","pickup","reward","heal","melee","energy","boss_warning"]:
		p.play_cue(cue)
		ok = ok and p.active_count() <= 4
	p.set_level(0)
	ok = ok and p.active_count() == 0 and not p.ambient_voice.playing
	p.reset()
	ok = ok and p.ambient_key.is_empty() and p.last_cue.is_empty()
	p.queue_free()
	if not ok:
		printerr("FAIL Godot combat presentation")
		quit(1)
		return
	print("PASS Godot combat presentation imports and hold lifecycle")
	quit(0)
