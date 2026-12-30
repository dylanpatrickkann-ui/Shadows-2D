extends Node2D
## An enemy without finished artwork: a code-drawn figure, brute, beast, bird or orb from its enemy file's "render" block (drawAI() on
## the page). It hangs under the pool sprite of its place in the paint order, so it sorts with the drawn actors. When artwork arrives,
## the enemy's render.kind becomes "sprite" and this file is no longer asked.

const RB := preload("res://runtime/room_builder.gd")

var w
var e = null
var tint := Color.WHITE
var alpha := 1.0


func show_enemy(world, enemy, t: Color, a: float) -> void:
	w = world
	e = enemy
	tint = t
	alpha = a
	visible = true
	queue_redraw()


func _col(c, a := 1.0) -> Color:
	var q := Color(c)
	return Color(q.r * tint.r, q.g * tint.g, q.b * tint.b, q.a * a * alpha)


func _oval(x: float, y: float, rx: float, ry: float, c: Color) -> void:
	var L := PackedVector2Array()
	for i in 24:
		L.append(Vector2(x + cos(i * TAU / 24) * rx, y + sin(i * TAU / 24) * ry))
	draw_colored_polygon(L, c)


func _draw() -> void:
	if e == null:
		return
	var R: Dictionary = w.combat.look(e)
	var tell: bool = e.ph == "tell"
	var act: bool = e.ph == "active"
	var h: float = w.nn(R.get("h"), 62.0)
	var wd: float = w.nn(R.get("w"), 26.0)
	var a := 1.0
	var M := Transform2D.IDENTITY
	var dull := 1.0
	if e.spared:                       # knocked out: lies there and breathes
		M = Transform2D(minf(1.4, e.dead_t * 3) * -e.face, Vector2(1 + 0.03 * sin(w.t * 2.2 + e.seed_), 1), 0.0, Vector2.ZERO)
	elif e.dead:
		var dt: float = e.dead_t
		match w.nn(R.get("death"), "fade"):
			"disperse":
				var u := minf(1.0, dt / 0.7)
				a = 1 - u
				M = Transform2D(0.0, Vector2(1 + u * 0.5, 1 - u * 0.85), 0.0, Vector2.ZERO)
			"shutdown":
				a = 1.0 if R.get("keep_wreck") else clampf(1 - (dt - 1.4), 0, 1)
				M = Transform2D(minf(0.22, dt * 0.8) * -e.face, Vector2(1, 1 - minf(0.12, dt * 0.3)), 0.0, Vector2.ZERO)
				dull = 0.55
			"collapse":
				a = 1.0 if R.get("keep_wreck") else clampf(1 - (dt - 1.6), 0, 1)
				M = Transform2D(minf(PI / 2, dt * 4) * -e.face, Vector2.ZERO)
			_:
				a = clampf(1 - (dt - 0.8), 0, 1)
				M = Transform2D(minf(1.4, dt * 3) * -e.face, Vector2.ZERO)
	M.origin = Vector2(e.x, RB.FT + e.z - (e.y if e.fly else e.y - e.ty))
	draw_set_transform_matrix(M)
	var flash: bool = e.flash > 0
	var col := _col(R.get("color", "#5a4a60"), a)
	col = Color(col.r * dull, col.g * dull, col.b * dull, col.a)
	if flash:
		col = Color(col.lerp(Color.WHITE, 0.6), col.a)
	var acc := _col("#ffffff" if tell else R.get("accent", "#d0703c"), a)
	var down: bool = e.ai != null and e.st == e.ai["stagger"]["state"] and e.ph == null
	var sh: float = (randf() - 0.5) * 3 if tell else 0.0
	var lean: float = e.face * 6.0 if act else (-e.face * 5.0 if down else 0.0)
	var bob: float = sin(w.t * 4 + e.seed_) * 1.5
	match R.get("kind"):
		"beast": _beast(h, wd, col, acc, sh, lean, bob, tell, act)
		"bird":
			var fl: float = sin(w.t * (2 if e.st in ["perch", "peck"] else 16) + e.seed_)
			_oval(sh, -h / 2 + bob, wd / 2, h * 0.22, col)
			if absf(fl) > 0.02:
				draw_colored_polygon(PackedVector2Array([Vector2(-wd * 0.1, -h / 2), Vector2(-wd * 0.6, -h / 2 - fl * h * 0.35), Vector2(wd * 0.2, -h / 2)]), col)
			draw_rect(Rect2(e.face * wd * 0.38 - 1, -h / 2 - 2, 3, 2), acc)
		"orb":
			draw_circle(Vector2(sh, -h / 2 + bob), wd / 2, col, true, -1, true)
			draw_circle(Vector2(sh + e.face * wd * 0.2, -h / 2 + bob), wd * 0.16, acc, true, -1, true)
		_: _figure(R, h, wd, col, acc, sh, lean, tell, act)


func _beast(h: float, wd: float, col: Color, acc: Color, sh: float, lean: float, bob: float, tell: bool, act: bool) -> void:      ## h = shoulder height, wd = body length
	var by := -h * 0.62 + bob
	var gait: float = sin(w.t * (12 if e.mv != null or e.ph != null else 3) + e.seed_) * (5 if act else 3)
	for q in [[0, -0.36], [1, -0.2], [2, 0.2], [3, 0.36]]:
		draw_rect(Rect2(q[1] * wd + sh + (gait if q[0] % 2 else -gait) * 0.5 - 2, by, 4, -by), col)
	_oval(sh + lean, by, wd / 2, h * 0.2, col)
	var hx: float = sh + lean * 1.6 + e.face * wd * 0.55
	var hy: float = by - h * 0.14 + (4 if tell else 0)
	_oval(hx, hy, wd * 0.17, h * 0.13, col)
	draw_rect(Rect2(hx + e.face * wd * 0.06 - 1.5, hy - 2, 3, 3), acc)


func _figure(R: Dictionary, h: float, wd: float, col: Color, acc: Color, sh: float, lean: float, tell: bool, act: bool) -> void:   ## legs, torso, head, a striking arm
	draw_rect(Rect2(-wd * 0.35 + sh, -h * 0.42, wd * 0.28, h * 0.42), col)
	draw_rect(Rect2(wd * 0.07 + sh, -h * 0.42, wd * 0.28, h * 0.42), col)
	draw_colored_polygon(PackedVector2Array([Vector2(-wd / 2 + sh + lean, -h * 0.4), Vector2(wd / 2 + sh + lean, -h * 0.4), Vector2(wd * 0.42 + sh + lean * 1.4, -h * 0.86), Vector2(-wd * 0.42 + sh + lean * 1.4, -h * 0.86)]), col)
	draw_circle(Vector2(sh + lean * 1.6, -h * 0.86 - wd * 0.26), wd * 0.26, col, true, -1, true)
	draw_rect(Rect2(sh + lean * 1.6 + e.face * wd * 0.1 - 2, -h * 0.86 - wd * 0.3, 4, 3), acc)
	var arm := Vector2(sh + lean + e.face * wd * 0.4, -h * 0.72)
	var reach: float = w.nn(R.get("reach"), 34.0) if act else (-6.0 if tell else 6.0)
	var hand := arm + Vector2(e.face * reach, 2 if act else 10)
	var thick := maxf(4.0, wd * 0.22)
	draw_line(arm, hand, col, thick, true)
	for q in [arm, hand]:
		draw_circle(q, thick / 2, col, true, -1, true)
	if act:
		draw_circle(hand, wd * 0.16, acc, true, -1, true)
