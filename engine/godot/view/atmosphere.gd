extends RefCounted
## What hangs in the air: dust, embers, light shafts, ambient emitters (pollen, leaves, embers of a camp), and soft contact shadows.
## Data: a room's lighting.atmosphere / lighting.shadows and "ambient" (design/rules/room-lighting.md, ambient-effects.md). Pictures only:
## its random numbers are its own.

const RB := preload("res://runtime/room_builder.gd")
const K := RB.K
const FT := RB.FT

var w                       ## World
var assets
var lighting
var dot: GradientTexture2D
var soft: GradientTexture2D
var beam: ImageTexture
var room = null
var at := 0.0
var rng := RandomNumberGenerator.new()
var dust := []
var embers := []
var acc := []
var emitters := []
var gust := 0.0
var gust_t := 0.0
var clock := 0.0


func setup(world, a, l) -> void:
	w = world
	assets = a
	lighting = l
	dot = _radial([0.0, 0.25, 1.0], [1.0, 0.45, 0.0])
	soft = _radial([0.0, 0.45, 1.0], [1.0, 0.85, 0.0])
	var im := Image.create(32, 64, false, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 32:
			im.set_pixel(x, y, Color(1, 1, 1, (1 - y / 63.0) * (1 - absf(x - 15.5) / 15.5)))
	beam = ImageTexture.create_from_image(im)


static func _radial(o: Array, a: Array) -> GradientTexture2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array(o)
	g.colors = PackedColorArray(a.map(func(v): return Color(1, 1, 1, v)))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	return t


func _cfg() -> Dictionary:
	return w.nn(lighting.cfg.get("atmosphere"), {}) if lighting.cfg else {}


func active() -> bool:
	return not _cfg().is_empty() or not emitters.is_empty()


func view() -> Rect2:
	var z: float = w.V["zoom"]
	return Rect2(-w.V["ox"] / z, -w.V["oy"] / z, 960 / z, 544 / z)


# ------------------------------------------------------------------ every frame
func update() -> void:
	var dt := clampf(w.t - at, 0.0, 0.1)
	at = w.t
	var v := view()
	if room != w.room:
		room = w.room
		rng.seed = hash(w.rk)
		dust = []
		embers = []
		clock = 0.0
		_start_emitters()
	var A := _cfg()
	var D = A.get("dust")
	if D:
		var ar := _area(D, v)
		while dust.size() < int(w.nn(D.get("count"), 40)):
			dust.append({"x": ar.position.x + rng.randf() * ar.size.x, "y": ar.position.y + rng.randf() * ar.size.y, "ph": rng.randf() * 6.28, "s": 0.6 + rng.randf() * 0.8})
		var sp: float = w.nn(D.get("speed"), 6.0)
		for m in dust:
			m["x"] = ar.position.x + fposmod(m["x"] + (sin(w.t * 0.3 + m["ph"]) * 0.4 + 0.15) * sp * dt - ar.position.x, ar.size.x)
			m["y"] = ar.position.y + fposmod(m["y"] + cos(w.t * 0.23 + m["ph"] * 1.7) * sp * 0.3 * dt - ar.position.y, ar.size.y)
	var L: Array = w.nn(A.get("embers"), [])
	if acc.size() != L.size():
		acc = L.map(func(_q): return 0.0)
	for i in L.size():
		var q: Dictionary = L[i]
		if q.get("on_if") and not w.cond(q["on_if"]):
			continue
		var P: Variant = lighting.point(lighting._place(q))
		if P == null:
			continue
		var spread: float = w.nn(q.get("spread"), 10.0) * K
		acc[i] += w.nn(q.get("rate"), 6.0) * dt
		while acc[i] >= 1 and embers.size() < 160:
			acc[i] -= 1
			embers.append({"x": P.x + (rng.randf() - 0.5) * spread, "y": P.y, "vx": (rng.randf() - 0.5) * spread * 0.6, "vy": -w.nn(q.get("rise"), 40.0) * K * (0.5 + rng.randf() * 0.7), "life": w.nn(q.get("life"), 1.6) * (0.6 + rng.randf() * 0.6), "t": 0.0,
				"spark": q.get("kind") == "spark", "col": Color(q.get("color", "#ffb04a")), "size": w.nn(q.get("size"), 1.2)})
	for m in embers:
		m["t"] += dt
		m["vy"] += (140.0 if m["spark"] else -6.0) * dt
		m["vx"] *= 1 - 0.8 * dt
		m["x"] += (m["vx"] + sin(m["t"] * 6 + m["y"]) * 4) * dt
		m["y"] += m["vy"] * dt
	embers = embers.filter(func(m): return m["t"] < m["life"])
	_update_emitters(dt, v)


func _area(D: Dictionary, v: Rect2) -> Rect2:
	var a = D.get("area")
	if not a:
		return v
	var z := RB.jz(w.nn(a.get("y"), 190.0))
	var y0: float = FT + z - w.nn(a.get("h1"), 120.0) * K
	return Rect2(RB.jx(a["x"]), y0, RB.jx(a["w"]), maxf(1.0, FT + z - w.nn(a.get("h0"), 0.0) * K - y0))


# ------------------------------------------------------------------ ambient emitters
func _start_emitters() -> void:
	emitters = []
	var A = w.room.data.get("ambient")
	if not A:
		return
	var W0: Dictionary = w.nn(A.get("wind"), {})
	gust = 0.0
	gust_t = W0["gust_every"][0] if W0.get("gust_every") else 0.0
	for e in w.nn(A.get("emitters"), []):
		var P: Dictionary = w.nn(w.c.data["AMBP"]["presets"].get(e.get("preset")), {}).merged(e, true)
		if P.get("kind"):
			var area = null
			if e.get("area"):
				area = Rect2(RB.jx(e["area"]["x"]), FT + RB.jz(e["area"]["y"]) - RB.jx(e["area"]["h"]), RB.jx(e["area"]["w"]), RB.jx(e["area"]["h"]))
			emitters.append({"P": P, "acc": 0.0, "live": [], "cap": int(w.nn(P.get("cap"), 12)), "area": area, "burst_t": _between(P["burst_every"]) if P.get("burst_every") else 0.0})


func _between(q: Array) -> float:
	return q[0] + rng.randf() * (q[1] - q[0])


func _update_emitters(dt: float, v: Rect2) -> void:
	if emitters.is_empty():
		return
	clock += dt
	var W0: Dictionary = w.nn(w.room.data["ambient"].get("wind"), {})
	if W0.get("gust_every"):
		gust_t -= dt
		if gust_t <= 0:
			gust = 1.0
			gust_t = _between(W0["gust_every"])
	gust = maxf(0.0, gust - dt / 1.6)
	var wind: float = w.nn(W0.get("x"), 0.0) * (1 + gust * w.nn(W0.get("gust_mul"), 2.5))
	for E in emitters:
		var P: Dictionary = E["P"]
		if P.get("if") and not w.cond(P["if"]):
			continue
		if E["area"] == null or E["area"].intersects(v):
			if P["kind"] == "wander":
				_spawn(E, v, E["cap"] - E["live"].size())
			else:
				E["acc"] += w.nn(P.get("rate"), 0.0) * dt
				_spawn(E, v, int(E["acc"]))
				E["acc"] = fmod(E["acc"], 1.0)
			if P.get("burst_every"):
				E["burst_t"] -= dt
				if E["burst_t"] <= 0:
					_spawn(E, v, int(w.nn(P.get("burst"), 6)))
					E["burst_t"] = _between(P["burst_every"])
			if gust > 0.95 and P.get("gust_burst"):
				_spawn(E, v, int(P["gust_burst"]))
		for o in E["live"]:
			o["life"] -= dt
			match P["kind"]:
				"fall":
					o["x"] += (o["vx"] + wind * w.nn(P.get("wind_k"), 1.0) + sin(clock * 1.7 + o["ph"]) * w.nn(P.get("sway"), 6.0)) * dt
					o["y"] += o["vy"] * dt
					o["rot"] += o["vr"] * dt
				"plume":
					var age: float = 1 - o["life"] / o["max"]
					o["x"] += (o["vx"] + wind * w.nn(P.get("wind_k"), 0.8)) * age * dt
					o["y"] += o["vy"] * dt * (1 - 0.5 * age)
				"drift":
					o["x"] += (o["vx"] + wind * w.nn(P.get("wind_k"), 0.6)) * dt
					o["y"] += (o["vy"] + sin(clock * 0.9 + o["ph"]) * w.nn(P.get("bob"), 3.0)) * dt
					o["rot"] += o["vr"] * dt
				"wander":
					o["ph"] += dt * (0.6 + 0.4 * sin(o["max"] + clock * 0.3))
					o["x"] += cos(o["ph"] * 1.3 + o["max"]) * w.nn(P.get("speed"), 8.0) * dt + wind * 0.15 * dt
					o["y"] += sin(o["ph"]) * w.nn(P.get("speed"), 8.0) * 0.6 * dt
		E["live"] = E["live"].filter(func(o): return o["life"] > 0 and o["x"] > v.position.x - 60 and o["x"] < v.end.x + 60 and o["y"] < v.end.y + 40)


func _spawn(E: Dictionary, v: Rect2, n: int) -> void:
	var P: Dictionary = E["P"]
	var a: Rect2 = E["area"] if E["area"] != null else Rect2(v.position.x - 20, v.position.y, v.size.x + 40, v.size.y)
	for i in mini(n, E["cap"] - E["live"].size()):
		var o := {"x": a.position.x + rng.randf() * a.size.x, "y": v.position.y - 10 - rng.randf() * 30 if P["kind"] == "fall" else a.position.y + rng.randf() * a.size.y, "vx": (rng.randf() - 0.5) * 2 * w.nn(P.get("drift"), 4.0),
			"vy": w.nn(P.get("fall"), 0.0) * (0.75 + rng.randf() * 0.5), "rot": rng.randf() * TAU, "vr": (rng.randf() - 0.5) * 2 * w.nn(P.get("spin"), 0.0), "ph": rng.randf() * TAU, "s": _between(P["size"]) if P.get("size") else 1.0, "flip": rng.randf() < 0.5}
		o["max"] = _between(P["life"])
		o["life"] = o["max"]
		o["f"] = P["sprites"][rng.randi() % P["sprites"].size()] if P.get("sprites") else null
		if P["kind"] == "plume":
			o["rot"] = 0.0
			o["vr"] = 0.0
			o["vy"] = -w.nn(P.get("rise"), 10.0) * (0.8 + rng.randf() * 0.4)
		E["live"].append(o)


static func _css(s: String) -> Color:       ## "rgba(255,240,170,.5)" or "#rrggbb"
	if not s.begins_with("rgb"):
		return Color(s)
	var q := s.get_slice("(", 1).trim_suffix(")").split(",")
	return Color(float(q[0]) / 255, float(q[1]) / 255, float(q[2]) / 255, float(q[3]) if q.size() > 3 else 1.0)


## leaves, smoke, motes with a body: normal blending. The glows are in paint_light.
func paint(ci: Node2D) -> void:
	for E in emitters:
		var P: Dictionary = E["P"]
		for o in E["live"]:
			var a := _alpha(P, o)
			if a <= 0.01:
				continue
			var n = P["seq"][mini(P["seq"].size() - 1, int((1 - o["life"] / o["max"]) * P["seq"].size()))] if P.get("seq") else o["f"]
			var f = w.c.kit_frame(n)
			var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
			if tx:
				var r: float = w.nn(f.get("res"), 1.0)
				var h: float = f["h"] * o["s"]
				var up: float = 0.0
				if P["kind"] == "plume":
					up = (f["pivot"][1] * o["s"] - h / 2) if f.get("pivot") is Array else h / 2
				ci.draw_set_transform(Vector2(o["x"], o["y"] - up), o["rot"], Vector2(-1 if o["flip"] else 1, 1))
				ci.draw_texture_rect_region(tx, Rect2(-f["w"] * o["s"] / 2, -h / 2, f["w"] * o["s"], h), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), Color(1, 1, 1, a))
				ci.draw_set_transform(Vector2.ZERO)
			elif P.get("dot"):
				var c := _css(P["dot"])
				ci.draw_rect(Rect2(o["x"] - o["s"] / 2, o["y"] - o["s"] / 2, o["s"], o["s"]), Color(c, c.a * a))


