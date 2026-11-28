extends SceneTree

# Isolated GDScript state/atlas test; no network or saved data.
func packet(players: Array, zone: int = 1) -> String:
	return "S|"+JSON.stringify({"map":1,"zone":zone,"players":players,"solids":[],"platforms":[]})

func player(y: float = 280.0, form: int = 0, dx: int = 0, hp: int = 100) -> Array:
	return [7,"MotionTest",0,120,y,dx,hp,31,form == 1,form == 2]

func _initialize() -> void:
	var game = load("res://main.gd").new()
	game.native_player_enabled = true
	var ok := true
	for entry in [["native_motion.png",Vector2(1536,576)],["native_motion_gear.png",Vector2(1536,2880)]]:
		var texture: Texture2D = load("res://assets/"+str(entry[0]))
		ok = ok and texture != null and texture.get_size() == entry[1]
	game.process_line(packet([player(280,1)]))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player()]))
	game.process_line(packet([player(280,1)]))
	ok = ok and game.native_motion_poses.get(7,{}).get("kind",-1) == 0
	var deadline: int = game.native_motion_poses.get(7,{}).get("until",0)
	game.process_line(packet([player(280,1)]))
	ok = ok and game.native_motion_poses.get(7,{}).get("until",0) == deadline
	game.process_line(packet([player(280,1,1)]))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player(280,1)]))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player()]))
	game.process_line(packet([player(280,2)]))
	ok = ok and game.native_motion_poses.get(7,{}).get("kind",-1) == 0
	game.process_line("FX|7|1|0|12|120|280|180")
	ok = ok and game.native_motion_poses.is_empty()
	game.attack_poses.clear()
	game.process_line(packet([player(240,2)]))
	game.process_line(packet([player(280,2)]))
	ok = ok and game.native_motion_poses.get(7,{}).get("kind",-1) == 1
	game.process_line(packet([player(280,2,0,0)]))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player(280,2)]))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player(240,2)]))
	game.process_line(packet([player(280,2)]))
	game.process_line(packet([player(280,2)],2))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([],2))
	game.process_line(packet([player(280,2)],2))
	ok = ok and game.native_motion_poses.is_empty()
	game.native_player_enabled = false
	game.process_line(packet([player()],2))
	game.process_line(packet([player(280,1)],2))
	ok = ok and game.native_motion_poses.is_empty()
	ok = ok and game.native_motion_frame(0,600) == 4 and game.native_motion_frame(0,0) == 11
	ok = ok and game.native_motion_frame(1,300) == 14 and game.native_motion_frame(1,0) == 23
	game.regional_animation_enabled = true
	game.process_line(packet([player()],3))
	game.process_line(packet([player(240)],3))
	game.process_line(packet([player(280)],3))
	ok = ok and game.native_motion_poses.get(7,{}).get("kind",-1) == 1
	game.process_line(packet([player(280,0,1)],3))
	ok = ok and game.native_motion_poses.is_empty()
	game.process_line(packet([player(280,0)],3))
	game.process_line(packet([player(280,2)],3))
	ok = ok and game.native_motion_poses.get(7,{}).get("kind",-1) == 0
	game.process_line("FX|7|1|2|22|120|280|180|1|0")
	ok = ok and game.native_motion_poses.is_empty() and is_equal_approx(float(game.attack_poses[7]["remaining"]),0.6)
	for entry in [["regional_locomotion.png",Vector2(1024,576)],["regional_locomotion_gear.png",Vector2(1024,2880)],["regional_motion.png",Vector2(1536,576)],["regional_motion_gear.png",Vector2(1536,2880)],["regional_cast.png",Vector2(960,384)],["regional_cast_gear.png",Vector2(960,1920)],["regional_finisher.png",Vector2(1088,192)],["regional_finisher_gear.png",Vector2(1088,960)]]:
		var texture: Texture2D = load("res://assets/"+str(entry[0]))
		ok = ok and texture != null and texture.get_size() == entry[1]
	ok = ok and game.regional_locomotion_frame(0,0,0) == 0 and game.regional_locomotion_frame(0,899,0) == 3
	ok = ok and game.regional_locomotion_frame(2,0,0) == 4 and game.regional_locomotion_frame(2,399,0) == 11
	ok = ok and game.regional_locomotion_frame(6,0,0) == 12 and game.regional_locomotion_frame(6,299,0) == 15
	game.free()
	if not ok:
		printerr("FAIL Godot native motion state/atlas contract")
		quit(1)
		return
	print("PASS Godot native motion state/atlas contract")
	quit(0)
