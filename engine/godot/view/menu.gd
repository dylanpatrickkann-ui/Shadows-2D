extends Node2D
## Draws the game menu (runtime/menu.gd) with the page's own layout and colours, on the HUD's text helpers. Pointer: click a tab, a
## party member or a row; click the selected row to confirm.

const TalentTree := preload("res://view/talent_tree.gd")
const W := 960.0
const H := 544.0
const B := Rect2(36, 24, 888, 496)
const C := Rect2(240, 90, 668, 386)
const ROW := 28.0
const LIST := 300.0
const TXT := Color("#efe6dc")
const DIM := Color("#a89aa8")
const FAINT := Color("#6b5a6e")
const ACC := Color("#d0703c")
const EDGE := Color("#b89560")
const LINE := Color(0.722, 0.584, 0.376, 0.35)
const HI := Color(0.816, 0.439, 0.235, 0.22)
const GOOD := Color("#8fd08a")
const BAD := Color("#e07a5a")
const SAN := Color("#9a7fd8")
const HP := Color("#7fbf6a")
const MANA := Color("#6aa8e0")
const XP := Color("#d8c8a8")
const ATTRS := [["strength", "str", "Melee attack, armor pierce"], ["agility", "agi", "Attack speed, dash cooldown"], ["vigor", "vig", "Max HP, a little armor"], ["dexterity", "dex", "Dodge, dash invulnerability"], ["resilience", "res", "Depends on the person"]]

var w                       ## World
var hud
var assets
var hits := []              ## [Rect2, {action: value}]
var scroll := {}
var talent_tree := TalentTree.new()


func setup(world, h, a) -> void:
	w = world
	hud = h
	assets = a


func render() -> void:
	visible = w.menu.is_open
	if visible:
		queue_redraw()


func click(at: Vector2) -> void:
	for q in hits:
		if q[0].has_point(at):
			w.pressed.merge(q[1], true)
			return
	if not B.has_point(at):
		w.pressed["close"] = true


