extends RefCounted
## Sophetia's light, drawn from geometry and time (engine/shared/lightmagic.js): sharp at any size, no image files. White with a faint
## warm edge; gold is the Chain's colour and never appears here. The canvas item it draws on adds light (BLEND_MODE_ADD), except ring().

const CORE := Color.WHITE
const EDGE := Color("#f3ecd8")
const DEEP := Color(0.839, 0.886, 1.0)

static var halo: GradientTexture2D


static func _halo() -> GradientTexture2D:
	if halo == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
		g.colors = PackedColorArray([CORE, Color(DEEP, 0.5), Color(DEEP, 0.0)])
		halo = GradientTexture2D.new()
		halo.gradient = g
		halo.fill = GradientTexture2D.FILL_RADIAL
		halo.fill_from = Vector2(0.5, 0.5)
		halo.fill_to = Vector2(1.0, 0.5)
	return halo


static func glow(ci: Node2D, x: float, y: float, r: float, a: float) -> void:
	ci.draw_texture_rect(_halo(), Rect2(x - r, y - r, 2 * r, 2 * r), false, Color(1, 1, 1, minf(1.0, a)))


## points of a regular star polygon {n/k}
static func star(n: int, k: int, r: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in n:
		out.append(Vector2.from_angle(-PI / 2 + float(i * k % n) / n * TAU) * r)
	return out


static func _loop(ci: Node2D, pts: PackedVector2Array, col: Color, width: float) -> void:
	var L := pts.duplicate()
	L.append(pts[0])
	ci.draw_polyline(L, col, width, true)


## short strokes on a 3x3 grid chosen by a number: abstract marks, not a story alphabet
static func rune(seed_: int, s: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	var q := (seed_ * 2654435761) & 0xFFFFFFFF
	var a := q % 9
	for i in 4:
		q = (q * 1103515245 + 12345) & 0xFFFFFFFF
		var b := (a + 1 + (q >> 8) % 8) % 9
		out.append(Vector2(a % 3 - 1, a / 3 - 1) * s)
		out.append(Vector2(b % 3 - 1, b / 3 - 1) * s)
		a = b
	return out


## a small six-pointed star over someone a light has laid bare
static func mark(ci: Node2D, x: float, y: float, col: Color) -> void:
	for i in 3:
		var d := Vector2.from_angle(PI / 2 + i * PI / 3) * 4
		ci.draw_line(Vector2(x, y) - d, Vector2(x, y) + d, col, 1.4, true)


## a circle of runes on the floor; k: how flat it lies
static func ring(ci: Node2D, x: float, y: float, r: float, k: float, t: float, a: float, n := 10) -> void:
	var at := Transform2D(0.0, Vector2(1, k), 0.0, Vector2(x, y))
	ci.draw_set_transform_matrix(at)
	ci.draw_arc(Vector2.ZERO, r, 0, TAU, 72, Color(CORE, a), 2.0, true)
	ci.draw_arc(Vector2.ZERO, r * 0.84, 0, TAU, 72, Color(EDGE, a), 1.0, true)
	ci.draw_set_transform_matrix(at * Transform2D(t * 0.15, Vector2.ZERO))
	_loop(ci, star(8, 3, r * 0.84), Color(EDGE, a * 0.5), 1.0)
	for i in n:
		ci.draw_set_transform_matrix(at * Transform2D(-t * 0.2 + float(i) / n * TAU, Vector2.ZERO) * Transform2D(PI / 2, Vector2(r * 0.92, 0)))
		ci.draw_multiline(rune(i + 3, r * 0.035 + 1.5), Color(EDGE, a), 1.6)
	ci.draw_set_transform(Vector2.ZERO)


static func bolt(ci: Node2D, x: float, y: float, vx: float, vy: float, r: float, t: float) -> void:
	var u := Vector2(vx, vy).normalized()
	var at := Vector2(x, y)
	var n := Vector2(-u.y, u.x) * r * 0.6
	glow(ci, x, y, r * 3, 0.55)
	ci.draw_colored_polygon(PackedVector2Array([at + u * r * 1.6, at + n, at - u * r * 4.5, at - n]), Color(EDGE, 0.8))
	ci.draw_set_transform(at, t * 6)
	ci.draw_colored_polygon(star(4, 1, r * 0.75), CORE)
	ci.draw_set_transform(Vector2.ZERO)


## a beam grows from the hand and swells along its way
static func _shaft(ci: Node2D, A: Vector2, B: Vector2, wd: float, col: Color) -> void:
	var d := (B - A).normalized() if A != B else Vector2.RIGHT
	var n := Vector2(-d.y, d.x)
	var pts := PackedVector2Array()
	var back := PackedVector2Array()
	for i in 11:
		var u := i / 10.0
		var h: float = wd * (0.35 + u / 0.12 * 0.65 if u < 0.12 else 1.0) * (1 + 0.12 * sin(u * 14))
		pts.append(A.lerp(B, u) + n * h)
		back.append(A.lerp(B, u) - n * h)
	back.reverse()
	pts.append_array(back)
	if A.distance_squared_to(B) > 1:
		ci.draw_colored_polygon(pts, col)


static func beam(ci: Node2D, x0: float, y0: float, x1: float, y1: float, wd: float, a: float, t: float) -> void:
	var A := Vector2(x0, y0)
	var B := Vector2(x1, y1)
	_shaft(ci, A, B, wd, Color(DEEP, a * 0.35))
	_shaft(ci, A, B, wd * 0.32, Color(CORE, a))
	for k in 2:
		var L := PackedVector2Array()
		for i in 25:
			var u := i / 24.0
			L.append(A.lerp(B, u) + Vector2(0, sin(u * 18 - t * 22 + k * PI) * wd * 0.7))
		ci.draw_polyline(L, Color(EDGE, a * 0.7), 1.0, true)
	glow(ci, x0, y0, wd * 2.2, a * 0.7)
	glow(ci, x1, y1, wd * 2.8, a * 0.8)


static func _oval(ci: Node2D, x: float, y: float, rx: float, ry: float, col: Color, width := 0.0) -> void:
	var L := PackedVector2Array()
	for i in 49:
		L.append(Vector2(x + cos(i * TAU / 48) * rx, y + sin(i * TAU / 48) * ry))
	if width > 0:
		ci.draw_polyline(L, col, width, true)
	else:
		L.remove_at(48)
		ci.draw_colored_polygon(L, col)


static func shield(ci: Node2D, x: float, y: float, f: float, t: float) -> void:
	_oval(ci, x, y, 28, 48, Color(CORE, 0.12 + 0.16 * f))
	_oval(ci, x, y, 28, 48, Color(CORE, 0.4 + 0.5 * f), 1.8)
	for i in range(-2, 3):
		_oval(ci, x + sin(t * 0.8) * 2, y + i * 16, 28 * sqrt(maxf(0.0, 1 - pow(i * 16 / 48.0, 2))), 4, Color(EDGE, 0.4 + 0.5 * f), 1.0)


static func mirror(ci: Node2D, x: float, y: float, face: int, left: int, t: float) -> void:
	var at := Transform2D(0.0, Vector2(face * 0.35, 1), 0.0, Vector2(x + face * 24, y))
	ci.draw_set_transform_matrix(at)
	ci.draw_colored_polygon(star(6, 1, 40), Color(CORE, 0.35))
	_loop(ci, star(6, 1, 40), Color(CORE, 0.95), 2.0)
	ci.draw_set_transform_matrix(at * Transform2D(t, Vector2.ZERO))
	var q := star(6, 2, 30)            # {6/2} is walked twice round a triangle, as the page does
	_loop(ci, q.slice(0, 3), Color(CORE, 0.6), 2.0)
	ci.draw_set_transform(Vector2.ZERO)
	for i in left:
		ci.draw_circle(Vector2(x + face * 24 - 8 + i * 6, y - 48), 1.8, CORE)


## prism beads: threads between all of them, one light travelling from bead to nearest bead
static func web(ci: Node2D, beads: Array, a: float, t: float) -> void:      ## beads: [Vector2 on screen]; the way is measured on the floor by the caller
	for i in beads.size():
		for j in range(i + 1, beads.size()):
			ci.draw_line(beads[i], beads[j], Color(EDGE, a * 0.45), 1.2, true)
	var n := beads.size()
	if n > 1:
		var u := fmod(t * 3, n)
		var A: Vector2 = beads[int(u)]
		var B: Vector2 = A.lerp(beads[(int(u) + 1) % n], u - floorf(u))
		beam(ci, A.x, A.y, B.x, B.y, 3, a, t)
	for b in beads:
		glow(ci, b.x, b.y, 11, a * 0.8)
		ci.draw_set_transform(b, t * 2)
		ci.draw_colored_polygon(star(4, 1, 4.5), Color(CORE, a))
		ci.draw_set_transform(Vector2.ZERO)


## where light goes between beads: from the first, always to the nearest one left
static func way(beads: Array) -> Array:
	var L := beads.duplicate()
	var out := []
	var c = L.pop_front()
	while c != null:
		out.append(c)
		var k := 0
		for i in range(1, L.size()):
			if Vector2(L[i]["x"] - c["x"], L[i]["z"] - c["z"]).length() < Vector2(L[k]["x"] - c["x"], L[k]["z"] - c["z"]).length():
				k = i
		c = L.pop_at(k) if not L.is_empty() else null
	return out
