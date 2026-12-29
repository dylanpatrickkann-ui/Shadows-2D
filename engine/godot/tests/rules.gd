extends SceneTree
## godot --headless --path engine/godot -s tests/rules.gd -- <repo root> <out.json> [quest walks of tests/godot/quest_walk.cjs]
## The rule modules alone, without a game: quests against the page's own vectors (tests/questfx/vectors.json), then statuses, factions
## and encounter persistence with the checks of tests/act2/act2_modules_node.cjs and the real rule files.

const RB := preload("res://runtime/room_builder.gd")
const Quests := preload("res://runtime/quests.gd")
const Statuses := preload("res://runtime/statuses.gd")
const Factions := preload("res://runtime/factions.gd")
const Encounters := preload("res://runtime/encounters.gd")
const Followers := preload("res://runtime/followers.gd")
const CharFX := preload("res://runtime/charfx.gd")
const Routes := preload("res://runtime/routes.gd")

var checks := 0
var bad := []


class Stand:          ## a story without a game
	var quests := {}
	var flags := {}
	var party = []
	var level := "test"
	var inv := []
	var marks := 0.0
	var ran := []
	var running := ""
	var follower := {"id": "rose", "state": "follow"}
	var q

	func cond(o) -> bool:
		if not o:
			return true
		var k: String = o.keys()[0]
		var v = o[k]
		match k:
			"flag": return RB.yes(flags.get(v))
			"not_flag": return not RB.yes(flags.get(v))
			"has_item": return inv.has(v)
			"not_item": return not inv.has(v)
			"in_party": return party.has(v)
			"marks_gte": return marks >= v
			"all": return v.all(cond)
			"any": return v.any(cond)
			"not": return not cond(v)
			"quest", "objective": return q.cond(k, v)
			"follower": return follower["id"] == v["id"] and follower["state"] == "follow"
		return true

	func run_effects(list) -> void:
		for e in list:
			ran.append(e)
			var k: String = e.keys()[0]
			match k:
				"set_flag":
					flags[e[k]] = 1
					q.hook("flag", {"flag": e[k]})
				"clear_flag": flags.erase(e[k])
				"add_marks": marks += e[k]
				"give_item": inv.append(e[k])
				"take_item": inv.erase(e[k])
				"quest": q.effect(e[k])

	func has_item(i) -> bool:
		return inv.has(i)

	func take_item(i) -> void:
		inv = inv.filter(func(x): return x != i)

	func put(f) -> void:
		flags[f] = 1

	func drop(f) -> void:
		flags.erase(f)

	func notify(_k, _d) -> void:
		pass

	func fighting(_r, id) -> bool:
		return id == running


func ok(name: String, good: bool, got = null) -> void:
	checks += 1
	if not good:
		bad.append(name if got == null else "%s: %s" % [name, str(got)])


func near(a, b) -> bool:
	return absf(a - b) < 1e-9


static func load_json(path: String):
	return JSON.parse_string(FileAccess.get_file_as_string(path))


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	quests(load_json(a[0] + "/tests/questfx/vectors.json"))
	quest_additions()
	statuses(load_json(a[0] + "/content/rules/status_effects.statuses.json"))
	factions(load_json(a[0] + "/content/rules/factions.factions.json"))
	encounters()
	followers()
	routes()
	looks(load_json(a[0] + "/tests/charfx/fixture.json"), load_json(a[0] + "/tests/charfx/vectors.json")["vectors"])
	if a.size() > 2:
		walk(load_json(a[2]))
	if a.size() > 3:
		wardrobes(load_json("res://data/content.json"), load_json(a[3]))
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "failed": bad.size(), "first": bad.slice(0, 5)}))
	f.close()
	quit()


static func same(a, b) -> bool:
	return JSON.stringify(a) == JSON.stringify(b) if not (a is float or a is int) else absf(a - b) < 1e-6


