extends RefCounted
## Room "lighting" (both models of the page): a light map multiplied over the backdrop (layered rooms) or the whole world pass
## (screen rooms), and in layered rooms one tint per character and prop. The page builds and caches a tinted copy of every
## frame; here the tint is the node's modulate and costs nothing.

const RB := preload("res://runtime/room_builder.gd")
const FT := RB.FT
const K := RB.K

var w
var src := []               ## [{x, y, r, aspect, col, i, linear, cone, dir, neg, on_if, flicker, pulse, aff, attach, ox, oh, glow}]
var emissive := []
var zones := []            ## what a place does to the picture: {x, y, attach, r, aspect, desaturate, darken, tint, tint_amount, hue, wash, wash_color}
var cfg = null
var layered := false
var inf := {}
var ambient := [1.0, 1.0, 1.0]
var grad = null
var authored := []
var changed := false
var live := []              ## [light, place, intensity] of the lights that shine in this picture; see begin()
var lit := false


## what the "lighting" effect has changed in this room, taken over once per frame
func refresh() -> void:
	if cfg == null or authored.is_empty():
		return
	var P = w.perception
	if P.light.is_empty() and w.pres_ambient == null and not changed:
		return
	changed = not P.light.is_empty() or w.pres_ambient != null
	var ai: float = P.value("ambient_intensity", w.nn(cfg.get("ambient_intensity"), 1.0))
	ambient = P.value("ambient", w.pres_ambient if w.pres_ambient != null else rgb(cfg.get("ambient", "#ffffff"))).map(func(v): return v * ai)
	for k in authored[1]:
		inf[k] = P.value("influence." + k, authored[1][k])
	if grad:
		for k in ["top", "bottom"]:
			grad[k] = P.value("gradient." + k, authored[2][k])
	for L in src:
		L["col"] = P.value("light.%s.color" % L.get("id"), L.get_or_add("col0", L["col"]))
		L["r"] = P.value("light.%s.radius" % L.get("id"), L.get_or_add("r0", L["r"] / K)) * K
	for L in emissive:
		L["col"] = P.value("emissive.%s.color" % L.get("id"), L.get_or_add("col0", L["col"]))


static func rgb(h) -> Array:
	var q := Color(str(h))
	return [q.r, q.g, q.b]


## Once per picture, before anything asks for a tint. Every prop and person asks every light; what a light does is the same for all of them.
func begin() -> void:
	live = _live()
	lit = true


func _live() -> Array:
	var out := []
	for L in src:
		var k := level(L)
		if k > 0:
			var P = point(L)
			if P != null:
				out.append([L, P, k])
	return out


