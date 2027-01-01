extends SceneTree
## godot --headless --path engine/godot -s tests/exploration.gd -- <repo root> <out.json>
## The open parts of the game, Couronne before the Mist and the forest before Alainne, played in the real main scene with a controller alone:
## every way from room to room and back, everybody who talks, every choice and purchase, the latch and the crate, the robber and the guards with
## blows and Arts, what Sanity pays, the wolf, the prey and the lion, and a save and a return after each.

const CITY := "act2_couronne_streets"
const WOOD := "act2_alainne_arrival"
const BUTTON := {"jump": JOY_BUTTON_A, "y": JOY_BUTTON_Y, "attack": JOY_BUTTON_X, "dash": JOY_BUTTON_B, "arts": JOY_BUTTON_RIGHT_SHOULDER, "toggle": JOY_BUTTON_BACK, "menu": JOY_BUTTON_START, "down": JOY_BUTTON_DPAD_DOWN, "right": JOY_BUTTON_DPAD_RIGHT}
const DT := 1.0 / 30

var main
var w
var bad := []
var n := 0


func ok(what: String, good: bool, got = null) -> bool:
	n += 1
	if not good:
		bad.append("%s: %s" % [what, str(got).left(300)])
	return good


# ------------------------------------------------------------------ the controller
func press(b, down := true) -> void:
	var e: InputEvent
	if b is String and b in ["lt", "rt"]:
		e = InputEventJoypadMotion.new()
		e.axis = JOY_AXIS_TRIGGER_LEFT if b == "lt" else JOY_AXIS_TRIGGER_RIGHT
		e.axis_value = 1.0 if down else 0.0
	else:
		e = InputEventJoypadButton.new()
		e.button_index = BUTTON[b]
		e.pressed = down
	main._input(e)


func stick(x: float, y: float) -> void:
	for q in [[JOY_AXIS_LEFT_X, x], [JOY_AXIS_LEFT_Y, y]]:
		var e := InputEventJoypadMotion.new()
		e.axis = q[0]
		e.axis_value = q[1]
		main._input(e)


func tick(k := 1) -> void:
	for i in k:
		w.step(DT)
		w.after_step()


func tap(b) -> void:
	press(b)
	tick(2)
	press(b, false)
	tick(1)


## walks with the stick to a place in the room's own pixels; gives up after a while
func go(x: float, y: float, near := 5.0) -> bool:
	var room: String = w.rk
	var X: float = w.jx(x)
	var Z: float = clampf(w.jz(y), w.room.zr[0], w.room.zr[1])
	for i in 900:
		var d := Vector2(X - w.p.x, Z - w.p.z)
		if absf(d.x) < near and absf(d.y) < 5.0 or w.rk != room or not w.dlg.is_empty() or w.enc != null and not fighting:
			break
		stick(0.0 if absf(d.x) < near else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y))
		tick()
	stick(0, 0)
	tick(2)
	return w.rk != room or absf(X - w.p.x) < near + 12 and absf(Z - w.p.z) < 14


var fighting := false
var heard := []


## reads with A; picks the choice whose text begins with `want` with the D-pad, the last one where nothing is wanted
func talk(want := "") -> void:
	heard = []
	for i in 400:
		if w.dlg.is_empty():
			break
		var D: Dictionary = w.dlg[0]
		heard.append(str(D.get("s")))
		if D.get("ch"):
			var at := -1
			for k in D["ch"].size():
				if want and str(D["ch"][k]["text"]).begins_with(want):
					at = k
			if at < 0:
				at = D["ch"].size() - 1
			for k in 12:
				if int(w.dlg[0]["sel"]) == at:
					break
				tap("down")
			if int(w.dlg[0]["sel"]) != at:
				ok("a choice is reached with the D-pad", false, D)
		tap("jump")
	ok("the talk ends", w.dlg.is_empty(), heard.slice(-2))
	tick(4)


# ------------------------------------------------------------------ states
func begin(level: String, hero: String, flags := {}, done := {}) -> void:
	w.hero = hero
	w.flags = {}
	w.start_level(level)
	w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "power_telepathy_send_alex": 1, "act1_complete": 1, "power_telepathy_evan": 1, "power_precognition_evan": 1, "power_chronokinesis_alex": 1}, true)
	w.flags.merge(flags, true)
	for q in done:
		w.flags["quest:%s:active" % q] = 1
		for o in done[q]:
			w.flags["quest:%s:obj:%s" % [q, o]] = 1
	hush()