## costumes, actions, portraits and pairs: the page's vectors, then the checks of tests/charfx/charfx_node.cjs
func looks(fix: Dictionary, V: Array) -> void:
	for v in V:
		var L := CharFX.new(fix.duplicate(true))
		var a: Array = v["args"]
		var want = v["expect"]
		var got = null
		match v["fn"]:
			"animation":
				var r := L.animation(a[0], a[1], a.size() > 2 and a[2])
				var q = r["anim"]
				got = r.merged({"frames": q["frames"].map(func(f): return f["f"]), "ms": q["frames"].map(func(f): return roundf(f["ms"])), "markers": q["markers"], "priority": q["priority"], "loop": q["loop"], "hold_last": q["hold_last"]} if q else {}, true)
			"action": got = L.action(a[0], a[1], a[2])
			"portrait":
				got = L.portrait(a[0], a[1], a[2])
				got = got[0] if got else null
			"costume": got = L.costume(a[0], a[1])
			"identity": got = L.identity(a[0])
			"paired":
				var r := L.plan(a[0], a[1], a[2] if a.size() > 2 else null)
				got = {"ok": r["ok"], "combined": r["combined"]["animId"] if r["combined"] else null, "hidden": {}, "frames": {}}
				for q in r["participants"]:
					got["hidden"][q["role"]] = q["hidden"]
					if q["anim"]:
						got["frames"][q["role"]] = q["anim"]["frames"].map(func(f): return f["f"])
		ok("look: " + v["name"], want.keys().all(func(k): return same(want[k], got.get(k))) if want is Dictionary else same(got, want), got)
	var L := CharFX.new(fix)
	var cast: Dictionary = L.animation("tchar_default", "cast")["anim"]
	var walk_: Dictionary = L.animation("tchar_default", "walk")["anim"]
	var C := CharFX.Controller.new()
	var ev := []
	C.on = func(t, e): ev.append("%s:%s" % [t, e.get("name", e.get("state", ""))])
	ok("controller: an idle one accepts", C.request({"state": "cast", "anim": cast, "priority": 20, "once": true}))
	ok("controller: a lesser state cannot interrupt", not C.request({"state": "walk", "anim": walk_, "priority": 0}))
	ok("controller: a greater one does", C.request({"state": "hit", "anim": walk_, "priority": 30, "once": true}) and C.cur["state"] == "hit")
	C.reset()
	C.request({"state": "cast", "anim": cast, "priority": 20, "once": true})
	var seen := []
	for dt in [0.05, 0.1, 0.2]:
		C.update(dt)
		seen.append(CharFX.frame_at(C.cur["anim"], C.cur["t"] * 1000, true)[0])
	ok("controller: frames keep their own times", seen == [0, 1, 2] and ev.has("marker:release"), seen)
	C.update(0.3)
	ok("controller: a one-shot ends", C.cur == null and ev.has("complete:cast"))
	C.request({"state": "sit", "anim": walk_, "priority": 10, "once": true, "hold": true, "owner": "a"})
	C.update(1)
	C.release("b")
	ok("controller: held until its owner lets go", C.cur != null and C.cur["holding"])
	C.release("a")
	C.request({"state": "stuck", "anim": walk_, "priority": 40, "once": false, "duration": 1, "interruptible": false})
	ok("controller: a stubborn state refuses", C.cur != null and not C.request({"state": "x", "anim": walk_, "priority": 50}))
	for i in 80:
		C.update(0.1)
	ok("controller: the watchdog frees it", C.cur == null and ev.has("watchdog:stuck"))
	C.request({"state": "death", "anim": walk_, "priority": 60, "once": true, "hold": true})
	ok("controller: death is final until a reset", not C.request({"state": "idle", "anim": walk_, "priority": 99}))
	C.on = Callable()
	var at := func(cid, an, i, face): return L.attachment({"attachment": "tprop", "costume": cid, "anim": an, "frame": i, "face": face})
	var q: Array = [at.call("tchar_default", cast, 0, 1), at.call("tchar_default", cast, 1, 1), at.call("tchar_default", cast, 1, -1)]
	ok("held: the frame's anchor, else the costume's, mirrored", [q[0]["x"], q[0]["y"], q[1]["x"], q[1]["y"], q[2]["x"]] == [13.0, -40.0, 11.0, -38.0, -11.0] and q[2]["flip"], q)
	ok("held: hidden, refused, no anchor", at.call("tchar_default", walk_, 0, 1)["hidden"] and at.call("tchar_captive", walk_, 0, 1)["code"] == "incompatible_attachment" and at.call("tchar_formal", null, 0, 1)["code"] == "missing_anchor")


