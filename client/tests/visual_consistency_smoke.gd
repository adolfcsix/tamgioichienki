extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var scene := load("res://main.tscn") as PackedScene
	var game = scene.instantiate()
	root.add_child(game)
	game.hud.text = "WWWWWWWWWWWWWWWW"
	game.hud_power.text = "Sức mạnh 2147483647"
	game.hud_gold.text = "Vàng 2147483647"
	game.map_label.text = "Cao Nguyên Gió · K2"
	game.map_label.tooltip_text = game.map_label.text
	await process_frame
	var ok := true
	var rows: Array = [game.hud.get_rect(),game.hud_power.get_rect(),game.hud_gold.get_rect()]
	for rect in rows:
		ok = ok and rect.end.x <= 250.0 and rect.end.y <= 53.0
	ok = ok and not rows[0].intersects(rows[1]) and not rows[1].intersects(rows[2])
	ok = ok and game.map_label.get_rect().end.x <= 570.0 and game.map_label.clip_text
	for race in range(3):
		for form in range(3):
			var player := [1,"Test",race,0,0,0,100,0,form == 1,form == 2]
			ok = ok and game.motion_form(player) == form
	if not ok:
		printerr("FAIL Godot bounded HUD and portrait layout")
		quit(1)
		return
	print("PASS Godot bounded HUD and portrait layout")
	quit(0)
