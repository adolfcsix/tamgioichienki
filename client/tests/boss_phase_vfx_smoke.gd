extends SceneTree

func mob(phase: int, hp: int = 100) -> Array:
	var m: Array = []
	m.resize(25)
	m[0] = 12
	m[2] = hp
	m[8] = phase
	m[23] = "Phong Bạo Long"
	return m

func snapshot(mobs: Array, dungeon: int = 0, zone: int = 1) -> Dictionary:
	return {"id":7,"map":16,"zone":zone,"dungeon":{"id":dungeon},"mobs":mobs}

func _initialize() -> void:
	var game = load("res://main.gd").new()
	var original = ProjectSettings.get_setting("game/cinematic_combat_vfx",true)
	ProjectSettings.set_setting("game/cinematic_combat_vfx",true)
	game.load_skill_vfx()
	game.load_form_vfx()
	var ok: bool = game.cinematic_boss_phase != null and game.cinematic_finisher != null and game.cinematic_form_release != null
	if ok:
		ok = game.cinematic_boss_phase.get_size() == Vector2(768,960) and game.cinematic_finisher.get_size() == Vector2(1980,128) and game.cinematic_form_release.get_size() == Vector2(768,576)
	var fx = game.boss_phase_fx
	fx.sync({},snapshot([mob(2)]),0)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([mob(1)]),snapshot([mob(2)]),100)
	ok = ok and fx.frame(12,2,100) == 0 and fx.frame(12,2,699) == 7 and fx.frame(12,2,700) == -1
	fx.sync(snapshot([mob(2)]),snapshot([mob(2)]),250)
	ok = ok and fx.frame(12,2,250) == 2
	fx.sync(snapshot([mob(2)]),snapshot([mob(3)]),300)
	ok = ok and fx.frame(12,3,300) == 0 and fx.frame(12,2,300) == -1
	fx.sync(snapshot([mob(3)]),snapshot([mob(3,0)]),350)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([mob(1,0)]),snapshot([mob(2)]),400)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([mob(1)]),snapshot([mob(3)],1),450)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([mob(1)]),snapshot([mob(2)]),500)
	fx.sync(snapshot([mob(2)]),snapshot([]),550)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([mob(1)]),snapshot([mob(2)]),600)
	fx.sync(snapshot([mob(2)]),snapshot([mob(1)]),650)
	ok = ok and fx.releases.is_empty()
	ProjectSettings.set_setting("game/cinematic_combat_vfx",false)
	game.load_skill_vfx()
	game.load_form_vfx()
	ok = ok and game.cinematic_boss_phase == null and game.cinematic_finisher == null and game.cinematic_form_release == null and fx.releases.is_empty()
	ProjectSettings.set_setting("game/cinematic_combat_vfx",original)
	game.free()
	if not ok:
		printerr("FAIL Godot cinematic combat phase lifecycle")
		quit(1)
		return
	print("PASS Godot cinematic combat phase lifecycle")
	quit(0)
