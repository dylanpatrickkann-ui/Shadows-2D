extends SceneTree
## godot --headless --path engine/godot -s tests/replay.gd -- <repo root> <out.json> [level ...] [--content <content.json of a build>]
## --legacy-guardian projects the old solo encounter for the historical Act I export tape only.
## Replays the inputs recorded from the page (tools/godot/oracle.py traces) and compares the state after every step.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const TOL := 0.002        # logical px; the reference is written with 4 decimals


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	var k := a.find("--content")
	if not (c.load_bundle(a[k + 1]) if k >= 0 else c.load_bundle()):
		quit(2)
		return
	if k >= 0:
		a = a.slice(0, k)
	if a.has("--legacy-guardian"):
		a.erase("--legacy-guardian")
		legacy_guardian(c)
	var out := {}
	var files := Array(DirAccess.get_files_at(a[0] + "/tests/godot/golden")).filter(func(f): return f.ends_with(".trace.json.gz"))
	for f in files:
		var id: String = f.trim_suffix(".trace.json.gz")
		if a.size() > 2 and not a.slice(2).has(id):
			continue
		out[id] = replay(c, load_gz(a[0] + "/tests/godot/golden/" + f))
	var w := FileAccess.open(a[1], FileAccess.WRITE)
	w.store_string(JSON.stringify(out))
	w.close()
	quit()


## The archived page tape predates the Godot-only Guardian support. Replaying it with
## this narrow, in-memory projection still verifies the entire campaign route and its
## post-Guardian scenes. guardian_support.gd exercises the actual, unmodified export.
static func legacy_guardian(c) -> void:
	for r in c.data["levels"]["fangs_point"]["rooms"]:
		if r["id"] != "fp_checkpoint":
			continue
		for t in r["triggers"]:
			if t["id"] == "fp_guardian_fight":
				t["effects"] = t["effects"].filter(func(e): return e.get("cinematic") != "cine_fp_guardian_intro")
		for en in r["encounters"]:
			if en["id"] == "fp_guardian":
				en.erase("support")


static func load_gz(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_bytes(path).decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())


static func mix(o: Dictionary, v: Dictionary) -> void:
	for k in v:
		if v[k] is Dictionary and o.get(k) is Dictionary:
			mix(o[k], v[k])
		else:
			o[k] = v[k]


static func begin(c, T: Dictionary):
	for q in [["cines", "CINE"], ["costumes", "COSTUMES"]]:      # scenes a recording brings along
		mix(c.data[q[1]], T.get("arena", {}).get(q[0], {}))
	var w := World.new(c)
	w.hero = T["start"]["hero"]
	w.seeded = true
	w.combat.spares_on = false       # the page kills; Evan sparing people is Godot's own (tests/spares.gd)
	w.rng = float(T["seed"])
	w.start_level(T["level"])
	if T.has("arts"):
		_arts(w, T["arts"])
	if T.has("arena"):
		_fighter(w, T["arena"])
	if T.has("growth"):
		_growth(w, T["growth"])
	w.rng = float(T["seed"])
	return w


## oracle.py growth: experience, gear in the pockets, then keys through the choices and the menu
static func _growth(w, A: Dictionary) -> void:
	w.flags["awakening_evan"] = true
	_arts(w, A.merged({"slots": A["slots"]}, true))
	var L: Array = A["slots"].duplicate()
	L.resize(6)
	w.arts.ch()["loadout"] = L
	w.p.hp = 100.0
	for i in A["items"]:
		w.add_item(i, w.c.data["ITEMS"][i]["name"], "")
	w.combat.grant_xp(A["xp"])


static func _fighter(w, A: Dictionary) -> void:
	w.party = [A["hero"]]
	w.chars[A["hero"]] = w.combat.new_char(A["hero"])
	for a in A["slots"] + A["known"]:
		if a:
			w.arts.learn(w.hero, a, true)
	w.arts.ch()["loadout"] = A["slots"].duplicate()
	w.stat = w.combat.char_stat(w.hero)


