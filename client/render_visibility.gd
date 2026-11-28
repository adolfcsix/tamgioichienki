extends RefCounted
# ART-08F: presentation-only bounds for the 640px logical viewport.
# Do not use these helpers for collision, targeting or snapshot interpolation.
const VIEW_WIDTH := 640.0
const TILE_WIDTH := 32

static func overlaps(left: float, right: float, camera: float) -> bool:
	return right > camera and left < camera + VIEW_WIDTH

static func actor_visible(screen_x: float, margin: float) -> bool:
	return overlaps(screen_x-margin,screen_x+margin,0.0)

# Half-open column indices relative to the original geometry's left edge.
# Clipping must preserve tile phase and partial last tile source dimensions.
static func tile_columns(left: int, right: int, camera: float) -> Vector2i:
	if right <= left or not overlaps(float(left),float(right),camera): return Vector2i.ZERO
	var count := ceili(float(right-left)/TILE_WIDTH)
	var first := clampi(floori((camera-left)/TILE_WIDTH),0,count)
	var end := clampi(ceili((camera+VIEW_WIDTH-left)/TILE_WIDTH),first,count)
	return Vector2i(first,end)