func enter_room() -> void:
	lit = false
	src = []
	emissive = []
	zones = []
	authored = []
	changed = false
	cfg = w.room.light
	layered = false
	grad = null
	if cfg == null:
		return
	ambient = rgb(cfg.get("ambient", "#ffffff")).map(func(v): return v * w.nn(cfg.get("ambient_intensity"), 1.0))
	if cfg.get("influence"):
		layered = true
		var q: Dictionary = cfg["influence"]
		inf = {"background": w.nn(q.get("background"), 1.0), "characters": w.nn(q.get("characters"), 1.0), "props": w.nn(q.get("props"), w.nn(q.get("characters"), 1.0))}
	if cfg.get("gradient"):
		var g: Dictionary = cfg["gradient"]
		grad = {"top": rgb(g.get("top", "#ffffff")), "bottom": rgb(g.get("bottom", "#ffffff")), "from": w.nn(g.get("from"), 0.0), "to": w.nn(g.get("to"), 1.0)}
	authored = [ambient, inf.duplicate(), grad.duplicate() if grad else null]
	for s in w.nn(cfg.get("sources"), []):
		var o := _place(s)
		var aff: Dictionary = w.nn(s.get("affects"), {})
		o.merge({"id": s.get("id"), "r": s["radius"] * K, "aspect": s["aspect"] if s.get("aspect") else 1.0, "col": rgb(s.get("color", "#ffffff")), "i": w.nn(s.get("intensity"), 1.0),
			"linear": s.get("falloff") == "linear", "cone": deg_to_rad(w.nn(s.get("angle"), 70.0)) if s.get("shape") == "cone" or (s.get("shape") == null and s.get("direction") != null) else 0.0,
			"dir": deg_to_rad(w.nn(s.get("direction"), 90.0)), "neg": RB.yes(s.get("negative")), "on_if": s.get("on_if"), "enabled": s.get("enabled") != false,
			"flicker": s.get("flicker"), "pulse": s.get("pulse"), "glow": w.nn(s.get("glow"), 0.0),
			"aff": {"background": w.nn(aff.get("background"), 1.0), "characters": w.nn(aff.get("characters"), 1.0), "props": w.nn(aff.get("props"), w.nn(aff.get("characters"), 1.0))}})
		src.append(o)
	for s in w.nn(cfg.get("emissive"), []):
		var o := _place(s)
		o.merge({"id": s.get("id"), "col": rgb(s.get("color", "#ffffff")), "i": w.nn(s.get("intensity"), 1.0), "r": w.nn(s.get("radius"), 10.0) * K, "core": w.nn(s.get("core"), 0.35),
			"pulse": s.get("pulse"), "flicker": s.get("flicker"), "on_if": s.get("on_if"), "enabled": s.get("enabled") != false})
		emissive.append(o)
	for s in w.nn(cfg.get("zones"), []):
		var o: Dictionary = {"attach": null, "x": 0.0, "y": 0.0, "r": 0.0} if s.get("global") else _place(s)
		if not s.get("global"):
			o["r"] = w.nn(s.get("radius"), 80.0) * K
		o.merge({"id": s.get("id"), "aspect": w.nn(s.get("aspect"), 0.6), "desaturate": w.nn(s.get("desaturate"), 0.0), "darken": w.nn(s.get("darken"), 0.0), "wash": w.nn(s.get("wash"), 0.0), "wash_color": rgb(w.nn(s.get("wash_color"), "#c8ccd4")),
			"tint": rgb(s["tint"]) if s.get("tint") else null, "tint_amount": w.nn(s.get("tint_amount"), 0.35), "hue": s.get("mode") == "hue", "pulse": s.get("pulse"), "on_if": s.get("on_if"), "enabled": s.get("enabled") != false})
		zones.append(o)


## the zones at work now, handed to view/zones.gdshader. Returns whether there are any.
func apply_zones(mat: ShaderMaterial) -> bool:
	var L := [[], [], [], []]
	for Z in zones:
		var at: String = "zone.%s." % Z["id"]
		var val := func(k: String) -> float: return w.perception.value(at + k, Z[k])
		var k: float = w.perception.value(at + "on", 1.0 if Z["enabled"] and w.cond(Z["on_if"]) else 0.0) * _pulse(Z["pulse"])
		var P = point(Z)
		if k <= 0.005 or P == null or L[0].size() == 8:
			continue
		var c: Array = w.perception.value(at + "color", Z["tint"]) if Z["tint"] != null else [0.0, 0.0, 0.0]
		L[0].append(Vector4(P.x, P.y, Z["r"], Z["aspect"]))
		L[1].append(Vector4(val.call("desaturate"), val.call("darken"), val.call("tint_amount") if Z["tint"] != null else 0.0, val.call("wash")) * k)
		L[2].append(Vector4(c[0], c[1], c[2], 1.0 if Z["hue"] else 0.0))
		L[3].append(Vector4(Z["wash_color"][0], Z["wash_color"][1], Z["wash_color"][2], 1.0))
	mat.set_shader_parameter("count", L[0].size())
	if not L[0].is_empty():
		var i := 0
		for n in ["place", "amount", "tint", "wash"]:
			mat.set_shader_parameter(n, PackedVector4Array(L[i]))
			i += 1
	return not L[0].is_empty()


func _place(s: Dictionary) -> Dictionary:
	var at: Dictionary = w.nn(s.get("at"), {})
	var ox: float = w.nn(at.get("x"), 0.0)
	var oy: float = w.nn(at.get("y"), 0.0)
	var h: float = w.nn(at.get("h"), 0.0) * K
	if s.get("attach"):
		return {"attach": s["attach"], "ox": ox * K, "oh": h, "x": 0.0, "y": 0.0}
	var P = w.prop(s["prop"]) if s.get("prop") else null
	if P and P.top:
		var b := prop_base(P)
		return {"attach": null, "x": b.x + ox * K, "y": b.y - h}
	return {"attach": null, "x": RB.jx((P.jxp if P else 0.0) + ox), "y": FT + RB.jz((P.jyp if P else 0.0) + oy) - h}


