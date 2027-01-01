extends Node2D
## Everything in screen space: labels over the world, bars, dialogue box, phone, letterbox, fades. Logical 960 x 544.
## Drawn from the same numbers as drawUI() / drawDialogue(); a Control-node HUD would be a redesign, so it is not one yet.

const RB := preload("res://runtime/room_builder.gd")
const W := 960.0
const H := 544.0
const FT := RB.FT

var w
var assets
var fonts := {}
var snapshot: ImageTexture     ## outgoing shot of a dissolve
var popups                     ## PopupsView
var controls = preload("res://controls.gd").new()     ## names the keys; the program puts its own here
var hidden_ui := false         ## picture tests compare the world only


func setup(world, a) -> void:
	w = world
	assets = a
	popups = preload("res://view/popups_view.gd").new(self)
	for k in {"b4": "barlow-latin-400-normal", "b4i": "barlow-latin-400-italic", "b6": "barlow-latin-600-normal", "b6i": "barlow-latin-600-italic", "b7": "barlow-latin-700-normal",
			"o6": "oswald-latin-600-normal", "o7": "oswald-latin-700-normal"}.keys():
		var f := FontFile.new()
		var path: String = "res://fonts/%s.woff2" % {"b4": "barlow-latin-400-normal", "b4i": "barlow-latin-400-italic", "b6": "barlow-latin-600-normal", "b6i": "barlow-latin-600-italic",
			"b7": "barlow-latin-700-normal", "o6": "oswald-latin-600-normal", "o7": "oswald-latin-700-normal"}[k]
		f.data = FileAccess.get_file_as_bytes(path)
		f.oversampling = 2.0
		fonts[k] = f


## what to press for something, in a menu or while somebody talks
func key(action: String) -> String:
	return controls.name_of(action, true)


func width(s: String, f: String, size: int) -> float:
	return fonts[f].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x


