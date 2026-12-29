extends RefCounted
## What only a trained eye or mind sees, over the room: Precognition's pencil marks, the blindfold, the mind sweep and its trails.
## Shapes of drawIntents(), drawForesight(), drawPrecogPreview(), drawBlindfold() and drawSense() on the page.

const RB := preload("res://runtime/room_builder.gd")
const FT := RB.FT
const PENCIL := "#d8d4e4"

var w                       ## World


func _init(world) -> void:
	w = world


func active() -> bool:
	return w.foresight.blind or w.senses.sweep != null or w.arts.precognition()


## a hand-drawn line that trembles a few times a second
func _sketch(ci: Node2D, a: Vector2, b: Vector2, seed_: float, col: Color, line := 1.4) -> void:
	var L := PackedVector2Array()
	for i in 6:
		L.append(a.lerp(b, i / 5.0) + Vector2(0, sin(seed_ * 7.3 + i * 2.7 + floorf(w.t * 8) * 1.9) * 1.6 if i > 0 and i < 5 else 0.0))
	ci.draw_polyline(L, col, line, true)


func _clock(ci: Node2D, at: Vector2, eta: float) -> void:
	ci.draw_arc(at, 7, -PI / 2, -PI / 2 + TAU * (1 - clampf(eta / 1.2, 0, 1)), 24, Color(PENCIL, 0.9), 2.0, true)


func _oval(ci: Node2D, c: Vector2, rx: float, ry: float, col: Color, line: float, dashed := false) -> void:
	var L := []
	for i in 33:
		L.append(c + Vector2(cos(i * TAU / 32) * rx, sin(i * TAU / 32) * ry))
	for i in 32:
		if not dashed or i % 2 == 0:
			ci.draw_line(L[i], L[i + 1], col, line, true)


func dark(ci: Node2D) -> void:                         ## under what the hero still perceives
	if w.foresight.blind:
		ci.draw_rect(Rect2(w.cam_x - 1000, w.cam_y - 1000, 3000, 3000), Color("#07060a", 0.9))
	elif w.senses.sweep != null:
		ci.draw_rect(Rect2(w.cam_x - 1000, w.cam_y - 1000, 3000, 3000), Color("#05040c", 0.62))


func paint(ci: Node2D) -> void:
	var F = w.foresight
	var P = F.power()
	if P != null:
		_marks(ci, F.threats(), P)
		for q in F.omens():
			_omen(ci, q)
	if F.blind:
		for s in w.shots:
			var at := Vector2(s["x"], FT + s["z"] - s["y"])
			ci.draw_arc(at, s["r"], 0, TAU, 20, Color("#e4e0f0"), 1.4, true)
			_sketch(ci, at, Vector2(s["x"] + s["vx"] * 0.16, FT + s["z"] + s["vz"] * 0.16 - s["y"]), 5, Color("#e4e0f0"))
	if w.senses.sweep != null:
		_sweep(ci)


func _marks(ci: Node2D, L: Array, P: Dictionary) -> void:
	var p = w.p
	var vio := Color(0.745, 0.549, 1, 0.8)
	for q in L:
		var e = q[0]
		var LK: Dictionary = w.combat.look(e)
		var at := Vector2(e.x, FT + e.z - e.y)
		ci.draw_dashed_line(at, Vector2(p.x, FT + p.z - p.y - 30), vio, 2.0, 6.0)
		var a = e.ai["attacks"].get(e.atk_id) if e.ai != null and e.atk_id else null
		var act = a.get("active") if a else null
		var mv = act.get("move") if act else null
		var lean: float = e.face * (26 if mv else 12) * (0.3 + 0.7 * clampf(1 - q[1] / 0.9, 0, 1))
		var X: float = e.x + lean
		var Y: float = FT + e.z - (e.y if e.fly else 0.0)
		var tall: float = LK["h"] if LK.get("h") else 60.0
		var half: float = (LK["w"] if LK.get("w") else 26.0) * 0.5
		var s: float = e.seed_ if e.seed_ else 1.0
		var col := Color(PENCIL, w.c.data["ACT2R"]["precognition"]["ghost_alpha"])
		# the pencilled next pose, a beat ahead of the body
		_sketch(ci, Vector2(X - half, Y), Vector2(X - half * 0.6, Y - tall * 0.55), s, col)
		_sketch(ci, Vector2(X + half, Y), Vector2(X + half * 0.6, Y - tall * 0.55), s + 1, col)
		_sketch(ci, Vector2(X - half, Y - tall * 0.45), Vector2(X + half, Y - tall * 0.8), s + 2, col)
		_sketch(ci, Vector2(X + half * 0.4, Y - tall * 0.75), Vector2(X + e.face * (half + 16), Y - tall * 0.7), s + 3, col)
		ci.draw_arc(Vector2(X, Y - tall * 0.92), half * 0.5, 0, TAU, 20, col, 1.4, true)
		_clock(ci, Vector2(X, Y - tall - 16), q[1])
		if not P.get("show_areas"):
			continue
		var d := Vector2(p.x - e.x, p.z - e.z)
		var u := d / (d.length() if d.length() > 0 else 1.0)
		if e.ai == null:
			ci.draw_dashed_line(Vector2(e.x, FT + e.z), Vector2(e.x + u.x * 203.5, FT + e.z + u.y * 142.5), vio, 1.5, 4.0)
			continue
		var hit = (act["hit"] if act.get("hit") else (act["events"][0] if act.get("events") else null)) if act else null
		var reach: float = w.nn(hit.get("reach"), 40.0) if hit else 40.0
		_oval(ci, Vector2(e.x + e.face * reach / 2, FT + e.z), reach / 2 + 6, (w.nn(hit.get("depth"), 18.0) if hit else 18.0) + 4, vio, 1.5, true)
		if mv and mv.get("type") == "dash":
			var far: float = w.nn(mv.get("speed"), 300.0) * w.nn(act.get("duration") if not act.get("duration") is Array else act["duration"][0], 0.3)
			_sketch(ci, Vector2(e.x, FT + e.z), Vector2(e.x + u.x * far, FT + e.z + u.y * far * 0.7), 9, col)
	if P.get("show_areas") and not L.is_empty():
		for s in w.shots:
			ci.draw_dashed_line(Vector2(s["x"], FT + s["z"] - s["y"]), Vector2(s["x"] + s["vx"] * 0.6, FT + s["z"] + s["vz"] * 0.6 - s["y"]), vio, 1.5, 4.0)
		for z in w.zones:
			if z["t"] < z["delay"]:
				_oval(ci, Vector2(z["x"], FT + z["z"]), z["r"], z["r"] * 0.6, vio, 1.5, true)