## the real costumes, against what the page's module makes of them (tests/godot/looks.cjs)
func wardrobes(D: Dictionary, J: Dictionary) -> void:
	var L := CharFX.new({"META": D["SHEETS"], "COSTUMES": D["COSTUMES"], "ACTIONS": D["SACTIONS"], "PAIRED": D["PAIRED"], "ATTACH": D["ATTACH"], "PORT": D["PORT"], "CHARS": D["CHARS"]})
	var n := func(o): return JSON.parse_string(JSON.stringify(o))
	for q in J["animations"]:
		var r := L.animation(q[0], q[1])
		var a = r["anim"]
		var got = [a["frames"].map(func(f): return f["f"]), a["frames"].map(func(f): return snappedf(f["ms"], 0.001)), a["loop"], a["hold_last"], a["mirror"], a["shadow"], a["priority"]] if a else null
		ok("costume %s plays %s" % [q[0], q[1]], n.call([r["ok"], r["via"], r["costume"], got]) == q.slice(2), got)
	for q in J["actions"]:
		var r := L.action(q[0], q[1], q[2])
		var got = ["animId", "sourceCostume", "once", "hold", "priority", "interruptible", "lock", "prop", "fx", "expression"].map(func(k): return r[k]) if r["ok"] else null
		ok("costume %s does %s" % [q[1], q[2]], n.call([r["ok"], got]) == q.slice(3), got)
	for q in J["portraits"]:
		var r = L.portrait(q[0], q[1], q[2])
		ok("portrait %s %s" % [q[1], q[2]], (r[0] if r else null) == q[3], r)
	for q in J["pairs"]:
		var bind := {}
		for role in D["PAIRED"][q[0]]["participants"]:
			bind[role] = role
		var r := L.plan(q[0], bind, q[1])
		var where = CharFX.positions(r, 100, 20, -1, true) if r["ok"] else {}
		ok("pair %s %s" % [q[0], q[1]], r["ok"] == q[2] and (r["combined"]["animId"] if r["combined"] else null) == q[3] and where.keys().all(func(k): return n.call(where[k]) == [q[4][k]["x"], q[4][k]["z"], q[4][k]["face"]]), where)


func quests(V: Dictionary) -> void:
	for sc in V["scenarios"]:
		var H := Stand.new()
		for id in sc["quests"]:
			H.quests[id] = V["quests"][id]
		H.party = sc["state"].get("party", []).duplicate()
		H.inv = sc["state"].get("inv", []).map(func(i): return i["id"] if i is Dictionary else i)
		H.marks = sc["state"].get("marks", 0.0)
		H.q = Quests.new(H)
		var snap := {}
		for n in sc["ops"].size():
			var op: Array = sc["ops"][n]
			match op[0]:
				"tick": H.q.tick()
				"effect": H.q.effect(op[1])
				"hook": H.q.hook(op[1], op[2])
				"set":
					H.put(op[1])
					H.q.hook("flag", {"flag": op[1]})
				"clear": H.drop(op[1])
				"give": H.inv.append(op[1])
				"take": H.take_item(op[1])
				"party": H.party = op[1]
				"force": H.q.force_state(op[1], op[2])
				"snapshot": snap = {"f": H.flags.duplicate(), "i": H.inv.duplicate(), "m": H.marks}
				"restore":
					H.flags = snap["f"].duplicate()
					H.inv = snap["i"].duplicate()
					H.marks = snap["m"]
				"check": _check(sc, n, H, op[1])
				_: ok("known op", false, op[0])