func hush() -> void:
	w.run = null
	w.cinema.reset()
	w.dlg = []
	w.pc_fade = null
	stick(0, 0)


func put(room: String, spawn) -> void:
	hush()
	if spawn is String:
		w.enter_at(room, w.rooms[room].spawns[spawn])
	else:
		w.enter_at(room, {"x": w.jx(spawn[0]), "z": w.jz(spawn[1])})
	tick(3)


func reload() -> void:
	var sv = JSON.parse_string(JSON.stringify(w.serialize()))
	ok("the save loads", w.load_game(sv), w.level)
	hush()
	tick(3)


func has(id: String) -> bool:
	return w.inv.any(func(q): return q["id"] == id)


func prompts() -> Array:          # what A would do here
	return [w.at_inspect["d"]["id"] if w.at_inspect != null else null, w.at_door["id"] if w.at_door != null else null, w.npcs_here().filter(w.near_npc).map(func(q): return q.id)]


# ------------------------------------------------------------------ rooms
func every_way(level: String, hero: String, flags: Dictionary, done: Dictionary, skip: Array) -> void:
	for r in main.world.c.data["levels"][level]["rooms"]:
		if skip.has(r["id"]):
			continue
		for ex in r.get("exits", []) if r.get("exits") else []:
			begin(level, hero, flags, done)
			var a: Dictionary = ex["area"]
			var from := [clampf(a["x"] + a["w"] / 2 + (90.0 if a["x"] < 300 else -90.0), 20, r["size"]["w"] - 20), a["y"] + a["h"] / 2 + 20]
			put(r["id"], from)
			var what := "%s to %s" % [r["id"], ex["to_room"]]
			go(a["x"] + a["w"] / 2, a["y"] + a["h"] / 2 + (4 if ex["kind"] == "door" else 0), 4.0)
			if ex["kind"] == "door":
				if not ok(what + ": the door is offered", w.at_door != null and w.at_door["id"] == ex["id"], prompts()):
					continue
				tap("jump")
			tick(4)
			if not ok(what, w.rk == ex["to_room"], [w.rk, prompts(), w.bcur, w.p.x / w.K, w.p.z]):
				continue
			var sp: Dictionary = w.rooms[w.rk].spawns[ex["to_spawn"]]
			if w.rk == "cs_alley":       # the theft begins here at once
				continue
			ok(what + ": arrives at its place", absf(w.p.x - sp["x"]) < 30, [w.p.x, sp])
			hush()
			tick(30)
			ok(what + ": and stays there", w.rk == ex["to_room"], w.rk)


func everybody(level: String, hero: String, flags: Dictionary, done: Dictionary, skip: Array) -> void:
	for r in main.world.c.data["levels"][level]["rooms"]:
		if skip.has(r["id"]):
			continue
		for q in r.get("npcs", []):
			if not q.get("dialogue"):
				continue
			begin(level, hero, flags, done)
			put(r["id"], [clampf(q["pos"]["x"] - 70, 20, r["size"]["w"] - 20), q["pos"]["y"] + 10])
			var who = w.npc(q["id"])
			go(q["pos"]["x"] - 14, q["pos"]["y"] + 6)
			tap("jump")
			if ok("%s in %s answers" % [q["id"], r["id"]], not w.dlg.is_empty() and w.talk_npc == who, prompts()):
				talk()


func city() -> void:
	var F := {"act2_cs_arrived": 1, "act2_cs_guards": 1}
	for k in ["chain_intro", "chain_near", "city_culture", "drug_study", "slums", "robber_met", "robber_clear", "warehouse_unlocked", "loading_clear", "stock_clear", "loading_loot", "stock_loot"]:
		F["act2_cs_exp_" + k] = 1
	var all := ["docks", "passage", "missing"]
	every_way(CITY, "evan", F, {"act2_cs_thief": all}, ["cs_ruin", "cs_alley"])
	every_way(CITY, "evan", F, {"act2_cs_thief": all + ["kid"]}, main.world.c.data["levels"][CITY]["rooms"].map(func(r): return r["id"]).filter(func(k): return k != "cs_alley"))
	everybody(CITY, "evan", F, {"act2_cs_thief": all}, ["cs_ruin"])
	# what the street still says by itself, once
	var fresh := {"act2_cs_arrived": 1}
	begin(CITY, "evan", fresh, {"act2_cs_thief": ["docks"]})
	put("cs_residential", "from_square")
	tick(6)
	ok("the talk about the study begins by itself", w.flags.get("act2_cs_exp_drug_study") and not w.dlg.is_empty())
	talk()
	ok("all of it is heard", heard.size() > 18, heard.size())
	reload()
	put("cs_residential", "from_square")
	tick(20)
	ok("and only once", w.dlg.is_empty())
	# locked ways say so
	put("cs_slums", "from_alley")
	go(929, 255)
	tap("jump")
	ok("the lane out is shut before the theft", w.rk == "cs_slums" and w.bcur != null, [w.rk, w.bcur])
	shop(fresh)
	warehouse(fresh)
	robber(fresh)