# ----- helpers: same names as on the page
func text(s, x: float, y: float, f := "b4", size := 16, col: Color = TXT, align := 0) -> void:
	var q: float = hud.width(str(s), f, size)
	draw_string(hud.fonts[f], Vector2(x - (q / 2 if align == 1 else (q if align == 2 else 0.0)), y), str(s), HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func para(s: String, x: float, y: float, wd: float, f := "b4", size := 15, col: Color = TXT) -> float:
	for l in hud.fold(s, f, size, wd):
		text(l, x, y, f, size, col)
		y += 20
	return y


func rect(x: float, y: float, a: float, b: float, col: Color) -> void:
	draw_rect(Rect2(x, y, a, b), col)


func bar(x: float, y: float, a: float, b: float, f: float, col: Color) -> void:
	rect(x, y, a, b, Color("#2a1f30"))
	rect(x, y, a * clampf(f, 0, 1), b, col)


func head(s: String, x: float, y: float, a: float) -> void:
	text(s.to_upper(), x, y, "o7", 13, ACC)
	rect(x, y + 6, a, 1, LINE)


func kv(k: String, v, x: float, y: float, a: float, col: Color = TXT) -> void:
	text(k, x, y, "b4", 15, DIM)
	text(v, x + a, y, "b6", 15, col, 2)


static func fixed(v: float, d := 0) -> String:
	return ("%." + str(d) + "f") % (floor(v * 10 ** d + 0.5) / 10 ** d)


static func pct(v: float) -> String:
	return fixed(v * 100, 1 if v < 0.1 else 0) + "%"


func keys(s: String) -> String:
	return hud.controls.words(s.replace("{use}", hud.key("use")).replace("{alt}", hud.key("attack")))


# ----- the frame
func _draw() -> void:
	if w == null or not w.menu.is_open:
		return
	var M = w.menu
	hits = []
	rect(0, 0, W, H, Color(0.031, 0.024, 0.047, 0.72))
	draw_rect(B, Color(0.063, 0.043, 0.086, 0.97))
	draw_rect(B.grow(-1), EDGE, false, 2)
	var x := B.position.x + 16
	for t in M.tabs():
		var lab: String = t[1].to_upper()
		var q: float = hud.width(lab, "o6", 16) + 28
		var on: bool = t[0] == M.tab
		rect(x, B.position.y + 14, q, 32, ACC if on else Color(1, 1, 1, 0.05))
		text(lab, x + q / 2, B.position.y + 36, "o6", 16, Color("#1a1018") if on else DIM, 1)
		if t[0] == "character" and M.ch()["pending"] > 0:
			draw_circle(Vector2(x + q - 7, B.position.y + 20), 4, Color("#1a1018") if on else ACC)
		hits.append([Rect2(x, B.position.y + 14, q, 32), {"tab": t[0]}])
		x += q + 6
	text("✕", B.end.x - 22, B.position.y + 37, "b6", 18, DIM, 1)
	hits.append([Rect2(B.end.x - 40, B.position.y + 14, 32, 32), {"close": true}])
	rect(B.position.x + 16, B.position.y + 54, B.size.x - 32, 1, LINE)
	_party(M)
	var L: Array = M.rows()
	match M.tab:
		"character": _character(M)
		"stats": _stats(M)
		"talents": talent_tree.draw(self, M)
		_:
			if L.is_empty():
				para(M.empty_text(), C.position.x, C.position.y + 24, C.size.x, "b4i", 17, FAINT)
			else:
				_list(M, L)
	var fy := B.end.y - 16
	rect(B.position.x + 16, fy - 22, B.size.x - 32, 1, LINE)
	var how := "←→ tab   ↑↓ select"
	if M.tab == "talents":
		how = keys("arrows move   {alt} next tree" if M.talents.inside else ("←→ tab   ↓ into the tree   {alt} next tree" if M.talents.node(w, M.who) != null else "←→ tab   {alt} next tree"))
	text(how + ("   %s confirm   %s close" % [hud.key("use"), hud.key("inv")] if hud.controls.pad else "   %s / Esc close" % hud.controls.name_of("inv")), B.position.x + 20, fy, "b4", 13, FAINT)
	if M.msg["t"] > 0:
		text(M.msg["s"], B.get_center().x, fy, "b6", 14, Color(XP, minf(1.0, M.msg["t"] * 2)), 1)
	elif not L.is_empty() and M.index(L) >= 0:
		var r: Dictionary = L[M.index(L)]
		var h: String = r["hint"] if r.get("hint") else ("{use} select" if r.get("pick") else "")
		text(keys(h), B.end.x - 20, fy, "b4", 13, DIM, 2)


func _party(M) -> void:
	var y := B.position.y + 66
	var x := B.position.x
	for id in w.party:
		var q: Dictionary = w.chars[id]
		var on: bool = id == M.who
		rect(x + 16, y, 176, 58, HI if on else Color(1, 1, 1, 0.03))
		if on:
			rect(x + 16, y, 3, 58, ACC)
		text(M.name_of(id).to_upper(), x + 28, y + 22, "o7", 17, FAINT if q["ko"] else TXT)
		text("Lv %d" % q["level"], x + 182, y + 22, "b6", 13, DIM, 2)
		if id == w.hero:
			text("▸ in control", x + 28, y + 38, "b4", 12, ACC)
		elif q["ko"]:
			text("down", x + 28, y + 38, "b4", 12, BAD)
		if q["pending"] > 0:
			text("%d level-up%s" % [q["pending"], "s" if q["pending"] > 1 else ""], x + 182, y + 38, "b4", 12, XP, 2)
		var f: float = M.hp_of(id) / w.combat.char_stat(id)["max_hp"]
		bar(x + 28, y + 46, 152, 5, f, HP if f > 0.35 else BAD)
		hits.append([Rect2(x + 16, y, 176, 58), {"who": id}])
		y += 64
	if w.party.size() > 1:
		text("%s: next member" % hud.key("switch"), x + 28, y + 14, "b4", 12, FAINT)


func _list(M, L: Array) -> void:
	var s: int = M.index(L)
	var vis := int(C.size.y / ROW)
	var top: int = scroll.get(M.tab, 0)
	top = clampi(mini(top, s) if s < top else maxi(top, s - vis + 1), 0, maxi(0, L.size() - vis))
	scroll[M.tab] = top
	var x := C.position.x
	for k in mini(vis, L.size() - top):
		var r: Dictionary = L[top + k]
		var y := C.position.y + k * ROW
		if r.has("header"):
			if r["label"]:
				head(keys(r["label"]), x, y + 20, LIST)
			continue
		var on: bool = top + k == s
		if on:
			rect(x, y + 2, LIST, ROW - 4, HI)
			rect(x, y + 2, 3, ROW - 4, ACC)
		text(keys(r["label"]), x + 12, y + 19, "b6" if on else "b4", 16, FAINT if r.get("dim") else TXT)
		var v = r.get("right")
		if v is Callable:
			v = v.call()
		if v:
			text(v, x + LIST - 8, y + 19, "b4", 13, TXT if r.get("bright") else DIM, 2)
		hits.append([Rect2(x, y, LIST, ROW), {"pick": top + k}])
	if top > 0:
		text("▲", x + LIST / 2, C.position.y - 2, "b4", 10, FAINT, 1)
	if top + vis < L.size():
		text("▼", x + LIST / 2, C.position.y + vis * ROW + 10, "b4", 10, FAINT, 1)
	var D := Rect2(x + LIST + 24, C.position.y, C.size.x - LIST - 24, C.size.y)
	rect(D.position.x - 8, D.position.y, D.size.x + 8, D.size.y, Color(0.118, 0.086, 0.149, 0.9))
	if s >= 0 and L[s].get("detail"):
		_detail(M, L[s]["detail"], Rect2(D.position.x + 8, D.position.y + 12, D.size.x - 16, D.size.y - 24))


func _detail(M, d: Dictionary, D: Rect2) -> void:
	var x := D.position.x
	var y := D.position.y
	var a := D.size.x
	match d["kind"]:
		"text":
			para(keys(d["text"]), x, y + 22, a, "b4", 15, FAINT)
		"goal":
			text("Now", x, y + 22, "o7", 20)
			para(keys(d["text"]), x, y + 50, a)
		"quest":
			var q: Dictionary = d["quest"]
			var z := y + 22
			for l in hud.fold(q["title"], "o7", 20, a):
				text(l, x, z, "o7", 20)
				z += 24
			text(("Main" if q["mandatory"] else "Side") + ("  ·  " + q["stage"] if q["stage"] else ""), x, z - 2, "b4", 13, DIM)
			z += 28
			if q["text"]:
				z = para(q["text"], x, z, a, "b4", 15, DIM) + 8
			for o in q["objectives"]:
				text("✓" if o["done"] else "•", x, z, "b6", 15, GOOD if o["done"] else ACC)
				z = para(o["title"] + (" (optional)" if o["optional"] else ""), x + 18, z, a - 18, "b4", 15, FAINT if o["done"] else TXT)
			for i in q["items"]:
				text("Carrying: " + w.nn(M._item(i).get("name"), i), x, z + 6, "b4", 13, XP)
				z += 20
		"talent":
			text(d["name"], x, y + 22, "o7", 20)
			para(d["text"], x, y + 50, a)
		"slot":
			text(d["slot"]["name"].to_upper(), x, y + 14, "o7", 13, ACC)
			if d["item"]:
				var it: Dictionary = M._item(d["item"])
				text(it["name"], x, y + 42, "o7", 20)
				var z := para(str(w.nn(it.get("description"), "")), x, y + 66, a, "b4", 15, DIM) + 10
				text("What it adds:", x, z + 8, "b4", 13, FAINT)
				_diff(x, z + 32, a, M.preview(d["slot"]["id"], null), w.combat.char_stat(M.who))
			else:
				para("%d item%s in pockets fit here." % [d["fits"], "s" if d["fits"] > 1 else ""] if d["fits"] else "Empty.", x, y + 44, a, "b4", 15, FAINT)
		"gear":
			var it: Dictionary = M._item(d["item"])
			text(it["name"], x, y + 22, "o7", 20)
			text(d["slot_name"] + ("  ·  on " + M.name_of(d["own"]) if d["own"] else ""), x, y + 44, "b4", 13, DIM)
			var z := para(str(w.nn(it.get("description"), "")), x, y + 70, a, "b4", 15, DIM) + 10
			if d["ok"] and d["own"] != M.who:
				text("If %s equips it:" % M.name_of(M.who), x, z + 8, "b4", 13, FAINT)
				_diff(x, z + 32, a, w.combat.char_stat(M.who), M.preview(d["slot"], d["item"]))
			elif not d["ok"]:
				text(M.name_of(M.who) + " can't use this.", x, z + 8, "b4i", 14, FAINT)
		"item":
			var i: Dictionary = d["item"]
			var it: Dictionary = M._item(i["id"])
			text(i["name"], x, y + 22, "o7", 20)
			text(d["group"], x, y + 44, "b4", 13, DIM)
			var z := para(str(i["desc"] if i.get("desc") else w.nn(it.get("description"), "")), x, y + 72, a) + 8
			if d["own"]:
				text("Equipped by %s." % M.name_of(d["own"]), x, z + 4, "b4", 14, ACC)
				z += 24
			if d["keep"]:
				text("Kept for now.", x, z + 4, "b4i", 14, FAINT)
				z += 24
			var f = w.c.kit_frame(it.get("icon"))
			if f:
				var room := D.end.y - z - 12
				var s: float = minf(minf(a * 0.8 / f["w"], room / f["h"]), 4)
				if s > 0.3:
					var tx = assets.texture(w.c.kit_image(f), true)
					var r: float = w.nn(f.get("res"), 1.0)
					if tx:
						draw_texture_rect_region(tx, Rect2(x + (a - f["w"] * s) / 2, z + 8 + (room - f["h"] * s) / 2, f["w"] * s, f["h"] * s), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r))
		"art":
			var q: Dictionary = w.c.data["ABILITIES"][d["art"]]
			text(q["name"], x, y + 22, "o7", 20)
			var bits := [("Form" if q.get("exclusive") else "Upgrade") if q["kind"] == "modifier" else M.KIND.get(q["kind"], q["kind"])]
			if q.get("tier") != null:
				bits.append("Tier " + w.num(q["tier"]))
			for t in w.c.data["ARTTREES"].values():
				if t["nodes"].has(q["id"]):
					bits.append(t["name"])
					break
			text("  ·  ".join(bits), x, y + 44, "b4", 13, DIM)
			var z := para(str(w.nn(q.get("description"), "")), x, y + 72, a) + 10
			var ln: String = M.cost_line(q)
			if ln:
				kv("Cost", ln, x, z, a)
				z += 24
			if q["kind"] == "modifier":
				kv("Changes", w.c.data["ABILITIES"][q["modifies"]]["name"], x, z, a)


