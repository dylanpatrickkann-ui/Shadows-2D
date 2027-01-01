extends RefCounted
## The screens that stop the world (runtime/popups.gd): same layout as drawUtilityModal(), drawAuthoredPuzzle() and drawAct2Modal() on
## the page, drawn with the HUD's own helpers. The scrying bowl follows engine/shared/lightmagic.js: white light, never gold.

const RB := preload("res://runtime/room_builder.gd")
const W := 960.0
const H := 544.0
const INK := "#efe6dc"

var h                       ## Hud
var w                       ## World
var hits := []              ## [Rect2, "submit" | "leave" | cell index]


func _init(hud) -> void:
	h = hud
	w = hud.w


func click(at: Vector2) -> void:
	for q in hits:
		if q[0].has_point(at):
			if q[1] is int:
				w.popups.open["sel"] = q[1]
				w.popups.change()
			elif q[1] == "submit":
				w.popups.submit()
			else:
				w.popups.open = null
			return
	if w.popups.open["kind"] in ["telepathy", "charm_result"]:
		w.pressed["utility"] = true
	elif w.popups.open["kind"] in ["scry", "memory"]:
		w.pressed["use"] = true


func draw() -> void:
	hits = []
	var m = w.popups.open
	if m == null:
		return
	match m["kind"]:
		"telepathy", "charm_result": _mind(m)
		"repair", "arcane": _puzzle(m)
		"scry": _scry(m)
		"memory": _memory(m)


func _mid(s: String, y: float, size: int, f := "b4", col = INK) -> void:
	h.text(s, W / 2, y, f, size, col, 1)


func _mind(m: Dictionary) -> void:
	h.rect(0, 0, W, H, Color(0.031, 0.02, 0.059, 0.8))
	h.rect(130, 170, W - 260, 200, "#21182b")
	h.frame(130, 170, W - 260, 200, "#b89560")
	if m["kind"] == "charm_result":
		_mid("Charm · Rolled %d" % m["roll"], 230, 24)
		_mid("They open up." if m["success"] else "They are unconvinced.", 278, 24)
		_mid("Press %s or click to continue." % (h.key("use") if h.controls.pad else "%s / %s" % [h.key("utility"), h.key("use")]), 330, 17)
		return
	_mid("Search their thoughts", 212, 24)
	var q := W - 360
	h.rect(180, 260, q, 20, "#090710")
	h.rect(180 + m["start"] * q, 260, m["width"] * q, 20, "#8c6da3")
	h.draw_circle(Vector2(180 + m["pos"] * q, 270), 7, Color(INK), true, -1, true)
	_mid("Press %s or click when the symbol reaches the highlighted section." % h.key("utility"), 325, 17)


func _lines(s: String, y: float, most: float) -> float:
	for l in h.fold(s, "b4", 15, W - 240).slice(0, int(most / 20)):
		y += 20
		_mid(l, y, 15)
	return y


func _button(id: String, label: String, x: float) -> void:
	h.rect(x, H - 105, 180, 38, "#493651")
	h.text(label, x + 90, H - 81, "b4", 16, "#ffffff", 1)
	hits.append([Rect2(x, H - 105, 180, 38), id])


