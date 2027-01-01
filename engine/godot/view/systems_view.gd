extends RefCounted
## Wards, Mist, traps, plates, hiding places, watchers' sight, an ally's shot: the shapes of drawAct2Floor() and drawAct2Front() in
## engine/shared/act2_systems.js. Provisional like the page's own until approved effect art exists.

const RB := preload("res://runtime/room_builder.gd")
const FT := RB.FT
const KIND := {"fire": "#ff8a3c", "steam": "#d8dce0", "electric": "#8fd0ff", "toxic": "#6fc25a", "collapse": "#b8a080", "falling": "#b8a080", "magic": "#b07ad0"}
const MIST := ["#a4a0c4", "#b89cb4", "#9cb8bc"]

var w                       ## World


var disc: ImageTexture      ## a filled circle: puffs are quads with this picture, which the renderer sends off together
var view := Rect2()         ## what the camera shows


func setup(world) -> void:
	w = world
	disc = filled_circle()


static func filled_circle(A := 128) -> ImageTexture:      ## A: about the size it is seen at
	var im := Image.create(A, A, false, Image.FORMAT_RGBA8)
	for y in A:
		for x in A:
			im.set_pixel(x, y, Color(1, 1, 1, clampf((A / 2.0 - 1.0) - Vector2(x + 0.5 - A / 2.0, y + 0.5 - A / 2.0).length() + 0.5, 0, 1)))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


static func _oval(ci: Node2D, x: float, y: float, rx: float, ry: float, col: Color, line := 0.0, rot := 0.0) -> void:
	if line > 0:
		var L := PackedVector2Array()
		for i in 25:
			L.append(Vector2(x, y) + Vector2(cos(i * TAU / 24) * rx, sin(i * TAU / 24) * ry).rotated(rot))
		ci.draw_polyline(L, col, line, true)
		return
	ci.draw_set_transform(Vector2(x, y), rot, Vector2(1, ry / rx))
	ci.draw_circle(Vector2.ZERO, rx, col)
	ci.draw_set_transform(Vector2.ZERO)


func floor_(ci: Node2D) -> void:
	var Z = w.terrain
	for f in Z.fields:
		if Z.on(f):
			if f["kind"] == "chain":
				_ward(ci, f)
			else:
				_mist(ci, f)
	for h in Z.hazards:
		_trap(ci, h)
	for q in w.nn(w.room.data.get("plates"), []):
		var r: Dictionary = Z.rect(q["area"])
		var R := Rect2(r["x"], FT + r["z"], r["w"], r["d"])
		ci.draw_rect(R, Color("#c8b070" if Z.plates.get(q["id"]) else "#6a6258", 0.8))
		ci.draw_rect(R, Color("#2a241e", 0.8), false, 1.0)
	for h in w.nn(w.watchers.data().get("hide"), []):
		var r: Dictionary = Z.rect(h)
		ci.draw_rect(Rect2(r["x"], FT + r["z"], r["w"], r["d"]), Color("#06040c", 0.32))


## a ring of chain links that turns slowly
func _ward(ci: Node2D, f: Dictionary) -> void:
	var q: Array = w.terrain.at(f)
	var a: float = minf(1.0, f["t"] / 0.4)
	var k: float = w.arts.DS
	_oval(ci, q[0], FT + q[1], f["r"], f["r"] * k, Color("#f0e2a8", 0.16 * a))
	var n := maxi(12, int(RB.jsround(f["r"] / 7)))
	for i in n:
		var u: float = i * TAU / n + w.t * 0.12
		_oval(ci, q[0] + cos(u) * f["r"], FT + q[1] + sin(u) * f["r"] * k, 6, 2.2 if i % 2 else 3.6, Color("#e8d9a0", 0.85 * a), 2.0, atan2(cos(u) * k, -sin(u)))


