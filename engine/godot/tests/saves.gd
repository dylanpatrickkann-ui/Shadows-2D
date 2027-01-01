extends SceneTree
## godot --headless --path engine/godot -s tests/saves.gd -- <repo root> <out.json>
## Loads the saves the page wrote at its checkpoints; the game must stand where the page stands, and write the same document back.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")


## what is left of a status goes through a save and to the next level, runs out by itself, and a knockout clears it
static func _statuses(c, bad: Array) -> void:
	var w := World.new(c)
	w.hero = "alex"
	w.start_level("test_enemy_ai")
	w.ailments.apply("hero", {"apply": "intoxicated"})
	w.ailments.by_hero["evan"] = {"hexed": {"t": 5.0, "T": 8.0, "acc": 0.0, "mag": 1.0}}
	for i in 60:
		w.ailments.tick(1.0 / 30)
	var left: float = w.ailments.by_hero["alex"]["intoxicated"]["t"]
	var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
	doc["statuses"]["evan"]["no_such_status"] = {"t": 9.0}
	var q := World.new(c)
	q.load_game(doc)
	var A: Dictionary = q.ailments.by_hero.get("alex", {})
	if not A.has("intoxicated") or absf(A["intoxicated"]["t"] - left) > 0.001 or absf(q.ailments.by_hero["evan"]["hexed"]["t"] - 3.0) > 0.001 or q.ailments.by_hero["evan"].size() != 1:
		bad.append("statuses after loading: %s, expected intoxicated %s and hexed 3.0" % [q.ailments.by_hero, left])
	for i in 120:
		q.ailments.tick(1.0 / 30)
	if q.ailments.by_hero["evan"].has("hexed"):
		bad.append("a status of someone who is not in control never runs out")
	q.combat.knocked_out()
	if not q.ailments.by_hero["alex"].is_empty():
		bad.append("a knockout must clear statuses")
	w.dispose()
	q.dispose()


## clothes and faces a story gave go through a save and to the next level; what a running scene only borrowed does not
static func _clothes(c, bad: Array) -> void:
	var w := World.new(c)
	w.hero = "evan"
	w.start_level("level5_the_study")
	w.run_effects([{"appearance": {"character": "alex", "costume": "alex_tank_top"}}, {"expression": {"character": "alex", "expression": "smirk"}}, {"attach": {"actor": "hero", "attachment": "water_bottle_held"}}])
	w.cinema.cine = {"own": {"appearance": {"alex": null, "evan": "evan_vitals"}, "expressions": {}}}
	var kept: Dictionary = w.wardrobe.saved()
	w.cinema.cine = null
	if kept != {"appearance": {"evan": "evan_vitals"}, "expressions": {"alex": "smirk"}}:
		bad.append("a save during a scene keeps its borrowed clothes: %s" % kept)
	var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
	doc["appearance"]["evan"] = "alex_tank_top"            # not his: left out
	var q := World.new(c)
	q.load_game(doc)
	if q.wardrobe.appearance != {"alex": "alex_tank_top"} or q.wardrobe.expr != {"alex": "smirk"} or not q.wardrobe.attach.is_empty():
		bad.append("clothes after loading: %s %s %s" % [q.wardrobe.appearance, q.wardrobe.expr, q.wardrobe.attach])
	q.next_level = "test_enemy_ai"
	q.finish()
	if q.wardrobe.appearance != {"alex": "alex_tank_top"}:
		bad.append("clothes in the next level: %s" % q.wardrobe.appearance)
	w.dispose()
	q.dispose()