func _check(sc: Dictionary, n: int, H: Stand, want: Dictionary) -> void:
	var at := "%s #%d " % [str(sc.get("name", sc.get("id"))), n]
	for id in want.get("state", {}):
		ok(at + id, H.q.state(id) == want["state"][id], H.q.state(id))
	for id in want.get("objectives", {}):
		var L: Array = H.q.objectives_of(H.quests[id]).map(func(e): return e[2]["id"]).filter(func(o): return H.q._done(H.quests[id], o))
		ok(at + "objectives " + id, L == want["objectives"][id], L)
	if want.has("marks"):
		ok(at + "marks", H.marks == want["marks"], H.marks)
	if want.has("inv"):
		var A: Array = H.inv.duplicate()
		var B: Array = want["inv"].duplicate()
		A.sort()
		B.sort()
		ok(at + "items", A == B, A)
	for f in want.get("flags_has", []):
		ok(at + "flag " + f, RB.yes(H.flags.get(f)))
	if want.has("journal"):       # every quest that is not a hidden one still to be found
		var L: Array = H.quests.keys().filter(func(id): return H.quests[id].get("category") != "hidden" or not H.q.state(id) in ["available", "unavailable"])
		L.sort()
		ok(at + "journal", L == want["journal"], L)
	for c in want.get("cond", []):
		ok(at + "condition %s" % str(c[0]), H.cond(c[0]) == c[1])


func quest_additions() -> void:        ## escort, protect, retry, failure
	var H := Stand.new()
	H.party = ["alex"]
	H.level = "l"
	H.quests = {"esc": {"id": "esc", "stages": [{"id": "s", "objectives": [{"id": "door", "type": "escort", "target": {"npc": "rose", "room": "r", "marker": "door"}}]},
			{"id": "t", "objectives": [{"id": "guard", "type": "protect", "target": {"npc": "rose", "room": "r"}, "fail_if": {"flag": "lost"}, "retry": true, "on_fail": [{"set_flag": "retried"}]}]}]},
		"hard": {"id": "hard", "can_fail": true, "objectives": [{"id": "a", "type": "condition", "complete_if": {"flag": "never"}, "fail_if": {"flag": "boom"}}]}}
	H.q = Quests.new(H)
	var Q = H.q
	Q.start("esc")
	Q.start("hard")
	Q.hook("follower_arrive", {"npc": "rose", "room": "r"})
	ok("escort with a marker ignores an arrival without it", not H.flags.has("quest:esc:obj:door"))
	Q.hook("follower_arrive", {"npc": "rose", "room": "r", "marker": "door"})
	ok("escort completes at the marker", H.flags.has("quest:esc:obj:door"))
	H.follower["state"] = "dismissed"
	Q.hook("encounter_clear", {"room": "r"})
	ok("protect needs the follower", not H.flags.has("quest:esc:obj:guard"))
	H.flags["lost"] = 1
	Q.tick()
	Q.tick()
	ok("retry runs on_fail once", H.ran.filter(func(e): return e.get("set_flag") == "retried").size() == 1 and Q.state("esc") == "active")
	H.flags.erase("lost")
	Q.tick()
	ok("the retry latch clears", not H.flags.has("quest:esc:retry:guard"))
	H.follower["state"] = "follow"
	Q.hook("encounter_clear", {"room": "r"})
	ok("protect completes", Q.state("esc") == "completed", Q.state("esc"))
	H.flags["boom"] = 1
	Q.tick()
	ok("a quest that can fail fails", Q.state("hard") == "failed")
	ok("journal sections", Q.journal().map(func(j): return j["id"] + ":" + j["section"]) == ["esc:completed", "hard:failed"], Q.journal().map(func(j): return j["id"] + ":" + j["section"]))


func _run(R: Dictionary, id: String, ctx := {}, o := {}, fps := 60) -> Dictionary:
	var out := {"map": {}, "dot": 0.0, "n": 0, "sanity": 0.0, "mana": 0.0, "expired": []}
	out["why"] = Statuses.apply(R, out["map"], id, o, ctx)
	var host := {"dot": func(_i, f):
			out["dot"] += f
			out["n"] += 1,
		"sanity": func(v): out["sanity"] += v,
		"mana": func(v): out["mana"] += v,
		"expired": func(i): out["expired"].append(i)}
	for i in 20 * fps:
		Statuses.tick(R, out["map"], 1.0 / fps, ctx, host)
	return out


