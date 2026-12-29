extends RefCounted
## Arts in the world: shots, fields, constructs, shields. Drawn shapes, provisional like the page's own until the effect sheets exist
## (design/rules/combat-art-inventory.md). Alex's approved effects are runtime/effects.gd + effects_view.gd; Sophetia's light is light_magic.gd.

const RB := preload("res://runtime/room_builder.gd")
const FT := RB.FT
const Light := preload("res://view/light_magic.gd")

var w                       ## World
var assets
var veil: GradientTexture2D


func setup(world, a) -> void:
	w = world
	assets = a
	veil = preload("res://view/overlay.gd")._radial([0.0, 1.0], [Color(1, 1, 1, 0), Color.WHITE])


static func _oval(ci: Node2D, x: float, y: float, r: float, k: float, col: Color, line := 0.0, rot := 0.0) -> void:
	ci.draw_set_transform(Vector2(x, y), rot, Vector2(1, k))
	if line > 0:
		ci.draw_arc(Vector2.ZERO, r, 0, TAU, 48, col, line)
	else:
		ci.draw_circle(Vector2.ZERO, r, col)
	ci.draw_set_transform(Vector2.ZERO)


## Sophetia's Arts are light: what they draw is added to the picture
func lit() -> bool:
	var p = w.p
	return w.hero == "sophetia" and (p.shield != null or p.reflect != null or not w.arts.shots.is_empty() or not w.arts.prisms.is_empty())


func light_floor(ci: Node2D) -> void:
	for P in w.arts.prisms:
		Light.web(ci, Light.way(P["beads"]).map(func(b): return Vector2(b["x"], FT + b["z"] - 24)), minf(1.0, P["t"] * 3), w.t)


func light_front(ci: Node2D) -> void:
	var p = w.p
	for s in w.arts.shots:
		if s["h"].get("damage_type") == "light":
			Light.bolt(ci, s["x"], FT + s["z"] - s["y"], s["vx"], s["vz"], s["r"], w.t)
	for b in w.arts.beams:
		Light.beam(ci, b["x0"], FT + b["z0"] - b["y"], b["x1"], FT + b["z1"] - b["y"], maxf(6.0, w.nn(b.get("w"), 12.0) * 0.6), minf(1.0, b["t"] * 10), w.t)
	if w.hero == "sophetia" and p.shield != null:
		Light.shield(ci, p.x, FT + p.z - p.y - 40, p.shield["hp"] / p.shield["max"], w.t)
	if w.hero == "sophetia" and p.reflect != null:
		Light.mirror(ci, p.x, FT + p.z - p.y - 40, p.face, int(p.reflect["left"]), w.t)


func floor_(ci: Node2D) -> void:
	var A = w.arts
	for f in A.fields:
		if f["ally"] and w.hero == "sophetia":
			var on: float = minf(1.0, f["t"] / 0.4)
			_oval(ci, f["x"], FT + f["z"], f["r"], A.DS, Color(1, 1, 1, 0.16 * on))
			Light.ring(ci, f["x"], FT + f["z"], f["r"], A.DS, w.t, 0.85 * on, 12)
			continue
		var a: float = minf(1.0, f["t"] / 0.4) * 0.55
		_oval(ci, f["x"], FT + f["z"], f["r"], A.DS, Color(0.94, 0.86, 0.55, 0.18 * a) if f["ally"] else (Color(0.04, 0.024, 0.08, 0.55 * a) if f["visual"] else Color(0.47, 0.588, 0.863, 0.18 * a)))
		_oval(ci, f["x"], FT + f["z"], f["r"], A.DS, Color(Color("#f0dc8c") if f["ally"] else (Color("#3a2a50") if f["visual"] else Color("#8fb0ff")), a), 2.0)
	for z in A.zones:
		var u: float = minf(1.0, z["t"] / maxf(0.01, z["delay"]))
		_oval(ci, z["x"], FT + z["z"], maxf(1.0, z["r"] * u), A.DS, Color(0.85, 0.85, 0.85, 0.6), 1.5)
		if not z["done"]:
			ci.draw_rect(Rect2(z["x"] - 14, FT + z["z"] - 180 * (1 - u) - 18, 28, 18), Color(0.74, 0.74, 0.74, 0.9))
	for P in (A.prisms if w.hero != "sophetia" else []):
		var B: Array = P["beads"]
		for i in B.size():
			for j in range(i + 1, B.size()):
				ci.draw_line(Vector2(B[i]["x"], FT + B[i]["z"] - 24), Vector2(B[j]["x"], FT + B[j]["z"] - 24), Color(1, 0.965, 0.784, 0.7), 2.0)
		for b in B:
			ci.draw_circle(Vector2(b["x"], FT + b["z"] - 24), 4, Color("#fffbe0"))
	for b in A.barriers:
		var a: float = minf(1.0, b.art["t"] * 2) * 0.9
		var y0: float = FT + b.z
		var y1: float = FT + b.z + b.d
		ci.draw_colored_polygon(PackedVector2Array([Vector2(b.x, y0), Vector2(b.x, y1), Vector2(b.x + b.w * 0.5, y1 - b.h), Vector2(b.x + b.w * 0.5, y0 - b.h)]), Color(0.88, 0.88, 0.86, 0.45 * a))
		for i in 10:
			var y: float = y0 + (y1 - y0) * i / 9
			ci.draw_line(Vector2(b.x, y), Vector2(b.x + b.w * 0.5, y - b.h), Color(0.23, 0.23, 0.23, a), 1.0)


