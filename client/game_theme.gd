extends RefCounted
## Shared pixel RPG theme. All controls use the same surface, border and typography rules.

static func plate(fill: Color, rim: Color, radius: int = 4) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = rim
	s.set_border_width_all(1)
	s.set_corner_radius_all(radius)
	s.content_margin_left = 7
	s.content_margin_right = 7
	s.content_margin_top = 4
	s.content_margin_bottom = 4
	return s

static func create() -> Theme:
	var t := Theme.new()
	t.default_font_size = 12
	var ink := Color("f4ead1")
	var muted := Color("b8c4b7")
	var gold := Color("b69a61")
	for kind in ["Button", "OptionButton", "LineEdit", "Label", "PopupMenu"]:
		t.set_color("font_color", kind, ink)
		t.set_color("font_disabled_color", kind, Color("82908a"))
		t.set_color("font_hover_color", kind, Color("fff6d7"))
	for kind in ["Button", "OptionButton"]:
		t.set_stylebox("normal",kind,plate(Color("273a37"),Color("688275")))
		t.set_stylebox("hover",kind,plate(Color("41564a"),gold))
		t.set_stylebox("pressed",kind,plate(Color("6b5030"),Color("e8ce8b")))
		t.set_stylebox("disabled",kind,plate(Color("26312f"),Color("48544e")))
		t.set_stylebox("focus",kind,plate(Color(0,0,0,0),Color("e8ce8b")))
	t.set_stylebox("panel","Panel",plate(Color("162b2d"),gold,7))
	t.set_stylebox("normal","LineEdit",plate(Color("102123"),Color("59716a")))
	t.set_stylebox("read_only","LineEdit",plate(Color("233331"),Color("48544e")))
	t.set_stylebox("focus","LineEdit",plate(Color("14282b"),Color("ebcf8c")))
	t.set_color("font_placeholder_color","LineEdit",muted)
	t.set_stylebox("panel","PopupMenu",plate(Color("192c2d"),gold))
	t.set_stylebox("hover","PopupMenu",plate(Color("435b4d"),gold))
	return t
