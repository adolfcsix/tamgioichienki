extends SceneTree

func packet(stage: int, remaining: int, x: int = 180, hp: int = 84) -> Dictionary:
	return {"map":9,"zone":2,"mobs":[[6,x,hp,2,1,1,240,true,2,76,stage,remaining,0,24]]}

func cast_packet(stage: int, remaining: int, cast_id: int, kind: int, x: int = 190, hp: int = 84) -> Dictionary:
	return {"map":9,"zone":2,"mobs":[[6,x,hp,2,1,1,240,true,2,76,stage if kind == 2 else 0,remaining,0,24,cast_id,180,280,stage,remaining,kind,215,280,1]]}

func _initialize() -> void:
	var game = load("res://main.gd").new()
	var ok := true
	game.sync_boss_sweeps(packet(1,550),1000)
	ok = ok and game.boss_sweeps[6]["origin"].x == 180
	ok = ok and game.boss_sweep_remaining(game.boss_sweeps[6],1200) == 350
	game.sync_boss_sweeps(packet(1,400),1200)
	ok = ok and game.boss_sweeps[6]["deadline"] == 1550
	game.sync_boss_sweeps(packet(2,250,183),1550)
	ok = ok and game.boss_sweeps[6]["origin"].x == 180
	game.sync_boss_sweeps(packet(2,150,190),1650)
	ok = ok and game.boss_sweeps[6]["origin"].x == 180
	ok = ok and game.boss_sweep_remaining(game.boss_sweeps[6],1801) == 0
	game.sync_boss_sweeps(packet(0,0),1801)
	ok = ok and game.boss_sweeps.is_empty()
	game.sync_boss_sweeps(packet(2,100,190),1850)
	ok = ok and game.boss_sweeps[6]["origin"].x == 190
	game.sync_boss_sweeps(packet(2,100,190,0),1900)
	ok = ok and game.boss_sweeps.is_empty()
	game.sync_boss_sweeps(packet(1,300),2000)
	game.process_line("S|"+JSON.stringify({"map":10,"zone":1,"mobs":[]}))
	ok = ok and game.boss_sweeps.is_empty()
	# Late join during recovery uses the committed server origin, not current sprite position.
	game.sync_boss_sweeps(cast_packet(2,150,7,2,195),3000)
	ok = ok and game.boss_sweeps[6]["origin"] == Vector2(180,280)
	game.sync_boss_sweeps(cast_packet(2,200,7,2,200),3100)
	ok = ok and game.boss_sweeps[6]["deadline"] == 3150
	# A missed transition cannot cause a new cast to inherit an old deadline.
	game.sync_boss_sweeps(cast_packet(2,250,8,1),3300)
	ok = ok and game.boss_sweeps[6]["deadline"] == 3550
	ok = ok and game.boss_sweeps[6]["impact"] == Vector2(215,280)
	ok = ok and game.boss_sweeps[6]["kind"] == 1
	game.sync_boss_sweeps(cast_packet(0,0,8,1),3550)
	ok = ok and game.boss_sweeps.is_empty()
	game.free()
	if not ok:
		printerr("FAIL committed boss sweep origin and timing")
		quit(1)
		return
	print("PASS Godot committed boss sweep origin and timing")
	quit(0)
