extends "res://tests/story.gd"
## godot --headless --path engine/godot -s tests/ships.gd -- <repo root> <out.json>
## Tulio's ship (approved 2026-12-28): ropes, crossings, vessels and modular figures by numbers, then units 2.07 and 2.10 from beginning to
## end on foot, with a save and reload, against the flags and unlocks they may set. Their words are still placeholders, so story.gd leaves them out.

const Rigs := preload("res://runtime/rigs.gd")
const Pose := preload("res://view/pose.gd")
const Q := "act2_ts_escape"


func _initialize() -> void:
	var c := Content.new()
	c.load_bundle()
	assets = Assets.new(c)
	figures(c)
	fresh(c, "act2_tulio_ship_escape")
	ropes()
	vessels()
	for who in [["cine_a2_ts_escape_bluff", "emera", ["smoke", "sight", "lock", "plan"]], ["cine_a2_ts_escape_rope", "hero", ["smoke", "sight", "lock", "plan", "bluff", "wheel"]]]:
		fresh(w.c, "act2_tulio_ship_escape")
		crossing(who[0], who[1], who[2])
	skipping()
	blast()
	await whole("act2_tulio_ship_escape", {"power_telepathy_evan": 1}, ["power_precognition_evan"])
	await whole("act2_blue_rose_wreck", {"power_telepathy_evan": 1, "power_precognition_evan": 1}, [])
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad, "trail": trail}, " "))
	f.close()
	quit(0)


func fresh(c, level: String) -> void:
	if w != null:
		w.dispose()
	w = World.new(c)
	w.seeded = true
	w.rng = 7.0
	w.hero = w.nn(c.level_table(level).get("party"), ["evan"])[0]
	w.start_level(level)
	w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "power_telepathy_send_alex": 1, "act1_complete": 1, "power_telepathy_evan": 1}, true)


func been(q: String, L: Array) -> void:
	w.flags["quest:%s:active" % q] = 1
	for o in L:
		w.flags["quest:%s:obj:%s" % [q, o]] = 1


func into(room: String) -> void:
	w.cinema.reset()
	w.run = null
	w.dlg = []
	w.pc_fade = null
	w.enter_at(room, w.rooms[room].spawns.values()[0])


# ------------------------------------------------------------------ figures
func figures(c) -> void:
	var R := Rigs.new(c)
	ok("a dozen men", R.people.size() == 12, R.people.keys())
	for who in R.people:
		var rig: Dictionary = R.people[who]["rig"]
		for m in rig["motions"]:
			var worst := 0.0
			var low := 0.0
			for i in 40:
				var k: Dictionary = R.at(who, m, i * 0.083)
				var q: Dictionary = R.place(who, k)
				for s in ["near", "far"]:
					for p in [["arm_", "forearm_"], ["forearm_", "hand_"], ["thigh_", "calf_"]]:
						worst = maxf(worst, q["joints"][p[0] + s][1].distance_to(q["joints"][p[1] + s][0]))
				if k["turn"] == 0.0:
					var sole := -INF
					for part in q["parts"]:
						if part[0].begins_with("foot"):
							var F: Dictionary = c.kit_frame(part[1])["anchors"]
							for x in [-2.0, F["end"][0]]:
								sole = maxf(sole, (part[2] + Vector2(x, F["sole"][1]).rotated(part[3])).y)
					low = maxf(low, absf(sole + k["y"]))
			ok("%s %s: limbs meet, one sole on the ground" % [who, m], worst < 0.01 and low < 0.01, [worst, low])
	var T: Array = c.sheet("nsh", "tulio").keys()
	ok("Tulio has his 36 drawings", T.size() == 36 and T.has("tulio__stumble"), T.size())


# ------------------------------------------------------------------ ropes and ships
func run(t: float) -> void:
	for i in int(t * 60):
		w._clock(1.0 / 60)
		w.after_step()