func shop(fresh: Dictionary) -> void:
	begin(CITY, "evan", fresh, {"act2_cs_thief": ["docks"]})
	w.inv = []
	put("cs_market", [250, 296])
	var ask := func(want: String) -> Array:
		go(300, 296)
		tap("jump")
		var offered := []
		for i in 60:
			if w.dlg.is_empty():
				break
			if w.dlg[0].get("ch"):
				offered = w.dlg[0]["ch"].map(func(q): return q["text"])
				break
			tap("jump")
		talk(want)
		return offered
	w.marks = 1.0
	var o: Array = ask.call("")
	ok("nothing is for sale to somebody without money", not o.is_empty() and not o.any(func(s): return s.begins_with("Buy")), o)
	w.marks = 7.0
	o = ask.call("Buy travel bread")
	ok("with seven marks all three are", o.filter(func(s): return s.begins_with("Buy")).size() == 3, o)
	ok("bread costs two", w.marks == 5 and has("travel_bread"), [w.marks, w.inv])
	o = ask.call("Buy hemp rope")
	ok("bread is not sold twice", not o.any(func(s): return s.begins_with("Buy travel bread")), o)
	ok("rope costs four", w.marks == 1 and has("hemp_rope"), [w.marks, w.inv])
	reload()
	ok("the purchases are in the save", w.marks == 1 and has("travel_bread") and has("hemp_rope") and not has("linen_bandage"), [w.marks, w.inv])
	ok("the save was written where they were bought", w.rk == "cs_market", w.rk)


func warehouse(fresh: Dictionary) -> void:
	# the ordinary way in
	begin(CITY, "evan", fresh, {"act2_cs_thief": ["docks"]})
	put("cs_warehouse_yard", [640, 290])
	go(720, 256, 4.0)
	tap("jump")
	ok("the loading door is latched", w.rk == "cs_warehouse_yard" and w.bcur != null, w.rk)
	go(556, 285)
	tap("jump")
	ok("the hatch can be searched", w.flags.get("act2_cs_exp_warehouse_unlocked") and not w.dlg.is_empty(), prompts())
	talk()
	# the other way: Telekinesis on the catch
	begin(CITY, "evan", fresh, {"act2_cs_thief": ["docks"]})
	w.inv = []
	w.marks = 0.0
	put("cs_warehouse_yard", [440, 290])
	ok("the catch is offered to Telekinesis", w.utilities._closest() != null, w.p.x)
	tap("rt")
	tick(10)
	ok("RT pulls the catch", w.flags.get("act2_cs_exp_warehouse_unlocked", 0) != 0, w.flags.keys().filter(func(k): return str(k).contains("exp")))
	go(720, 256, 4.0)
	tap("jump")
	tick(5)
	if not ok("and the door opens", w.rk == "cs_warehouse_loading", w.rk):
		return
	w.in_combat = false
	go(440, 290)
	ok("a guard bars the cargo", w.enc != null and w.exit_locked(w.room.exits[0]), w.enc)
	fight("the first guard", true)
	ok("his room stays clear", w.flags.get("act2_cs_exp_loading_clear") == 1)
	go(451, 285)
	tap("jump")
	tick(5)
	ok("the cargo is searched", has("linen_bandage") and has("hemp_rope"), w.inv)
	tap("jump")
	tick(40)
	reload()
	ok("the cleared room is in the save", w.rk == "cs_warehouse_loading" and w.flags.get("act2_cs_exp_loading_clear") and has("hemp_rope"), [w.rk, w.inv])
	go(451, 285)
	ok("nobody stands there again and nothing is left to take", w.enc == null and (w.at_inspect == null or w.at_inspect["d"]["id"] != "loot"), prompts())
	go(630, 256, 4.0)
	tap("jump")
	tick(5)
	ok("on into the stockroom", w.rk == "cs_warehouse_store", w.rk)
	go(440, 290)
	fight("the second guard", false)
	go(580, 285)
	tap("jump")
	tick(5)
	ok("the stockroom pays once", w.marks == 4 and has("travel_bread"), [w.marks, w.inv])
	reload()
	go(580, 285)
	tap("jump")
	tick(5)
	ok("and not again after a load", w.marks == 4, w.marks)