func _alpha(P: Dictionary, o: Dictionary) -> float:
	var a: float = w.nn(P.get("alpha"), 1.0) * minf(1.0, (o["max"] - o["life"]) / 0.6) * minf(1.0, o["life"] / (P["fade_out"] if P.get("fade_out") else 1.0))
	if P.get("pulse"):
		a *= 0.35 + 0.65 * maxf(0.0, sin(clock * P["pulse"] + o["ph"]))
	return a


## everything that adds light
func paint_light(ci: Node2D) -> void:
	var A := _cfg()
	for s in w.nn(A.get("shafts"), []):
		if s.get("on_if") and not w.cond(s["on_if"]):
			continue
		var P: Variant = lighting.point(lighting._place(s))
		if P == null:
			continue
		var a: float = w.nn(s.get("alpha"), 0.18) * (1 - w.nn(s.get("sway"), 0.25) * (0.5 + 0.5 * sin(w.t * 0.6 + P.x * 0.01)))
		var wd: float = w.nn(s.get("width"), 40.0) * K
		ci.draw_set_transform(P, deg_to_rad(w.nn(s.get("angle"), 15.0)))
		ci.draw_texture_rect(beam, Rect2(-wd / 2, 0, wd, w.nn(s.get("length"), 260.0) * K), false, Color(Color(s.get("color", "#fff1d0")), a))
		ci.draw_set_transform(Vector2.ZERO)
	var v := view()
	var D = A.get("dust")
	if D:
		var col := Color(D.get("color", "#fff4dc"))
		var lit: bool = not (D.get("lit") is bool and D["lit"] == false)
		for m in dust:
			if not v.has_point(Vector2(m["x"], m["y"])):
				continue
			var lum: float = maxf(0.0, lighting.sample(m["x"], m["y"]) - 0.35) * 1.4 if lit else 1.0
			var al: float = w.nn(D.get("alpha"), 0.55) * lum * (0.6 + 0.4 * sin(w.t * 1.3 + m["ph"]))
			if al > 0.02:
				_dot(ci, m["x"], m["y"], w.nn(D.get("size"), 1.4) * m["s"] * 2, Color(col, minf(1.0, al)))
	for m in embers:
		var u: float = m["t"] / m["life"]
		_dot(ci, m["x"], m["y"], m["size"] * (0.8 if m["spark"] else 1.0) * (1 - u * 0.5) * 2.5, Color(m["col"], (1 - u) * (1.0 if m["spark"] else 0.85)))
	for E in emitters:
		if E["P"].get("glow"):
			var c := _css(E["P"]["glow"])
			for o in E["live"]:
				_dot(ci, o["x"], o["y"], (E["P"]["glow_r"] if E["P"].get("glow_r") else 6.0) * 2, Color(c, c.a * _alpha(E["P"], o)))