## the fighter of oracle.py arts: every named Art known, tough enemies
static func _arts(w, A: Dictionary) -> void:
	w.party = [A["hero"]]
	w.chars[A["hero"]] = w.combat.new_char(A["hero"])
	for a in A["slots"] + A["known"]:
		w.arts.learn(w.hero, a, true)
	w.arts.ch()["loadout"] = A["slots"].duplicate()
	w.stat = w.combat.char_stat(w.hero)
	w._enter(A["room"])
	var s: Dictionary = w.room.spawns.values()[0]
	w.p.x = s["x"]
	w.p.z = s["z"]
	w.p.y = 0.0
	w.p.hp = 1e6
	w.dis = {"board": true}
	w.dlg = []
	w.run = null
	w.cinema.queued = null
	if A.get("enc"):
		w.combat.start_encounter(A["enc"], null)
	for e in w.room.enemies:
		e.hp = 3000.0
		e.max_hp = 3000.0
	w.snap_cam()


## everything a recording does before step i: the next arena segment, its effects, the keys
static func feed(w, T: Dictionary, tape: Dictionary, i: int) -> void:
	if T.has("arena"):
		var gi: int = tape.get("gi", -1)
		if gi + 1 < T["starts"].size() and int(T["starts"][gi + 1]) == i:
			gi += 1
			tape["gi"] = gi
			tape["g"] = T["arena"]["segments"][gi]
			for k in w.keys.keys():
				if w.keys[k]:
					w.press(k, false)
			segment(w, T["arena"], tape["g"])
			if gi == 0:
				w.rng = float(T["seed"])
	var keys: Array = T["keys"]
	var ki: int = tape.get("ki", 0)
	while ki < keys.size() and int(keys[ki][0]) == i:
		if keys[ki][1] == "continue_card":
			w.continue_card()
		else:
			w.press(keys[ki][1], keys[ki][2] == 1.0)
		ki += 1
	tape["ki"] = ki
	if T.has("arena"):
		for o in tape["g"].get("ops", []):
			if int(o[0]) == i - int(T["starts"][tape["gi"]]):
				w.run_effects(o[1])


## oracle.py arenas: the next encounter, set up exactly as the recorder does
static func segment(w, A: Dictionary, g: Dictionary) -> void:
	w.enc = null
	w.run = null
	w.cinema.queued = null
	w.cinema.cine = null
	w.pc_fade = null
	w._enter(g["room"])
	w.dlg = []
	w.run = null
	w.cinema.queued = null
	w.events.waiting = []
	if not g.get("keep"):
		w.room.triggers = []
		w.room.exits = []
	w.room.enemies = [] as Array[E.Enemy]
	w.ailments.reset()
	w.combat_t = 0.0
	w.hitstop = 0.0
	var s: Dictionary = {"x": w.jx(g["at"][0]), "z": w.jz(g["at"][1])} if g.get("at") else w.room.spawns.values()[0]
	var p = w.p
	p.x = s["x"]
	p.z = s["z"]
	p.y = 0.0
	p.vx = 0.0
	p.vz = 0.0
	p.vy = 0.0
	p.on = true
	p.atk = null
	p.dash = null
	p.cast = null
	p.inv = 0.0
	p.hurt_t = 0.0
	p.hp = g["hp"] if g.get("hp") else w.stat["max_hp"]
	p.spawn = {"x": s["x"], "z": s["z"], "y": 0.0}
	if g.get("face"):
		p.face = int(g["face"])
	var ch: Dictionary = w.arts.ch()
	ch.merge({"cds": {}, "toggles": {}, "bd": 0.0, "bdLock": 0.0, "sanity": 100.0 if w.combat.is_warlock(w.hero) else 0.0, "mana": w.nn(w.c.data["CHARS"][w.hero].get("max_mana"), 0.0)}, true)
	w.dis = {"board": true}
	if g.get("spawns"):
		w.room.encounters = w.room.encounters.filter(func(e): return e["id"] != "zz")
		var d := {"id": "zz", "ambient": RB.yes(g.get("ambient")), "waves": [{"spawns": g["spawns"]}]}
		if g.get("resolution"):
			d["resolution"] = g["resolution"]
		w.room.encounters.append({"d": d, "id": "zz", "active": false})
	for en in w.room.encounters:
		en["active"] = false
	var id = "zz" if g.get("spawns") else g.get("enc")
	if id:
		w.combat.start_encounter(id, null)
	if g.get("foe_hp"):
		for e in w.room.enemies:
			if not e.dead:
				e.hp = g["foe_hp"]
				e.max_hp = g["foe_hp"]
	w.snap_cam()


