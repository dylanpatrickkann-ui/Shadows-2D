extends Node2D
## Over the lit world and under the HUD: perception (runtime/perception.gd) and, in levels without it, the plain Sanity veil.

const RB := preload("res://runtime/room_builder.gd")
const W := 960.0
const H := 544.0

var w                       ## World
var assets
var veil: ColorRect
var vignette: GradientTexture2D
var glow: GradientTexture2D


func setup(world, a) -> void:
	w = world
	assets = a
	veil = ColorRect.new()
	veil.size = Vector2(W, H)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.show_behind_parent = true
	veil.material = ShaderMaterial.new()
	veil.material.shader = preload("res://view/overlay.gdshader")
	add_child(veil)
	vignette = _radial([0.0, 1.0], [Color(1, 1, 1, 0), Color.WHITE])
	glow = _radial([0.0, 1.0], [Color.WHITE, Color(1, 1, 1, 0)])


static func _radial(at: Array, cols: Array) -> GradientTexture2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array(at)
	g.colors = PackedColorArray(cols)
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 512
	t.height = 512
	return t


## a radial veil: clear up to r0, full at r1, everything outside covered
func _vignette(cx: float, cy: float, r0: float, r1: float, col: Color) -> void:
	vignette.gradient.offsets = PackedFloat32Array([r0 / r1, 1.0])
	draw_texture_rect(vignette, Rect2(cx - r1, cy - r1, 2 * r1, 2 * r1), false, col)
	for q in [Rect2(0, 0, W, cy - r1), Rect2(0, cy + r1, W, H - cy - r1), Rect2(0, 0, cx - r1, H), Rect2(cx + r1, 0, W - cx - r1, H)]:
		if q.size.x > 0 and q.size.y > 0:
			draw_rect(q, col)


func _state() -> Array:
	var P = w.perception
	var san = null
	if not w.LV.get("perc") and w.combat.is_warlock(w.hero):
		var s: Variant = w.arts.san_state(w.arts.ch()["sanity"])
		san = {"strained": 0.08, "fraying": 0.16, "breaking": 0.26, "breakdown": 0.34}.get(s["id"]) if s else null
	return [P, san]


func render() -> void:
	var q := _state()
	var C: Dictionary = q[0].cur
	var k = q[1]
	visible = k != null or q[0].visible()
	if not visible:
		return
	var t: float = w.t
	var ghost := Vector4(sin(t * 1.7) * C["distortion"] * 14 / W, cos(t * 1.3) * C["distortion"] * 5 / H, minf(0.35, C["distortion"] * 0.35), 0)
	if k != null and k > 0.1:
		ghost = Vector4(sin(t * 3.1) * k * 30 / W, cos(t * 2.3) * k * 12 / H, k * 0.6, 0)
	veil.visible = ghost.z > 0.003 or C["desaturate"] > 0.01 or C["tint"] > 0.01
	if veil.visible:
		var m: ShaderMaterial = veil.material
		m.set_shader_parameter("ghost", ghost)
		m.set_shader_parameter("desaturate", C["desaturate"])
		m.set_shader_parameter("tint", Vector4(q[0].col[0], q[0].col[1], q[0].col[2], minf(1.0, C["tint"] * 0.9)))
	queue_redraw()


func _draw() -> void:
	if w == null or w.room == null:
		return
	var q := _state()
	var C: Dictionary = q[0].cur
	if C["haze"] > 0.01:
		var a := Color(0.769, 0.808, 0.878, C["haze"] * 0.5)
		var b := Color(a, C["haze"] * 0.22)
		draw_polygon([Vector2(0, 0), Vector2(W, 0), Vector2(W, H), Vector2(0, H)], [a, a, b, b])
	for e in q[0].ents:
		var a: float = q[0].strength(e)
		if a > 0.003:
			_figure(e, minf(1.0, a))
	if C["vignette"] > 0.01:
		_vignette(W / 2, H / 2, H * 0.28, sqrt(W * W + H * H) * 0.55, Color(0.055, 0.024, 0.094, minf(0.92, C["vignette"] * 0.95)))
	if q[1] != null:
		_vignette(W / 2, H / 2, H * 0.25, H * 0.8, Color(0.157, 0.039, 0.235, q[1] * 2))


func _at(x: float, y: float) -> Vector2:
	return Vector2(RB.jsround(w.V["ox"] + w.V["zoom"] * x), RB.jsround(w.V["oy"] + w.V["zoom"] * y))