func robber(fresh: Dictionary) -> void:
	begin(CITY, "evan", fresh, {"act2_cs_thief": ["docks"]})
	put("cs_backstreets", "from_warehouse_yard")
	go(300, 290)
	ok("the robber speaks first", not w.dlg.is_empty() and w.enc == null)
	talk()
	tick(10)
	if not ok("then he fights", w.enc != null, w.flags.get("act2_cs_exp_robber_met")):
		return
	var e = w.room.enemies.filter(func(q): return q.id == "cs_robber")[0]
	ok("he is an enemy", w.allegiance.wants_hero(e), e.disp)
	var hp: float = e.hp
	fighting = true
	go(430, 300)
	for i in 90:                # a blow he takes first interrupts it, as it should
		w.p.hp = w.stat["max_hp"]
		if not w.utilities.flights.is_empty():
			break
		press("rt")
		tick()
		press("rt", false)
	ok("RT lifts the crate", not w.utilities.flights.is_empty(), [w.p.hurt_t, w.p.x - w.jx(440)])
	var at := Vector2(e.x, e.z)
	for i in 60:                # somebody who walks on is missed; this one stands
		if w.utilities.flights.is_empty():
			break
		e.x = at.x
		e.z = at.y
		tick()
	ok("the crate strikes him", e.hp < hp, [hp, e.hp, w.utilities.offers()])
	# Precognition: the toggle costs Sanity while it is on
	for i in 90:
		if w.p.hurt_t <= 0:
			break
		tick()
	var q: Dictionary = w.chars["evan"]
	q["sanity"] = 80.0
	tap("toggle")
	ok("View turns Precognition on", not q["toggles"].is_empty(), [q["toggles"], q["learned"], w.toast])
	var s0: float = q["sanity"]
	w.p.hp = w.stat["max_hp"]
	tick(45)
	ok("it drains Sanity", q["sanity"] < s0, [s0, q["sanity"]])
	tap("toggle")
	ok("View turns it off", q["toggles"].is_empty() or not q["toggles"].values().has(true) if q["toggles"] is Dictionary else q["toggles"].is_empty(), q["toggles"])
	fight("the robber", true)
	ok("he is beaten for good", w.flags.get("act2_cs_exp_robber_clear") == 1)
	reload()
	put("cs_backstreets", "from_warehouse_yard")
	go(440, 290)
	ok("nobody waits there after a load", w.enc == null and w.dlg.is_empty())


## closes in with the stick and strikes with X; with arts: every equipped Art too, on the Arts button, and what they take from Sanity
func fight(name: String, arts: bool) -> void:
	fighting = true
	var q: Dictionary = w.chars[w.hero]
	var AB: Dictionary = w.c.data["ABILITIES"]
	var spent := false
	var done := {}
	var struck := false
	if arts:
		q["sanity"] = 100.0
		for a in AB:
			if w.arts.owns(AB[a], w.hero) and AB[a]["kind"] == "active" and not q["learned"].has(a):
				q["learned"].append(a)
		q["loadout"] = q["learned"].filter(func(a): return AB[a]["kind"] == "active").slice(0, 6)
		while q["loadout"].size() < 6:
			q["loadout"].append(null)
	for i in 2400:
		if w.enc == null:
			break
		w.p.hp = w.stat["max_hp"]
		var foes: Array = w.room.enemies.filter(func(e): return not e.dead and not e.gone)
		if foes.is_empty():
			stick(0, 0)
			tick()
			continue
		var e = foes[0]
		var d := Vector2(e.x - w.p.x, e.z - w.p.z)
		if absf(d.x) > 50 or absf(d.y) > 10:
			stick(signf(d.x) if absf(d.x) > 44 else 0.0, signf(d.y) if absf(d.y) > 8 else 0.0)
			tick()
			continue
		stick(signf(d.x), 0)
		tick()
		stick(0, 0)
		if not struck or arts and done.size() < q["loadout"].filter(func(a): return a != null).size():
			e.hp = 400.0      # he stands until everything was tried
		if arts and done.size() < q["loadout"].filter(func(a): return a != null).size() and not w.arts.busy() and w.p.atk == null:
			var k := done.size()
			var s0: float = q["sanity"]
			cast(k)
			if w.p.cast != null or q["cds"].get(q["loadout"][k], 0.0) > 0:
				done[k] = true
			spent = spent or q["sanity"] < s0
			tick(50)
			continue
		var hp: float = e.hp
		tap("attack")
		tick(6)
		struck = struck or e.hp < hp
	stick(0, 0)
	fighting = false
	ok(name + " can be struck with X", struck)
	ok(name + " can be beaten", w.enc == null, w.room.enemies.map(func(e): return [e.k, e.hp, e.disp]))
	if arts:
		ok("every Art answers in the fight with " + name, done.size() == q["loadout"].filter(func(a): return a != null).size(), [q["loadout"], done])
		ok("Arts take Sanity", spent)
	tick(60)
	talk()