static func _r3(v: float) -> float:
	return RB.jsround(v * 1000) / 1000


## what the room, its watchers, the followers and the routes are doing (world() in oracle.py)
static func world_state(w) -> Array:
	var Z = w.terrain
	var C = w.company
	var R = C.routes
	return [Z.fields.map(func(f):
			var q: Array = Z.at(f)
			return [f["kind"], q[0], q[1], f["w"] if f["kind"] == "mist" else f["r"], -1.0 if f["t"] == INF else f["t"], int(Z.on(f))]),
		Z.hazards.map(func(h): return [h["src"]["id"], int(h["live"] > 0), h["clock"], -1.0 if h["armed"] == null else h["armed"], maxf(0.0, h["hit_t"])]),
		w.watchers.watch.keys().map(func(k): return [k, w.watchers.watch[k]["v"], w.watchers.watch[k]["t"]]), Z.plates.keys().map(func(k): return [k, int(Z.plates[k])]), int(Z.in_ward), int(Z.in_mist), int(Z.suppressed()),
		w.room.props.filter(func(P): return P.hid).map(func(P): return P.id if P.id else ""), C.list.map(func(f): return [f["id"], f["state"], f["room"], f["x"], f["z"], f["face"]]),
		w.watchers.hold["t"] if w.watchers.hold != null else -1, w.npcs_here().filter(func(n): return n.restrained).map(func(n): return n.id), C.cooldown.keys().map(func(k): return [k, maxf(0.0, C.cooldown[k])]),
		[R["active"]] + R["leads"].keys().map(func(l): return [l, R["leads"][l]["hub"], int(R["leads"][l]["done"]), int(R["leads"][l]["snap"] != null)]) if R != null else [], w.hero, w.key_text(w.goal) if w.goal else "",
		w.chars[w.hero]["level"], w.chars[w.hero]["pending"], w.inv.map(func(i): return i["id"]), popup_state(w.popups.open),
		[] if w.foresight.drill == null else [w.foresight.drill["d"]["id"], w.foresight.drill["i"], w.foresight.drill["n"], w.foresight.drill["t"]], int(w.foresight.blind),
		[] if w.senses.sweep == null else [w.senses.sweep["t"], w.senses.sweep["r"]], w.popups.waiting, w.utilities.mash.values(),
		w.room.props.filter(func(P): return P.data.get("strength") or P.data.get("telekinesis")).map(func(P): return [P.id, P.cx, P.zf]), track_state(w.senses.track())]


static func track_state(T) -> Array:
	return [T["dir"], int(T["near"]), T["kind"] if T["kind"] else ""] if T != null else []


static func popup_state(m) -> Array:
	if m == null:
		return []
	match m["kind"]:
		"telepathy": return [m["kind"], m["pos"], m["start"], m["width"]]
		"charm_result": return [m["kind"], m["roll"], int(m["success"])]
		"repair": return [m["kind"], m["sel"], m["cells"].map(func(q): return q["rotation"]), m["message"]]
		"arcane": return [m["kind"], m["stage"], m["sel"], m["slots"].map(func(q): return q if q else ""), m["message"]]
		"scry": return [m["kind"], m["t"], m["dir"], m["conf"]]
	return [m["kind"], m["id"], m["i"], m["t"], m["miss"]]


static func same(a, b) -> bool:
	if a is Array:
		return b is Array and a.size() == b.size() and range(a.size()).all(func(i): return same(a[i], b[i]))
	if a is String or b is String:
		return a is String and b is String and a == b
	return absf(a - b) <= TOL


