extends RefCounted
## Streets and interiors composed from a recipe ("facades" and building "types" of the environment kits): the page's hBuilding, hInterior,
## hFloor, hSky and hDecal, in the same order with the same rounding, so a recipe looks the same in both engines.
## Painted once per room into the stage's bake; only the sky is a picture of its own, because it moves at its own speed.

const RB := preload("res://runtime/room_builder.gd")
const FT := RB.FT
const D := RB.D
const W := 960.0
const H := 544.0

var w
var assets
var neon: GradientTexture2D


func setup(world, a) -> void:
	w = world
	assets = a
	var g := Gradient.new()
	g.set_color(0, Color8(255, 200, 140, 76))
	g.set_color(1, Color8(255, 200, 140, 0))
	neon = GradientTexture2D.new()
	neon.gradient = g
	neon.width = 128
	neon.height = 128
	neon.fill = GradientTexture2D.FILL_RADIAL
	neon.fill_from = Vector2(0.5, 0.5)
	neon.fill_to = Vector2(1.0, 0.5)


## {recipe, sky, par, skyline, floor, anchors, grade} of a room, or empty when it has no facade
func of(R) -> Dictionary:
	var fa: Dictionary = w.c.data["facades"]
	var out := {}
	for e in R.background:
		var n = e.get("sprite")
		var f = w.c.kit_frame(n)
		if fa.has(n) and not out.has("recipe"):
			out["recipe"] = fa[n]
		if f and f.get("role") == "sky" and not out.has("sky"):
			out["sky"] = n
			out["par"] = w.nn(e.get("parallax"), 0.25)
		if e.get("skyline") and f and not out.has("skyline"):
			out["skyline"] = e
	if not out.has("recipe"):
		return {}
	var fl = R.data.get("floor")
	out["floor"] = fl["tile"] if fl and w.c.data["floors"].has(fl.get("tile")) else null
	out["anchors"] = R.props.filter(func(P): return P.wall).map(func(P): return {"f": P.env, "x": RB.jsround(P.cx)})
	out["grade"] = R.data.get("grade")
	out["w"] = maxf(R.w, W)
	return out


func material(G) -> ShaderMaterial:
	if not G:
		return null
	var m := ShaderMaterial.new()
	m.shader = preload("res://view/facade.gdshader")
	var t := Color(str(w.nn(G.get("tint"), "#ffffff")))
	m.set_shader_parameter("air", Vector3(t.r, t.g, t.b))
	m.set_shader_parameter("amount", w.nn(G.get("tint_alpha"), 0.0) if G.get("tint") else 0.0)
	m.set_shader_parameter("saturation", w.nn(G.get("saturate"), 1.0))
	m.set_shader_parameter("brightness", w.nn(G.get("brightness"), 1.0))
	return m


# ------------------------------------------------------------------ pieces
func _f(n) -> Dictionary:
	var f = w.c.kit_frame(n)
	return f if f != null else {}


func _part(ci: Node2D, n, sx: float, sy: float, sw: float, sh: float, dx: float, dy: float) -> void:
	var f := _f(n)
	if f.is_empty() or sw <= 0 or sh <= 0:
		return
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true)
	if tx:
		var r: float = w.nn(f.get("res"), 1.0)
		ci.draw_texture_rect_region(tx, Rect2(RB.jsround(dx), RB.jsround(dy), sw, sh), Rect2(f["x"] + sx * r, f["y"] + sy * r, sw * r, sh * r))


func _blit(ci: Node2D, n, x: float, y: float) -> void:
	var f := _f(n)
	if not f.is_empty():
		_part(ci, n, 0, 0, f["w"], f["h"], x, y)


func _scaled(ci: Node2D, n, x: float, y: float, s: float) -> void:
	var f := _f(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if not f.is_empty() else null
	if tx:
		var r: float = w.nn(f.get("res"), 1.0)
		ci.draw_texture_rect_region(tx, Rect2(RB.jsround(x), RB.jsround(y), f["w"] * s, f["h"] * s), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r))


