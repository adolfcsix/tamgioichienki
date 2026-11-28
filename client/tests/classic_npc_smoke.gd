extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	game.controls.show()
	game.logged = true
	game.state = {"hp":100,"mentorNear":true,"quest":0}
	game.open_npc()
	var ok: bool = game.npc_panel.visible and game.npc_mode == "mentor" and not game.play_controls.visible
	ok = ok and game.npc_panel.size == Vector2(400,186) and game.npc_portrait.texture != null
	ok = ok and game.npc_more.visible and not game.npc_quest.disabled and game.npc_train.disabled
	game.state["mentorNear"] = false
	game.update_npc()
	ok = ok and not game.npc_panel.visible and game.play_controls.visible
	game.state = {"hp":100,"forgeNear":true}
	game.open_npc()
	ok = ok and game.npc_mode == "forge" and not game.npc_train.visible
	game.npc_choice(0)
	ok = ok and game.details.visible and not game.npc_panel.visible
	game.toggle_details()
	game.state = {"hp":100,"keeperNear":true,"warehouseNear":true}
	game.open_npc()
	game.npc_choice(0)
	ok = ok and game.details.visible and game.warehouse_view
	game.toggle_details()
	game.state = {"hp":100,"shopNear":true}
	game.open_npc()
	ok = ok and game.npc_mode == "shop" and game.npc_panel.size == Vector2(496,270) and game.shop_buy.disabled and not game.npc_quest.visible
	ok = ok and game.shop_cells.size() == 7
	game.state["shopBuyPrices"] = [0,3,12,14,10,10,13,8]
	game.state["shopSellPrices"] = [0,1,5,6,4,4,5,0]
	game.state["gold"] = 16
	game.state["stones"] = 98
	game.select_shop_item(7)
	ok = ok and not game.shop_buy.disabled and game.shop_sell.disabled
	game.shop_qty.value = 2
	game.update_npc()
	ok = ok and game.shop_buy.disabled
	game.state["shopBuyPrices"].append_array([35,40,45,50])
	game.state["shopSellPrices"].append_array([11,13,15,16])
	game.state["gearCatalog"] = {"8":{"slot":3,"tier":2,"race":-1,"power":60,"bonus":4,"name":"Áo võ giả"}}
	game.state["gold"] = 100
	game.state["power"] = 59
	game.cycle_shop_page()
	ok = ok and game.shop_selected == 8 and game.shop_buy.disabled and game.shop_cells[4].visible
	game.state["power"] = 60
	game.update_npc()
	ok = ok and not game.shop_buy.disabled and game.item_slot(8) == 3
	game.shop_pending = "BUY|1|1"
	game.state["hp"] = 0
	game.update_npc()
	ok = ok and not game.npc_panel.visible and game.shop_pending.is_empty()
	game.logged = false
	if not ok:
		printerr("FAIL Godot classic NPC dialogue and role routing")
		quit(1)
		return
	print("PASS Godot classic NPC dialogue and role routing")
	quit(0)
