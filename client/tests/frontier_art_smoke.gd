extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	var ok: bool = game.frontier_terrain.size() == 3
	ok = ok and game.world_master_far.size() == 16 and game.world_master_mid.size() == 16 and game.world_master_near.size() == 15
	for i in range(16):
		ok = ok and game.world_master_far[i].get_size() == Vector2(320,180)
		ok = ok and game.world_master_mid[i].get_size() == Vector2(320,180)
		if i < 15:
			ok = ok and game.world_master_near[i].get_size() == Vector2(320,180)
	for i in range(3):
		ok = ok and game.FRONTIER_PROPS[i].size() == 5
		ok = ok and game.frontier_terrain[i].get_size() == Vector2(128,32)
		game.state["map"] = 12+i
		game.state["platforms"] = [[192,288,232]]
		game.state["solids"] = [[352,448,128,160]]
		game.queue_redraw()
		await process_frame
		await process_frame
	ok = ok and game.deep_world_far.size() == 3 and game.deep_world_mid.size() == 3 and game.deep_world_near.size() == 3
	for i in range(3):
		ok = ok and game.deep_world_far[i].get_size() == Vector2(320,180)
		ok = ok and game.deep_world_mid[i].get_size() == Vector2(320,180)
		ok = ok and game.deep_world_near[i].get_size() == Vector2(320,180)
		game.state["map"] = 16+i
		game.state["privateHome"] = false
		for offset in [0.0,400.0,639.5,800.0]:
			game.camera_x = offset
			game.queue_redraw()
			await process_frame
			await process_frame
	ok = ok and game.REGIONAL_PROPS.size() == 12
	ok = ok and game.regional_homes.get_size() == Vector2(192,56)
	for i in range(12):
		game.state["map"] = i
		game.state["privateHome"] = i >= 6 and i <= 8
		game.queue_redraw()
		await process_frame
		await process_frame
	ok = ok and game.hub_city.get_size() == Vector2(720,180)
	ok = ok and game.hub_terrain.get_size() == Vector2(64,32)
	game.state["map"] = 15
	game.state["privateHome"] = false
	game.state["platforms"] = []
	game.state["solids"] = []
	game.state["worldNavigation"] = {"left":null,"right":{"map":0,"locked":false}}
	for offset in [0.0,400.0,800.0]:
		game.camera_x = offset
		game.queue_redraw()
		await process_frame
		await process_frame
	ok = ok and game.environment_glow.get_size() == Vector2(64,64)
	var fx = load("res://environment_fx.gd")
	ok = ok and fx.particle_count(0) == 0 and fx.particle_count(1) == 0 and fx.particle_count(2) == 12
	for quality in range(3):
		game.environment_quality = quality
		for map_id in range(19):
			game.state["map"] = map_id
			game.state["privateHome"] = map_id >= 6 and map_id <= 8
			ok = ok and fx.profile(map_id) >= 0
			game.queue_redraw()
			await process_frame
			await process_frame
	# Exercise the real GDScript interval helper against a brute-force oracle.
	var visibility = load("res://render_visibility.gd")
	for interval in [Vector2i(0,1440),Vector2i(17,50),Vector2i(400,1090),Vector2i(1160,1290)]:
		for camera in [0.0,17.0,17.5,49.0,400.0,639.5,640.0,800.0]:
			var cols: Vector2i = visibility.tile_columns(interval.x,interval.y,camera)
			var expected: Array = []
			for wx in range(interval.x,interval.y,32):
				if min(wx+32,interval.y) > camera and wx < camera+640.0:
					expected.append(int((wx-interval.x)/32))
			ok = ok and range(cols.x,cols.y) == expected
	ok = ok and not visibility.actor_visible(-73.0,72.0) and visibility.actor_visible(-71.0,72.0)
	ok = ok and not visibility.actor_visible(713.0,72.0) and visibility.actor_visible(711.0,72.0)
	if game.regional_monster_art_enabled:
		ok = ok and game.regional_monsters.get_size() == Vector2(1152,1344)
		ok = ok and game.deep_monsters.get_size() == Vector2(1152,768)
		ok = ok and game.regional_boss.get_size() == Vector2(1536,192)
		ok = ok and game.boss_masterwork.get_size() == Vector2(1536,1440)
	var boss_names := ["Phong Bạo Long","Cổ Mộc Thần","Tinh Uyên Ma Giáp","Thạch Tâm Hộ Chủ","Thạch Tâm Hộ Chủ - Cuồng Nộ"]
	var boss_maps := [16,17,18,9,9]
	for variant in range(5):
		for phase in range(1,4):
			ok = ok and game.boss_masterwork_row(boss_maps[variant],boss_names[variant],phase) == variant*3+phase-1
	ok = ok and game.boss_masterwork_row(9,"Hộ Vệ Cổ Thạch",2) == -1
	ok = ok and game.boss_masterwork_row(16,"",1) == -1
	for race in range(3):
		ok = ok and game.regional_monster_row(race,race,false,false,false,0) == race
		ok = ok and game.regional_monster_row(3+race,race,true,false,false,0) == 3+race
		ok = ok and game.regional_monster_row(3+race,race,true,true,false,0) == 6+race
		for role in range(4):
			ok = ok and game.deep_monster_row(race,role) == race*4+role
			ok = ok and game.regional_monster_row(3+race,race,true,role==3,true,role) == 9+race*4+role
	game.free()
	if not ok:
		printerr("FAIL Godot frontier scenery contract")
		quit(1)
		return
	print("PASS Godot frontier scenery contract")
	quit(0)