func _diff(x: float, y: float, a: float, was: Dictionary, now: Dictionary) -> void:
	for q in [["Max HP", "max_hp", 0], ["Attack", "atk", 1], ["Armor", "armor", 1], ["Pierce", "pierce", -1], ["Dodge", "dodge", -1], ["Atk speed", "aspd", 2]]:
		var d: float = now[q[1]] - was[q[1]]
		var f := func(v): return pct(v) if q[2] < 0 else fixed(v, q[2])
		var same := absf(d) < 1e-6
		kv(q[0], f.call(now[q[1]]), x, y, a - 60, TXT if same else (GOOD if d > 0 else BAD))
		if not same:
			text(("▲ " if d > 0 else "▼ ") + f.call(absf(d)), x + a, y, "b4", 13, GOOD if d > 0 else BAD, 2)
		y += 22


func _character(M) -> void:
	var id: String = M.who
	var q: Dictionary = M.ch()
	var D: Dictionary = w.c.data["CHARS"][id]
	var st: Dictionary = w.combat.char_stat(id)
	var x := C.position.x
	var a := C.size.x
	var y := C.position.y + 30
	text(M.name_of(id).to_upper(), x, y, "o7", 32)
	text("Level %d" % q["level"], x + a, y, "o6", 18, DIM, 2)
	y += 30
	var X: Dictionary = w.c.data["RULES"]["progression"]["xp_curve"]
	var need: float = X["base"] + X["per_level"] * (q["level"] - 1)
	var full: bool = q["level"] >= w.c.data["CAMPAIGN"]["level_cap"]
	text("Experience: level cap" if full else "Experience  %d / %s" % [int(q["xp"]), w.num(need)], x, y, "b4", 14, DIM)
	bar(x, y + 8, a, 6, 1.0 if full else q["xp"] / need, XP)
	y += 42
	var hp: float = M.hp_of(id)
	kv("Health", "%d / %s" % [maxi(0, ceili(hp)), w.num(st["max_hp"])], x, y, a)
	bar(x, y + 10, a, 10, hp / st["max_hp"], HP if hp / st["max_hp"] > 0.35 else BAD)
	y += 44
	if w.combat.is_warlock(id):
		var mx: float = w.nn(D.get("max_sanity"), 100.0)
		var bd: bool = q["bd"] > 0
		if w.arts.is_open(id) or q["sanity"] < mx or bd:
			kv("Sanity", "%d / %s  ·  %s" % [roundi(q["sanity"]), w.num(mx), "Breakdown" if bd else str(w.arts.san_state(q["sanity"])["id"]).capitalize()], x, y, a, BAD if bd else TXT)
			bar(x, y + 10, a, 10, q["sanity"] / mx, BAD if bd else SAN)
			y += 44
	elif D.get("max_mana"):
		kv("Mana", "%d / %s" % [int(q["mana"]), w.num(D["max_mana"])], x, y, a)
		bar(x, y + 10, a, 10, q["mana"] / D["max_mana"], MANA)
		y += 44
	head("Status", x, y, a)
	y += 28
	var chips := ["In control" if id == w.hero else ("Down" if q["ko"] else "In party")]
	if q["bd"] > 0:
		chips.append("Breakdown")
	for k in q["toggles"]:
		chips.append(w.c.data["ABILITIES"][k]["name"])
	if w.in_combat and id == w.hero:
		chips.append("In combat")
	var cx := x
	for s in chips:
		var cw: float = hud.width(s, "b6", 13) + 18
		rect(cx, y - 15, cw, 22, Color(0.431, 0.314, 0.667, 0.6))
		text(s, cx + 9, y, "b6", 13)
		cx += cw + 6
	y += 34
	if q["pending"] > 0:
		para("%d level-up choice%s waiting. You will be asked to choose once things are calm." % [q["pending"], "s are" if q["pending"] > 1 else " is"], x, y, a, "b4", 15, XP)
		y += 44
	head("Marks", x, y, a)
	text(w.num(w.marks) + " marks", x, y + 26, "b6", 16, XP)


