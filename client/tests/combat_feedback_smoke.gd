extends SceneTree
const Feedback = preload("res://combat_feedback.gd")

func snapshot(hp: int, zone: int = 1, id: int = 7) -> Dictionary:
	return {"id":id,"map":1,"zone":zone,"hp":hp}

func _initialize() -> void:
	var fx := Feedback.new()
	fx.sync({},snapshot(100),0,true)
	var ok := fx.loss_alpha(0) == 0.0 and fx.offset(0) == 0.0
	fx.sync(snapshot(100),snapshot(86),100,true)
	ok = ok and fx.hp_loss == 14 and fx.loss_alpha(100) == 1.0 and fx.loss_alpha(800) == 0.0
	for i in range(180):
		ok = ok and absf(fx.offset(100+i)) <= 3.0
	ok = ok and fx.offset(280) == 0.0
	fx.sync(snapshot(86),snapshot(90),200,true)
	ok = ok and fx.loss_alpha(200) == 0.0
	fx.sync(snapshot(90),snapshot(80,2),300,true)
	ok = ok and fx.offset(310) == 0.0 and fx.loss_alpha(300) == 0.0
	fx.sync(snapshot(80,2),snapshot(60,2),400,false)
	ok = ok and fx.hp_loss == 20 and fx.offset(410) == 0.0
	fx.sync(snapshot(60,2),snapshot(100,2,8),500,true)
	ok = ok and fx.loss_alpha(500) == 0.0
	var hit := {"actor":7,"damage":12,"skill":1,"race":0}
	ok = ok and not Feedback.local_impact(hit,7,0.0,0.1) and Feedback.local_impact(hit,7,0.1,0.17)
	ok = ok and not Feedback.local_impact(hit,7,0.17,0.3) and not Feedback.local_impact(hit,8,0.1,0.17)
	ok = ok and not Feedback.local_impact(hit,7,0.0,1.0)
	hit["skill"] = 0
	ok = ok and Feedback.local_impact(hit,7,0.0,0.016)
	hit["damage"] = 0
	ok = ok and not Feedback.local_impact(hit,7,0.0,0.016)
	if not ok:
		printerr("FAIL Godot combat feedback lifecycle and local impact")
		quit(1)
		return
	print("PASS Godot combat feedback lifecycle and local impact")
	quit(0)
