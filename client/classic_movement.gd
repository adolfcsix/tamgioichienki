extends Control
## Pointer ownership is local presentation only; axes remain in [-1,1].
signal axis_changed(value: Vector2i)
signal jump_requested
const PAD := Rect2(8,260,90,90)
const JUMP := Rect2(102,260,44,44)
const NO_OWNER := -2
const MOUSE_OWNER := -1
const PAD_TEXTURE = preload("res://assets/ui/movement_pad.png")
const JUMP_TEXTURE = preload("res://assets/ui/movement_jump.png")
var active := false
var axes := Vector2i.ZERO
var pad_owner := NO_OWNER
var jump_owner := NO_OWNER
var captures: Dictionary = {}
var action_buttons: Array[Button] = []
var emulated_blocked := false

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visibility_changed.connect(func():
		if not is_visible_in_tree(): reset())

static func direction(offset: Vector2) -> Vector2i:
	var magnitude := maxf(absf(offset.x),absf(offset.y))
	if magnitude < 9.0: return Vector2i.ZERO
	return Vector2i(int(signf(offset.x)) if absf(offset.x) >= magnitude*0.5 else 0,int(signf(offset.y)) if absf(offset.y) >= magnitude*0.5 else 0)

func update_axes(value: Vector2i) -> void:
	if axes == value: return
	axes = value
	axis_changed.emit(axes)
	queue_redraw()

func reset() -> void:
	pad_owner = NO_OWNER
	jump_owner = NO_OWNER
	captures.clear()
	update_axes(Vector2i.ZERO)
	queue_redraw()

func action_at(point: Vector2) -> Button:
	for b in action_buttons:
		if b.is_visible_in_tree() and Rect2(Vector2.ZERO,b.size).has_point(b.get_global_transform_with_canvas().affine_inverse()*point): return b
	return null

func local_point(point: Vector2) -> Vector2:
	return get_global_transform_with_canvas().affine_inverse()*point

func capture_press(id: int, point: Vector2, allow_actions: bool) -> bool:
	if not active or not is_visible_in_tree(): return false
	if captures.has(id): return true
	var p := local_point(point)
	if PAD.has_point(p):
		# A second finger in the pad cannot take over its current owner.
		captures[id] = "pad"
		if pad_owner == NO_OWNER:
			pad_owner = id
			update_axes(direction(p-PAD.get_center()))
		return true
	if JUMP.has_point(p):
		captures[id] = "jump"
		if jump_owner == NO_OWNER:
			jump_owner = id
			jump_requested.emit()
			queue_redraw()
		return true
	if allow_actions:
		var b := action_at(point)
		if b != null:
			# A disabled or already-owned action consumes the touch, but cannot fire.
			captures[id] = "blocked_action" if b.disabled or captures.values().has(b) else b
			return true
	return false

func capture_drag(id: int, point: Vector2) -> bool:
	if not captures.has(id): return false
	if id == pad_owner: update_axes(direction(local_point(point)-PAD.get_center()))
	return true

func capture_release(id: int, point: Vector2, cancelled: bool = false) -> bool:
	if not captures.has(id): return false
	var captured = captures[id]
	captures.erase(id)
	if id == pad_owner:
		pad_owner = NO_OWNER
		update_axes(Vector2i.ZERO)
	if id == jump_owner:
		jump_owner = NO_OWNER
		queue_redraw()
	if captured is Button and not cancelled and active and is_visible_in_tree():
		if not captured.disabled and action_at(point) == captured: captured.pressed.emit()
	return true

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.device == InputEvent.DEVICE_ID_EMULATION:
		# Godot still emulates mouse clicks for ordinary menus. Suppress only routed
		# gameplay presses and their matching releases, irrespective of event order.
		if event.pressed:
			var p := local_point(event.position)
			emulated_blocked = active and is_visible_in_tree() and (PAD.has_point(p) or JUMP.has_point(p) or action_at(event.position) != null)
		if emulated_blocked: get_viewport().set_input_as_handled()
		if not event.pressed: emulated_blocked = false
		return
	if event is InputEventMouseMotion and event.device == InputEvent.DEVICE_ID_EMULATION:
		if emulated_blocked: get_viewport().set_input_as_handled()
		return
	if not active or not is_visible_in_tree(): return
	var handled := false
	if event is InputEventScreenTouch:
		if event.pressed: handled = capture_press(event.index,event.position,true)
		else: handled = capture_release(event.index,event.position,event.canceled)
	elif event is InputEventScreenDrag:
		handled = capture_drag(event.index,event.position)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed: handled = capture_press(MOUSE_OWNER,event.position,false)
		else: handled = capture_release(MOUSE_OWNER,event.position)
	elif event is InputEventMouseMotion:
		handled = capture_drag(MOUSE_OWNER,event.position)
	if handled: get_viewport().set_input_as_handled()

func _draw() -> void:
	var frame := (axes.y+1)*3+axes.x+1
	draw_texture_rect_region(PAD_TEXTURE,PAD,Rect2(frame*90,0,90,90))
	draw_texture_rect_region(JUMP_TEXTURE,JUMP,Rect2(0 if jump_owner == NO_OWNER else 44,0,44,44))