func _figure(e: Dictionary, a: float) -> void:
	var z: float = w.V["zoom"]
	if e["sprite"] and e["space"] != "actor":
		var f = w.c.kit_frame(e["sprite"])
		var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
		if tx:
			_sprite(e, a, f, tx, z)
			return
	match e["space"] if e["space"] == "actor" else e["kind"]:
		"actor":
			var n = w.npc(e["npc"])
			if n == null or not w.npcs_here().has(n):
				return
			var em = null
			for k in [n.sheet, n.actor]:
				if em == null and k and e["auto"]:
					em = w.nn(w.c.meta(k), {}).get("eye")
			var s := _at(n.x + n.face * (em[0] if em else 3.0), 300 + n.z - n.y - (em[1] if em else e["dy"]))
			var c := Color(e["color"] if e["color"] else "#ff3030")
			draw_texture_rect(glow, Rect2(s.x - 7 * z, s.y - 7 * z, 14 * z, 14 * z), false, Color(c, 0.7 * a))
			var d := Color(Color(e["color"] if e["color"] else "#ff4a3a"), a)
			if em and not em[2]:
				draw_rect(Rect2(s.x, s.y, ceilf(z), ceilf(z)), d)
			else:
				draw_rect(Rect2(RB.jsround(s.x - 2 * z), s.y, ceilf(z), ceilf(z)), d)
				draw_rect(Rect2(RB.jsround(s.x + z), s.y, ceilf(z), ceilf(z)), d)
		"vista":
			var h := RB.jsround(H * 0.55)
			var top := Color(0.47, 0.588, 0.745, 0.9 * a)
			var bot := Color(0.784, 0.706, 0.863, 0.0)
			draw_polygon([Vector2(0, 0), Vector2(W, 0), Vector2(W, h), Vector2(0, h)], [top, top, bot, bot])
			for r in [0.8, 0.55]:
				draw_arc(Vector2(W * 0.62, h * 0.95), h * r, PI, TAU, 48, Color(0.92, 0.9, 0.98, 0.55 * a), 6.5)
			for i in 9:
				var sh: float = h * (0.25 + ((i * 37) % 5) * 0.08)
				draw_rect(Rect2(W * (0.08 + i * 0.11), h - sh, W * 0.012, sh), Color(0.157, 0.118, 0.275, 0.55 * a))
		"tendril":
			var ln: float = W * 0.22 * minf(1.0, a / maxf(0.001, e["alpha"]) + 0.2)
			var ex: float = W if e["edge"] == "right" else 0.0
			var dir := -1.0 if e["edge"] == "right" else 1.0
			var c := Color(Color(e["color"]) if e["color"] else Color(0.078, 0.031, 0.125, 0.95))
			c.a *= a
			for i in 4:
				var yy: float = H * e["at"] + (i - 1.5) * 18
				var ph: float = e["seed"] + i
				var P := [Vector2(ex, yy), Vector2(ex + dir * ln * 0.35, yy + sin(w.t * 1.3 + ph) * 26), Vector2(ex + dir * ln * 0.7, yy - cos(w.t * 0.9 + ph) * 30), Vector2(ex + dir * ln * (0.75 + 0.06 * i), yy + sin(w.t * 0.7 + ph * 2) * 14)]
				var pts := PackedVector2Array()
				for j in 17:
					pts.append(P[0].bezier_interpolate(P[1], P[2], P[3], j / 16.0))
				draw_polyline(pts, c, 7.0 - i, true)
		_:
			var x: float
			var y: float
			var hh: float
			if e["space"] == "world":
				var s := _at(e["x"] + e["dx"], 300 + e["z"] - e["h"])
				x = s.x
				y = s.y
				hh = 70 * z * e["scale"]
			else:
				hh = 150 * e["scale"]
				x = (W - hh * 0.12 if e["edge"] == "right" else hh * 0.12) + e["dx"]
				y = H * (0.45 + e["at"] * 0.4)
			var c := Color(Color(e["color"]) if e["color"] else Color(0.04, 0.024, 0.07, 0.9))
			c.a *= a
			draw_set_transform(Vector2(x, y - hh * 0.86), 0, Vector2(1, 0.11 / 0.09))
			draw_circle(Vector2.ZERO, hh * 0.09, Color(c, c.a * 0.86))
			draw_set_transform(Vector2.ZERO)
			var pts := PackedVector2Array()
			for j in 13:
				pts.append(_quad(Vector2(x - hh * 0.15, y), Vector2(x - hh * 0.17, y - hh * 0.7), Vector2(x, y - hh * 0.76), j / 12.0))
			for j in range(1, 13):
				pts.append(_quad(Vector2(x, y - hh * 0.76), Vector2(x + hh * 0.17, y - hh * 0.7), Vector2(x + hh * 0.15, y), j / 12.0))
			var cols := PackedColorArray()
			for p in pts:
				cols.append(Color(c, c.a * (y - p.y) / hh))
			draw_polygon(pts, cols)


static func _quad(a: Vector2, b: Vector2, c: Vector2, u: float) -> Vector2:
	return a.lerp(b, u).lerp(b.lerp(c, u), u)


func _sprite(e: Dictionary, a: float, f: Dictionary, tx: ImageTexture, z: float) -> void:
	var r: float = w.nn(f.get("res"), 1.0)
	var R: Rect2
	if f.get("kind") == "vista":
		R = Rect2(0, H * 0.04, W, f["h"] * W / f["w"])
	elif e["space"] == "world":
		var s := _at(e["x"] + e["dx"], 300 + e["z"] - e["h"])
		R = Rect2(s.x - f["w"] * z * e["scale"] / 2, s.y - f["h"] * z * e["scale"], f["w"] * z * e["scale"], f["h"] * z * e["scale"])
	else:
		var sc: float = 1.7 * e["scale"]
		R = Rect2((W - f["w"] * sc * 0.75 if e["edge"] == "right" else -f["w"] * sc * 0.25) + e["dx"], H * (0.25 + e["at"] * 0.5) - f["h"] * sc / 2, f["w"] * sc, f["h"] * sc)
	R.position.y += sin(w.t * 0.7 + e["seed"]) * 2
	R = Rect2(R.position.round(), R.size.round())
	if e["space"] == "edge" and e["edge"] == "right":
		R.size.x *= -1
	var add: bool = f.get("blend") in ["screen", "lighter"]
	draw_texture_rect_region(tx, R, Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), Color(1, 1, 1, a * (0.8 if add else 1.0)))