func _omen(ci: Node2D, q: Array) -> void:
	var col := Color(PENCIL, w.c.data["ACT2R"]["precognition"]["ghost_alpha"] + 0.3)
	if q[0] == "turn":
		var o = q[1]
		_sketch(ci, Vector2(o.x, FT + o.z - 60), Vector2(o.x - o.face * 34, FT + o.z - 60), 6, col)
		_clock(ci, Vector2(o.x, FT + o.z - 100), q[2])
		return
	var h: Dictionary = q[1]
	var a := Vector2(h["x"], FT + h["z"])
	var b := a + Vector2(h["w"], h["d"])
	_sketch(ci, a, Vector2(b.x, a.y), 1, col)
	_sketch(ci, Vector2(b.x, a.y), b, 2, col)
	_sketch(ci, b, Vector2(a.x, b.y), 3, col)
	_sketch(ci, Vector2(a.x, b.y), a, 4, col)
	for i in range(1, 4):
		var x: float = h["x"] + h["w"] * i / 4
		_sketch(ci, Vector2(x - 8, b.y), Vector2(x + 8, a.y), 4 + i, col)
	_clock(ci, Vector2(h["x"] + h["w"] / 2, a.y - 14), q[2])


func _sweep(ci: Node2D) -> void:
	var p = w.p
	var r: float = w.senses.sweep["r"]
	_oval(ci, Vector2(p.x, FT + p.z - 20), r, r * 0.5, Color("#8a5a78", 0.4), 1.5)
	for T in w.senses.trails():
		var n: int = w.senses.followed(T)
		for i in mini(n + 1, T["points"].size()):
			var c := Vector2(w.jx(T["points"][i]["x"]), FT + w.jz(T["points"][i]["y"]) - 2)
			ci.draw_set_transform(c, 0.0, Vector2(1, 0.45))
			ci.draw_circle(Vector2.ZERO, 9, Color("#c0304a", 0.35 if i < n else 0.6 + 0.3 * sin(w.t * 6)))
			ci.draw_set_transform(Vector2.ZERO)
	for m in w.senses.minds():
		if w.terrain._far(m["x"], m["z"], p.x, p.z) > r:
			continue
		var c := Vector2(m["x"], FT + m["z"] - 44)
		var a: float = 0.75 + 0.25 * sin(w.t * 7 + m["x"])
		if m.get("kind") == "mist":
			for i in 9:
				ci.draw_rect(Rect2(c + Vector2(sin(i * 9.1 + floorf(w.t * 14)), cos(i * 5.3 + floorf(w.t * 14))) * 12, Vector2(2, 2)), Color("#8d8aa8", a))
			continue
		var red: bool = m.get("kind") in ["warlock", "repel"]
		var col := Color("#ff4050" if red else ("#b8d8a0" if m.get("kind") == "animal" else "#ffe0a0"))
		for i in 8:
			ci.draw_circle(c, 12 * (1 - i / 8.0), Color(col, a * 0.16), true, -1, true)
		if red:
			for i in 4:
				var d := Vector2(cos(i * PI / 4), sin(i * PI / 4)) * 10
				ci.draw_line(c - d, c + d, Color(col, a), 1.5, true)
