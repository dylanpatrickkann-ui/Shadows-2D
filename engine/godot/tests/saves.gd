extends SceneTree
## godot --headless --path engine/godot -s tests/saves.gd -- <repo root> <out.json>
## Loads the saves the page wrote at its checkpoints; the game must stand where the page stands, and write the same document back.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")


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
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"saves": L.size(), "failed": bad.size(), "first": bad.slice(0, 20)}))
	f.close()
	quit()