func text(s: String, x: float, y: float, f: String, size: int, col, align := 0) -> void:
	var q := width(s, f, size)
	draw_string(fonts[f], Vector2(x - (q / 2 if align == 1 else (q if align == 2 else 0.0)), y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col if col is Color else Color(col))


## text in which *words between asterisks* stand out: italic in upright text, upright in italic text. `on` carries over from the line before
func rich(s: String, x: float, y: float, f: String, size: int, col, on: bool, align := 0) -> bool:
	var other := f.trim_suffix("i") if f.ends_with("i") else f + "i"
	var parts := s.split("*")
	var fs := []
	var total := 0.0
	for i in parts.size():
		if i > 0:
			on = not on
		fs.append(other if on else f)
		total += width(parts[i], fs[i], size)
	x -= total / 2 if align == 1 else 0.0
	for i in parts.size():
		if parts[i]:
			text(parts[i], x, y, fs[i], size, col)
			x += width(parts[i], fs[i], size)
	return on


func fold(s: String, f: String, size: int, max_w: float) -> Array:
	var out := []
	var l := ""
	for word in s.split(" "):
		var q: String = l + " " + word if l else word
		if width(q, f, size) > max_w:
			out.append(l)
			l = word
		else:
			l = q
	out.append(l)
	return out


func rect(x: float, y: float, a: float, b: float, col) -> void:
	draw_rect(Rect2(x, y, a, b), col if col is Color else Color(col))


func frame(x: float, y: float, a: float, b: float, col, t := 1.0) -> void:
	draw_rect(Rect2(x + t / 2, y + t / 2, a - t, b - t), col if col is Color else Color(col), false, t)


func world(x: float, y: float) -> Vector2:
	return Vector2(RB.jsround(w.V["ox"] + w.V["zoom"] * x), RB.jsround(w.V["oy"] + w.V["zoom"] * y))


func _draw() -> void:
	if w == null or w.room == null:
		return
	if hidden_ui:
		return
	var C = w.cinema.cine
	_labels(C)
	_narrator()
	var X = w.cinema.cx
	if X != null and X["phase"] == "in" and snapshot:
		var u: float = minf(1.0, X["t"] / X["din"])
		draw_texture_rect(snapshot, Rect2(0, 0, W, H), false, Color(1, 1, 1, 1 - u * u * (3 - 2 * u)))
	if C != null:
		_bars(C["lb"])
	elif X != null and X["phase"] == "in":
		_bars(X["lb"] * (1 - minf(1.0, X["t"] / X["din"])))
	var film: bool = C != null or RB.yes(w.LV.get("cine"))
	if not film:
		_status()
	if w.toast["t"] > 0:
		var a := minf(1.0, w.toast["t"])
		var said: String = controls.words(w.toast["s"])
		var q := width(said, "b6", 18) + 30
		rect(W / 2 - q / 2, 64, q, 34, Color(0.047, 0.035, 0.07, 0.8 * a))
		text(said, W / 2, 87, "b6", 18, Color("#efe6dc", a), 1)
	if w.fade > 0:
		rect(0, 0, W, H, Color(0, 0, 0, clampf(w.fade * 1.6, 0, 1)))
	popups.draw()
	if w.phone != null:
		_phone(w.phone)
	if w.closeup != null:
		_closeup()
	if not w.dlg.is_empty() and not (C != null and C["block"]):
		_dialogue(w.dlg[0], C)
	if w.pc_fade != null and w.pc_fade["v"] > 0:
		rect(0, 0, W, H, Color(Color(w.pc_fade["col"]), minf(1.0, w.pc_fade["v"])))
	if C != null and C["card"] != null:
		var q: Dictionary = C["card"]
		var a: float = clampf(minf(q["t"] / 0.6, (q["d"] - q["t"]) / 0.6), 0, 1)
		text(str(q["v"].get("text", "")), W / 2, H / 2, "o6", 40, Color("#efe6dc", a), 1)
		if q["v"].get("sub"):
			text(str(q["v"]["sub"]), W / 2, H / 2 + 36, "b4", 20, Color("#b8a68c", a), 1)


func _bars(lb: float) -> void:
	var h := RB.jsround(H * 0.085 * lb)
	if h > 0:
		rect(0, 0, W, h, "#000000")
		rect(0, H - h, W, h, "#000000")
	var C = w.cinema.cine
	if C != null and C["J"].get("skippable") != false and not C["skipping"]:
		var lab := "Hold %s · Skip" % (key("inv") if controls.pad else "Esc")
		var q := ceilf(width(lab, "b6", 14)) + 24
		rect(W - q - 14, 10, q, 26, Color(0.047, 0.035, 0.07, 0.72))
		frame(W - q - 14, 10, q, 26, "#4a3a55")
		if C["skip_hold"] > 0:
			rect(W - q - 13, 11, (q - 2) * minf(1.0, C["skip_hold"] / 0.6), 24, Color(0.816, 0.44, 0.235, 0.55))
		text(lab, W - q / 2 - 14, 28, "b6", 14, "#d8c8a8", 1)


func _status() -> void:
	var p = w.p
	var bg := Color(0.047, 0.035, 0.07, 0.7)
	rect(14, 14, 232, 42, bg)
	var nm: String = w.hero_name().to_upper()
	text(nm, 24, 33, "o7", 16, "#efe6dc")
	text("Lv %d" % w.chars[w.hero]["level"], 30 + width(nm, "o7", 16), 33, "b6", 12, "#a89aa8")
	text("%d / %s" % [maxi(0, ceili(p.hp)), w.num(w.stat["max_hp"])], 236, 33, "b6", 13, "#a89aa8", 2)
	rect(24, 40, 212, 8, "#2a1f30")
	rect(24, 40, 212 * maxf(0.0, p.hp) / w.stat["max_hp"], 8, "#7fbf6a" if p.hp / w.stat["max_hp"] > 0.35 else "#d0603c")
	if p.dash_cd > 0:
		rect(24, 49, 212 * (1 - p.dash_cd / w.stat["dash_cd"]), 2, Color(0.624, 0.816, 1, 0.7))
	var x := 14.0
	var cy := 60.0
	var q0: Dictionary = w.chars[w.hero]
	var D: Dictionary = w.c.data["CHARS"][w.hero]
	var pool = null       # [filled share, colour]: Sanity once it matters, or mana
	if w.combat.is_warlock(w.hero) and (w.arts.is_open(w.hero) or q0["sanity"] < w.nn(D.get("max_sanity"), 100.0) or q0["bd"] > 0):
		pool = [q0["sanity"] / w.nn(D.get("max_sanity"), 100.0), "#d0603c" if q0["bd"] > 0 else "#9a7fd8"]
		cy = 70.0
	elif D.get("class") == "wizard" and D.get("max_mana"):
		pool = [q0["mana"] / D["max_mana"], "#e8d27a"]
	if pool != null:
		rect(14, 56, 232, 10, bg)
		rect(24, 57, 212, 6, "#2a1f30")
		rect(24, 57, 212 * pool[0], 6, pool[1])
	var chips: Array = q0["toggles"].keys().map(func(k): return w.c.data["ABILITIES"][k]["name"])
	if q0["bd"] > 0:
		chips.append("Breakdown")
	for s in chips:
		var q := width(s, "b6", 13) + 16
		rect(x, cy, q, 20, Color(0.431, 0.314, 0.667, 0.85))
		text(s, x + 8, cy + 15, "b6", 13, "#ffffff")
		x += q + 6
	if w.drunk:
		var q := width("Drunk", "b6", 13) + 16
		rect(x, cy, q, 20, Color(0.706, 0.353, 0.588, 0.85))
		text("Drunk", x + 8, cy + 15, "b6", 13, "#ffffff")
		x += q + 6
	var mk: String = w.num(w.marks) + " marks" + str(w.nn(w.LV.get("hudMarksSuffix"), ""))
	rect(x, cy, width(mk, "b6", 13) + 16, 20, bg)
	text(mk, x + 8, cy + 15, "b6", 13, "#d8c8a8")
	if w.banner > 0:
		var a := minf(1.0, w.banner)
		var q := width(w.room.name, "o6", 20) + 40
		rect(W / 2 - q / 2, 16, q, 36, Color(0.047, 0.035, 0.07, 0.7 * a))
		text(w.room.name, W / 2, 41, "o6", 20, Color("#efe6dc", a), 1)
	_minimap()
	if w.LV.get("showGoal") and w.goal:
		var s: String = "Goal: " + controls.words(w.goal)
		rect(14, 84, width(s, "b6", 13) + 16, 20, bg)
		text(s, 22, 99, "b6", 13, "#efe6dc")
	_objective()
	_arts_bar()
	_restraint()
	_pull()
	_offers()
	var held: Dictionary = w.ailments.by_hero.get(w.hero, {})
	for i in held.size():
		var id: String = held.keys()[i]
		status_icon(id, Vector2(30 + i * 26, H - 26), 1.0)
		draw_arc(Vector2(30 + i * 26, H - 26), 10, -PI / 2, -PI / 2 + TAU * maxf(0.0, held[id]["t"] / held[id]["T"]), 32, Color(w.ailments.table()["statuses"][id]["color"]), 2.0, true)
	if w.enc != null and w.enc["room"] == w.rk:
		for e in w.enc["mobs"]:
			if e.boss != null and not (e.dead and e.dead_t > 1.5):
				rect(W / 2 - 220, 104, 440, 42, Color(0.047, 0.035, 0.07, 0.82))
				text(str(w.nn(e.boss.get("name"), "")).to_upper(), W / 2, 122, "o7", 15, "#efe6dc", 1)
				rect(W / 2 - 210, 128, 420, 9, "#2a1f30")
				rect(W / 2 - 210, 128, 420 * maxf(0.0, e.hp) / e.max_hp, 9, "#a89aa8" if e.invuln > 0 else "#c0503c")
				for P in (e.ai["phases"] if e.ai != null else []):
					if P.get("when") is Dictionary and P["when"].get("hp_below"):
						rect(W / 2 - 211 + 420 * P["when"]["hp_below"], 126, 2, 13, "#efe6dc")
				break


## the Arts that can be cast here: [[slot, ability]]. None before the Awakening, and none where nobody fights
func _arts() -> Array:
	if not w.running or w.run != null or not w.dlg.is_empty() or w.popups.open != null or w.cinema.cine != null or not w.arts.is_open(w.hero) or w.dis.has("offense") or w.dis.has("powers"):
		return []
	var out := []
	var L: Array = w.chars[w.hero]["loadout"]
	for i in L.size():
		if L[i] and w.c.data["ABILITIES"].has(L[i]) and w.c.data["ABILITIES"][L[i]]["kind"] == "active" and w.arts.knows(w.hero, L[i]):
			out.append([i, L[i]])
	return out


## Equipped Arts along the bottom: what to press, and how long until it is ready. Quiet outside a fight, bright while the Arts button is held.
func _arts_bar() -> void:
	var L := _arts()
	if L.is_empty():
		return
	var chord: bool = controls.pad and L.any(func(q): return controls.button_of("art%d" % (q[0] + 1)).begins_with("mod+"))
	var hold: bool = chord and controls.mod
	var a := 1.0 if w.in_combat or hold else 0.8
	const S := Vector2(84, 38)
	var lead := width(controls.button_name(controls.button_of("arts")) + " +", "b7", 14) + 16 if chord else 0.0
	var x := (W - lead - L.size() * (S.x + 4) + 4) / 2
	var y := H - S.y - 12
	if chord:
		text(controls.button_name(controls.button_of("arts")) + " +", x, y + 24, "b7", 14, Color("#ffd0a8" if hold else "#efe6dc", a))
		x += lead
	var q: Dictionary = w.chars[w.hero]
	for l in L:
		var A: Dictionary = w.arts.effective(l[1])
		var left: float = q["cds"].get(l[1], 0.0)
		var ready: bool = left <= 1e-6 and not w.arts.blocked() and q["mana"] >= w.nn(w.nn(A.get("cost"), {}).get("mana"), 0.0) * w.arts.cost_scale(A, "mana", w.hero)
		rect(x, y, S.x, S.y, Color(0.047, 0.035, 0.07, 0.8 * a))
		if left > 0:
			rect(x, y, S.x * clampf(left / maxf(0.1, w.nn(A.get("cooldown_s"), 1.0)), 0, 1), S.y, Color(0.431, 0.314, 0.667, 0.4 * a))
		frame(x, y, S.x, S.y, Color("#d0703c" if hold else "#b89560", a * (1.0 if ready else 0.4)))
		var ink := Color("#efe6dc", a * (1.0 if ready else 0.5))
		var b: String = controls.button_of("art%d" % (l[0] + 1))
		text(controls.button_name(b.trim_prefix("mod+") if chord and b.begins_with("mod+") else b) if controls.pad else controls.name_of("art%d" % (l[0] + 1)), x + 7, y + 15, "b7", 13, Color("#ffd0a8", ink.a))
		if left > 0:
			text("%.1f" % left, x + S.x - 6, y + 15, "b6", 12, ink, 2)
		var name_: String = w.c.data["ABILITIES"][l[1]]["name"]
		var size := 12
		while size > 8 and width(name_, "b4", size) > S.x - 12:
			size -= 1
		text(name_, x + 7, y + 31, "b4", size, ink)
		x += S.x + 4


## what the running encounter asks for, with its clock and how much danger the people it protects are in
func _objective() -> void:
	var L: Array = w.objectives.line()
	if w.foresight.drill != null:
		var s: String = w.foresight.line()
		var qd := maxf(180.0, width(s, "b6", 13) + 28)
		var y := 76.0 if L.is_empty() else 114.0
		rect(W / 2 - qd / 2, y, qd, 24, Color(0.047, 0.035, 0.07, 0.82))
		text(s, W / 2, y + 16, "b6", 13, "#efe6dc", 1)
	if L.is_empty():
		return
	var q := maxf(180.0, width(L[0], "b6", 13) + 28)
	rect(W / 2 - q / 2, 76, q, 24 if L[1] == null else 32, Color(0.047, 0.035, 0.07, 0.82))
	text(L[0], W / 2, 92, "b6", 13, "#efe6dc", 1)
	if L[1] != null:
		rect(W / 2 - q / 2 + 10, 98, q - 20, 5, "#2a1f30")
		rect(W / 2 - q / 2 + 10, 98, (q - 20) * clampf(L[1], 0, 1), 5, "#ff7040")


## how long the hold has lasted, with the stretch in which letting go is right
func _restraint() -> void:
	if w.watchers.hold == null:
		return
	var L: Array = w.watchers.limits()
	var x := W / 2 - 100
	var y := H - 120
	rect(x - 8, y - 22, 216, 40, Color(0.047, 0.035, 0.07, 0.85))
	rect(x, y, 200, 8, "#2a1f30")
	rect(x + 200 * L[0] / L[1], y, 200 * (1 - L[0] / L[1]), 8, "#7fae84")
	rect(x + 200 * minf(1.0, w.watchers.hold["t"] / L[1]) - 1, y - 3, 3, 14, "#efe6dc")
	text("Hold, then let go in time", W / 2, y - 7, "b6", 13, "#efe6dc", 1)


## a direction, never a place: the arrow leans toward it, a ring means it is here
func _pull() -> void:
	var T = w.senses.track() if w.run == null else null
	if T == null:
		return
	var col := Color("#c0304a" if T["kind"] == "pull" else "#f4f0e0", 0.45 + 0.45 * T["confidence"] * (0.6 + 0.4 * sin(w.t * 3)))
	if T["near"]:
		draw_arc(Vector2(W / 2, 54), 9, 0, TAU, 24, col, 3.0, true)
	else:
		var at := Vector2(W / 2 + T["dir"] * 150, 54)
		draw_polyline(PackedVector2Array([at + Vector2(-T["dir"] * 10, -9), at, at + Vector2(-T["dir"] * 10, 9)]), col, 3.0, true)


## what the hero could do right now beside the usual: call an ally, take someone out quietly
func _offers() -> void:
	if not w.running or w.run != null or not w.dlg.is_empty() or w.popups.open != null:
		return
	var L := []
	var a = w.company.prompt()
	if a != null:
		var who = w.c.data["CHARS"].get(a["actor"])
		L.append("%s  %s: %s" % [controls.name_of("ally"), who["name"] if who else str(a["actor"]).capitalize(), a["name"]])
	if w.watchers.hold == null and not w.combat.busy() and w.watchers.target() != null:
		L.append("Hold %s  Restrain" % controls.name_of("utility"))
	if w.popups.scry_prop() != null:
		L.append("%s  Scry" % controls.name_of("utility"))
	for i in L.size():
		var q := width(L[i], "b6", 13) + 18
		var y := H - (64 if _arts().is_empty() else 92) - i * 28
		rect(W - 24 - q, y - 16, q, 23, Color(0.047, 0.035, 0.07, 0.82))
		text(L[i], W - 33, y, "b6", 13, "#efe6dc", 2)


func status_icon(id: String, at: Vector2, k: float) -> void:       ## the shapes of a2Icon() in engine/shared/act2_systems.js
	var d = w.ailments.table()["statuses"].get(id)
	if d == null:
		return
	var col := Color(d.get("color", "#dddddd"))
	draw_circle(at, 7 * k, Color(0.047, 0.035, 0.07, 0.85), true, -1, true)
	var line := func(L: Array): draw_polyline(PackedVector2Array(L.map(func(q): return at + Vector2(q[0], q[1]) * k)), col, 1.5 * k, true)
	match d.get("icon"):
		"drop": draw_colored_polygon(PackedVector2Array([[0, -5], [2, -2], [3.4, 1], [2.4, 3.4], [0, 4], [-2.4, 3.4], [-3.4, 1], [-2, -2]].map(func(q): return at + Vector2(q[0], q[1]) * k)), col)
		"flame": draw_colored_polygon(PackedVector2Array([[0, -5], [3, -1.4], [3.4, 1.6], [1, 4], [-2.6, 3.4], [-3.6, 1.4], [-2, -1]].map(func(q): return at + Vector2(q[0], q[1]) * k)), col)
		"bolt": line.call([[1, -5], [-3, 1], [1, 0], [-1, 5]])
		"up": line.call([[-4, 2], [0, -4], [4, 2]])
		"down": line.call([[-4, -2], [0, 4], [4, -2]])
		"chain", "eye":
			for x in ([-2.0, 2.0] if d["icon"] == "chain" else [0.0]):
				var L := []
				for i in 17:
					L.append([x + cos(i * TAU / 16) * (3 if d["icon"] == "chain" else 5), sin(i * TAU / 16) * (2 if d["icon"] == "chain" else 3)])
				line.call(L)
			if d["icon"] == "eye":
				draw_rect(Rect2(at - Vector2(k, k), Vector2(2, 2) * k), col)
		_: line.call([[-3, -3], [3, -3], [3, 3], [-3, 3], [-3, -3]])


func _minimap() -> void:
	var col := 0
	var row := 99
	for k in w.rooms:
		col = maxi(col, int(w.rooms[k].grid[0]))
		row = mini(row, int(w.rooms[k].grid[1]))
	var mx := W - (col + 1) * 26 - 8
	rect(mx - 6, 10, (col + 1) * 26 + 8, 52, Color(0.047, 0.035, 0.07, 0.6))
	for k in w.rooms:
		var g: Array = w.rooms[k].grid
		var x: float = mx + g[0] * 26
		var y: float = 14 + (g[1] - row) * 22
		rect(x, y, 22, 18, ("#d0703c" if k == w.rk else "#6b5a6e") if w.visited.get(k) else Color(1, 1, 1, 0.06))
		if k == w.LV.get("goal"):
			draw_circle(Vector2(x + 11, y + 9), 3, Color("#efe6dc"))


func _prompt(at: Vector2, label = null) -> void:
	var s: String = (str(label) + "  ·  " + controls.name_of("use")) if label else controls.name_of("use")
	var q := maxf(24.0, ceilf(width(s, "b7", 14)) + 16)
	rect(at.x - q / 2, at.y - 20, q, 20, Color(0.08, 0.06, 0.11, 0.85))
	frame(at.x - q / 2, at.y - 20, q, 20, "#b89560")
	text(s, at.x, at.y - 5, "b7", 14, "#efe6dc", 1)


func _bubble(at: Vector2, s: String, col := Color(0.98, 0.965, 0.933, 0.96)) -> void:
	var ls := fold(controls.words(s), "b6", 15, 230)
	var q := 0.0
	for l in ls:
		q = maxf(q, width(l, "b6", 15))
	q = minf(250.0, q + 22)
	var h: float = ls.size() * 19 + 12.0
	var x := RB.jsround(at.x - q / 2)
	var y := RB.jsround(at.y - h - 10)
	rect(x, y, q, h, col)
	draw_colored_polygon([Vector2(at.x - 6, y + h), Vector2(at.x + 6, y + h), Vector2(at.x, y + h + 8)], col)
	frame(x, y, q, h, "#2b2230", 2.0)
	for i in ls.size():
		text(ls[i], at.x, y + 20 + i * 19, "b6", 15, "#1d1620", 1)


func _labels(C) -> void:
	var quiet: bool = w.dlg.is_empty() and C == null
	for q in w.pops:
		var at := world(q["x"], FT + q["z"] - q["y"])
		var a: float = minf(1.0, q["t"] * 2)
		text(q["txt"], at.x + 1, at.y + 1, "o7", 18, Color("#120a16", a), 1)
		text(q["txt"], at.x, at.y, "o7", 18, Color(Color(q["col"]), a), 1)
	for e in w.room.enemies:
		if (e.dead and not e.say) or (e.hidden and not e.dead) or w.foresight.blind:
			continue
		var h: float = 40.0 if e.ai == null else w.nn(w.combat.look(e).get("h"), 62.0)
		var z: float = w.V["zoom"]      # marks on an enemy belong to the world and grow with the camera
		draw_set_transform(world(e.x, FT + e.z - (e.y if e.ai == null or e.fly else e.y - e.ty) - h), 0, Vector2(z, z))
		if not e.dead:
			var K: Dictionary = w.combat.look(e)
			if e.ph == "tell" and K.get("tell_mark") != false:
				text("!", 0, -10, "o7", 18, "#ffd060" if int(floor(w.t * 12)) % 2 else "#ff7040", 1)
			if e.ai != null and e.invuln > 0 and not e.yielded:
				var rx: float = w.nn(K.get("w"), 26.0) * 0.9
				draw_set_transform(world(e.x, FT + e.z - (e.y if e.fly else e.y - e.ty) - h / 2), 0, Vector2(z, z * h * 0.6 / rx))
				draw_arc(Vector2.ZERO, rx, 0, TAU, 48, Color(0.706, 0.549, 1, 0.7), 2.0, true)
				draw_set_transform(world(e.x, FT + e.z - (e.y if e.fly else e.y - e.ty) - h), 0, Vector2(z, z))
			if e.boss == null and not e.yielded and e.hp < e.max_hp and not K.get("no_hp_bar"):
				rect(-21, -8, 42, 6, Color(0.047, 0.035, 0.07, 0.8))
				rect(-20, -7, 40 * maxf(0.0, e.hp) / e.max_hp, 4, "#d0703c")
		if not e.dead and not e.status.is_empty():
			var at := world(e.x, FT + e.z - e.y - 62)
			draw_set_transform(Vector2.ZERO)
			for i in e.status.size():
				status_icon(e.status.keys()[i], at + Vector2((i * 14 - (e.status.size() - 1) * 7) * z, 0), z)
			draw_set_transform(world(e.x, FT + e.z - (e.y if e.ai == null or e.fly else e.y - e.ty) - h), 0, Vector2(z, z))
		if e.say:
			var q := width(e.say["s"], "b6", 13) + 14
			rect(-q / 2, -40, q, 22, Color(0.047, 0.035, 0.07, 0.85))
			text(e.say["s"], 0, -24, "b6", 13, "#efe6dc", 1)
		draw_set_transform(Vector2.ZERO)
	for n in w.npcs_here():
		if quiet and w.run == null and w.near_npc(n):
			var at := world(n.x, FT + n.z - (n.y + 46 if n.sit else 76.0))
			var q := width(n.name + "  ·  " + controls.name_of("use"), "b6", 14) + 18 if controls.name_of("use") != "E" else width(n.name, "b6", 14) + 40
			rect(at.x - q / 2, at.y - 22, q, 22, Color(0.08, 0.06, 0.11, 0.85))
			frame(at.x - q / 2, at.y - 22, q, 22, "#d0703c")
			text(n.name + "  ·  " + controls.name_of("use"), at.x, at.y - 6, "b6", 14, "#efe6dc", 1)
		if n.bub and C == null:
			_bubble(world(n.x, FT + n.z - (78 if n.sit else 80)), n.bub["s"])
	if quiet:
		for o in w.room.things:
			if w.near(o["x"], o["z"]):
				_prompt(world(o["x"], FT + o["z"] - 56), o.get("label"))
		if w.stealth.lock != null:
			var at := world(w.p.x, FT + w.p.z - w.p.y - 86)
			text("Picking lock · Move or press %s to cancel" % controls.name_of("use"), at.x, at.y - 7, "b7", 13, "#ffffff", 1)
			rect(at.x - 34, at.y, 68 * w.stealth.lock["elapsed"] / w.stealth.lock["door"]["lockpick"]["seconds"], 4, "#ffffff")
		else:
			for q in [w.at_inspect["d"] if w.at_inspect != null else null, w.at_door]:
				if q and not _hero_bark() and (q == w.at_door or q.get("label") or not w.npcs_here().any(w.near_npc)):
					var a: Dictionary = q["area"]
					_prompt(world(RB.jx(a["x"] + a["w"] / 2), FT + RB.jz(a["y"]) - 70))
		for q in w.utilities.offers():
			text(controls.words(q[0]), world(q[1], 0).x, world(0, FT + q[2] - 90).y, "b4", 14, "#efe6dc", 1)
		if w.stealth.guard_id():
			var g = w.npc(w.stealth.guard_id())
			var at := world(g.x, FT + g.z - 79)
			text("!  %d%%" % ceili(w.stealth.suspicion * 100) if w.stealth.suspicion > 0 else (("Watch →" if g.face > 0 else "← Watch") if w.stealth.watching else "At terminal"), at.x, at.y, "b7", 14, "#ffffff", 1)
	if _hero_bark():
		_bubble(world(w.p.x, FT + w.p.z - w.p.y - 80), w.bcur["s"], Color(1, 0.91, 0.808, 0.97))


func _hero_bark() -> bool:
	return w.bcur != null and (w.bcur["who"] == "evan" or w.bcur["who"] == w.hero)


func _narrator() -> void:
	if w.bcur == null or _hero_bark():
		return
	var says: String = "" if w.nn(w.bcur["who"], "narrator") == "narrator" else str(w.bcur["who"]).capitalize() + ": "
	var ls := fold(says + controls.words(w.bcur["s"]), "b4i", 17, 560)
	var q := 0.0
	for l in ls:
		q = maxf(q, width(l, "b4i", 17))
	q += 40
	var h: float = ls.size() * 22 + 16.0
	var low := 24.0 if _arts().is_empty() else 76.0       # above the Arts
	rect(W / 2 - q / 2, H - low - h, q, h, Color(0.063, 0.043, 0.086, 0.86))
	frame(W / 2 - q / 2, H - low - h, q, h, "#b89560")
	var em := false
	for i in ls.size():
		em = rich(ls[i], W / 2, H + 27 - low - h + i * 22, "b4i", 17, "#e8dccb", em, 1)


## the portrait of a line: the costume the speaker wears (wardrobe.gd), and the face the line or the scene asks for
func _portrait(d: Dictionary, C):
	if (C != null and not C["portraits"]) or not d.get("pc"):
		return null
	var W = w.wardrobe
	var r = W.fx.portrait(d["pc"], W.portrait_costume(d["pc"]), d["pe"] if d.get("pe") else W.expr.get(d["pc"]))
	return r[1] if r != null else null


func _dialogue(d: Dictionary, C) -> void:
	var pt = _portrait(d, C)
	var cell: Array = w.c.data["PORT"]["cell"]
	var pw: float = cell[0] if pt else 0.0
	var ph: float = cell[1] if pt else 0.0
	var tx := 64.0 + (pw + 18 if pt else 0.0)
	var tw := 40.0 + 880 - 24 - tx - 16
	var mind: bool = d.get("voice") == "mind"
	var body := "b4" if d["who"] and not mind else "b4i"
	var lines: Array = fold(controls.words(d["s"]), body, 20, tw)
	var ch: Array = d["ch"] if d.get("ch") != null else []
	var rows: Array = ch.map(func(q): return fold("[" + q["text"] + "]" if q["action"] else q["text"], "b6i" if q["action"] else "b6", 18, tw - 28))
	var ch_h := 0.0
	for l in rows:
		ch_h += 30 + (l.size() - 1) * 22
	var name_h := 28.0 if d["who"] else 0.0
	var bh: float = maxf(maxf(124.0 + ch.size() * 30, 32 + name_h + lines.size() * 26 + (6 + ch_h if ch else 0.0) + 14), ph + 28 if pt else 0.0)
	var by: float = H - 26 - bh
	rect(40, by, 880, bh, Color(0.063, 0.043, 0.086, 0.94))
	frame(40, by, 880, bh, "#b89560", 2.0)
	if pt:
		var i := int(pt["i"])
		var cols := int(w.c.data["PORT"]["cols"])
		rect(52, by + 12, pw + 4, ph + 4, "#07050a")
		var im: ImageTexture = assets.texture("art/atlases/prototype/" + w.c.data["PORT"]["src"])
		if im:
			draw_texture_rect_region(im, Rect2(54, by + 14, pw, ph), Rect2((i % cols) * pw, (i / cols) * ph, pw, ph))
		frame(52, by + 12, pw + 4, ph + 4, "#b89560")
	var y: float = by + 32
	if d["who"]:
		text(d["who"], tx, y, "o7", 20, "#d0703c")
		y += name_h
	var em := false
	for l in lines:
		em = rich(l, tx, y, body, 20, "#c9b4f2" if mind else ("#efe6dc" if d["who"] else "#cbbfcf"), em)
		y += 26
	if ch:
		y += 6
		for i in ch.size():
			var on: bool = i == d["sel"]
			var act: bool = ch[i]["action"]
			var h: float = 30.0 + (rows[i].size() - 1) * 22
			if on:
				rect(tx - 8, y - 20, 896 - tx + 8, h - 3, Color(0.816, 0.44, 0.235, 0.22))
			for j in rows[i].size():
				text(("▸ " if on and j == 0 else "   ") + rows[i][j], tx, y + j * 22, ("b6i" if act else "b6") if on else ("b4i" if act else "b4"), 18,
					("#bfe6dc" if on else "#8fb3aa") if act else ("#ffd0a8" if on else "#a89aa8"))
			y += h
		text("↑↓ choose · %s pick" % key("use"), 900, by + bh - 12, "b4", 13, "#6b5a6e", 2)
	else:
		text(("▸ " if int(floor(w.t * 2)) % 2 else "  ") + (key("use") if controls.pad else "%s / %s" % [controls.name_of("use"), controls.name_of("jump")]), 900, by + bh - 12, "b4", 14, "#a89aa8", 2)


func _kit(n: String, r: Rect2, a := 1.0) -> void:
	var f = w.c.kit_frame(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f)) if f else null
	if tx:
		var s: float = w.nn(f.get("res"), 1.0)
		draw_texture_rect_region(tx, r, Rect2(f["x"], f["y"], f["w"] * s, f["h"] * s), Color(1, 1, 1, a))


