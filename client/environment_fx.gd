extends RefCounted
# ART-08E: local, cosmetic only. No random state, network or per-particle nodes.
const PROFILE_BY_MAP = [0,0,1,1,2,2,0,1,2,0,1,2,0,1,2,3,0,1,2]
const TINTS = [Color("f5deb0"),Color("b4dd8a"),Color("8bcff5"),Color("ffce83")]
const QUALITY_NAMES = ["Tắt", "Thấp", "Cao"]

static func profile(map_id: int) -> int:
	return PROFILE_BY_MAP[map_id] if map_id >= 0 and map_id < PROFILE_BY_MAP.size() else -1

static func particle_count(quality: int) -> int:
	return 12 if quality == 2 else 0

static func paint(canvas: CanvasItem, glow: Texture2D, map_id: int, camera_x: float, elapsed: float, quality: int) -> void:
	var kind := profile(map_id)
	if quality <= 0 or kind < 0 or glow == null: return
	var tint: Color = TINTS[kind]
	# Two fixed world-space glows per visible viewport at most. Background only.
	var anchors: Array = [220.0,660.0,1100.0] if kind != 3 else [280.0,720.0,1160.0]
	for wx in anchors:
		var x := float(wx)-camera_x
		var radius := 92.0 if kind == 2 else 116.0
		if x+radius < 0.0 or x-radius > 640.0: continue
		var pulse := 0.85 if quality == 1 else 0.85+0.15*sin(elapsed*0.8+float(wx)*0.01)
		var color := Color(tint.r,tint.g,tint.b,pulse)
		var y := 204.0 if kind >= 2 else 104.0
		canvas.draw_texture_rect(glow,Rect2(x-radius,y-radius,radius*2.0,radius*2.0),false,color)
	# Low quality keeps static light, disables all animated ambient particles.
	for i in range(particle_count(quality)):
		var seed := float(i*127+map_id*83)
		var x := fposmod(seed+elapsed*(21.0 if kind == 0 else 6.0),1440.0)-camera_x
		if x < -12.0 or x > 652.0: continue
		var y := 94.0+fposmod(seed*0.73+elapsed*(8.0 if kind == 1 else -3.0),138.0)
		var alpha := 0.24+0.14*sin(elapsed*1.4+seed)
		var color := Color(tint.r,tint.g,tint.b,alpha)
		var p := Vector2(floor(x),floor(y))
		match kind:
			0: canvas.draw_line(p,p+Vector2(9,-2),color,1.0)
			1: canvas.draw_rect(Rect2(p,Vector2(3,2)),color)
			2: canvas.draw_line(p-Vector2(2,0),p+Vector2(2,0),color,1.0)
			3: canvas.draw_rect(Rect2(p,Vector2(2,2)),color)