func _puzzle(m: Dictionary) -> void:
	var fix: bool = m["kind"] == "repair"
	var C: Dictionary = m["cfg"]
	var go: String = h.key("use") if h.controls.pad else "%s / %s" % [h.key("use"), h.key("utility")]
	h.rect(0, 0, W, H, Color(0.031, 0.02, 0.059, 0.88))
	h.rect(90, 35, W - 180, H - 70, "#21182b")
	h.frame(90, 35, W - 180, H - 70, "#b89560")
	_mid("Repair circuit" if fix else "Interpret glyphs", 70, 23)
	var clues: Array = w.nn(C.get("clues"), [])
	if not fix and m["stage"] == "interpret":
		var done: bool = w.popups.arcane_done()
		var y := _lines(w.nn(C.get("interpretation"), ""), 100, 80)
		if done:
			y = _lines("This inscription has already been altered.", y + 10, 40)
		for q in clues:
			y = _lines(q, y + 8, 45)
		_button("submit", "Alter glyph · " + go if not m["slots"].is_empty() and not done else "Close · " + go, W / 2 - 190)
	else:
		_lines((C["description"] if C.get("description") else "Connect the left input to the right output.") if fix else " ".join(clues), 85, 50)
		var n: int = m["cells"].size() if fix else m["slots"].size()
		var cols: int = int(C["cols"]) if fix else n
		var z := 48.0 if fix else 66.0
		for i in n:
			_cell(m, i, Vector2((W - cols * z) / 2 + (i % cols) * z, 155 + (i / cols) * z), z)
		if not fix:
			var G: Array = w.c.data["UTILITIES"]["arcane"]["glyphs"]
			for i in G.size():
				_mid("%s: %s" % [G[i]["name"], G[i]["meaning"]], 285 + i * 20, 13, "b4", "#c9b4d4")
		_mid(m["message"] if m["message"] else ("%s change · %s check · %s leave" % [h.key("jump"), h.key("use"), h.key("inv")] if h.controls.pad else "Arrows select · %s / %s changes · %s checks · %s / Esc leaves" % [h.key("utility"), h.key("jump"), h.key("use"), h.key("inv")]), H - 127, 14, "b4", "#f4c991")
		_button("submit", "Check · " + h.key("use"), W / 2 - 190)
	_button("leave", "Leave · " + (h.key("inv") if h.controls.pad else h.key("inv") + " / Esc"), W / 2 + 10)


func _cell(m: Dictionary, i: int, at: Vector2, z: float) -> void:
	var fix: bool = m["kind"] == "repair"
	var held: bool = RB.yes(m["cells"][i].get("fixed")) if fix else m["cfg"]["slots"][i] != null
	var col := Color("#867e89" if held else "#d9c2ed")
	var mid := at + Vector2(z, z) / 2
	h.rect(at.x + 2, at.y + 2, z - 4, z - 4, "#634d73" if i == m["sel"] else "#18121f")
	hits.append([Rect2(at, Vector2(z, z)), i])
	if not fix:
		_glyph(w.nn(m["slots"][i], ""), mid, 12.5, col)
		h.text(m["slots"][i] if m["slots"][i] else "empty", mid.x, at.y + z - 6, "b4", 11, INK, 1)
		return
	var k: int = w.popups.mask(m["cells"][i])
	for q in [[1, Vector2(0, -1)], [2, Vector2(1, 0)], [4, Vector2(0, 1)], [8, Vector2(-1, 0)]]:
		if k & q[0]:
			h.draw_line(mid, mid + q[1] * z / 2, col, 3.0, true)
	if i == int(m["cfg"]["source"]):
		h.text("IN", at.x - 18, mid.y, "b4", 12, "#e6c388", 1)
	if i == int(m["cfg"]["sink"]):
		h.text("OUT", at.x + z + 20, mid.y, "b4", 12, "#e6c388", 1)


func _glyph(id: String, c: Vector2, s: float, col: Color) -> void:
	var line := func(L: Array): h.draw_polyline(PackedVector2Array(L.map(func(q): return c + Vector2(q[0], q[1]) * s)), col, 3.0, true)
	match id:
		"bind":
			line.call([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]])
			line.call([[-1, 0], [1, 0]])
		"flow":
			line.call([[-1, 1], [0, -1], [1, 1]])
			line.call([[0, -1], [0, 1]])
		"ward": line.call([[0, -1], [1, 0], [0, 1], [-1, 0], [0, -1]])
		"reveal":
			line.call(range(25).map(func(i): return [cos(i * TAU / 24), sin(i * TAU / 24) * 0.6]))
			h.draw_circle(c, 2, col)
		_: line.call([[-0.5, 0], [0.5, 0]])