func _row(ci: Node2D, n, x0: float, x1: float, y: float) -> void:
	var f := _f(n)
	if f.is_empty():
		return
	var x := x0
	while x < x1:
		_part(ci, n, 0, 0, minf(f["w"], x1 - x), f["h"], x, y)
		x += f["w"]


func _area(ci: Node2D, n, x0: float, y0: float, x1: float, y1: float) -> void:
	var f := _f(n)
	if f.is_empty():
		return
	var y: float = y1 - f["h"]
	while y > y0 - f["h"]:
		var s := maxf(0.0, y0 - y)
		var x := x0
		while x < x1:
			_part(ci, n, 0, s, minf(f["w"], x1 - x), f["h"] - s, x, y + s)
			x += f["w"]
		y -= f["h"]


func _column(ci: Node2D, n, cx: float, y0: float, y1: float) -> void:      ## fixed cap and base, plain shaft repeats
	var f := _f(n)
	if f.is_empty():
		return
	var sl: Array = w.nn(f.get("sl"), [0, 0])
	var t: float = sl[0]
	var b: float = sl[1]
	var fw: float = f["w"]
	var mid: float = f["h"] - t - b
	var x := RB.jsround(cx - fw / 2)
	_part(ci, n, 0, 0, fw, minf(t, y1 - y0), x, y0)
	var y := y0 + t
	while y < y1 - b and mid > 0:
		var h := minf(mid, y1 - b - y)
		_part(ci, n, 0, t, fw, h, x, y)
		y += h
	_part(ci, n, 0, f["h"] - b, fw, b, x, y1 - b)


func _fade(ci: Node2D, r: Rect2, a: Color, b: Color) -> void:
	ci.draw_polygon([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)], [a, a, b, b])


# ------------------------------------------------------------------ the room
func paint(ci: Node2D, Q: Dictionary, seed_: int) -> void:       ## everything the room's grade covers
	var F: Dictionary = Q["recipe"]
	var inside: bool = F.get("kind") == "interior"
	var wd: float = Q["w"]
	if inside:
		_interior(ci, F, wd)
	else:
		for b in F["buildings"]:
			_building(ci, b, Q["anchors"])
	if Q["floor"]:
		_floor(ci, wd, Q["floor"], seed_)
	if inside:
		var c := Color8(210, 220, 228, 26) if F.get("window_view") == "overcast" else Color8(255, 236, 190, 56)
		for q in F["windows"]:
			var x: float = q["x"]
			var h: float = q["w"] / 2.0
			ci.draw_polygon([Vector2(x - h, FT), Vector2(x + h, FT), Vector2(x + h + 70, FT + D), Vector2(x - h + 70, FT + D)], [c, c, Color(c, 0), Color(c, 0)])
	for d in w.nn(F.get("decor"), []):
		var f := _f(d["f"])
		if not f.is_empty():
			_blit(ci, d["f"], d["x"] - floorf(f["w"] / 2.0), FT + w.nn(d.get("dy"), 0.0) - f["h"])


func paint_over(ci: Node2D, Q: Dictionary) -> void:       ## what the grade leaves alone: wall decals and the front edge
	for d in w.nn(Q["recipe"].get("decals"), []):
		_decal(ci, d)
	ci.draw_rect(Rect2(0, FT + D, Q["w"], H - FT - D), Color("#2b2622"))
	ci.draw_rect(Rect2(0, FT + D, Q["w"], 4), Color("#46403a"))


func sky_size(Q: Dictionary) -> Vector2i:
	return Vector2i(int(W + ceilf((Q["w"] - W) * Q["par"]) + 4), int(FT))