## where a prop's base sits on screen: the floor, the wall, or the top of the furniture it stands on
func prop_base(P) -> Vector2:
	if P.top:
		var B = w.prop(P.top["of"])
		var f = w.c.kit_frame(B.env) if B else null
		if f:
			return Vector2(B.cx + P.top["dx"], FT + B.zf - f["h"] + P.top["inset"])
		return Vector2(P.cx, FT + P.zf)
	return Vector2(P.cx, P.wy if P.layer == "wall" else FT + P.zf)


func point(L: Dictionary) -> Variant:
	if L["attach"] == null:
		return Vector2(L["x"], L["y"])
	var q: PackedStringArray = str(L["attach"]).split(":")
	var o = null
	if q[0] == "hero":
		o = w.p
	elif q[0] == "npc":
		for n in w.npcs_here():
			if n.id == q[1]:
				o = n
	elif q[0] == "enemy":
		for e in w.room.enemies:
			if e.id == q[1] and not e.dead:
				o = e
	elif q[0] == "prop":
		var P = w.prop(q[1])
		if P and not P.hid:
			return Vector2(P.cx + L["ox"], FT + P.zf - P.elev - L["oh"])
	return Vector2(o.x + L["ox"], FT + o.z - o.y - L["oh"]) if o else null


func level(L: Dictionary) -> float:   ## intensity now: switch, flicker and pulse
	var on = w.light_switch.get(L.get("id"))
	var at: String = "%s.%s." % ["light" if L.has("aff") else "emissive", L.get("id")]
	var ov = w.perception.value(at + "on", null)       # the "lighting" effect may fade a light in or out
	if ov == null and (not L["enabled"] or not (w.cond(L["on_if"]) if on == null else on)):
		return 0.0
	var k: float = w.perception.value(at + "intensity", L["i"]) * (1.0 if ov == null else ov)
	var f = L["flicker"]
	if f:
		var q: float = w.t * w.nn(f.get("speed"), 5.0) + w.nn(f.get("seed"), 0.0)
		k *= 1 - clampf(w.nn(f.get("amount"), 0.2), 0.0, 1.0) * (0.5 + 0.5 * (sin(q) + 0.5 * sin(q * 2.31) + 0.25 * sin(q * 5.13)) / 1.75)
	return k * _pulse(L["pulse"])


func _pulse(P) -> float:
	if not P:
		return 1.0
	var s := sin(w.t * 2 * PI / maxf(0.05, w.nn(P.get("period"), 2.0)) + w.nn(P.get("phase"), 0.0))
	if P.get("wave") == "square":
		s = 1.0 if s >= 0 else -1.0
	return 1 - clampf(w.nn(P.get("amount"), 0.3), 0.0, 1.0) * (0.5 + 0.5 * s)


func apply(mat: ShaderMaterial, kind: String, amount: float) -> void:
	var pos := PackedVector4Array()
	var col := PackedVector4Array()
	var shp := PackedVector4Array()
	for L in src:
		var P = point(L)
		var k: float = level(L) * (L["aff"]["background"] if kind == "bg" else 1.0)
		if P == null or k <= 0 or pos.size() >= 48:
			continue
		pos.append(Vector4(P.x, P.y, L["r"], L["aspect"]))
		col.append(Vector4(k, k, k, 0) if L["neg"] else Vector4(L["col"][0] * k, L["col"][1] * k, L["col"][2] * k, 1.0 if L["linear"] else 0.0))
		shp.append(Vector4(L["dir"], L["cone"], 1.0 if L["neg"] else 0.0, 0))
	mat.set_shader_parameter("count", pos.size())
	mat.set_shader_parameter("pos", pos)
	mat.set_shader_parameter("col", col)
	mat.set_shader_parameter("shape", shp)
	mat.set_shader_parameter("ambient", Vector3(ambient[0], ambient[1], ambient[2]))
	mat.set_shader_parameter("amount", amount)
	if grad:
		var y0: float = w.room.cam["y0"] if w.room.cam else 0.0
		var y1: float = w.room.cam["y1"] if w.room.cam else 544.0
		mat.set_shader_parameter("grad_top", Vector3(grad["top"][0], grad["top"][1], grad["top"][2]))
		mat.set_shader_parameter("grad_bottom", Vector3(grad["bottom"][0], grad["bottom"][1], grad["bottom"][2]))
		mat.set_shader_parameter("grad_y", Vector2(y0 + (y1 - y0) * grad["from"], y0 + (y1 - y0) * grad["to"]))
	else:
		mat.set_shader_parameter("grad_top", Vector3.ONE)
		mat.set_shader_parameter("grad_bottom", Vector3.ONE)


