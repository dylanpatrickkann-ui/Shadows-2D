extends RefCounted
## Paints what runtime/rigs.gd works out (a figure of loose parts) and runtime/tackle.gd (ropes, sails, foam). Every function draws into a
## canvas item that already stands at the right place in the paint order, with its origin at the figure's feet or at the stage's.

const RB := preload("res://runtime/room_builder.gd")

var w
var assets


var disc: ImageTexture


func setup(world, a) -> void:
	w = world
	assets = a
	disc = preload("res://view/systems_view.gd").filled_circle(32)


func _disc(ci: Node2D, c: Vector2, r: float, col: Color) -> void:
	r *= 16.0 / 15.0
	ci.draw_texture_rect(disc, Rect2(c.x - r, c.y - r, 2 * r, 2 * r), false, col)


func _frame(ci: Node2D, n: String, T: Transform2D, col: Color) -> void:
	var f = w.c.kit_frame(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
	if tx == null:
		return
	var r: float = w.nn(f.get("res"), 1.0)
	var p: Array = f["pivot"] if f.get("pivot") is Array else [f["w"] / 2.0, f["h"]]
	ci.draw_set_transform_matrix(T)
	ci.draw_texture_rect_region(tx, Rect2(-p[0], -p[1], f["w"], f["h"]), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), col)


func figure(ci: Node2D, who: String, k: Dictionary, tint: Color, armed: bool) -> void:
	var q: Dictionary = w.rigs.place(who, k)
	var hold: Dictionary = w.nn(w.rigs.people[who]["man"].get("hold"), {}) if armed else {}
	for part in q["parts"]:
		var H = hold.get("near") if part[0] == "hand_near" else null
		if H:
			_held(ci, H, q["joints"]["hand_near"], tint)
		_frame(ci, part[1], Transform2D(part[3], part[2]), w.rigs.tint(who, part[0]) * tint)
	ci.draw_set_transform(Vector2.ZERO)


## what the near hand holds, along the forearm. "proxy": stands in for art that does not exist yet
func _held(ci: Node2D, H: Dictionary, J: Array, tint: Color) -> void:
	var along: float = (J[1] - J[0]).angle()
	if H.get("frame"):
		var s: float = w.nn(H.get("scale"), 1.0)
		_frame(ci, H["frame"], Transform2D(along + deg_to_rad(w.nn(H.get("rot"), 0.0)), Vector2(s, s), 0.0, J[1]), tint)
	elif H.get("proxy") == "pistol":     # PROXY: no approved archaic pistol (design/levels/act2/TULIO_SHIP_ART_PLAN.md)
		ci.draw_set_transform_matrix(Transform2D(along, J[1]))
		var wood := Color("#4a2c1c") * tint
		var iron := Color("#6d6a68") * tint
		var ink := Color("#1c1412") * tint
		ci.draw_colored_polygon(PackedVector2Array([Vector2(-3.4, 5.4), Vector2(-0.6, 5.9), Vector2(1.6, 0.6), Vector2(9.6, 0.2), Vector2(9.6, -1.6), Vector2(-1.4, -1.6)]), ink)
		ci.draw_colored_polygon(PackedVector2Array([Vector2(-2.8, 4.9), Vector2(-1.0, 5.2), Vector2(1.2, 0.2), Vector2(9.0, -0.2), Vector2(9.0, -1.0), Vector2(-1.0, -1.1)]), wood)
		ci.draw_rect(Rect2(0.0, -2.3, 12.4, 1.7), ink)
		ci.draw_rect(Rect2(0.4, -2.0, 11.6, 1.1), iron)
		ci.draw_line(Vector2(0.4, -2.0), Vector2(-1.2, -3.6), ink, 0.9)


func rope(ci: Node2D, q: Dictionary, tint: Color) -> void:
	var P: PackedVector2Array = q["pts"]
	var wd: float = w.nn(q["d"].get("width"), 2.2)
	var body := Color(w.nn(q["d"].get("color"), "#b98f58")) * tint
	var halves := [P] if q["cut"] < 0 else [P.slice(0, q["cut"] + 1), P.slice(q["cut"] + 1)]
	for L in halves:
		if L.size() < 2:
			continue
		var S := _smooth(L)
		ci.draw_polyline(S, Color(0.17, 0.1, 0.06, tint.a), wd + 1.2, true)
		ci.draw_polyline(S, body, wd, true)
		_lay(ci, S, wd, body.darkened(0.42))