func front(ci: Node2D) -> void:
	telekinesis(ci)
	var A = w.arts
	var p = w.p
	for s in A.shots:
		if s["h"].get("damage_type") == "light" or (s["id"] == "shadow_bolt" and w.alex.mine()):       # light_front, effects_view.gd
			continue
		var y: float = FT + s["z"] - s["y"]
		var col := Color(s["col"]) if s["col"] else (Color("#7a1020") if w.hero == "alex" else Color("#2a1640")) if s["id"] == "shadow_bolt" else Color("#fff2b0")
		var rot := atan2(s["vz"], s["vx"])
		_oval(ci, s["x"] - s["vx"] * 0.02, y - s["vz"] * 0.02, s["r"] + 8, 0.8, Color(col, 0.4), 0.0, rot)
		_oval(ci, s["x"], y, s["r"] + 4, 0.6, Color(col, 0.9), 0.0, rot)
	for d in A.decoys:
		_oval(ci, d["x"], FT + d["z"] - 30, 12, 2.4, Color(0.85, 0.9, 1, 0.3 + 0.08 * sin(w.t * 9)))
	var X: float = p.x
	var Y: float = FT + p.z - p.y - 40
	if p.shield != null and w.hero != "sophetia":
		_oval(ci, X, Y, 26, 46.0 / 26, Color(1, 0.94, 0.667, 0.4 + 0.4 * p.shield["hp"] / p.shield["max"]), 2.0)
	if p.reflect != null and w.hero != "sophetia":
		ci.draw_line(Vector2(X + p.face * 20, Y - 34), Vector2(X + p.face * 24, Y + 30), Color(0.863, 0.92, 1, 0.9), 3.0)
	if p.parry != null:
		ci.draw_arc(Vector2(X + p.face * 10, Y), 30, -1.0 if p.face > 0 else 2.1, 1.0 if p.face > 0 else 4.2, 20, Color(0.784, 0.667, 1, 0.9), 3.0)
	if p.buffs.has("ambush"):           # his eyes, while the next blow is an ambush
		for dx in [-4, 4]:
			ci.draw_circle(Vector2(X + dx, Y - 30), 2, Color("#ff3040"))
	for e in w.room.enemies:
		if not e.dead and e.vuln != null:
			Light.mark(ci, e.x, FT + e.z - e.y - 38, Color(0.91, 0.94, 1, 0.8))
		if not e.dead and e.root != null:
			for i in range(-2, 3):
				ci.draw_line(Vector2(e.x + i * 5, FT + e.z), Vector2(e.x + i * 3, FT + e.z - 18), Color("#2e2e2e"), 1.5)
	if A.freeze != null:
		ci.draw_rect(Rect2(w.cam_x - 50, 0, 1060, 544), Color(0.56, 0.69, 0.847, 0.18))
		ci.draw_arc(Vector2(X, Y), 40 + A.freeze["t"] / A.freeze["T"] * 600, 0, TAU, 64, Color(0.81, 0.88, 1, 0.6), 2.0)
	var C = p.cast
	if C != null and C["ph"] != "wind" and w.nn(C["a"].get("delivery"), "strike") == "strike" and w.hero != "evan" and not w.alex.active():       # the page draws no arc for Evan's casts
		var a: float = 1.0 if C["ph"] == "act" else maxf(0.0, 1 - (C["t"] - C["wind"] - C["act"]) / C["rec"])
		ci.draw_set_transform(Vector2(X + p.face * C["hit"]["reach"] * 0.55, Y), 0, Vector2(1, 14 / maxf(1.0, C["hit"]["reach"] * 0.5)))
		for q in [[7.0, Color("#3b1f5c")], [2.0, Color("#b48cff")]]:
			ci.draw_arc(Vector2.ZERO, C["hit"]["reach"] * 0.5, -1.3 if p.face > 0 else 1.84, 1.3 if p.face > 0 else 4.44, 24, Color(q[1], 0.75 * a), q[0])
		ci.draw_set_transform(Vector2.ZERO)