## followers and restrained people through a save (the page's own record too) and into the next level
static func _company(c, bad: Array) -> void:
	var w := World.new(c)
	w.hero = "alex"
	w.start_level("test_act2_systems")
	w._enter("a2_escort")
	w.run_effects([{"follower": {"add": "ref_1", "transitions": true}}, {"follower": {"add": "ref_2"}}, {"follower": {"wait": "ref_2"}}])
	w.p.x = 700.0
	w._enter("a2_mist")
	w.flags["utility:test_act2_systems:a2_stealth:guard:restrained"] = 1
	w.cp = {"room": "a2_mist", "x": 700.0, "z": 100.0}
	var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
	for f in doc["followers"]:
		f.erase("level")            # the page keeps the whole person in "tpl" instead
		f["tpl"] = {"id": f["id"]}
	var q := World.new(c)
	q.load_game(doc)
	var at := func(room, id): return q.rooms[room].npcs.filter(func(n): return n.id == id).size()
	if at.call("a2_mist", "ref_1") != 1 or at.call("a2_escort", "ref_1") != 0 or at.call("a2_escort", "ref_2") != 1 or q.company._record("ref_2")["state"] != "wait":
		bad.append("followers after loading: %s" % [q.company.list])
	q._enter("a2_stealth")
	if not q.npc("guard").restrained or q.watchers.who({"ref": "npc:guard"}) != null:
		bad.append("a restrained guard is up again after loading")
	q.next_level = "test_enemy_ai"
	q.company.list[0]["state"] = "follow"
	q.finish()
	if q.level != "test_enemy_ai" or q.company.list.size() != 1 or q.room.npcs.filter(func(n): return n.id == "ref_1" and n.follower).size() != 1:
		bad.append("only a follower who may travel comes along to the next level: %s in %s" % [q.company.list, q.level])
	w.dispose()
	q.dispose()


## what is not a matter of steps: outcomes of utilities last through a save, a popup never does, and new levels' people can talk
static func _abilities(c, bad: Array) -> void:
	var w := World.new(c)
	w.hero = "emera"
	w.start_level("test_utilities")
	var P = w.prop("practice_terminal")
	w.p.x = P.cx
	w.p.z = P.zf
	if not w.utilities.use() or w.popups.open == null:
		bad.append("the repair puzzle does not open")
	else:
		var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
		var q := World.new(c)
		q.load_game(doc)
		if q.popups.open != null:
			bad.append("a popup came back with a save")
		q.dispose()
		for i in 3:
			w.popups.open["cells"][i]["rotation"] = 1
		w.popups.submit()
		doc = JSON.parse_string(JSON.stringify(w.serialize()))
		q = World.new(c)
		q.load_game(doc)
		q.p.x = P.cx
		q.p.z = P.zf
		if w.popups.open != null or not q.utilities.has("repaired", "practice_terminal") or q.utilities.use():
			bad.append("a repair must be solved once and stay solved")
		q.dispose()
	w.dispose()


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	c.load_bundle()
	var L: Array = JSON.parse_string(FileAccess.get_file_as_bytes(a[0] + "/tests/godot/golden/saves.json.gz").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())
	var bad := []
	for q in L:
		var w := World.new(c)
		var ok: bool = w.load_game(q["save"].duplicate(true))
		var fl: Array = w.flags.keys().filter(func(k): return w.flags[k])
		fl.sort()
		var ch: Dictionary = w.chars.get(w.hero, {})
		var got := [w.level, w.rk, w.p.x, w.p.z, w.p.hp, w.hero, ",".join(w.party), ",".join(fl), ",".join(w.inv.map(func(i): return i["id"])), w.marks, w.key_text(w.goal) if w.goal else "",
			",".join(ch.get("loadout", []).map(func(x): return x if x else "-")), ch.get("sanity", 0.0), 1.0 if w.running else 0.0]
		for i in got.size():
			var e = q["loaded"][i]
			if not ok or (absf(got[i] - e) > 0.001 if not got[i] is String else got[i] != e):
				bad.append("%s/%s field %d: %s, expected %s" % [q["save"]["level"], q["loaded"][1], i, got[i], e])
				break
		var back: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
		for k in q["save"]:
			if not back.has(k):
				bad.append("%s: %s is not written back" % [q["save"]["level"], k])
		w.dispose()
	_statuses(c, bad)
	_company(c, bad)
	_clothes(c, bad)
	_abilities(c, bad)
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"saves": L.size(), "failed": bad.size(), "first": bad.slice(0, 20)}))
	f.close()
	quit()