func _closeup() -> void:
	var q: Dictionary = w.closeup
	var d = w.dlg[0] if not w.dlg.is_empty() else null
	if d == null or (q["at"] != null and q.get("hold") != "dialogue" and (d.get("tree") != q["at"][0] or d.get("node") != q["at"][1])):
		if d == null or q.get("shown"):
			w.closeup = null
			return
	else:
		q["shown"] = true
	var f = w.c.kit_frame(q["sprite"])
	if not q.get("shown") or f == null:
		return
	var a: float = minf(1.0, (w.t - q["t0"]) / 0.25)
	var s: float = minf(minf(H * 0.62 / f["h"], W * 0.5 / f["w"]), w.nn(q.get("scale"), 9.0))
	rect(0, 0, W, H, Color(0, 0, 0, a * 0.55))
	_kit(q["sprite"], Rect2((W - f["w"] * s) / 2, maxf(12.0, H * 0.36 - f["h"] * s / 2), f["w"] * s, f["h"] * s), a)


## runtime phone UI over a plate: every word is text, nothing is baked (drawPhone on the page)
func _phone(P: Dictionary) -> void:
	var q = P.get("quad")
	if not q:
		return
	var el: float = w.t - P["t0"]
	var o := Vector2(q[0][0], q[0][1])
	var ex := Vector2(q[1][0] - q[0][0], q[1][1] - q[0][1]) / 300.0
	var ey := Vector2(q[3][0] - q[0][0], q[3][1] - q[0][1]) / 540.0
	if P.get("frame"):
		var a: float = q[1][0] - q[0][0]
		var b: float = q[3][1] - q[0][1]
		var R = P.get("frame_rect")
		_kit(P["frame"], Rect2(R[0], R[1], R[2], R[3]) if R else Rect2(o.x - a * 0.075, o.y - b * 0.055, a * 1.15, b * 1.11))
	draw_set_transform_matrix(Transform2D(ex, ey, o))
	if P.get("screen"):
		_kit(P["screen"], Rect2(0, 0, 300, 540))
		for i in P.get("items", []):
			if el < w.nn(i.get("at"), 0.0):
				continue
			if i.get("sprite"):
				var f = w.c.kit_frame(i["sprite"])
				if f:
					var fw: float = f["w"] * i["h"] / f["h"]
					_kit(i["sprite"], Rect2(i["x"] - fw / 2, i["y"] - i["h"] / 2, fw, i["h"]))
			else:
				text(i["text"], i["x"], i["y"], "o6" if i.get("head") else "b6", int(w.nn(i.get("size"), 20)), i.get("color", "#f2e6c8"), {"center": 1, "right": 2}.get(i.get("align"), 0))
		draw_set_transform_matrix(Transform2D.IDENTITY)
		return
	draw_polygon([Vector2(0, 0), Vector2(300, 0), Vector2(300, 540), Vector2(0, 540)], [Color("#0f3b3d"), Color("#0f3b3d"), Color("#0a2a2d"), Color("#0a2a2d")])
	text(P.get("time", "07:00"), 16, 28, "b6", 18, "#f2e6c8")
	for i in [["ui_signal", 208, 12, 22], ["ui_battery", 244, 14, 18]]:
		var f = w.c.kit_frame(i[0])
		if f:
			_kit(i[0], Rect2(i[1], i[2], f["w"] * i[3] / f["h"], i[3]))
	rect(12, 44, 276, 1.5, Color(0.83, 0.667, 0.353, 0.55))
	text(str(P.get("contact", "")), 150, 78, "o7", 22, "#f2e6c8", 1)
	var y := 110.0
	for m in P.get("messages", []):
		if el < w.nn(m.get("at"), 0.0) or (m.get("until") != null and el >= m["until"]):
			continue
		var a: float = minf(1.0, (el - w.nn(m.get("at"), 0.0)) / 0.25)
		var out: bool = m.get("typing", m.get("from")) == "out"
		if m.get("typing"):
			var f = w.c.kit_frame("ui_typing_indicator")
			if f:
				var fw: float = f["w"] * 40 / f["h"]
				_kit("ui_typing_indicator", Rect2(286 - fw if out else 14.0, y, fw, 40), a)
			y += 52
			continue
		var tw: float = minf(272.0, maxf(90.0, width(m["text"], "b4", 20) + 44))
		var x: float = 286 - tw if out else 14.0
		_bubble3("ui_bubble_out_short" if out else "ui_bubble_in_short", x, y, tw, 48.0, a)
		text(m["text"], x + tw / 2, y + 31, "b4", 20, Color("#f2e6c8", a), 1)
		y += 60
	draw_set_transform_matrix(Transform2D.IDENTITY)


func _bubble3(n: String, x: float, y: float, bw: float, h: float, a: float) -> void:
	var f = w.c.kit_frame(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f)) if f else null
	if tx == null:
		rect(x, y, bw, h, Color("#12565c", a))
		return
	var s: float = h / f["h"]
	var cap: float = minf(f["w"] * 0.3, 24 / s)
	var r: float = w.nn(f.get("res"), 1.0)
	var q := Color(1, 1, 1, a)
	draw_texture_rect_region(tx, Rect2(x, y, cap * s, h), Rect2(f["x"], f["y"], cap * r, f["h"] * r), q)
	draw_texture_rect_region(tx, Rect2(x + bw - cap * s, y, cap * s, h), Rect2(f["x"] + (f["w"] - cap) * r, f["y"], cap * r, f["h"] * r), q)
	draw_texture_rect_region(tx, Rect2(x + cap * s, y, bw - 2 * cap * s, h), Rect2(f["x"] + cap * r, f["y"], (f["w"] - 2 * cap) * r, f["h"] * r), q)
