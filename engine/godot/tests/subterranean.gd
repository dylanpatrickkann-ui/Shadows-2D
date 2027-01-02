extends "res://tests/exploration.gd"
## godot --headless --path engine/godot -s tests/subterranean.gd -- <repo root> <out.json>
## The Subterranean kit in the real main scene with a controller alone: every way through the demonstration level, portals that let people through
## and jambs that do not, water and buffer that stop, scenery that never does, the state pairs (one canvas, there and back), and the three
## campaign rooms: nothing of their scenery is in the way, every kit picture exists.

const DEMO := "test_subterranean"
const CAVES := [["act2_e2_ostet", "e2_cave", "evan"], ["act2_a1_alainne", "a1_cave", "alex"], ["act2_a1_alainne", "a1_orepath", "alex"]]
const PAIRS := [["ore_iron_full", "ore_iron_depleted"], ["ore_copper_full", "ore_copper_depleted"], ["ore_silver_full", "ore_silver_depleted"], ["ore_gold_full", "ore_gold_depleted"],
	["support_square", "support_damaged"], ["cart_loaded", "cart_empty"], ["bridge_rope_intact", "bridge_rope_broken"]]


func data(level: String, room: String) -> Dictionary:
	return main.world.c.data["levels"][level]["rooms"].filter(func(r): return r["id"] == room)[0]


func pictures(level: String, room: String) -> void:
	var r := data(level, room)
	for q in r["background"] + r["props"]:
		for f in [q.get("sprite")] + (q.get("states") if q.get("states") else []).map(func(s): return s["sprite"]):
			if f is String and f.begins_with("sub_"):
				ok("%s: picture %s" % [room, f], w.c.kit_frame(f) != null)


## walking straight towards a collider from `from` ends before its middle
func stops(room: String, id: String, from: Array) -> void:
	put(room, from)
	var b: Dictionary = data(DEMO, room)["colliders"].filter(func(q): return q["id"].ends_with(id))[0]
	var to := [b["x"] + b["w"] / 2, b["y"] + b["d"] / 2]
	go(to[0], to[1], 2.0)
	ok("%s: %s stops" % [room, id], absf(w.p.x - w.jx(to[0])) > w.jx(b["w"]) / 2 or absf(w.p.z - w.jz(to[1])) > (b["d"] * w.K) / 2, [w.p.x, w.p.z, b])


func demo() -> void:
	every_way(DEMO, "evan", {}, {}, [])
	begin(DEMO, "evan")
	for r in main.world.c.data["levels"][DEMO]["rooms"]:
		pictures(DEMO, r["id"])
		for q in r["props"]:
			if q["sprite"].begins_with("sub_fg_") or q["sprite"].begins_with("sub_ceiling_"):
				ok("%s never collides" % q["id"], not q.get("solid"))
	stops("cave_natural", "tunnel_jamb_0", [512, 260])
	stops("cave_natural", "chamber_jamb_1", [1190, 260])
	stops("cave_water", "pond_water", [258, 335])
	stops("cave_water", "stream_water", [600, 280])
	var buffer: Dictionary = data(DEMO, "cave_mine")["colliders"].filter(func(q): return q["id"] == "rail_end")[0]
	stops("cave_mine", "rail_end", [buffer["x"] + 60, 290])
	for q in PAIRS:
		var a: Dictionary = w.c.kit_frame("sub_" + q[0])
		var b: Dictionary = w.c.kit_frame("sub_" + q[1])
		ok("%s and %s share a canvas" % q, [a["w"], a["h"], a["res"]] == [b["w"], b["h"], b["res"]], [a, b])
	put("cave_scale", [300, 306])
	var flag := "test_subterranean_worked"
	for want in [true, false]:
		tap("jump")
		tick(6)
		ok("the pairs are switched (%s)" % want, bool(w.nn(w.flags.get(flag), false)) == want, [w.flags.get(flag), prompts()])
		tick(20)


func campaign() -> void:
	for q in CAVES:
		begin(q[0], q[2])
		pictures(q[0], q[1])
		var r := data(q[0], q[1])
		for p in r["props"]:
			if "_bg_" in p["id"]:
				ok("%s is scenery" % p["id"], not p.get("solid"))
			var n_: String = p["sprite"]
			if "_bg_" in p["id"] and n_.begins_with("sub_") and not n_.begins_with("sub_fg_") and p.get("layer") != "wall":
				ok("%s stands behind the walk line" % p["id"], p["pos"]["y"] <= r["floor"]["walk_top"], p["pos"])
		put(q[1], [60, 300])
		ok("%s has no blocks of its own" % q[1], w.solids().is_empty(), w.solids().size())


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child.call_deferred(main)
	await main.ready
	main.set_process(false)
	main.settings_file = "user://settings_of_a_test.cfg"
	main.controls.reset()
	w = main.world
	w.autosave = false
	main.menu = false
	demo()
	campaign()
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
