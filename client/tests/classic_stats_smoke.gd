extends SceneTree

func _initialize() -> void:
	call_deferred("run_smoke")

func run_smoke() -> void:
	var game = (load("res://main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await process_frame
	game.state = {"hp":100,"ki":64,"power":200,"potential":30,"attackLevel":4,"equipmentBonus":7,"transformBonus":6,"fusionBonus":0,"defense":3}
	game.refresh_training_stats()
	var ok: bool = "Sức đánh: 33" in game.details_label.text and "Phòng thủ: 3" in game.details_label.text
	ok = ok and "Tu luyện +8 (4/20)" in game.attack_breakdown.text and "Trang bị +7" in game.attack_breakdown.text and "Biến thân +6" in game.attack_breakdown.text
	ok = ok and not game.train_button.disabled and "30 TN" in game.train_button.text
	game.state["potential"] = 29
	game.refresh_training_stats()
	ok = ok and game.train_button.disabled and "Thiếu 1 TN" in game.train_button.text
	game.state["potential"] = 999
	game.state["hp"] = 0
	game.refresh_training_stats()
	ok = ok and game.train_button.disabled and game.train_button.text == "Cần hồi sinh"
	game.state["hp"] = 100
	game.state["attackLevel"] = 20
	game.refresh_training_stats()
	ok = ok and game.train_button.disabled and "20/20" in game.train_button.text
	game.state["attackLevel"] = 4
	game.state["transformBonus"] = 0
	game.state["fusionBonus"] = 10
	game.refresh_training_stats()
	ok = ok and "Sức đánh: 37" in game.details_label.text and "Hợp thể +10" in game.attack_breakdown.text
	game.request_attack_training()
	ok = ok and int(game.state["attackLevel"]) == 4 and int(game.state["potential"]) == 999
	game.state["maxHp"] = 105
	game.state["maxKi"] = 110
	game.state["statTraining"] = {"hpRank":1,"kiRank":2,"defenseRank":0,"hpGain":5,"kiGain":5,"hpCost":25,"kiCost":35,"defenseCost":30,"resourceCap":20,"defenseCap":10}
	game.refresh_training_stats()
	ok = ok and "HP 100/105 · KI 64/110" in game.details_label.text
	ok = ok and not game.stat_train_buttons["HP"].disabled and "25 TN" in game.stat_train_buttons["HP"].text
	game.state["potential"] = 24
	game.refresh_training_stats()
	ok = ok and game.stat_train_buttons["HP"].disabled
	game.state["potential"] = 40
	game.state["statTraining"].merge({"criticalRank":0,"criticalCap":10,"criticalCost":40,"criticalGain":2,"criticalChance":0},true)
	game.refresh_training_stats()
	ok = ok and not game.stat_train_buttons["CRITICAL"].disabled and "+2%" in game.stat_train_buttons["CRITICAL"].text
	game.state["statTraining"]["criticalRank"] = 10
	game.state["statTraining"]["criticalChance"] = 20
	game.refresh_training_stats()
	ok = ok and game.stat_train_buttons["CRITICAL"].disabled and "20%" in game.stat_train_buttons["CRITICAL"].text
	if not ok:
		printerr("FAIL Godot classic stats and training gates")
		quit(1)
		return
	print("PASS Godot classic stats and training gates")
	quit(0)