## The lay of the strands: one strip along the rope with a small picture that repeats. (A line for every strand was several hundred
## drawing commands for one long rope, in every picture.)
func _lay(ci: Node2D, S: PackedVector2Array, wd: float, col: Color) -> void:
	var step := wd * 1.15
	var half := wd * 0.5 + 0.4
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var tri := PackedInt32Array()
	var gone := 0.0
	for i in S.size():
		var u := (S[mini(i + 1, S.size() - 1)] - S[maxi(i - 1, 0)]).normalized()
		var n := Vector2(-u.y, u.x) * half
		if i > 0:
			gone += S[i].distance_to(S[i - 1])
			var o := i * 2
			tri.append_array([o - 2, o - 1, o, o - 1, o + 1, o])
		pts.append(S[i] - n)
		pts.append(S[i] + n)
		uvs.append(Vector2(gone / step, 0.0))
		uvs.append(Vector2(gone / step, 1.0))
		cols.append(col)
		cols.append(col)
	var id := ci.get_canvas_item()
	RenderingServer.canvas_item_set_default_texture_repeat(id, RenderingServer.CANVAS_ITEM_TEXTURE_REPEAT_ENABLED)
	RenderingServer.canvas_item_add_triangle_array(id, tri, pts, cols, uvs, PackedInt32Array(), PackedFloat32Array(), _strand(wd).get_rid())


var strands := {}           ## rope width -> one strand crossing the rope, 0.55 px wide, as coverage


func _strand(wd: float) -> ImageTexture:
	if strands.has(wd):
		return strands[wd]
	const A := 8                 # about the size it is seen at: a larger picture would blur to an even grey
	var step := wd * 1.15
	var half := wd * 0.5 + 0.4
	var im := Image.create(A, A, false, Image.FORMAT_RGBA8)
	var d := Vector2(wd * 0.7, wd * 0.84)          # along and across the rope
	var l := d.length()
	for y in A:
		for x in A:
			var a := 0.0
			for shift in [-1, 0, 1]:                # its neighbours reach into this picture
				var q := Vector2((float(x) + 0.5) / A * step - shift * step, ((float(y) + 0.5) / A * 2 - 1) * half)
				var along := absf(q.dot(d) / l)
				var off := absf(q.cross(d) / l)
				var soft := step / A
				a = maxf(a, clampf((0.275 - off) / soft + 0.5, 0, 1) * clampf((l / 2 - along) / soft + 0.5, 0, 1))
			im.set_pixel(x, y, Color(1, 1, 1, a))
	strands[wd] = ImageTexture.create_from_image(im)
	return strands[wd]