func _mist(ci: Node2D, f: Dictionary) -> void:
	var wards: bool = w.terrain.fields.any(func(q): return q["kind"] == "chain")
	var n := ceili(f["w"] / 46)
	for i in range(maxi(0, floori((view.position.x - f["x"] - 100) / 46)), mini(n, ceili((view.end.x - f["x"] + 100) / 46))):       # it grows far behind the player's back
		for j in 3:
			var x: float = f["x"] + minf(f["w"], i * 46 + 23 + sin(w.t * 0.6 + i + j * 2) * 14)
			var z: float = f["z"] + f["d"] * (j + 0.5) / 3
			if wards and w.terrain.ward_at(x, z) != null:
				continue
			for q in 2:
				var r := Vector2(46 - q * 14, 18 - q * 3) * (64.0 / 63.0)
				ci.draw_set_transform(Vector2(x + q * 12, FT + z - (10 + q * 24 + sin(w.t + i + q) * 6)), sin(w.t * 0.4 + i) * 0.12)
				ci.draw_texture_rect(disc, Rect2(-r, 2 * r), false, Color(MIST[(i + j) % 3], 0.26))
	ci.draw_set_transform(Vector2.ZERO)


func _trap(ci: Node2D, h: Dictionary) -> void:
	var Z = w.terrain
	var gone: bool = Z.off(h)
	var warn: bool = Z.warns(h)
	var live: bool = h["live"] > 0
	var kind: String = w.nn(h["src"].get("kind"), "")
	if h["src"].get("concealed") and not gone and not warn and not live and not (h["src"].get("magical") and w.hero == "sophetia"):
		return                       # she reads magical traps; nobody else sees a hidden one
	var col := Color(KIND.get(kind, "#d0a060"))
	var R := Rect2(h["x"], FT + h["z"], h["w"], h["d"])
	ci.draw_rect(R, Color(col, 0.12 if gone else (0.6 if live else (0.35 + 0.2 * sin(w.t * 18) if warn else 0.16))))
	if gone:
		for L in [[R.position, R.position + Vector2(R.size.x, 0)], [R.position + Vector2(R.size.x, 0), R.end], [R.end, R.position + Vector2(0, R.size.y)], [R.position + Vector2(0, R.size.y), R.position]]:
			ci.draw_dashed_line(L[0], L[1], Color(col, 0.25), 1.5, 4.0)
	else:
		ci.draw_rect(R, Color(col, 0.8), false, 1.5)
	if not live:
		return
	for i in ceili(h["w"] / 16):
		var x: float = h["x"] + 8 + i * 16
		var tall: float = 18 + 18 * absf(sin(w.t * 9 + i * 1.7))
		if kind == "electric":
			var y: float = R.end.y
			ci.draw_polyline(PackedVector2Array([Vector2(x, y), Vector2(x + 5, y - tall * 0.5), Vector2(x - 3, y - tall * 0.6), Vector2(x + 3, y - tall)]), Color(col, 0.7), 1.5, true)
		else:
			_oval(ci, x, R.get_center().y - tall / 2, 6, tall / 2, Color(col, 0.7))


func front(ci: Node2D) -> void:
	for f in w.company.tracers:
		ci.draw_line(Vector2(f["x0"], f["y0"]), Vector2(f["x1"], f["y1"]), Color(f.get("color", "#ffe9b0"), f["t"] / f["T"]), f.get("width", 2.0), true)
	for q in w.nn(w.watchers.data().get("watchers"), []):
		var o = w.watchers.who(q)
		var st = w.watchers.watch.get(q["ref"])
		if o == null or st == null:
			continue
		if st["v"] > 0 or w.terrain._far(o.x, o.z, w.p.x, w.p.z) < w.jx(260):
			var r: float = w.jx(w.nn(q.get("range"), w.c.data["ACT2R"]["stealth"]["range"])) * o.face
			ci.draw_colored_polygon(PackedVector2Array([Vector2(o.x, FT + o.z - 30), Vector2(o.x + r, FT + o.z - 34), Vector2(o.x + r, FT + o.z + 34)]), Color("#ff7040", 0.2) if st["sees"] else Color("#ffe9b0", 0.1))
		if st["v"] > 0:
			var y: float = FT + o.z - 86
			ci.draw_rect(Rect2(o.x - 16, y, 32, 5), Color("#120a16"))
			ci.draw_rect(Rect2(o.x - 15, y + 1, 30 * st["v"], 3), Color("#ff5030" if st["v"] > 0.66 else "#ffc050"))
