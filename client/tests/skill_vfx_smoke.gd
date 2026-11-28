extends SceneTree

# Actual Godot texture loading and legacy fallback, no network required.
func _initialize() -> void:
	var game = load("res://main.gd").new()
	var original_setting = ProjectSettings.get_setting("game/regional_skill_vfx",true)
	var original_advanced = ProjectSettings.get_setting("game/advanced_combat_vfx",true)
	ProjectSettings.set_setting("game/advanced_combat_vfx",true)
	var original_masterwork = ProjectSettings.get_setting("game/combat_masterwork_vfx",true)
	ProjectSettings.set_setting("game/combat_masterwork_vfx",true)
	ProjectSettings.set_setting("game/regional_skill_vfx",true)
	game.load_skill_vfx()
	var ok: bool = game.skill_vfx.size() == 9 and game.combat_masterwork_impacts != null
	if game.combat_masterwork_impacts != null:
		ok = ok and game.combat_masterwork_impacts.get_size() == Vector2(576,576)
	ok = ok and game.advanced_signature_flight != null and game.advanced_boss_slam != null
	if game.advanced_signature_flight != null and game.advanced_boss_slam != null:
		ok = ok and game.advanced_signature_flight.get_size() == Vector2(576,192) and game.advanced_boss_slam.get_size() == Vector2(1152,800)
	ProjectSettings.set_setting("game/advanced_combat_vfx",false)
	game.load_skill_vfx()
	ok = ok and game.advanced_signature_flight == null and game.advanced_boss_slam == null
	for name in ["native_laser_bolt","native_hit","native_uppercut","pixelfx_arcane_orb","combat_projectiles","signature0","signature1","signature2","pixelfx_heal"]:
		var original: Texture2D = load("res://assets/%s.png" % name)
		var selected: Texture2D = game.skill_texture(original)
		ok = ok and selected != null and selected.get_size() == original.get_size() and selected.resource_path == "res://assets/skill_%s.png" % name
	ProjectSettings.set_setting("game/combat_masterwork_vfx",false)
	game.load_skill_vfx()
	ok = ok and game.combat_masterwork_impacts == null and game.skill_vfx.size() == 9
	ProjectSettings.set_setting("game/regional_skill_vfx",false)
	game.load_skill_vfx()
	var legacy: Texture2D = load("res://assets/native_hit.png")
	ok = ok and game.skill_vfx.is_empty() and game.skill_texture(legacy) == legacy
	ProjectSettings.set_setting("game/regional_skill_vfx",original_setting)
	ProjectSettings.set_setting("game/combat_masterwork_vfx",original_masterwork)
	ProjectSettings.set_setting("game/advanced_combat_vfx",original_advanced)
	game.free()
	if not ok:
		printerr("FAIL Godot regional skill VFX imports and fallback")
		quit(1)
		return
	print("PASS Godot regional skill VFX imports and fallback")
	quit(0)
