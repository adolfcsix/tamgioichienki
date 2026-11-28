extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	game.controls.show()
	game.logged = true
	game.state = {"hp":100,"beans":2,"warehouseNear":true,"gear":[["coat",3,true]],"gloveItems":[]}
	game.toggle_details()
	var ok: bool = game.details.visible and game.bag_panel.is_visible_in_tree() and not game.play_controls.visible
	ok = ok and game.equipped_cells.size() == 5 and not game.equipped_cells[1].disabled
	game.select_equipped(3)
	ok = ok and game.selected_item == "coat"
	game.toggle_warehouse()
	ok = ok and game.warehouse_view and not game.equipped_cells[1].visible
	game.show_character_page(game.PAGE_TRAIN)
	ok = ok and game.training_panel.visible and not game.bag_panel.visible and not game.warehouse_view
	game.show_character_page(game.PAGE_PET)
	ok = ok and game.companion_panel.visible and not game.training_panel.visible
	game.toggle_pet_gear()
	ok = ok and game.pet_gear_panel.visible and not game.companion_panel.visible and game.character_tabs[2].button_pressed
	game.toggle_pet_gear()
	ok = ok and game.companion_panel.visible and not game.pet_gear_panel.visible
	game.toggle_details()
	ok = ok and not game.details.visible and game.play_controls.visible
	game.toggle_details()
	ok = ok and game.character_page == game.PAGE_BAG and game.character_tabs[0].button_pressed
	game.logged = false
	if not ok:
		printerr("FAIL Godot character menu page and equipped selection")
		quit(1)
		return
	print("PASS Godot character menu page and equipped selection")
	quit(0)