## what people look like (look() in oracle.py)
static func look_state(w) -> Array:
	var W = w.wardrobe
	var af := func(o) -> String:
		var f = W.frame(o) if o.act != null else null
		return "%s:%s" % [f["costume"], f["frame"]] if f else ""
	var L: Dictionary = w.perception.light
	var keys: Array = L.keys().filter(func(k): return L[k]["v"] != null and not L[k]["v"] is Array)
	keys.sort()
	return [w.alex.frame if w.alex.frame != null else "", w.alex.ko["t"] if w.alex.ko != null else -1.0,
		w.effects.live.map(func(e): return ["tendril" if e["shape"] else e["frames"][e["i"]], e["x"], e["z"], e["y"], e["scale"], e["rot"], e["face"], e["layer"], e["t"], e["life"]]), af.call(w.p),
		w.npcs_here().map(func(n): return af.call(n) + ("hidden" if n.pair_hidden else "")), [W.pair["id"], W.pair["t"]] if W.pair != null else [], W.attach.keys().filter(func(k): return not W.attach[k].is_empty()).map(func(k): return [k] + W.attach[k]),
		W.appearance.keys().map(func(k): return [k, W.appearance[k]]), W.expr.keys().map(func(k): return [k, W.expr[k]]), w.fog, nn(W.hero_costume(), ""), int(W.locked()), keys.map(func(k): return [k, float(L[k]["v"])])]


static func arena_state(w) -> Array:
	var st := func(m): return m.keys().map(func(i): return [i, m[i]["t"]])
	var en = w.enc
	var q: Dictionary = w.arts.ch()
	return [[en["id"], en["rt"], en["threat"]] if en != null else null, st.call(w.ailments.by_hero.get(w.hero, {})), w.shots.size(), w.zones.size(), q["sanity"], q["mana"], q["xp"], w.key_text(w.toast["s"]) if w.toast["t"] > 0 else "", w.marks,
		w.room.enemies.map(func(e): return [e.disp if e.disp else "", st.call(e.status), int(e.hidden), int(e.emerge != null), e.absorb["hp"] if e.absorb != null else 0.0, e.guard_hits, int(e.rally != null), int(e.fly),
			"" if e.tgt == null else "%s:%s" % [e.tgt["type"], e.tgt["o"].id if e.tgt["type"] == "npc" else w.room.enemies.find(e.tgt["o"])]])]


## the recorder writes numbers inside text, rounded to 3 decimals: compare them as numbers
static func _same_statuses(L: Array, want: String) -> bool:
	var W := want.split(",", false)
	if W.size() != L.size():
		return false
	for i in L.size():
		if W[i].get_slice(":", 0) != L[i][0] or absf(W[i].get_slice(":", 1).to_float() - L[i][1]) > 0.0015:
			return false
	return true


static func diff_arena(w, s: Array):
	var g := arena_state(w)
	var en: PackedStringArray = s[0].split(":") if s[0] else PackedStringArray()
	if (g[0] == null) != en.is_empty() or (g[0] != null and (en[0] != g[0][0] or absf(en[1].to_float() - g[0][1]) > 0.0015 or absf(en[2].to_float() - g[0][2]) > 0.0015)):
		return "encounter %s, expected %s" % [g[0], s[0]]
	if not _same_statuses(g[1], s[1]):
		return "hero statuses %s, expected %s" % [g[1], s[1]]
	for i in [2, 3, 4, 5, 6, 8]:
		if absf(g[i] - s[i]) > 0.0015:
			return "%s = %s, expected %s" % [["", "", "shots", "zones", "sanity", "mana", "xp", "", "marks"][i], g[i], s[i]]
	if g[7] != s[7] and not g[7].begins_with("Got: "):
		return "message '%s', expected '%s'" % [g[7], s[7]]
	for j in g[9].size():
		var a: Array = g[9][j]
		var b: PackedStringArray = s[9][j].split("|")
		if a[0] != b[0] or not _same_statuses(a[1], b[1]) or absf(a[4] - b[4].to_float()) > 0.0015 or a[8] != b[8] or [2, 3, 5, 6, 7].any(func(i): return a[i] != b[i].to_int()):
			return "enemy %d %s %s, expected %s" % [j, w.room.enemies[j].k, a, s[9][j]]
	if s.size() > 10:
		var W := world_state(w)
		for i in mini(W.size(), s[10].size()):
			if not same(W[i], s[10][i]):
				return "%s = %s, expected %s" % [["fields", "traps", "watchers", "plates", "in ward", "in mist", "suppressed", "gone props", "followers", "restraint", "restrained", "ally cooldowns", "routes", "hero", "goal", "level", "choices", "pockets", "popup", "drill", "blindfold", "sweep", "memories", "strength", "objects", "pull"][i], W[i], s[10][i]]
	if s.size() > 11:
		var W := look_state(w)
		for i in W.size():
			if not same(W[i], s[11][i]):
				return "%s = %s, expected %s" % [["combat frame", "fall", "effects", "action", "actions", "pair", "held", "costumes", "faces", "fog", "costume", "controls", "lights"][i], W[i], s[11][i]]
	return null


