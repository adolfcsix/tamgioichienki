extends SceneTree
## Runs two actual instances of the existing Godot game scene against local Java.
## Not a replacement for visual/touch/interactive acceptance.

func _initialize() -> void:
	call_deferred("run_smoke")

func wait_for(predicate: Callable, timeout_ms: int = 6000) -> bool:
	var deadline := Time.get_ticks_msec() + timeout_ms
	while Time.get_ticks_msec() < deadline:
		if predicate.call():
			return true
		await process_frame
	return false

func run_smoke() -> void:
	var game_scene := load("res://main.tscn") as PackedScene
	if game_scene == null:
		printerr("FAIL load game scene")
		quit(1)
		return
	var a = game_scene.instantiate()
	var b = game_scene.instantiate()
	root.add_child(a)
	root.add_child(b)
	a.name_field.text = "RuntimeA"
	b.name_field.text = "RuntimeB"
	a.connect_game()
	b.connect_game()
	var ready := await wait_for(func(): return a.logged and b.logged and a.state.get("players", []).size() == 2 and b.state.get("players", []).size() == 2)
	if not ready:
		printerr("FAIL two Godot clients did not share a map")
		quit(1)
		return
	print("PASS Godot scene, login and two-client snapshot")
	if a.item_masterwork == null or a.item_masterwork.get_size() != Vector2(416,288) or a.masterwork_icons.size() != 117:
		printerr("FAIL item masterwork atlas import")
		quit(1)
		return
	for type in range(1,40):
		for quality in range(3):
			var n := type-1
			var grade := quality if ((type >= 2 and type <= 6) or (type >= 8 and type <= 27)) else 0
			var expected := Rect2((n%13)*32,(floori(float(n)/13.0)+3*grade)*32,32,32)
			var icon: AtlasTexture = a.item_icon(type,quality)
			if icon == null or icon.atlas != a.item_masterwork or icon.region != expected:
				printerr("FAIL item icon mapping")
				quit(1)
				return
	print("PASS Godot item icon mapping across 39 IDs and three qualities")
	var navigation: Dictionary = a.state.get("worldNavigation",{})
	if navigation.get("access",[]).size() != 19 or int(navigation["access"][16]) != 1 or int(navigation["access"][9]) != 1 or int(navigation["access"][2]) != 0 or int(navigation["access"][15]) != 1:
		printerr("FAIL world guide server contract")
		quit(1)
		return
	a.toggle_world()
	if not a.world_panel.visible or a.play_controls.visible or not a.world_cells[0].text.contains("Đang ở") or not a.world_cells[16].text.contains("Khóa") or not a.world_cells[9].text.contains("Khóa") or not a.world_cells[2].text.contains("Khác hệ") or not a.world_hub.text.contains("Khóa"):
		printerr("FAIL world guide panel")
		quit(1)
		return
	a.toggle_journal()
	if a.journal_panel.visible:
		printerr("FAIL world guide modal isolation")
		quit(1)
		return
	a.toggle_world()
	if a.world_panel.visible or not a.play_controls.visible or int(a.state.get("map",-1)) != 0:
		printerr("FAIL world guide close")
		quit(1)
		return
	print("PASS Godot world navigation and modal isolation")
	# Parser/presentation test only; server scheduling covered by combat_combo.py.
	a.process_line("FX|%d|1|2|12|120|280|180|0|0|1|3" % int(a.state.get("id",0)))
	if a.effects.size() != 1 or int(a.effects[0].get("combo",0)) != 1 or int(a.effects[0].get("damage",0)) != 12:
		printerr("FAIL combo FX parser")
		quit(1)
		return
	var actor := int(a.state.get("id",0))
	for hit in range(1,4):
		a.process_line("FX|%d|1|2|12|120|280|180|0|0|%d|3" % [actor,hit])
		var expected_duration := 0.5 if hit == 3 and (a.native_player_enabled or a.regional_animation_enabled) else 0.2
		if int(a.attack_poses[actor].get("combo",0)) != hit or not is_equal_approx(float(a.attack_poses[actor].get("remaining",0.0)),expected_duration):
			printerr("FAIL combo pose selection")
			quit(1)
			return
	for entry in [[a.hero_rig_atlas,Vector2(1152,576)],[a.hero_gear_atlas,Vector2(1152,2880)],[a.combo_impact_atlas,Vector2(240,144)],[a.projectile_atlas,Vector2(240,96)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL combat art atlas dimensions")
			quit(1)
			return
	for entry in [[a.native_hit_atlas,Vector2(2040,240)],[a.native_uppercut_atlas,Vector2(3432,128)],[a.native_uppercut_hero,Vector2(128,192)],[a.native_uppercut_gear,Vector2(128,960)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL native combat atlas import")
			quit(1)
			return
	print("PASS Godot native combat atlas imports")
	var regional_hero := bool(ProjectSettings.get_setting("game/regional_hero", true))
	var expected_hero := "res://assets/regional_heroes.png" if regional_hero else "res://assets/rig_heroes.png"
	var expected_gear := "res://assets/regional_hero_equipment.png" if regional_hero else "res://assets/rig_equipment.png"
	var expected_uppercut := "res://assets/regional_uppercut_hero.png" if regional_hero else "res://assets/native_uppercut_hero.png"
	var expected_uppercut_gear := "res://assets/regional_uppercut_equipment.png" if regional_hero else "res://assets/native_uppercut_gear.png"
	if a.hero_rig_atlas.resource_path != expected_hero or a.hero_gear_atlas.resource_path != expected_gear or a.native_uppercut_hero.resource_path != expected_uppercut or a.native_uppercut_gear.resource_path != expected_uppercut_gear:
		printerr("FAIL regional hero paired atlas selection")
		quit(1)
		return
	print("PASS Godot regional hero paired atlas selection")
	if a.wearable_layout.size() != 12 or a.wearable_textures.size() != 12:
		printerr("FAIL wearable finish atlas import")
		quit(1)
		return
	print("PASS Godot wearable finish atlas imports")
	if a.equipment_cosmetics:
		if a.cosmetic_mantle_layout.size() != 12 or a.cosmetic_mantle_atlas == null or a.cosmetic_mantle_atlas.get_size() != Vector2(1024,22):
			printerr("FAIL cosmetic mantle atlas import")
			quit(1)
			return
		print("PASS Godot cosmetic mantle atlas import")
	for entry in [[a.boss_sprite,Vector2(768,96)],[a.boss_slam,Vector2(1152,160)],[a.boss_debris,Vector2(1152,160)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL boss phase and ground slam imports")
			quit(1)
			return
	print("PASS Godot boss phase and ground slam imports")
	for entry in [[a.native_player_atlas,Vector2(1536,576)],[a.native_player_gear,Vector2(1536,2880)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL native player atlas import")
			quit(1)
			return
	if a.native_player_frame(0,-1,219) != 0 or a.native_player_frame(0,-1,220) != 1 or a.native_player_frame(0,-1,400) != 2 or a.native_player_frame(0,-1,620) != 3 or a.native_player_frame(2,-1,700) != 11 or a.native_player_frame(11,-1,0) != 17 or a.native_player_frame(8,5,0) != 23:
		printerr("FAIL native player clip boundaries")
		quit(1)
		return
	for entry in [[a.native_animation_uppercut,Vector2(1088,192)],[a.native_animation_uppercut_gear,Vector2(1088,960)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL native animation atlas import")
			quit(1)
			return
	if a.native_finish_frame(0.5) != 5 or a.native_finish_frame(0.0) != 16 or a.native_finish_frame(1.0) != 5:
		printerr("FAIL native animation contact/recovery bounds")
		quit(1)
		return
	a.native_player_enabled = true
	a.process_line("FX|%d|1|2|11|120|280|180|0|0|3|3" % actor)
	if not is_equal_approx(float(a.attack_poses[actor].get("remaining",0.0)),0.5):
		printerr("FAIL native confirmed finisher timing")
		quit(1)
		return
	print("PASS Godot native uppercut timeline import and bounds")
	for entry in [[a.native_cast_atlas,Vector2(960,384)],[a.native_cast_gear,Vector2(960,1920)]]:
		if entry[0] == null or entry[0].get_size() != entry[1]:
			printerr("FAIL native casting atlas import")
			quit(1)
			return
	for race in [1,2]:
		a.process_line("FX|%d|1|2|22|120|280|180|%d|0" % [actor,race])
		if int(a.attack_poses[actor].get("cast",0)) != race or not is_equal_approx(float(a.attack_poses[actor].get("remaining",0.0)),0.6) or a.native_cast_frame(race,0.6) != 3 or a.native_cast_frame(race,0.0) != 14:
			printerr("FAIL native cast parser or bounds")
			quit(1)
			return
	a.process_line("FX|%d|1|1|12|120|280|180" % actor)
	if int(a.attack_poses[actor].get("cast",0)) != 0 or not is_equal_approx(float(a.attack_poses[actor].get("remaining",0.0)),0.3):
		printerr("FAIL legacy attack misclassified")
		quit(1)
		return
	print("PASS Godot native cast atlas and confirmed FX selection")
	a.update_race_preview()
	a.queue_redraw()
	await process_frame
	a.native_player_enabled = false
	a.update_race_preview()
	print("PASS Godot native player atlas and clip selection")
	await process_frame
	a.effects.clear()
	a.attack_poses.clear()
	print("PASS Godot combo FX parser")
	print("PASS Godot combat art atlas and pose selection")
	print("PASS Godot articulated hero and gear atlas import")
	# Isolated parser/position test, not a live elevated encounter.
	var saved_state: Dictionary = a.state
	a.state = {"mobElevations":{"1":220}}
	var raised: Vector2 = a.mob_position([1,360,75])
	var ground: Vector2 = a.mob_position([2,600,75])
	a.process_line("FX|%d|1|0|12|360|220|360|220" % actor)
	if raised != Vector2(360,220) or ground != Vector2(600,280) or a.effects.size() != 1 or a.effects[0]["destination"] != Vector2(360,200):
		printerr("FAIL elevated mob position and FX parser")
		quit(1)
		return
	a.state = saved_state
	a.effects.clear()
	a.attack_poses.clear()
	print("PASS Godot elevated mob position and FX parser")
	if a.elite_sprites.size() != 3:
		printerr("FAIL elite atlas count")
		quit(1)
		return
	for i in range(3):
		if a.elite_sprites[i] == null or a.elite_sprites[i].get_size() != Vector2(576,32):
			printerr("FAIL elite atlas import/dimensions")
			quit(1)
			return
	print("PASS Godot elite atlas import and dimensions")
	if a.mob_sprites.size() != 6:
		printerr("FAIL regional mob atlas count")
		quit(1)
		return
	for i in range(3):
		var tex: Texture2D = a.mob_sprites[i+3]
		if tex == null or tex.get_size() != Vector2(576,32) or tex.resource_path != ["res://assets/advanced_mob0.png", "res://assets/combat_forest_frog.png", "res://assets/combat_crystal_slime.png"][i]:
			printerr("FAIL regional combat model mapping")
			quit(1)
			return
	print("PASS Godot licensed combat model atlas mapping")
	if a.companion_sprites.size() != 3 or a.butterfly_atlas == null or a.heal_overlay == null:
		printerr("FAIL companion and PixelFX atlas imports")
		quit(1)
		return
	for atlas in a.companion_sprites:
		if atlas == null or atlas.get_size() != Vector2(384,32):
			printerr("FAIL companion atlas dimensions")
			quit(1)
			return
	if a.butterfly_atlas.get_size() != Vector2(1024,264) or a.heal_overlay.get_size() != Vector2(512,64):
		printerr("FAIL PixelFX atlas dimensions")
		quit(1)
		return
	a.process_line("FX|%d|1|2|22|120|280|180|1|10|280" % actor)
	if a.effects.size() != 1 or int(a.effects[0].get("heal",0)) != 10:
		printerr("FAIL healing FX parser")
		quit(1)
		return
	a.effects.clear()
	a.attack_poses.clear()
	print("PASS Godot companion and PixelFX atlas import and healing parser")
	if a.companion_gear_atlas == null or a.companion_gear_atlas.get_size() != Vector2(384,64) or not a.pet_guard_wear.disabled:
		printerr("FAIL companion gear import or locked UI")
		quit(1)
		return
	print("PASS Godot companion equipment atlas and locked controls")
	if a.companion_growth.size() != 3 or a.companion_growth_gear.size() != 3:
		printerr("FAIL growth atlas count")
		quit(1)
		return
	for race in range(3):
		if a.companion_growth[race] == null or a.companion_growth_gear[race] == null or a.companion_growth[race].get_size() != Vector2(576,144) or a.companion_growth_gear[race].get_size() != Vector2(576,288):
			printerr("FAIL growth atlas size")
			quit(1)
			return
	print("PASS Godot growth atlas imports")
	if a.open_slime_atlas == null or a.open_walker_atlas == null or a.open_orb_atlas == null:
		printerr("FAIL licensed model atlas imports")
		quit(1)
		return
	if a.open_slime_atlas.get_size() != Vector2(128,96) or a.open_walker_atlas.get_size() != Vector2(128,96) or a.open_orb_atlas.get_size() != Vector2(768,240):
		printerr("FAIL licensed model atlas dimensions")
		quit(1)
		return
	print("PASS Godot licensed model atlas import and dimensions")
	if a.native_character_atlas == null or a.native_character_atlas.get_size() != Vector2(768,192):
		printerr("FAIL native character atlas import")
		quit(1)
		return
	print("PASS Godot native character atlas import")
	a.process_line("PETFX|%d|1|18|120|280|180|280|1" % actor)
	if a.effects.size() != 1 or int(a.effects[0].get("skill",0)) != 4 or int(a.effects[0].get("damage",0)) != 18 or not a.pet_attack_poses.has(actor):
		printerr("FAIL companion orb parser")
		quit(1)
		return
	a.effects.clear()
	a.pet_attack_poses.clear()
	a.process_line("PETFX|%d|1|12|120|280|180|280" % actor)
	if a.effects.size() != 1 or int(a.effects[0].get("skill",-1)) != 0:
		printerr("FAIL legacy companion parser")
		quit(1)
		return
	a.effects.clear()
	a.pet_attack_poses.clear()
	print("PASS Godot companion orb and legacy PETFX parser")
	if a.hero_rig_atlas == null or a.transform_aura == null or a.transform_button == null or a.awaken_button == null:
		printerr("FAIL transformation imports")
		quit(1)
		return
	if a.transform_aura.get_size() != Vector2(960,240) or a.hero_rig_atlas.get_size() != Vector2(1152,576) or not a.transform_button.disabled or not a.awaken_button.disabled:
		printerr("FAIL transformation dimensions or locked UI")
		quit(1)
		return
	print("PASS Godot transformation imports and locked UI")
	if a.hero_rig_atlas == null or a.hero_rig_atlas.get_size() != Vector2(1152,576) or not a.fusion_button.disabled:
		printerr("FAIL fusion imports or locked UI")
		quit(1)
		return
	if a.transform_button.get_rect().intersects(a.awaken_button.get_rect()) or a.awaken_button.get_rect().intersects(a.fusion_button.get_rect()) or a.transform_button.get_rect().intersects(a.fusion_button.get_rect()) or a.fusion_button.get_rect().intersects(a.pet_assist_button.get_rect()):
		printerr("FAIL form/assist button overlap")
		quit(1)
		return
	print("PASS Godot fusion imports and button layout")
	if a.state.get("platforms", []).size() != 2 or a.login.visible or not a.controls.visible:
		printerr("FAIL terrain snapshot or login/HUD transition")
		quit(1)
		return
	a.toggle_details()
	if not a.details.visible or a.play_controls.visible:
		printerr("FAIL details/modal action visibility")
		quit(1)
		return
	a.toggle_details()
	if a.details.visible or not a.play_controls.visible:
		printerr("FAIL details close restores actions")
		quit(1)
		return
	print("PASS Godot HUD transition, terrain geometry and details toggle")
	a.toggle_journal()
	if not a.journal_panel.visible or a.play_controls.visible:
		printerr("FAIL journal modal")
		quit(1)
		return
	a.journal_tab.pressed.emit()
	if a.journal_view != 1 or not a.side_action.visible or not a.daily_action.visible or not a.side_action.disabled or not a.daily_action.disabled:
		printerr("FAIL optional quest locked tab")
		quit(1)
		return
	a.journal_tab.pressed.emit()
	if a.journal_view != 2 or not a.regional_action.visible or not a.regional_action.disabled:
		printerr("FAIL regional quest locked tab")
		quit(1)
		return
	a.toggle_journal()
	a.send_line("HOME")
	var home := await wait_for(func(): return a.state.get("privateHome",false) and a.state.get("players",[]).size() == 1 and b.state.get("players",[]).size() == 1)
	if not home:
		printerr("FAIL private home isolation")
		quit(1)
		return
	a.toggle_details()
	if not a.bag_panel.visible: a.toggle_bag()
	a.select_bag(0)
	a.warehouse_quantity.value = 1
	a.transfer_warehouse()
	var stored := await wait_for(func(): return a.state.get("warehouse",{}).get("beans",0) == 1 and a.state.get("beans",0) == 2)
	if not stored:
		printerr("FAIL warehouse deposit via UI")
		quit(1)
		return
	a.toggle_warehouse()
	a.select_bag(0)
	a.transfer_warehouse()
	var withdrawn := await wait_for(func(): return a.state.get("warehouse",{}).get("beans",0) == 0 and a.state.get("beans",0) == 3)
	if not withdrawn:
		printerr("FAIL warehouse withdrawal via UI")
		quit(1)
		return
	# Empty stone stack must be selectable in both views but not transferable.
	a.select_bag(1)
	if a.selected_item != "stone" or not a.warehouse_quantity.visible or not a.warehouse_action.disabled:
		printerr("FAIL empty stone vault UI")
		quit(1)
		return
	a.toggle_warehouse()
	a.select_bag(1)
	if a.selected_item != "stone" or not a.warehouse_quantity.visible or not a.warehouse_action.disabled or not a.equip_button.disabled:
		printerr("FAIL empty stone bag UI")
		quit(1)
		return
	a.toggle_details()
	print("PASS Godot warehouse UI deposit/withdraw")
	a.send_line("HOME")
	var returned := await wait_for(func(): return not a.state.get("privateHome",false) and a.state.get("players",[]).size() == 2 and b.state.get("players",[]).size() == 2)
	if not returned:
		printerr("FAIL private home exit")
		quit(1)
		return
	print("PASS Godot journal and private home transition")
	# Move using the real input loop; wait on server's proximity field.
	a.touch_x = 1
	var at_shop := await wait_for(func(): return a.state.get("shopNear",false))
	a.touch_x = 0
	a.send_line("INPUT|0|0")
	if not at_shop:
		printerr("FAIL merchant proximity")
		quit(1)
		return
	a.open_npc()
	if not a.npc_panel.visible or a.npc_mode != "shop" or a.play_controls.visible:
		printerr("FAIL merchant panel")
		quit(1)
		return
	a.select_shop_item(1)
	a.shop_qty.value = 3
	a.confirm_shop(false)
	a.shop_confirm.confirmed.emit()
	a.shop_confirm.hide()
	var sold := await wait_for(func(): return a.state.get("beans",-1) == 0 and a.state.get("gold",-1) == 3)
	if not sold:
		printerr("FAIL merchant stack sale via UI")
		quit(1)
		return
	a.shop_qty.value = 1
	a.confirm_shop(true)
	a.shop_confirm.confirmed.emit()
	a.shop_confirm.hide()
	var bought := await wait_for(func(): return a.state.get("beans",0) == 1 and a.state.get("gold",-1) == 0)
	if not bought:
		printerr("FAIL merchant purchase via UI")
		quit(1)
		return
	a.close_npc()
	print("PASS Godot merchant UI sale and purchase")
	# Use real mentor proximity and journal actions (no direct mutation of server state).
	a.touch_x = -1
	var at_mentor := await wait_for(func(): return a.state.get("mentorNear",false))
	a.touch_x = 0
	a.send_line("INPUT|0|0")
	if not at_mentor:
		printerr("FAIL optional quest mentor proximity")
		quit(1)
		return
	a.toggle_journal()
	a.journal_action.pressed.emit()
	var accepted_main := await wait_for(func(): return a.state.get("quest",0) == 1)
	if not accepted_main:
		printerr("FAIL main quest accept via journal")
		quit(1)
		return
	a.journal_tab.pressed.emit()
	a.side_action.pressed.emit()
	a.daily_action.pressed.emit()
	var accepted_extra := await wait_for(func(): return a.state.get("extraQuests",{}).get("sideStage",0) == 1 and a.state.get("extraQuests",{}).get("dailyStage",0) == 1)
	if not accepted_extra or not a.side_action.disabled or not a.daily_action.disabled:
		printerr("FAIL optional quest acceptance and claim gating")
		quit(1)
		return
	# Fresh character must not be able to accept a deep contract or equip locked titles.
	a.journal_view = 7
	a.update_hud()
	if not a.contract_action.visible or not a.contract_action.disabled or not a.contract_cycle.disabled or a.title_action.visible:
		printerr("FAIL locked field contract journal")
		quit(1)
		return
	a.journal_view = 8
	a.update_hud()
	if not a.title_options.visible or a.title_options.item_count != 19 or a.contract_action.visible:
		printerr("FAIL achievement journal catalog")
		quit(1)
		return
	a.title_options.select(18)
	a.update_hud()
	if not a.title_action.disabled or not a.journal_text.text.contains("Chưa mở khóa"):
		printerr("FAIL locked title action")
		quit(1)
		return
	a.journal_view = 1
	a.update_hud()
	print("PASS Godot progression journal locked contract and title")
	a.toggle_journal()
	print("PASS Godot optional quest tab and acceptance")
	# Forge panel must open from real proximity, and a bean cannot be refined.
	a.touch_x = 1
	var at_forge := await wait_for(func(): return a.state.get("forgeNear",false))
	a.touch_x = 0
	a.send_line("INPUT|0|0")
	if not at_forge:
		printerr("FAIL forge proximity")
		quit(1)
		return
	a.open_npc()
	a.npc_choice(0)
	a.select_bag(0)
	if not a.details.visible or not a.bag_panel.is_visible_in_tree() or not a.forge_button.visible or not a.forge_button.disabled:
		printerr("FAIL forge inventory and bean gating")
		quit(1)
		return
	a.toggle_details()
	print("PASS Godot forge inventory and bean gating")
	a.send_line("ZONE|2")
	var isolated := await wait_for(func(): return a.state.get("zone", 0) == 2 and a.state.get("players", []).size() == 1 and b.state.get("players", []).size() == 1)
	if not isolated:
		printerr("FAIL Godot zone isolation")
		quit(1)
		return
	print("PASS Godot zone isolation")
	a.disconnect_game()
	var removed := await wait_for(func(): return not a.logged and not a.session_token.is_empty())
	if not removed:
		printerr("FAIL client disconnect state")
		quit(1)
		return
	# Inject explicit server responses to exercise the retry policy deterministically.
	var saved_session: String = a.session_token
	a.joining = true
	a.resume_attempts = 4
	a.process_line("E|RESUME_PENDING")
	if a.joining or a.session_token != saved_session or a.resume_button.disabled or a.resume_retry_at != 0 or a.resume_attempts != 0:
		printerr("FAIL pending resume retry budget")
		quit(1)
		return
	a.joining = true
	a.resume_attempts = 1
	a.process_line("E|RESUME_PENDING")
	if a.joining or a.session_token != saved_session or a.resume_button.disabled or a.resume_retry_at <= Time.get_ticks_msec():
		printerr("FAIL pending resume must preserve token and schedule retry")
		quit(1)
		return
	print("PASS Godot pending resume preserves retry token")
	a.disconnect_game()
	if a.resume_retry_at != 0 or a.resume_attempts != 0:
		printerr("FAIL explicit disconnect cancels retry")
		quit(1)
		return
	# A non-pending error must not schedule another connection.
	a.joining = true
	a.resume_attempts = 1
	a.process_line("E|SERVER_FULL")
	if a.resume_retry_at != 0 or a.resume_attempts != 0 or a.session_token != saved_session:
		printerr("FAIL non-pending response retry policy")
		quit(1)
		return
	# A genuinely invalid token is cleared, never retried. Use a fake token here.
	a.session_token = "invalid-test-token"
	a.joining = true
	a.resume_attempts = 1
	a.process_line("E|RESUME_INVALID")
	if a.resume_retry_at != 0 or a.resume_attempts != 0 or not a.session_token.is_empty() or not a.resume_button.disabled:
		printerr("FAIL invalid resume clears token")
		quit(1)
		return
	a.session_token = saved_session
	# Re-arm one retry and let the actual client reconnect without another click.
	a.joining = true
	a.resume_attempts = 1
	a.process_line("E|RESUME_PENDING")
	var resumed := await wait_for(func(): return a.logged and a.state.get("zone", 0) == 2)
	if not resumed or a.resume_attempts != 0 or a.resume_retry_at != 0 or a.session_token == saved_session:
		printerr("FAIL Godot reconnect")
		quit(1)
		return
	print("PASS Godot reconnect")
	print("PASS Godot bounded pending resume auto retry")
	a.logout_game()
	b.logout_game()
	quit(0)