func statuses(R: Dictionary) -> void:
	for q in [["bleeding", 0.1], ["poisoned", 0.15], ["burning", 0.12], ["electrified", 0.06]]:
		ok(q[0] + " total", near(_run(R, q[0])["dot"], q[1]), _run(R, q[0])["dot"])
	for fps in [30, 144]:
		ok("burning at %d FPS" % fps, near(_run(R, "burning", {}, {}, fps)["dot"], 0.12))
	var M := {"mechanical": true}
	ok("machines neither bleed nor are poisoned; they burn", _run(R, "bleeding", M)["why"] == "immune" and _run(R, "poisoned", M)["why"] == "immune" and _run(R, "burning", M)["why"] == "")
	ok("boss cap", near(_run(R, "burning", {"boss": true})["dot"], 4 * R["boss_dot_cap_fraction_per_s"]))
	ok("requirements", _run(R, "silenced", {"warlock": true})["why"] == "immune" and _run(R, "silenced")["why"] == "" and _run(R, "mana_burn")["why"] == "no_mana"
		and near(_run(R, "mana_burn", {"mana": true})["mana"], 0.15) and _run(R, "bound")["why"] == "not_eldritch" and _run(R, "bound", {"warlock": true})["why"] == "")
	var rf := _run(R, "reality_fracture", {"warlock": true})
	ok("Reality Fracture", near(rf["sanity"], -10) and rf["n"] == 0 and near(_run(R, "reality_fracture")["dot"], 0.1))
	var m := {}
	Statuses.apply(R, m, "slowed", {"duration": 2.0})
	Statuses.apply(R, m, "slowed", {"duration": 5.0})
	ok("no stacking", m.size() == 1 and m["slowed"]["t"] == 5 and near(Statuses.mods(R, m)["move"], 0.7))
	Statuses.apply(R, m, "strengthened", {"magnitude": 0.3, "duration": 5.0})
	ok("weaker is ignored", Statuses.apply(R, m, "strengthened", {"magnitude": 0.1, "duration": 50.0}) == "weaker" and near(Statuses.mods(R, m)["physical_out"], 1.3))
	ok("a magnitude is needed", Statuses.apply(R, {}, "focused", {"duration": 3.0}) == "needs_magnitude")
	var b := {}
	Statuses.apply(R, b, "bound", {}, {"warlock": true})
	Statuses.apply(R, b, "hexed")
	Statuses.cure(R, b, {"tags": ["magical"]})
	ok("purification keeps the Chain", b.keys() == ["bound"])
	ok("stun immunity", Statuses.apply(R, {}, "stunned", {}, {"imm": 2.0}) == "control_immunity" and Statuses.apply(R, {}, "stunned", {}, {"imm": 0.0}) == "")
	var h := {}
	Statuses.apply(R, h, "rooted", {}, {"resist": func(_k): return 0.5})
	ok("resistance", Statuses.apply(R, {}, "rooted", {}, {"resist": func(_k): return 1.0}) == "resisted" and h["rooted"]["t"] == 1.5)
	var d := {}
	Statuses.apply(R, d, "intoxicated")
	for i in 61 * 30:
		Statuses.tick(R, d, 1.0 / 30, {}, {})
	ok("intoxication ends in a hangover", d.keys() == ["hangover"], d)