func paint_sky(ci: Node2D, Q: Dictionary) -> void:
	var f := _f(Q["sky"])
	var wd := float(sky_size(Q).x)
	_part(ci, Q["sky"], 0, 0, minf(f["w"], wd), minf(f["h"], FT), 0, 0)
	if wd > f["w"]:
		_part(ci, Q["sky"], 0, 0, wd - f["w"], minf(f["h"], FT), f["w"], 0)
	if Q.has("skyline"):
		var e: Dictionary = Q["skyline"]
		var q := _f(e["sprite"])
		var s: float = w.nn(e.get("scale"), 1.0)
		var x := 0.0
		while x < wd:
			_scaled(ci, e["sprite"], x, FT - q["h"] * s + w.nn(e.get("dy"), 0.0), s)
			x += q["w"] * s


func paint_haze(ci: Node2D, Q: Dictionary) -> void:       ## fog over the graded sky, from a quarter of its height down
	var G = Q["grade"]
	if G and G.get("fog"):
		var c := Color(str(w.nn(G.get("fog_color"), "#c9d0d6")))
		# the page fades from transparent black; canvas gradients mix premultiplied, so the colour itself does not darken
		_fade(ci, Rect2(0, FT * 0.25, sky_size(Q).x, FT * 0.75), Color(c, 0), Color(c, G["fog"]))


func _building(ci: Node2D, b: Dictionary, wall_props: Array) -> void:
	var T: Dictionary = w.c.data["types"].get(b.get("type"), {}).merged(b, true)
	var x0: float = b["x"]
	var x1: float = x0 + b["w"]
	var base := FT
	var band_h: float = _f(T["band"])["h"] if T.get("band") else 0.0
	var g_top: float = base - T["ground_h"]
	var cor_y: float = g_top - T["floors"] * (band_h + T["upper_h"]) - _f(T["cornice"])["h"]
	_area(ci, T["wall"], x0, cor_y + 4, x1, g_top)
	_area(ci, T["ground_wall"] if T.get("ground_wall") else T["wall"], x0, g_top, x1, base)
	if T.get("plinth"):
		_row(ci, T["plinth"], x0, x1, base - _f(T["plinth"])["h"])
	# ground floor: anchored modules, then the spans between them filled from the cycle
	var anchors := []
	for a in w.nn(T.get("anchors"), []) + wall_props.filter(func(q): return q["x"] > x0 and q["x"] < x1):
		var aw: float = _f(a["f"])["w"]
		var l := RB.jsround(a["x"] - aw / 2)
		anchors.append({"f": a["f"], "l": l, "r": l + aw})
	anchors.sort_custom(func(p, q): return p["l"] < q["l"])
	var spans := []
	var s0: float = x0 + T["margin"]
	for a in anchors:
		spans.append([s0, a["l"] - T["module_gap"]])
		s0 = a["r"] + T["module_gap"]
	spans.append([s0, x1 - T["margin"]])
	var cyc: Array = T["ground_cycle"]
	var wide := func(it) -> float: return _f(it)["w"] if it is String else it["gap"]
	var ci_ := int(w.nn(T.get("seed"), 0))
	for q in spans:
		var seq := []
		var wd := 0.0
		for i in cyc.size() * 4:
			var it = cyc[ci_ % cyc.size()]
			if wd + wide.call(it) > q[1] - q[0]:
				break
			seq.append(it)
			wd += wide.call(it)
			ci_ += 1
		while not seq.is_empty() and not seq[-1] is String:
			wd -= seq.pop_back()["gap"]
		var x: float = q[0] + floorf((q[1] - q[0] - wd) / 2)
		for it in seq:
			if it is String:
				_blit(ci, it, x, base - _f(it)["h"])
			x += wide.call(it)
	for a in anchors:
		_blit(ci, a["f"], a["l"], base - _f(a["f"])["h"])
	# upper storeys: one window per bay, pilasters on the joints
	var yb := g_top
	for k in int(T["floors"]):
		_row(ci, T.get("band"), x0, x1, yb - band_h)
		var s_bot := yb - band_h
		var s_top: float = s_bot - T["upper_h"]
		var bay: float = T["bay"]
		var n := int(floorf((x1 - x0 - 2 * T["margin"]) / bay))
		var bx := x0 + floorf((x1 - x0 - n * bay) / 2)
		for j in n:
			var wn = T["upper_cycle"][(j + k + int(w.nn(T.get("seed"), 0))) % T["upper_cycle"].size()]
			var f := _f(wn)
			_blit(ci, wn, bx + j * bay + floorf((bay - f["w"]) / 2), s_bot - T["sill"] - f["h"])
		for j in n + 1:
			_column(ci, T.get("pilaster"), bx + j * bay, s_top, s_bot)
		yb = s_top
	_row(ci, T["cornice"], x0 - 3, x1 + 3, cor_y)
	if T.get("crest"):
		var f := _f(T["crest"])
		var cx: float = T["crest_x"] if T.get("crest_x") != null else RB.jsround((x0 + x1) / 2)
		_blit(ci, T["crest"], cx - floorf(f["w"] / 2.0), cor_y - f["h"] + 4)
	for q in w.nn(T.get("roof"), []):
		var f := _f(q["f"])
		_blit(ci, q["f"], q["x"] - floorf(f["w"] / 2.0), cor_y - f["h"] + 3)
	for q in w.nn(T.get("fixtures"), []):
		var f := _f(q["f"])
		_blit(ci, q["f"], q["x"] - floorf(f["w"] / 2.0), base - q["y"] - f["h"])
	var shade := Color(24 / 255.0, 20 / 255.0, 30 / 255.0, 0.28)
	ci.draw_rect(Rect2(x0, cor_y, 3, base - cor_y), shade)
	ci.draw_rect(Rect2(x1 - 3, cor_y, 3, base - cor_y), shade)


