extends SceneTree

func player(form: int = 0, hp: int = 100, id: int = 7) -> Array:
	return [id,"FormTest",0,120,280,0,hp,31,form == 1,form == 2]

func snapshot(players: Array, zone: int = 1) -> Dictionary:
	return {"map":1,"zone":zone,"players":players}

func _initialize() -> void:
	var game = load("res://main.gd").new()
	var advanced_setting = ProjectSettings.get_setting("game/advanced_combat_vfx",true)
	ProjectSettings.set_setting("game/advanced_combat_vfx",true)
	var setting = ProjectSettings.get_setting("game/regional_form_vfx",true)
	ProjectSettings.set_setting("game/regional_form_vfx",true)
	game.load_form_vfx()
	var ok: bool = game.regional_form_aura != null and game.regional_form_release != null
	if ok:
		ok = game.regional_form_aura.get_size() == Vector2(960,480) and game.regional_form_release.get_size() == Vector2(768,576)
	ok = ok and game.advanced_form_aura != null
	if game.advanced_form_aura != null:
		ok = ok and game.advanced_form_aura.get_size() == Vector2(960,480)
	ProjectSettings.set_setting("game/advanced_combat_vfx",false)
	game.load_form_vfx()
	ok = ok and game.advanced_form_aura == null and game.regional_form_aura != null
	var fx = game.form_fx
	fx.sync(snapshot([]),snapshot([player(1)]),0)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([player()]),snapshot([player(1)]),100)
	ok = ok and fx.frame(7,1,100) == 0 and fx.frame(7,1,699) == 7 and fx.frame(7,1,700) == -1
	fx.sync(snapshot([player(1)]),snapshot([player(1)]),200)
	ok = ok and fx.frame(7,1,200) == 1
	fx.sync(snapshot([player(1)]),snapshot([player(2)]),300)
	ok = ok and fx.frame(7,2,300) == 0 and fx.frame(7,1,300) == -1
	fx.sync(snapshot([player(2)]),snapshot([player(2,0)]),350)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([player(0,0)]),snapshot([player(1)]),400)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([player()]),snapshot([player(2)]),500)
	fx.sync(snapshot([player(2)]),snapshot([player(2)],2),550)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([player()],2),snapshot([player(2)],2),600)
	fx.sync(snapshot([player(2)],2),snapshot([],2),650)
	ok = ok and fx.releases.is_empty()
	fx.sync(snapshot([player()]),snapshot([player(1)]),700)
	fx.sync(snapshot([player(1)]),snapshot([player()]),750)
	ok = ok and fx.releases.is_empty()
	ProjectSettings.set_setting("game/regional_form_vfx",false)
	game.load_form_vfx()
	ok = ok and game.regional_form_aura == null and game.regional_form_release == null and fx.releases.is_empty()
	ProjectSettings.set_setting("game/regional_form_vfx",setting)
	ProjectSettings.set_setting("game/advanced_combat_vfx",advanced_setting)
	game.free()
	if not ok:
		printerr("FAIL Godot form VFX imports and snapshot lifecycle")
		quit(1)
		return
	print("PASS Godot form VFX imports and snapshot lifecycle")
	quit(0)