func replay(c, T: Dictionary) -> Dictionary:
	var w = begin(c, T)
	var tape := {}
	var n: int = T["states"].size()
	var first = null
	var rng_first = null
	var us := 0
	var worst := 0
	var i := 0
	var g := {}
	var gi := -1
	while i < n:
		feed(w, T, tape, i)
		g = tape.get("g", {})
		gi = tape.get("gi", -1)
		var t0 := Time.get_ticks_usec()
		w.step(T["dt"])
		if not T["whole"] and (w.level != T["level"] or not w.running):
			i += 1
			break
		if not w.running:          # a completion card: the next input continues
			i += 1
			continue
		w.after_step()
		var d := Time.get_ticks_usec() - t0
		us += d
		worst = maxi(worst, d)
		var why = diff(w, T, T["states"][i])
		if rng_first == null and w.rng != T["states"][i][22]:
			rng_first = i
		if T.has("arts") and i % 600 == 599:
			for e in w.room.enemies:
				if not e.dead:
					e.hp = 3000.0
		if why != null:
			first = {"step": i, "why": why, "room": w.rk, "cine": w.cinema.cine["id"] if w.cinema.cine else null, "run": str(w.run["cur"]).left(200) if w.run else null, "rng_since": rng_first}
			if not g.is_empty():
				first["segment"] = "%d: %s %s, step %d" % [gi, g["room"], g["enc"] if g.get("enc") else ("" if not g.get("spawns") else g["spawns"][0]["enemy_type"]), i - int(T["starts"][gi])]
			break
		i += 1
	var r := {"steps": n, "matched": i, "first": first, "gaps": w.gaps, "us_per_step": us / maxi(1, i), "us_worst": worst, "rng_since": rng_first, "ended": w.level if w.level != T["level"] else null, "rooms": T["rooms"].size(), "cines": T["cines"].size(), "lines": T["lines"].size()}
	if first == null and not T["whole"] and w.level != nn(T["ended"], T["level"]):
		r["first"] = {"step": i, "why": "ends in %s, expected %s" % [w.level, T["ended"]]}
	w.dispose()
	return r


static func nn(v, d):
	return d if v == null else v