func ropes() -> void:
	into("ts_deck")
	been(Q, ["smoke", "sight", "lock", "plan", "bluff", "wheel"])
	run(2.0)
	var q: Dictionary = w.tackle.ropes["tow"]
	var A: Vector2 = w.tackle.spot(q["from"])
	var B: Vector2 = w.tackle.spot(q["to"])
	ok("the tow rope is fast at both ends", q["on"] and q["pts"][0].distance_to(A) < 0.01 and q["pts"][-1].distance_to(B) < 0.01, [A, B])
	var long := 0.0
	for i in q["pts"].size() - 1:
		long += q["pts"][i].distance_to(q["pts"][i + 1])
	ok("it is as long as it should be", long < A.distance_to(B) * (1 + q["slack"]) * 1.03, [long, A.distance_to(B)])
	ok("it hangs", w.tackle.at("tow", 0.5).y > A.lerp(B, 0.5).y, null)
	w.tackle.command({"id": "tow", "cut": 0.9})
	run(2.5)
	var i: int = q["cut"]
	ok("cut, it is in two", q["pts"][i].distance_to(q["pts"][i + 1]) > 40.0 and q["pts"][0].distance_to(A) < 1.0, q["pts"][i].distance_to(q["pts"][i + 1]))
	ok("a loose end does not sink", q["pts"][i].y <= w.RB.FT + w.jz(345.0) + 1.0, q["pts"][i].y)
	been(Q, ["rope"])
	w.after_step()
	ok("after the escape there is no tow rope", not q["on"], null)


func vessels() -> void:
	into("ts_shore")
	run(1.0)
	var a: Transform2D = w.cinema.rig_of("props", "sg_hull")
	ok("ship, mast and men move as one", a.is_equal_approx(w.cinema.rig_of("props", "sg_mast_main")) and a.is_equal_approx(w.cinema.rig_of("actors", "sg_tulio")), null)
	ok("the two hulls lie apart", not a.is_equal_approx(w.cinema.rig_of("props", "sw_hull")), null)
	var set_ := {}
	for P in w.room.props:
		if str(P.id).begins_with("sg_"):
			set_[[P.cx, P.zf, P.elev, P.scale]] = true
	ok("every part stands on one origin", set_.size() == 1, set_.size())
	ok("neither is a wreck", not w.room.props.any(func(P): return str(P.env).begins_with("brw_")), null)


## every drawing of a crossing, step by step: how far fists and hooked ankle are from the rope
func crossing(cine: String, actor: String, before: Array) -> void:
	into("ts_deck")
	been(Q, before)
	w.cinema.start(cine)
	var pose := Pose.new()
	pose.setup(w, assets)
	var worst := 0.0
	var n := 0
	var seen := {}
	var jump := 0.0
	var last = null
	for i in 60 * 40:
		if w.cinema.cine == null:
			break
		w.step(1.0 / 60)
		if not w.dlg.is_empty() and w.cinema.cine != null and not w.cinema.cine["block"]:
			w.press("use", true)
			w.step(1.0 / 60)
			w.press("use", false)
		w.after_step()
		if w.cinema.cine == null:
			break
		var a = w.cinema.cine["actors"].get(actor)
		if a == null or a.get("rope") == null:
			last = null
			continue
		var o = w.cinema.actor_obj(actor)
		var q: Dictionary = pose.cine_pose(a, o.face)
		if not q.has("hang"):
			continue
		n += 1
		seen[q["frame"]] = true
		var C: Dictionary = w.c.data["CONTACTS"][w.cinema.cine["J"]["poses"][a["pose"]]["atlas"]][q["frame"]]
		var m: Vector2 = Vector2(-1 if q["flip"] else 1, 1) * q["scale"]
		for h in C["hands"] + C.get("ankle", []):
			var p: Vector2 = q["hang"]["at"] + (Vector2(h[0], h[1]) * m).rotated(q["hang"]["rot"])
			var near := INF
			for k in 200:
				near = minf(near, p.distance_to(w.tackle.at("tow", k / 199.0)))
			worst = maxf(worst, near)
		var H: Vector2 = w.tackle.at("tow", a["rope"]["u"])
		if last != null:
			jump = maxf(jump, H.distance_to(last))
		last = H
	ok("%s crosses on the rope" % cine, n > 100 and seen.size() >= 7, [n, seen.keys()])
	ok("%s: hands and ankle within 4 px of it" % cine, worst < 4.0, worst)
	ok("%s: no jumps along it" % cine, jump < 9.0, jump)


## the scenes leave the same state whether they are watched or skipped
func skipping() -> void:
	for id in ["cine_a2_ts_escape_wheel", "cine_a2_ts_escape_rope", "cine_a2_ts_escape_bluff"]:
		fresh(w.c, "act2_tulio_ship_escape")
		into("ts_deck")
		been(Q, ["smoke", "sight", "lock", "plan"] + ([] if id.ends_with("bluff") else (["bluff"] if id.ends_with("wheel") else ["bluff", "wheel"])))
		var had: Array = w.flags.keys()
		w.cinema.start(id)
		for i in 20:
			tick()
		w.press("inv", true)
		for i in 90:
			tick()
		w.press("inv", false)
		var new: Array = w.flags.keys().filter(func(k): return not had.has(k) and not str(k).begins_with("quest:"))
		ok("%s, skipped: its objective and nothing else" % id, w.flags.has("quest:%s:obj:%s" % [Q, id.get_slice("escape_", 1)]) and new.is_empty(), new)
		ok("%s, skipped: nothing left lying about" % id, not w.room.props.any(func(P): return P.mv != null) and not w.tackle.ropes.has("tendril"), null)