# ------------------------------------------------------------------ the forest
func forest() -> void:
	var carried := {"act2_av_arrival": ["scout", "carry"]}
	var all := {"act2_av_arrival": ["scout", "carry", "village", "inside", "lantern", "table"]}
	var quiet := {"act2_av_arrived": 1, "act2_av_forest_hunt_talk": 1, "act2_av_forest_wolf_met": 1}
	for a in ["wolf", "deer", "rabbit_a", "rabbit_b", "lion"]:
		quiet["act2_av_forest_%s_gone" % a] = 1
	every_way(WOOD, "alex", quiet, all, [])
	# the wolf
	begin(WOOD, "alex", {"act2_av_arrived": 1}, carried)
	w.run_effects([{"follower": {"add": "av_rose", "distance": 26, "speed": 70, "transitions": true}}])
	put("av_edge", [860, 240])
	go(919, 240)
	ok("the forest lies behind the landing", w.rk == "av_forest_trail", w.rk)
	ok("Rose comes along", w.npcs_here().any(func(q): return q.id == "av_rose"), w.npcs_here().map(func(q): return q.id))
	go(250, 290)
	ok("the wolf is met", w.flags.get("act2_av_forest_wolf_met") == 1 and not w.dlg.is_empty())
	talk()
	var W = w.room.enemies.filter(func(e): return e.id == "av_forest_wolf")[0]
	var hp: float = w.p.hp
	ok("it is a friend and no fight begins", W.disp == "friendly" and w.enc == null and not w.allegiance.wants_hero(W), [W.disp, w.enc])
	go(560, 300)
	tick(60)
	ok("it follows Alex", W.st == "follow_alex" and absf(W.x - w.p.x) < 190, [W.st, W.x, w.p.x])
	ok("it never bites", w.p.hp >= hp and W.disp == "friendly", [hp, w.p.hp])
	reload()
	ok("the meeting is in the save", w.rk == "av_forest_trail" and w.flags.get("act2_av_forest_wolf_met") == 1, [w.rk, w.cp])
	tick(10)
	ok("Rose is still there", w.npcs_here().any(func(q): return q.id == "av_rose"))
	var again: Array = w.room.enemies.filter(func(e): return e.id == "av_forest_wolf" and not e.gone)
	ok("one wolf, still a friend, and the talk does not repeat", again.size() == 1 and again[0].disp == "friendly" and w.dlg.is_empty(), [again.size(), w.dlg])
	# on with the wolf about: the optional glade
	go(675, 246, 4.0)
	ok("the game trail is offered with the wolf beside him", w.at_door != null and w.at_door["id"] == "to_glade", prompts())
	tap("jump")
	tick(5)
	ok("into the glade", w.rk == "av_forest_glade", w.rk)
	tick(10)
	talk()
	hunt()
	# the lion
	put("av_forest_den", "from_glade")
	tick(20)
	var L: Array = w.room.enemies.filter(func(e): return e.id == "av_forest_lion")
	if ok("the lion is in the den", L.size() == 1):
		var e = L[0]
		ok("it is an enemy but shuts nobody in", w.allegiance.wants_hero(e) and not w.exit_locked(w.room.exits[0]), e.disp)
		hunt_down(e, 2400)
		ok("the lion is beaten or driven off", e.dead or e.gone, [e.hp, e.disp, e.st])
		tick(60)
		ok("and does not come back", w.flags.get("act2_av_forest_lion_gone") == 1)
	put("av_forest_den", [60, 290])
	go(6, 290)
	ok("out of the den", w.rk == "av_forest_glade", w.rk)
	# struck, the wolf runs and never bites back
	begin(WOOD, "alex", {"act2_av_arrived": 1, "act2_av_forest_wolf_met": 1}, carried)
	put("av_forest_trail", [330, 285])
	tick(10)
	W = w.room.enemies.filter(func(e): return e.id == "av_forest_wolf")[0]
	hp = w.p.hp
	hunt_down(W, 240, 1)
	tick(300)
	ok("a struck wolf runs away for good and never bites", (W.gone or W.dead) and w.p.hp >= hp and w.flags.get("act2_av_forest_wolf_gone") == 1, [W.st, W.disp, w.p.hp - hp])
	put("av_forest_trail", [860, 285])
	go(894, 285)
	ok("the village is reached", w.rk == "av_village", w.rk)
	ok("and there the fists are down again", w.dis.has("attack") and w.dis.has("offense"), w.dis)