func factions(F: Dictionary) -> void:
	var no := func(_c): return false
	var yes := func(_c): return true
	var to := func(f, hero, lock, cond, kin = false): return Factions.toward_hero(F, f, hero, lock, kin, cond, [])
	ok("Imperials", to.call("imperial", "evan", true, no) == "hostile" and to.call("imperial", "alex", true, no) == "hostile" and to.call("imperial", "sophetia", false, no) == "friendly")
	ok("Beyond", to.call("beyond", "alex", true, no) == "neutral" and to.call("beyond", "sophetia", false, no) == "hostile" and to.call("beyond", "alex", true, no, true) == "hostile")
	ok("Haven military", to.call("haven_military", "evan", true, no) == "hostile" and to.call("haven_military", "evan", true, yes) == "friendly" and to.call("haven_military", "alex", true, yes) == "hostile")
	var st: Array = Factions.change(F, [], {"from": "imperial", "toward": "outlaw", "is": "neutral"})
	ok("a story change overrides", Factions.relation(F, "imperial", "outlaw", st) == "neutral")
	st = Factions.change(F, st, {"from": "imperial", "toward": "outlaw", "is": "friendly"})
	ok("one record a pair", st.size() == 1)
	ok("and can be forgotten", Factions.relation(F, "imperial", "outlaw", Factions.change(F, st, {"from": "imperial", "toward": "outlaw", "is": null})) == "hostile")
	var v := {"default": "outlaw", "rules": [{"if": "x", "is": "imperial"}]}
	ok("a faction may depend on conditions", Factions.pick("beyond", no) == "beyond" and Factions.pick(v, no) == "outlaw" and Factions.pick(v, yes) == "imperial" and Factions.pick(null, no) == null)
	ok("unknown factions are refused", Factions.change(F, [], {"from": "witches", "toward": "imperial", "is": "hostile"}) == null)


func encounters() -> void:
	var H := Stand.new()
	H.level = "zz"
	var X := Encounters.new(H)
	var R := {"r": [{"id": "a", "persistence": "once", "rewards": [{"x": 5}]}, {"id": "b", "persistence": "repeatable", "rewards": [{"x": 1}]},
		{"id": "c", "persistence": "resettable", "reset_on": ["level_start"]}, {"id": "d", "persistence": "permanent"}, {"id": "e"}]}
	var en := {}
	for e in R["r"]:
		en[e["id"]] = e
	ok("unstarted can start", X.can_start(en["a"], "r"))
	X.clear(en["a"], "r")
	X.clear(en["a"], "r")
	ok("once: pays once, stays down", H.ran.size() == 1 and X.state(en["a"], "r") == "cleared" and not X.can_start(en["a"], "r"))
	X.clear(en["b"], "r")
	X.clear(en["b"], "r")
	ok("repeatable", X.can_start(en["b"], "r") and H.ran.size() == 2)
	X.clear(en["c"], "r")
	ok("resettable: down", not X.can_start(en["c"], "r") and X.state(en["c"], "r") == "resettable")
	X.level_start(R)
	ok("a level start re-arms it", X.can_start(en["c"], "r") and not X.can_start(en["a"], "r"))
	X.clear(en["d"], "r")
	ok("permanent", X.state(en["d"], "r") == "completed" and not X.effect({"reset": "r/d"}, R))
	X.clear(en["e"], "r")
	ok("legacy", X.state(en["e"], "r") == "repeatable" and X.can_start(en["e"], "r"))
	ok("conditions", X.cond({"room": "r", "id": "a"}, R) and X.cond({"room": "r", "id": "d", "state": "completed"}, R) and not X.cond({"room": "r", "id": "c"}, R))
	ok("a scripted clear pays nothing twice", X.effect({"clear": "r/a"}, R) and H.ran.size() == 2)
	H.running = "a"
	ok("active", X.state(en["a"], "r") == "active")