func _floor(ci: Node2D, wd: float, tile: String, seed_: int) -> void:
	var F: Dictionary = w.c.data["floors"][tile]
	var v: Array = F["variants"]
	var f := _f(v[0])
	var r := seed_ & 0xFFFFFFFF
	var z := 0.0
	while z < D:
		var x := 0.0
		while x < wd:
			r = (r * 1664525 + 1013904223) & 0xFFFFFFFF
			_part(ci, v[int(float(r) / 4294967296.0 * v.size())], 0, 0, minf(f["w"], wd - x), minf(f["h"], D - z), x, FT + z)
			x += f["w"]
		z += f["h"]
	var c := Color(30 / 255.0, 24 / 255.0, 34 / 255.0, 0.30)
	_fade(ci, Rect2(0, FT, wd, F["back_shadow"]), c, Color(c, 0))
	_fade(ci, Rect2(0, FT, wd, D), Color(40 / 255.0, 36 / 255.0, 50 / 255.0, 0.10), Color(1, 248 / 255.0, 236 / 255.0, 0.06))


func _interior(ci: Node2D, F: Dictionary, wd: float) -> void:
	var base := FT
	var brass := Color("#b8893c")
	_area(ci, F["wall"], 0, 0, wd, base)
	var grey: bool = F.get("window_view") == "overcast"
	for q in F["windows"]:
		var ww: float = q["w"]
		var x0 := RB.jsround(q["x"] - ww / 2)
		var y1 := base - 88
		var y0 := y1 - 128
		var c: Array = [Color("#9aa4ad"), Color("#c3c8cc"), Color("#cfd1cf")] if grey else [Color("#a9cce4"), Color("#e7eef0"), Color("#f3e6cc")]
		_fade(ci, Rect2(x0, y0, ww, 128 * 0.7), c[0], c[1])
		_fade(ci, Rect2(x0, y0 + 128 * 0.7, ww, 128 * 0.3), c[1], c[2])
		var s := int(q["x"])
		var town := Color(110 / 255.0, 118 / 255.0, 128 / 255.0, 0.8) if grey else Color(150 / 255.0, 170 / 255.0, 186 / 255.0, 0.75)
		var x := x0
		while x < x0 + ww:
			s = s * 16807 % 2147483647
			var bw := 14 + s / 2147483647.0 * 26
			s = s * 16807 % 2147483647
			var bh := 30 + s / 2147483647.0 * 70
			ci.draw_rect(Rect2(x, y1 - bh, bw, bh), town)
			x += bw + 3
		ci.draw_colored_polygon([Vector2(x0 + 10, y0), Vector2(x0 + 40, y0), Vector2(x0 + 12, y1), Vector2(x0 - 8, y1)], Color(1, 252 / 255.0, 240 / 255.0, 0.28))
		for r in [Rect2(x0 - 4, y0 - 4, ww + 8, 4), Rect2(x0 - 4, y1, ww + 8, 5), Rect2(x0 - 4, y0, 4, 128), Rect2(x0 + ww, y0, 4, 128), Rect2(x0 + ww / 2 - 1, y0, 3, 128)]:
			ci.draw_rect(r, brass)
		ci.draw_rect(Rect2(x0 - 4, y0 - 4, ww + 8, 1), Color("#e9c97a"))
		if F.get("window_transom"):
			var f := _f(F["window_transom"])
			_blit(ci, F["window_transom"], RB.jsround(q["x"] - f["w"] / 2.0), y0 - 4 - f["h"])
	var y := base
	if F.get("wainscot_fill"):
		var q: Dictionary = F["wainscot_fill"]
		var h: float = q["h"]
		var p: float = q["panel"]
		y -= h
		ci.draw_rect(Rect2(0, y, wd, h), Color(str(q["color"])))
		ci.draw_rect(Rect2(0, base - 6, wd, 6), Color(0, 0, 0, 0.22))
		var x := 10.0
		while x < wd:
			ci.draw_rect(Rect2(x, y + 10, p - 16, h - 22), Color(0, 0, 0, 0.18))
			ci.draw_rect(Rect2(x, y + 10, p - 16, 2), Color(1, 220 / 255.0, 200 / 255.0, 0.10))
			ci.draw_rect(Rect2(x + p - 12, y + 6, 2, h - 12), brass)
			x += p
	for t in w.nn(F.get("wainscot"), []):
		y -= _f(t)["h"]
		_row(ci, t, 0, wd, y)
	if F.get("rail"):
		_row(ci, F["rail"], 0, wd, y - _f(F["rail"])["h"])
	if F.get("crown"):
		_row(ci, F["crown"], 0, wd, 0)
	for q in F["wall_items"]:
		var f := _f(q["f"])
		if f.get("role") == "neon":
			var r: float = f["w"] * 0.9
			ci.draw_texture_rect(neon, Rect2(q["x"] - r, base - q["y"] - f["h"] / 2.0 - r, r * 2, r * 2), false)
	for q in F["wall_items"]:
		var f := _f(q["f"])
		_blit(ci, q["f"], RB.jsround(q["x"] - f["w"] / 2.0), base - q["y"] - f["h"])
	if F.get("shelf"):
		var s: Dictionary = F["shelf"]
		ci.draw_rect(Rect2(s["x0"], base - s["y"], s["x1"] - s["x0"], 6), Color("#3a3640"))
		ci.draw_rect(Rect2(s["x0"], base - s["y"], s["x1"] - s["x0"], 2), Color("#c4984a"))
		for q in w.nn(F.get("shelf_items"), []):
			var f := _f(q["f"])
			_blit(ci, q["f"], RB.jsround(q["x"] - f["w"] / 2.0), base - s["y"] - f["h"])


func _decal(ci: Node2D, d: Dictionary) -> void:
	var n: String = d["f"] if d.get("f") else "ark_" + str(d["kind"])
	var f := _f(n)
	if f.is_empty():
		w.gap("decal", n)
		return
	var u: float = w.nn(d.get("h"), 110.0) / 110.0
	var b := FT - 4
	if d["kind"] == "study_flyer":
		var s: float = 38 * u / f["h"]
		ci.draw_set_transform(Vector2(d["x"] + 48 * u, b - 70 * u), -0.06)
		_scaled(ci, n, -f["w"] * s / 2, -f["h"] * s / 2, s)
		ci.draw_set_transform(Vector2.ZERO)
	else:
		var s: float = 104 * u / f["h"]
		_scaled(ci, n, d["x"] + 53 * u - f["w"] * s, b - f["h"] * s, s)