func hunt() -> void:
	w.inv = []
	var prey: Array = w.room.enemies.filter(func(e): return str(e.id).begins_with("av_forest_"))
	ok("three animals graze", prey.size() == 3, prey.map(func(e): return e.id))
	ok("none of them is a fight", w.enc == null and not prey.any(func(e): return w.allegiance.wants_hero(e)))
	var deer = prey.filter(func(e): return e.k == "deer")[0]
	# no walking up to it: a bolt from where it does not mind him, on the Arts button, until it is down or away
	var q: Dictionary = w.chars["alex"]
	if not q["learned"].has("shadow_bolt"):
		q["learned"].append("shadow_bolt")
	q["loadout"] = ["shadow_bolt", null, null, null, null, null]
	q["sanity"] = 60.0
	tick(20)
	ok("standing still does not startle it", deer.st == "graze", deer.st)
	var full: float = deer.hp
	var paid := false
	for i in 12:
		if deer.dead or deer.gone:
			break
		w.p.x = deer.x - 190        # crept after it
		w.p.z = deer.z
		w.p.face = 1
		var s0: float = q["sanity"]
		cast(0)
		paid = paid or q["sanity"] < s0
		if deer.hp < full and deer.hp > 1:
			ok("a bolt reaches it", true)
			deer.hp = 1.0
		tick(20)
	tick(40)
	ok("a deer shot down gives meat", deer.dead and has("raw_game_meat"), [deer.hp, deer.st, deer.x, w.p.x, w.inv])
	ok("and the bolts took Sanity", paid)
	var meat: int = w.inv.size()
	var rabbits: Array = prey.filter(func(e): return e.k == "rabbit")
	go(520, 290)
	for i in 1200:
		stick(1 if i % 200 < 120 else -1, 0)
		tick()
		if w.rk != "av_forest_glade" or rabbits.all(func(e): return e.gone or e.dead):
			break
	stick(0, 0)
	ok("rabbits run off", w.rk != "av_forest_glade" or rabbits.any(func(e): return e.gone), rabbits.map(func(e): return [e.st, e.x]))
	ok("and leave no meat", w.inv.size() == meat, w.inv)
	reload()
	ok("the meat is in the save", has("raw_game_meat"), w.inv)
	put("av_forest_glade", "from_trail")
	tick(10)
	ok("the deer does not come back", not w.room.enemies.any(func(e): return e.k == "deer" and not e.gone), w.room.enemies.map(func(e): return e.id))


## the Arts button held, and the button of a slot
func cast(k: int) -> void:
	var b: String = ["jump", "dash", "attack", "y", "lt", "rt"][k]
	press("arts")
	press(b)
	tick(2)
	press(b, false)
	press("arts", false)


## after one animal with the stick and X
func hunt_down(e, steps: int, blows := 99) -> void:
	var hit := 0
	for i in steps:
		if e.dead or e.gone or hit >= blows:
			break
		if e.k == "mountain_lion":
			w.p.hp = w.stat["max_hp"]
		var d := Vector2(e.x - w.p.x, e.z - w.p.z)
		if absf(d.x) > 46 or absf(d.y) > 10:
			stick(signf(d.x) if absf(d.x) > 40 else 0.0, signf(d.y) if absf(d.y) > 8 else 0.0)
			tick()
			continue
		stick(signf(d.x), 0)
		tick()
		stick(0, 0)
		var hp: float = e.hp
		tap("attack")
		tick(6)
		if e.hp < hp:
			hit += 1
	stick(0, 0)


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
	city()
	forest()
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
