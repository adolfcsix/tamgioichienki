extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	game.controls.show()
	game.logged = true
	var move = game.movement_input
	move.active = true
	var ok: bool = move.capture_press(0,Vector2(80,280),true) and move.axes == Vector2i(1,-1)
	ok = ok and game.touch_x == 1 and game.touch_y == -1
	ok = ok and move.capture_press(1,Vector2(124,282),true)
	ok = ok and move.jump_owner == 1 and move.pad_owner == 0
	ok = ok and move.capture_release(1,Vector2(124,282)) and move.axes == Vector2i(1,-1)
	ok = ok and move.capture_press(2,Vector2(422,328),true)
	ok = ok and move.capture_release(2,Vector2(422,328)) and game.selected_skill == 1
	ok = ok and move.axes == Vector2i(1,-1)
	ok = ok and move.capture_drag(0,Vector2(20,305)) and move.axes == Vector2i(-1,0)
	ok = ok and move.capture_press(3,Vector2(85,305),true) and move.pad_owner == 0
	ok = ok and move.capture_release(3,Vector2(85,305)) and move.axes == Vector2i(-1,0)
	ok = ok and move.capture_release(0,Vector2(20,305),true) and move.axes == Vector2i.ZERO
	ok = ok and move.capture_press(4,Vector2(374,328),true)
	ok = ok and move.capture_release(4,Vector2(374,328),true) and game.selected_skill == 1
	# Two fingers on one action can trigger only the original owner.
	ok = ok and move.capture_press(7,Vector2(312,328),true)
	ok = ok and move.capture_press(8,Vector2(312,328),true)
	ok = ok and move.capture_release(8,Vector2(312,328)) and not game.quick_menu.visible
	ok = ok and move.capture_release(7,Vector2(312,328)) and game.quick_menu.visible
	game.toggle_quick_menu()
	# An action disabled on press must not activate if a snapshot enables it before release.
	game.attack_button.disabled = true
	ok = ok and move.capture_press(9,Vector2(374,328),true)
	game.attack_button.disabled = false
	ok = ok and move.capture_release(9,Vector2(374,328)) and game.selected_skill == 1
	ok = ok and move.capture_press(5,Vector2(80,305),true)
	game.toggle_skill_book()
	ok = ok and move.axes == Vector2i.ZERO and move.captures.is_empty() and game.touch_x == 0
	game.toggle_skill_book()
	ok = ok and move.capture_press(6,Vector2(80,305),true)
	game._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	ok = ok and not move.active and move.axes == Vector2i.ZERO and move.captures.is_empty()
	game.logged = false
	if not ok:
		printerr("FAIL Godot classic movement ownership and modal cleanup")
		quit(1)
		return
	print("PASS Godot classic movement ownership and modal cleanup")
	quit(0)