# ------------------------------------------------------------------ scrying
func _oval(c: Vector2, rx: float, ry: float, col: Color, line := 0.0) -> void:
	var L := PackedVector2Array()
	for i in 65:
		L.append(c + Vector2(cos(i * TAU / 64) * rx, sin(i * TAU / 64) * ry))
	if line > 0:
		h.draw_polyline(L, col, line, true)
	else:
		h.draw_colored_polygon(L.slice(0, 64), col)


func _glow(c: Vector2, r: float, a: float) -> void:
	for i in 8:
		h.draw_circle(c, r * (1 - i / 8.0), Color(0.9, 0.94, 1, a * 0.16), true, -1, true)


func _scry(m: Dictionary) -> void:
	var u: float = minf(1.0, m["t"] / w.c.data["ACT2R"]["scry"]["settle_s"])
	var c := Vector2(W / 2, H / 2 - 10)
	var r := 150.0
	var k: float = m["conf"]
	var t: float = w.t + m["t"]          # the world's clock stands still; the water doesn't
	h.rect(0, 0, W, H, Color(0.031, 0.031, 0.055, 0.86))
	_oval(c, r, r * 0.42, Color("#10141f"))
	_oval(c, r, r * 0.42, Color("#8a8270"), 6.0)
	for i in 5:
		var q := fmod(t * 0.35 + i / 5.0, 1.0)
		_oval(c, (r - 4) * q, (r * 0.42 - 4) * q, Color(1, 1, 1, (1 - q) * 0.35 * (1.2 - u)), 1.5)
	var s: int = {"left": -1, "right": 1}.get(m["dir"], 0)
	if s and u > 0.3:
		var a := (u - 0.3) / 0.7
		var wob := sin(t * 5) * (1 - k) * 26 + sin(t * 2.1) * (1 - k) * 14
		var to := c + Vector2(s * r * 0.78 * a, wob * 0.4)
		var b := a * (0.4 + 0.6 * k)
		h.draw_line(c, to, Color(0.84, 0.886, 1, b * 0.35), (3 + k * 3) * 2, true)
		h.draw_line(c, to, Color(1, 1, 1, b), 3 + k * 3, true)
		_glow(c, 10, b)
		_glow(to, 14, b)
	else:
		_glow(c, 26, 0.6)
	_mid("The water stirs." if u < 1 else ("Nothing answers." if m["dir"] == "still" else "The light leans %s%s" % [m["dir"], ", barely." if k < 0.4 else (", unsteadily." if k < 0.75 else ".")]), c.y + 140, 20, "b6", "#f4f0e0")
	if u >= 1:
		_mid("Press E", c.y + 168, 15, "b4", "#f4f0e0")


# ------------------------------------------------------------------ memories
func _memory(m: Dictionary) -> void:
	var M: Dictionary = w.c.data["MEMORIES"][m["id"]]
	var f: Dictionary = M["fragments"][m["i"]]
	var col := Color("#c0304a" if M.get("source") == "devour" else "#cfc8e8")
	var a := minf(1.0, m["t"] / 0.5)
	var t: float = w.t + m["t"]
	h.rect(0, 0, W, H, Color(0.024, 0.016, 0.047, 0.94))
	for i in 7:
		h.draw_arc(Vector2(W / 2 + sin(t * 0.3 + i) * 60, H / 2 + cos(t * 0.25 + i * 2) * 30), 60 + i * 34, t * 0.1 + i, t * 0.1 + i + 1.8, 32, Color(col, 0.35), 1.0, true)
	var L: Array = h.fold(f["text"], "b4i", 24, 620)
	for i in L.size():
		_mid(L[i], H / 2 - 10 + i * 32, 24, "b4i", Color(INK, a))
	if f.get("focus"):
		h.rect(W / 2 - 140, H / 2 + 70, 280, 10, Color("#241c30", a))
		h.rect(W / 2 - 56, H / 2 + 70, 112, 10, Color(col, a))
		h.rect(W / 2 - 142 + 280 * m["pos"], H / 2 + 66, 4, 18, Color(1, 1, 1, a))
	_mid("E  next     Esc  skip", H - 50, 14, "b4", Color(INK, 0.75))