func _reach(L: Dictionary, x: float, y: float) -> float:
	var P = point(L)
	return 0.0 if P == null else _falls(L, P, x, y)


static func _falls(L: Dictionary, P: Vector2, x: float, y: float) -> float:
	var dx: float = x - P.x
	var dy: float = (y - P.y) / L["aspect"]
	var d := sqrt(dx * dx + dy * dy) / float(L["r"])
	if d >= 1:
		return 0.0
	var f := 1 - d if L["linear"] else (1 - d * d) * (1 - d * d)
	if L["cone"] > 0 and d > 0.001:
		var a := absf(wrapf(atan2(dy, dx) - L["dir"], -PI, PI))
		var h: float = L["cone"] / 2
		f *= 1.0 if a < h * 0.8 else (0.0 if a > h else 1 - (a - h * 0.8) / (h * 0.2))
	return f


## brightness of the air at a point (dust shows where light falls)
func sample(x: float, y: float) -> float:
	var m: float = (ambient[0] + ambient[1] + ambient[2]) / 3
	for q in (live if lit else _live()):
		var L: Dictionary = q[0]
		var k: float = q[2] * _falls(L, q[1], x, y)
		m += -k * m if L["neg"] else (L["col"][0] + L["col"][1] + L["col"][2]) / 3 * k
	return m


## modulate of one character or prop at a world point
func tint(x: float, y: float, kind: String) -> Color:
	if cfg == null:
		return Color.WHITE
	if not layered:
		# painted rooms without painting.lighting light their actors by brightness only
		if kind != "characters" or w.room.painting == null or w.room.painting["lighting"]:
			return Color.WHITE
		var m: float = (ambient[0] + ambient[1] + ambient[2]) / 3
		for s in (live if lit else _live()):
			var L: Dictionary = s[0]
			if not L["neg"]:
				m += (L["col"][0] + L["col"][1] + L["col"][2]) / 3 * s[2] * _falls(L, s[1], x, y)
		m = minf(1.06, m)
		return Color(m, m, m)
	var q: float = inf[kind]
	if q <= 0:
		return Color.WHITE
	var out := ambient.duplicate()
	if grad:
		var y0: float = w.room.cam["y0"] if w.room.cam else 0.0
		var y1: float = w.room.cam["y1"] if w.room.cam else 544.0
		var a: float = y0 + (y1 - y0) * grad["from"]
		var b: float = y0 + (y1 - y0) * grad["to"]
		var u := clampf((y - a) / maxf(1.0, b - a), 0.0, 1.0)
		for i in 3:
			out[i] *= lerpf(grad["top"][i], grad["bottom"][i], u)
	var neg := 1.0
	for s in (live if lit else _live()):
		var L: Dictionary = s[0]
		var k: float = s[2] * _falls(L, s[1], x, y) * L["aff"][kind]
		if k <= 0:
			continue
		if L["neg"]:
			neg *= 1 - clampf(k, 0.0, 1.0)
		else:
			for i in 3:
				out[i] += L["col"][i] * k
	for i in 3:
		out[i] = 1 + (out[i] * neg - 1) * q
	return Color(clampf(out[0], 0.0, 1.17), clampf(out[1], 0.0, 1.17), clampf(out[2], 0.0, 1.17))


## the page multiplies the whole world in rooms lit by the screen model, except painted plates that keep their baked light
func screen_model() -> bool:
	return cfg != null and not layered and (w.room.painting == null or w.room.painting["lighting"])
