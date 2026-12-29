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
		var got := [w.level, w.rk, w.p.x, w.p.z, w.p.hp, w.hero, ",".join(w.party), ",".join(fl), ",".join(w.inv.map(func(i): return i["id"])), w.marks, w.goal if w.goal else "",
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
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"saves": L.size(), "failed": bad.size(), "first": bad.slice(0, 20)}))
	f.close()
	quit()
