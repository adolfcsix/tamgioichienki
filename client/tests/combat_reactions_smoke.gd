extends SceneTree
const Reactions = preload("res://combat_reactions.gd")

func snapshot(hp: int, mob_hp: int, pose: int, zone: int = 1) -> Dictionary:
	return {"id":7,"map":1,"zone":zone,"players":[[7,"hero",0,50,280,0,hp]],"mobs":[[42,80,mob_hp,0,1,pose,100,false]]}

func _initialize() -> void:
	var r := Reactions.new()
	var live := snapshot(100,100,0)
	var dead := snapshot(85,0,4)
	r.sync({},dead,100)
	var ok := r.death_frame(42,100) == -1 and r.hurt_offset(7,150) == 0.0
	r.sync(live,dead,200)
	ok = ok and r.death_frame(42,200) == 10 and r.death_frame(42,380) == 11
	ok = ok and r.death_alpha(42,500) == 1.0 and is_equal_approx(r.death_alpha(42,600),0.5)
	ok = ok and r.death_frame(42,700) == -1 and is_equal_approx(r.hurt_offset(7,290),2.0)
	ok = ok and r.hurt_offset(7,380) == 0.0
	r.sync(dead,dead,300)
	ok = ok and r.death_frame(42,380) == 11
	r.sync(dead,snapshot(85,0,5),400)
	ok = ok and r.death_frame(42,400) == -1
	r.sync(dead,live,500)
	ok = ok and r.death_frame(42,500) == -1 and r.hurt_offset(7,550) == 0.0
	r.sync(live,dead,600)
	r.sync(dead,snapshot(85,0,4,2),650)
	ok = ok and r.death_frame(42,650) == -1 and r.hurt_offset(7,690) == 0.0
	if not ok:
		printerr("FAIL Godot combat reactions lifecycle")
		quit(1)
		return
	print("PASS Godot combat reactions lifecycle")
	quit(0)
