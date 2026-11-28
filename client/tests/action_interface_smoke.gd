extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var scene := load("res://main.tscn") as PackedScene
	var game = scene.instantiate()
	root.add_child(game)
	await process_frame
	var ok := game.action_icons.size() == 8 and game.bag_styles.size() == 4
	var buttons: Array = [game.attack_button,game.blast_button,game.signature_button,game.pet_attack_button,game.pet_orb_button,game.bean_button,game.cast_button]
	for i in range(buttons.size()):
		var b: Button = buttons[i]
		ok = ok and b.icon != null and b.get_rect().end.x <= 640 and b.get_rect().end.y <= 360
		for j in range(i+1,buttons.size()):
			ok = ok and not b.get_rect().intersects(buttons[j].get_rect())
	ok = ok and game.skill_slots.size() == 5 and game.selected_skill == 0 and not game.quick_menu.visible
	game.select_skill(2)
	ok = ok and game.selected_skill == 2 and game.cast_button.icon == game.signature_button.icon
	ok = ok and game.selected_skill_caption.text == "Chiêu riêng · Sẵn sàng"
	var caption_rect: Rect2 = game.selected_skill_caption.get_parent().get_rect()
	ok = ok and not caption_rect.intersects(game.cast_button.get_rect())
	for b in buttons:
		ok = ok and not caption_rect.intersects(b.get_rect())
	game.set_slot_status(game.signature_button,"2.4s","Song Tâm Chấn · 30 KI")
	ok = ok and game.signature_button.get_theme_stylebox("normal") == game.slot_style("selected")
	game.signature_button.disabled = true
	game.refresh_cast_button()
	ok = ok and game.cast_button.disabled and game.selected_skill_caption.text == "Song Tâm Chấn · 2.4s"
	game.select_skill(0)
	ok = ok and not game.cast_button.disabled
	game.toggle_quick_menu()
	ok = ok and game.quick_menu.visible
	game.toggle_quick_menu()
	ok = ok and not game.quick_menu.visible
	# Exercise the real slot swap and modal, without issuing a network command.
	game.logged = true
	game.toggle_skill_book()
	ok = ok and game.skill_book.visible and not game.play_controls.visible
	game.choose_book_skill(2)
	game.assign_book_skill(0)
	ok = ok and game.skill_order == [2,1,0,3,4]
	ok = ok and game.signature_button.position == Vector2(352,306) and game.attack_button.position == Vector2(448,306)
	ok = ok and game.book_slots[0].icon == game.signature_button.icon
	game.choose_book_skill(4)
	game.assign_book_skill(1)
	ok = ok and game.skill_order == [2,4,0,3,1]
	game.reset_skill_order()
	ok = ok and game.skill_order == [0,1,2,3,4]
	game.toggle_skill_book()
	ok = ok and not game.skill_book.visible and game.play_controls.visible
	game.logged = false
	for i in range(game.bag_cells.size()):
		var cell: Button = game.bag_cells[i]
		var count: Label = game.bag_counts[i]
		ok = ok and cell.get_rect().end.x <= 480 and cell.get_rect().end.y <= 184
		ok = ok and count.get_rect().end.y <= cell.size.y
	if not ok:
		printerr("FAIL Godot combat action and inventory layout")
		quit(1)
		return
	print("PASS Godot combat action and inventory layout")
	quit(0)