static func diff(w, T: Dictionary, s: Array):
	var p = w.p
	var near := func(a, b): return b == null or absf(a - b) <= TOL
	var rk: String = w.level + "/" + w.rk if T["whole"] else w.rk
	if T["rooms"][int(s[0])] != rk:
		return "room %s, expected %s" % [rk, T["rooms"][int(s[0])]]
	var vals := {"x": p.x, "z": p.z, "y": p.y, "vx": p.vx, "vz": p.vz, "vy": p.vy, "face": p.face, "hp": p.hp, "camx": w.cam_x, "camy": w.cam_y, "zoom": w.V["zoom"], "t": w.t}
	var i := 1
	for k in vals:
		if not near.call(float(vals[k]), s[i]):
			return "%s = %.4f, expected %.4f" % [k, vals[k], s[i]]
		i += 1
	var d = w.dlg[0] if not w.dlg.is_empty() else null
	var line: String = "%s|%s|%s" % [d["who"], w.key_text(d["s"]), d.get("sel", "")] if d != null else ""
	var want: String = T["lines"][int(s[13])] if s[13] >= 0 else ""
	if line != want:
		return "line '%s', expected '%s'" % [line, want]
	var cine: String = w.cinema.cine["id"] if w.cinema.cine != null else ""
	if cine != (T["cines"][int(s[14])] if s[14] >= 0 else ""):
		return "cinematic '%s', expected '%s'" % [cine, T["cines"][int(s[14])] if s[14] >= 0 else ""]
	var fl: Array = w.flags.keys()
	fl.sort()
	if ",".join(fl) != T["flagsets"][int(s[15])]:
		return "flags %s, expected %s" % [",".join(fl), T["flagsets"][int(s[15])]]
	var atk: String = "%d:%s" % [p.atk["n"], p.atk["ph"]] if p.atk != null else ""
	if atk != s[16] and not s[16].ends_with("undefined"):
		return "attack '%s', expected '%s'" % [atk, s[16]]
	if (p.dash != null) != (s[17] == 1.0):
		return "dash"
	if (w.key_text(w.bcur["s"]) if w.bcur != null else "") != (T["barks"][int(s[18])] if s[18] >= 0 else ""):
		return "bark '%s', expected '%s'" % [w.bcur["s"] if w.bcur else "", T["barks"][int(s[18])] if s[18] >= 0 else ""]
	if not near.call(w.pc_fade["v"] if w.pc_fade != null else 0.0, s[19]):
		return "fade"
	if w.room.enemies.size() != s[20].size():
		return "%d enemies, expected %d" % [w.room.enemies.size(), s[20].size()]
	for j in s[20].size():
		var e = w.room.enemies[j]
		var q: Array = s[20][j]
		var st: String = "%s:%s" % [e.atk_id, e.ph] if e.ph != null else str(e.st if e.ai != null else e.state)
		if not (near.call(e.x, q[0]) and near.call(e.z, q[1]) and near.call(e.y, q[2]) and absf(e.hp - q[3]) < 0.02 and st == q[5]):
			return "enemy %d %s (%.3f %.3f %.3f) hp %.2f, expected %s" % [j, st, e.x, e.z, e.y, e.hp, str(q)]
	var here: Array = w.npcs_here()
	if here.size() != s[21].size():
		return "npcs %s, expected %s" % [here.map(func(n): return n.id), s[21].map(func(q): return q[0])]
	for j in here.size():
		var n = here[j]
		if not (n.id == s[21][j][0] and near.call(n.x, s[21][j][1]) and near.call(n.z, s[21][j][2]) and n.face == int(s[21][j][3])):
			return "npc %s (%.3f %.3f) face %d, expected %s" % [n.id, n.x, n.z, n.face, str(s[21][j])]
	if T.has("arena"):
		return diff_arena(w, s[23])
	if s.size() > 23:
		var A = w.arts
		var q: Dictionary = A.ch()
		var got := [q["sanity"], q["mana"], "%s:%s" % [p.cast["aid"], p.cast["ph"]] if p.cast != null else "", A.shots.size(), A.fields.size(), A.zones.size(), A.barriers.size(), A.decoys.size(), A.prisms.size(),
			",".join(p.buffs.keys()), 0 if A.freeze == null else 1, q["toggles"].size()]
		if T.has("growth"):
			var j_ := func(a): return ",".join(a.map(func(x): return x if x else "-"))
			got = [q["level"], q["pending"], q["xp"], w.stat["max_hp"], w.stat["atk"], ",".join(q["learned"]), j_.call(q["loadout"]), "%s:%d" % [w.menu.tab, w.menu.sel.get(w.menu.tab, 0)] if w.menu.is_open else "", j_.call(q["equip"].values()),
				",".join(w.inv.map(func(i): return "%s%d" % [i["id"], w.nn(i.get("qty"), 1)])), w.marks]
		for j in got.size():
			if (absf(got[j] - s[23][j]) > 1e-6) if not got[j] is String else got[j] != s[23][j]:
				return "state %s, expected %s" % [str(got), str(s[23])]
	return null