## a kit frame drawn from its pivot, turned and stretched along its own axis
func _fx(ci: Node2D, n, x: float, y: float, sx: float, sy: float, rot: float, a: float) -> void:
	var f = w.c.kit_frame(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
	if tx == null or a <= 0:
		return
	var r: float = w.nn(f.get("res"), 1.0)
	var v: Array = w.nn(f.get("pivot"), [f["w"] / 2, f["h"] / 2])
	ci.draw_set_transform(Vector2(x, y), rot, Vector2(sx, sy))
	ci.draw_texture_rect_region(tx, Rect2(-v[0], -v[1], f["w"], f["h"]), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), Color(1, 1, 1, a))
	ci.draw_set_transform(Vector2.ZERO)


## Evan's telekinesis: the star in his mind, the tendril from his hand to the part he moves, the part that answers
func telekinesis(ci: Node2D) -> void:
	if w.run != null or w.cinema.cine != null or w.menu.is_open:
		return
	var M = w.room.data.get("first_magick")
	var p = w.p
	var t: float = w.t
	if M and w.focus_t != null and not w.flags.get("mr_awakened"):
		var u: float = minf(1.0, (t - w.focus_t) / 0.7)
		var e := u * u * (3 - 2 * u)
		var y: float = FT + p.z - 84
		veil.gradient.offsets = PackedFloat32Array([30.0 / 170, 1.0])
		var c := Color(0.016, 0.016, 0.04, 0.72 * e)
		ci.draw_texture_rect(veil, Rect2(p.x - 170, y + 26 - 170, 340, 340), false, c)
		var v := Rect2(w.cam_x - 20, w.cam_y - 20, 1000, 584)
		for q in [Rect2(v.position.x, v.position.y, v.size.x, y - 144 - v.position.y), Rect2(v.position.x, y + 196, v.size.x, v.end.y - y - 196), Rect2(v.position.x, y - 144, p.x - 170 - v.position.x, 340), Rect2(p.x + 170, y - 144, v.end.x - p.x - 170, 340)]:
			if q.size.x > 0 and q.size.y > 0:
				ci.draw_rect(q, c)
		var s: float = 0.42 + 0.1 * e + sin(t * 2.2) * 0.012
		_fx(ci, M["star"], p.x, y, s, s, 0.0, 0.92 * e)
	if not w.combat.is_warlock(w.hero) or not w.arts.is_open(w.hero) or w.arts.blocked():
		return
	var near = w.utilities._closest() if w.nn(w.c.data["CHARS"][w.hero].get("utilities"), []).has("telekinesis") else null
	if near != null:
		if M:
			var s: float = 0.62 + 0.05 * sin(t * 2.3)
			_fx(ci, M["embers"], near.cx, FT + near.zf - 6, s, s, sin(t * 0.7) * 0.25, 0.62 + 0.28 * sin(t * 3.1))
		else:
			_wisps(ci, near, false)
	for f in w.utilities.flights:
		var P = f["prop"]
		if not M:
			_wisps(ci, P, true)
			continue
		var F = w.c.kit_frame(M["tether"])
		var h := Vector2(p.x + p.face * M["hand"][0], FT + p.z - p.y - M["hand"][1])
		var to := Vector2(P.cx, FT + P.zf - P.elev - 5)
		var sx: float = h.distance_to(to) / (F["w"] - (F["pivot"][0] if F.get("pivot") else 0.0))
		var u: float = f["t"] / w.c.data["UTILITIES"]["telekinesis"]["tuning"]["flight_s"]
		var a: float = maxf(0.0, minf(1.0, u * 8) * minf(1.0, (1 - u) * 5))
		_fx(ci, M["tether"], h.x, h.y, sx, clampf(1 / sqrt(maxf(0.4, sx)) + 0.25, 0.55, 1.25) * (-1 if to.x < h.x else 1), (to - h).angle(), a)
		_fx(ci, M["embers"], to.x, to.y, 0.7, 0.7, 0.0, a * 0.9)


func _wisps(ci: Node2D, P, active: bool) -> void:
	for i in 14:
		var ph: float = w.t * 2 + i * 2.4
		ci.draw_circle(Vector2(P.cx + sin(ph) * 22, FT + P.zf - P.elev - 12 - fmod(i * 9 + w.t * 25, 42)), maxf(0.5, 3 + sin(ph)), Color(0, 0, 0, 0.9) if active else Color(0.51, 0.51, 0.57, 0.35))
	if active:
		for i in 6:
			ci.draw_rect(Rect2(P.cx + sin(w.t * 5 + i * 2) * 18, FT + P.zf - P.elev - 20 - fmod(i * 7 + w.t * 38, 30), 2, 2), Color("#b4263e"))