func followers() -> void:
	var F := Followers
	var L := {"x": 600.0, "z": 100.0, "face": 1, "room": "a"}
	var wall := func(x, _z): return x > 300 and x < 340
	var env := {"blocked": func(_x, _z): return false, "dt": 1.0 / 60, "cond": func(q): return q["flag"] == "yes"}
	var f := F.make("r", {"room": "a", "x": 200.0, "z": 100.0})
	for i in 300:
		F.step(f, L, env)
	ok("walks up behind the leader and stops", absf(f["x"] - 552) < 9 and not F.step(f, L, env)["walking"], f["x"])
	f = F.make("r", {"room": "a", "x": 200.0, "z": 100.0})
	env["blocked"] = wall
	for i in 400:
		F.step(f, L, env)
	ok("shut in by a wall: rejoins behind the leader", absf(f["x"] - 552) < 9, f["x"])
	env["blocked"] = func(_x, _z): return false
	f = F.make("r", {"room": "a", "x": 200.0, "z": 100.0}, {"if": {"flag": "no"}})
	F.step(f, L, env)
	ok("holds while its condition is false", f["x"] == 200.0)
	var g := F.make("g", {"room": "a", "x": 1.0, "z": 1.0}, {"transitions": ["b"]})
	f = F.make("r", {"room": "a", "x": 1.0, "z": 1.0})
	var out := F.transition([f, g], "a", "b", L.merged({"room": "b"}, true), env)
	ok("only those allowed change rooms", out == [["r", false], ["g", true]] and f["state"] == "separated" and f["room"] == "a" and g["room"] == "b", out)
	ok("a separated one rejoins when the leader comes close", not F.reunite(f, L) and F.reunite(f, {"x": 30.0, "z": 20.0, "face": 1, "room": "a"}) and f["state"] == "follow")
	ok("conditions", F.cond({"id": "x", "state": "none"}, [f], L) and F.cond({"id": "r", "state": ["wait", "follow"], "with_leader": true}, [f], L) and not F.cond({"id": "g", "room": "a"}, [g], L))


func routes() -> void:
	var R := Routes.make(["e", "a", "s"], {"order": "tiered", "hubs": 2})
	ok("tiered: nobody runs ahead", Routes.finish_hub(R, "e") and not Routes.can_play(R, "e") and Routes.can_play(R, "a"))
	Routes.store(R, "e", {"level": "one", "inv": [{"id": "key"}], "marks": 5.0, "flags": {"x": 1}, "goal": "mine"})
	var sv = Routes.resume(R, "a", {"level": "one", "inv": [{"id": "key"}], "marks": 5.0, "flags": {"x": 1}, "goal": "mine", "chars": {"e": {}}}, {"level": "two"})
	ok("a lead never inherits another's pockets, money or goal; flags are shared", sv["inv"] == [] and sv["marks"] == 0.0 and sv["goal"] == null and sv["flags"] == {"x": 1} and sv["level"] == "two" and sv["hero"] == "a", sv)
	sv = Routes.resume(R, "e", {"level": "two", "inv": [], "marks": 9.0, "flags": {"x": 1, "y": 1}})
	ok("and returns to their own", sv["inv"][0]["id"] == "key" and sv["marks"] == 5.0 and sv["flags"].has("y") and sv["level"] == "one", sv)
	ok("nowhere to go without a start", Routes.resume(R, "s", {}) == null)
	Routes.finish_hub(R, "e")
	ok("done", R["leads"]["e"]["done"] and R["leads"]["e"]["snap"] == null and not Routes.finish_hub(R, "e") and not Routes.all_done(R) and Routes.cond(R, {"lead": "e", "done": true}) and not Routes.cond(null, {"all_done": false}))


## every quest of the game, step by step as the page's own module went through it
func walk(L: Array) -> void:
	var C := load_json("res://data/content.json") as Dictionary
	for o in L:
		var H := Stand.new()
		H.quests = C["QUESTS"]
		H.party = o["party"]
		H.q = Quests.new(H)
		for i in o["ops"].size():
			var op: Array = o["ops"][i]
			var n := H.ran.size()
			match op[0]:
				"tick": H.q.tick()
				"effect": H.q.effect(op[1])
				"hook": H.q.hook(op[1], op[2])
				"set":
					H.put(op[1])
					H.q.hook("flag", {"flag": op[1]})
				"give": H.inv.append(op[1])
			var fl: Array = H.flags.keys()
			fl.sort()
			var got := [",".join(fl), ",".join(H.inv.map(func(x): return str(x))), H.marks, ",".join(H.ran.slice(n).map(func(e): return e.keys()[0])), H.q.state(o["id"])]
			if got != o["log"][i]:
				ok("%s (%s) step %d %s" % [o["id"], o["way"], i, str(op)], false, "%s, expected %s" % [got, o["log"][i]])
				break
			checks += 1
		H.q.h = null