func blast() -> void:
	fresh(w.c, "act2_blue_rose_wreck")
	into("bw_beach")
	been("act2_bw_wreck", ["hull", "prints", "engine", "trap"])
	var shown := func(id): var P = w.prop(id); return P != null and not P.hid and (P.cond == null or w.cond(P.cond))
	var O: Array = [w.prop("bw_br_hull").cx, w.prop("bw_br_hull").zf]
	ok("she lies whole before", shown.call("bw_br_hull") and not shown.call("bw_wreck_hull") and not shown.call("bx_wreck_hull"), null)
	w.cinema.start("cine_a2_bw_wreck_blast")
	var both := 0
	var flash := false
	for i in 60 * 14:
		if w.cinema.cine == null:
			break
		w.step(1.0 / 60)
		if not w.dlg.is_empty() and w.cinema.cine != null and not w.cinema.cine["block"]:
			w.press("use", true)
			w.step(1.0 / 60)
			w.press("use", false)
		w.after_step()
		if w.cinema.cine == null:
			break
		var a: bool = shown.call("bw_br_hull")
		var b: bool = shown.call("bx_wreck_hull")
		both += 1 if a == b else 0
		if b and not flash:
			flash = true
			ok("the change is hidden by the flash", w.pc_fade != null and w.pc_fade["v"] > 0.6, w.pc_fade)
	ok("always one hull, never two or none", flash and both == 0, both)
	ok("after it the wreck stays, on the same origin", shown.call("bw_wreck_hull") and not shown.call("bw_br_hull") and not shown.call("bx_wreck_hull") and [w.prop("bw_wreck_hull").cx, w.prop("bw_wreck_hull").zf] == O, null)


# ------------------------------------------------------------------ the whole level, on foot
func whole(lv: String, start: Dictionary, unlocks: Array) -> void:
	fresh(w.c, lv)
	w.flags.merge(start, true)
	var had: Array = w.flags.keys()
	var skills: Array = w.learned.keys() if "learned" in w and w.learned is Dictionary else []
	trail = []
	done = {}
	known = {}
	for id in w.rooms:                   # this walker does not sneak; watchers and loose boards have recordings of their own (world_*)
		w.rooms[id].data = w.rooms[id].data.duplicate()
		w.rooms[id].data.erase("stealth")
		w.rooms[id].data.erase("hazards")
	await play(lv)
	var new: Array = w.flags.keys().filter(func(k): return str(k).begins_with("power_") and not had.has(k))
	new.sort()
	ok("%s unlocks %s and nothing more" % [lv, unlocks], new == unlocks, new)
	if "learned" in w and w.learned is Dictionary:
		ok("%s teaches no Art" % lv, w.learned.keys() == skills, w.learned.keys())


func reload(lv: String) -> void:
	super.reload(lv)
	for id in w.rooms:
		w.rooms[id].data = w.rooms[id].data.duplicate()
		w.rooms[id].data.erase("stealth")
		w.rooms[id].data.erase("hazards")


func target():
	if w.room.enemies.any(func(e): return not e.dead):
		ok("no fight in %s" % w.rk, false, w.rk)
	for P in w.room.props:
		if P.hid or (P.cond != null and not w.cond(P.cond)):
			continue
		var K = P.data.get("telekinesis") if P.data.get("telekinesis") else P.data.get("arcane")
		if K and P.cond != null and not done.has(P.id):       # the bolt and the crude spell: their puzzles have tests of their own (world_*)
			if walk({"x": P.cx, "z": clampf(P.zf + 20, w.room.zr[0], w.room.zr[1])}, 40.0):
				still()
				done[P.id] = true
				w.run_effects(K["effects"])
			return {"x": w.p.x, "z": w.p.z, "auto": true, "name": P.id}
	for n in w.npcs_here():
		if n.id == "ts_emera" and not w.cond({"objective": {"quest": Q, "id": "plan", "done": true}}):
			return {"x": n.x - 18.0, "z": n.z + 4.0, "name": n.id}
	if w.rk == "ts_emcell" and w.dlg.is_empty():         # the way back, which story.gd does not take by itself
		return spot(w.room.exits[0]["area"], w.room.exits[0], "back")
	return super.target()