func _stats(M) -> void:
	var id: String = M.who
	var st: Dictionary = w.combat.char_stat(id)
	var raw: Dictionary = w.combat.attributes(id, {})
	var cw := (C.size.x - 32) / 2
	var x1 := C.position.x
	var x2 := x1 + cw + 32
	var y := C.position.y + 22
	head("Attributes", x1, y, cw)
	y += 30
	for q in ATTRS:
		var v: float = st[q[1]]
		var add: float = v - raw[q[1]]
		text(q[0].capitalize(), x1, y, "b6", 17)
		text(fixed(v), x1 + cw, y, "o7", 18, TXT, 2)
		if add > 0:
			text("+" + fixed(add), x1 + cw - 36, y, "b4", 13, GOOD, 2)
		text(q[2], x1, y + 17, "b4", 13, FAINT)
		y += 44
	text("+ from level-up choices and gear", x1, y, "b4", 12, FAINT)
	y = C.position.y + 22
	head("Combat", x2, y, cw)
	y += 30
	for q in [["Max HP", fixed(st["max_hp"])], ["Attack", fixed(st["atk"], 1)], ["Armor", "%s  (%s reduction)" % [fixed(st["armor"], 1), pct(st["armor"] / (st["armor"] + 100))]], ["Armor pierce", pct(st["pierce"])], ["Dodge", pct(st["dodge"])],
			["Attack speed", "×" + fixed(st["aspd"], 2)], ["Move speed", "×" + fixed(st["mspd"], 2)], ["Dash cooldown", fixed(st["dash_cd"], 2) + " s"], ["Dash invulnerable", fixed(st["dash_inv"], 2) + " s"]]:
		kv(q[0], q[1], x2, y, cw)
		y += 26
	var R: Dictionary = w.nn(w.arts.cls(id).get("resilience"), {})
	var k: String = str(w.c.data["CHARS"][id].get("class"))
	y += 8
	head("Resilience", x2, y, cw)
	y += 30
	if k == "warlock" and R.get("external_loss_k"):
		var e: float = st["res"] / (st["res"] + R["external_loss_k"])
		kv("Sanity loss resisted", pct(e), x2, y, cw)
		kv("Power cost reduced", pct(minf(R["self_cost_cap"], e * R["self_cost_factor"])), x2, y + 26, cw)
	elif k == "wizard" and R.get("mana_regen_base") != null:
		kv("Mana regen", fixed(R["mana_regen_base"] + st["res"] * R["mana_regen_per_res"], 1) + " / s", x2, y, cw)
	elif k == "chainer" and R.get("cdr_k"):
		kv("Cooldown reduction", pct(minf(R["cdr_cap"], st["res"] / (st["res"] + R["cdr_k"]))), x2, y, cw)
	else:
		text("Effect not decided yet.", x2, y, "b4i", 14, FAINT)