func _dot(ci: Node2D, x: float, y: float, r: float, c: Color) -> void:
	ci.draw_texture_rect(dot, Rect2(x - r, y - r, 2 * r, 2 * r), false, c)


# ------------------------------------------------------------------ contact shadows
## a soft shadow that shrinks with height and, with direction "lights", leans away from the strongest lamp. false: the room has plain ones
func shadow(ci: Node2D, x: float, z: float, ground: float, rx: float, ry: float, elev := 0.0, alpha = null) -> bool:
	var S = lighting.cfg.get("shadows") if lighting.cfg else null
	if not S:
		return false
	var lift := maxf(0.0, elev)
	var wx: float = rx * w.nn(S.get("width"), 1.0) * (1 - minf(0.5, lift / 180))
	var ox := 0.0
	var stretch := 1.0
	var y := FT + z - ground
	if S.get("direction") == "lights":
		var best := 0.0
		var bx := 0.0
		for L in lighting.src:
			if not L["neg"]:
				var f: float = lighting.level(L) * lighting._reach(L, x, y)
				if f > best:
					best = f
					bx = lighting.point(L).x
		if best > 0.05:
			var ln: float = w.nn(S.get("length"), 0.35) * minf(1.0, best)
			ox = (-1.0 if x < bx else 1.0) * wx * ln
			stretch = 1 + ln
	var wd := wx * 2 * stretch
	var h: float = maxf(3.0, wx * 2 * w.nn(S.get("depth"), 0.3) * (ry / maxf(1.0, rx)) / 0.29)
	var a: float = w.nn(alpha, w.nn(S.get("opacity"), 0.48)) * (1 - minf(0.8, lift / 140))
	soft.gradient.offsets = PackedFloat32Array([0.0, clampf(1 - w.nn(S.get("softness"), 0.55), 0.001, 0.95), 1.0])
	ci.draw_texture_rect(soft, Rect2(x + ox - wd / 2, y - h / 2, wd, h), false, Color(Color(S.get("color", "#000000")), a))
	return true
