extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	game.controls.show()
	game.logged = true
	game.state = {"id":1,"hp":100,"players":[[1,"Alpha",0,120,280,0,100],[2,"Beta",0,120,280,0,100]],"party":{"id":0,"leader":0,"members":[],"invite":{"name":"Beta","ticket":"sample","remainingMs":30000}}}
	game.refresh_party_panel()
	var ok: bool = game.quick_menu_button.text == "Menu !"
	game.toggle_party()
	ok = ok and game.party_panel.visible and not game.play_controls.visible and not game.party_create.disabled and not game.party_accept.disabled
	game.state["party"] = {"id":1,"leader":1,"members":[{"id":1,"name":"Alpha","hp":100,"maxHp":100,"map":0,"zone":1}],"invite":null}
	game.refresh_party_panel()
	ok = ok and game.party_create.disabled and not game.party_invite.disabled and game.party_accept.disabled
	game.state["party"]["members"].append({"id":2,"name":"Beta","hp":80,"maxHp":100,"map":0,"zone":2})
	game.refresh_party_panel()
	ok = ok and not game.party_kick.disabled and not game.party_transfer.disabled and game.party_invite.disabled
	game.state["dungeon"] = {"active":false,"id":0,"canStart":true,"canStartHard":true}
	game.refresh_party_panel()
	ok = ok and not game.dungeon_start.disabled and not game.dungeon_hard.disabled and game.dungeon_leave.disabled
	game.state["dungeon"] = {"active":true,"id":1,"alive":3,"remainingMs":170000,"cleared":false}
	game.refresh_party_panel()
	ok = ok and game.dungeon_start.disabled and game.dungeon_hard.disabled and not game.dungeon_leave.disabled and game.party_kick.disabled
	game.toggle_details()
	ok = ok and not game.details.visible
	game.toggle_party()
	ok = ok and game.play_controls.visible and not game.party_panel.visible
	game.logged = false
	if not ok:
		printerr("FAIL Godot party panel")
		quit(1)
		return
	print("PASS Godot party panel")
	quit(0)