static func _smooth(L: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in L.size() - 1:
		var a := L[maxi(0, i - 1)]
		var d := L[mini(L.size() - 1, i + 2)]
		for k in 3:
			out.append(L[i].cubic_interpolate(L[i + 1], a, d, k / 3.0))
	out.append(L[-1])
	return out


## A sail: its picture on a net between the four corners the frame names. Fast at gaff and boom, free between them.
func sail(ci: Node2D, f: Dictionary, wind: Dictionary, col: Color) -> void:
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true)
	if tx == null:
		return
	const G := 10
	var A: Dictionary = f["anchors"]
	var c := {}
	for k in ["throat", "peak", "clew", "tack"]:
		c[k] = Vector2(A[k][0], A[k][1])
	var r: float = f["res"]
	var size := Vector2(tx.get_width(), tx.get_height())
	var amp: float = w.nn(wind.get("amp"), 5.0)
	var rate: float = w.nn(wind.get("rate"), 1.0)
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var cols := PackedColorArray()
	var box := Rect2(0, 0, f["w"], f["h"])
	for j in G + 1:
		var v := lerpf(-0.05, 1.05, float(j) / G)            # boom to gaff
		for i in G + 1:
			var s := lerpf(-0.05, 1.05, float(i) / G)        # luff to leech
			var at: Vector2 = c["tack"].lerp(c["clew"], s).lerp(c["throat"].lerp(c["peak"], s), v)
			at = at.clamp(box.position, box.end)
			var free := sin(clampf(v, 0.0, 1.0) * PI) * (0.25 + 0.75 * clampf(s, 0.0, 1.0))
			var a: float = w.t * 2.1 * rate - s * 3.4 + v * 1.9
			var push: float = free * amp * (0.65 + 0.35 * sin(a) + 0.12 * sin(a * 2.3 + 1.0))
			pts.append(at + Vector2(push, -push * 0.18) - Vector2(f["pivot"][0], f["pivot"][1]))
			uvs.append((Vector2(f["x"], f["y"]) + at * r) / size)
			var lit := 1.0 + 0.07 * free * cos(a)
			cols.append(Color(col.r * lit, col.g * lit, col.b * lit, col.a))
	var tri := PackedInt32Array()
	for j in G:
		for i in G:
			var o := j * (G + 1) + i
			tri.append_array([o, o + 1, o + G + 1, o + 1, o + G + 2, o + G + 1])
	RenderingServer.canvas_item_add_triangle_array(ci.get_canvas_item(), tri, pts, cols, uvs, PackedInt32Array(), PackedFloat32Array(), tx.get_rid())


## Foam where a hull parts the water, or surf along a beach: {from, to, h (how high it plays), speed, n}
func foam(ci: Node2D, d: Dictionary, A: Vector2, B: Vector2, tint: Color) -> void:
	var n := int(w.nn(d.get("n"), 26))
	var h: float = w.nn(d.get("h"), 3.0) * RB.K
	var speed: float = w.nn(d.get("speed"), 0.12)
	for i in n:
		var ph: float = fposmod(i * 0.61803 + w.t * speed * (0.7 + 0.06 * (i % 7)), 1.0)
		var u: float = fposmod((i + 0.5) / n + w.t * speed, 1.0) if d.get("run") else (i + 0.5) / n
		var c := A.lerp(B, u) + Vector2(sin(i * 12.9) * 5, sin(i * 7.7) * h * 0.5 - sin(ph * PI) * h * 0.5)
		var a: float = sin(ph * PI) * w.nn(d.get("alpha"), 0.6)
		var l: float = (5.0 + 9.0 * absf(sin(i * 3.3))) * (0.6 + 0.6 * ph)
		ci.draw_set_transform(c, sin(i * 5.1) * 0.12, Vector2(1.0, 0.26))
		_disc(ci, Vector2.ZERO, l, Color(0.80, 0.90, 0.97, a * 0.35) * tint)
		_disc(ci, Vector2(l * 0.15, -l * 0.3), l * 0.62, Color(1, 1, 1, a) * tint)
	ci.draw_set_transform(Vector2.ZERO)


## footprints in sand from one place to another: {n steps, pairs (people side by side)}
func prints(ci: Node2D, d: Dictionary, A: Vector2, B: Vector2, tint: Color) -> void:
	var way := (B - A).normalized()
	var side := Vector2(-way.y, way.x)
	for p in int(w.nn(d.get("pairs"), 1)):
		for i in int(w.nn(d.get("n"), 10)):
			var c := A.lerp(B, (i + p * 0.4) / w.nn(d.get("n"), 10)) + side * (p * 13.0 + (3.0 if i % 2 else -3.0)) + way * sin(i * 7.3 + p) * 2
			ci.draw_set_transform(c, way.angle(), Vector2(1.0, 0.42))
			ci.draw_circle(Vector2(0.8, 0.9), 4.6, Color(1, 1, 1, 0.10) * tint)
			ci.draw_circle(Vector2.ZERO, 4.4, Color(0.10, 0.09, 0.12, 0.42) * tint)
			ci.draw_circle(Vector2(-4.6, 0), 2.7, Color(0.10, 0.09, 0.12, 0.38) * tint)
	ci.draw_set_transform(Vector2.ZERO)
