extends SceneTree
## godot --headless --path engine/godot -s tests/story.gd -- <repo root> <out.json> [--shots <dir>] [--from <level>] [--until <level>]
## Plays the finished Act II levels in the campaign's own order, from Act I's end card, with the player's keys only: it walks to whatever
## can be done now (a place, a person, a mind to sense, a way out), presses the key and reads every line. Fails when a level cannot be
## finished on foot, when it reads placeholder text, or when a save made on the way does not come back. Locks, glyphs and fights are played
## with their own keys; in a fight the hero is kept standing, because this is a test of the story, not of the balance.
## --chapter <level> <room> <quest> <done,done> <last>: only the finished part of a region that is otherwise still a greybox, from the objectives
## behind it to the last one named.
## --region <level>: a whole region: every quest, optional ones first, every person's every conversation, there and back through its rooms.
## --shots draws every new line with the real stage (run it with xvfb-run, without --headless).

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Overlay := preload("res://view/overlay.gd")

const DT := 1.0 / 30
const PATIENCE := 45.0       ## seconds without anything new before the walk counts as stuck

const BEFORE := {"awakening_evan": 1, "awakening_alex": 1, "power_telepathy_send_alex": 1, "act1_complete": 1, "power_telepathy_evan": 1, "power_precognition_evan": 1, "power_chronokinesis_alex": 1}

var hub := false
var w
var assets
var checks := 0
var bad := []
var lines := []
var trail := []
var shots := ""
var shot_n := 0
var done := {}               ## places that answered without anything changing: read once, not again
var fought := 0              ## steps spent fighting in this room
var stall := 0
var turns := 0
var detour := 0
var was := Vector2.ZERO
var tried := {}
var downed := {}
var goal := ""               ## --chapter: the flag that ends it
var known := {}              ## every state seen so far; only a new one counts as getting on


func arg(name: String, d = null):
	var a := OS.get_cmdline_user_args()
	return a[a.find(name) + 1] if a.has(name) else d


func ok(name: String, yes: bool, got = null) -> void:
	checks += 1
	if not yes:
		bad.append("%s: %s" % [name, str(got).left(400)])


func _initialize() -> void:
	var c := Content.new()
	c.load_bundle()
	assets = Assets.new(c)
	shots = arg("--shots", "")
	if shots:
		DirAccess.make_dir_recursive_absolute(shots)
	w = World.new(c)
	w.seeded = true
	w.rng = 7.0
	var all: Array = c.data["CAMPAIGN"]["levels"]
	var act2: Array = all.slice(all.find("fangs_point") + 1)
	var from = arg("--from")
	if arg("--chapter"):
		chapter(OS.get_cmdline_user_args())
		act2 = [w.level]
	elif arg("--region"):
		hub = true
		w.hero = w.nn(c.level_table(arg("--region")).get("party"), ["evan"])[0]
		w.start_level(arg("--region"))
		w.flags.merge(BEFORE, true)
		act2 = [w.level]
	elif from:
		w.hero = w.nn(c.level_table(from).get("party"), ["evan"])[0]
		w.start_level(from)
		w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "power_telepathy_send_alex": 1, "act1_complete": 1, "power_telepathy_evan": 1}, true)
		act2 = act2.slice(maxi(0, act2.find(from)))
	else:
		w.hero = "evan"
		w.start_level("fangs_point")
		w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "power_telepathy_send_alex": 1}, true)
		w.run_effects([{"end_level": true}])
		for i in 200:
			tick()
		ok("Act I ends on its card", not w.running and w.flags.get("act1_complete"), [w.running, w.level])
		ok("its card goes on into Act II", w.continue_card() and w.level == act2[0], w.level)
	for lv in act2:
		ok("%s is next" % lv, w.level == lv, w.level)
		if w.level != lv:
			break
		await play(lv)
		if lv == arg("--until") or not bad.is_empty():
			break
	var words := " ".join(lines)
	ok("nothing left to write", not words.contains("Placeholder"), words.substr(maxi(0, words.find("Placeholder") - 40), 160))
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad, "lines": lines.size(), "trail": trail, "ended": w.level, "missing": assets.missing.keys(), "script": lines}, " "))
	f.close()
	quit(0)


func chapter(a: PackedStringArray) -> void:
	var i := a.find("--chapter")
	w.hero = w.nn(w.c.level_table(a[i + 1]).get("party"), ["evan"])[0]
	w.start_level(a[i + 1])
	w.flags.merge(BEFORE, true)
	if a[i + 4] != "-":
		w.flags["quest:%s:active" % a[i + 3]] = 1
		for o in a[i + 4].split(","):
			w.flags["quest:%s:obj:%s" % [a[i + 3], o]] = 1
	goal = "quest:%s:obj:%s" % [a[i + 3], a[i + 5]]
	if w.rk != a[i + 2]:
		w.run = null
		w.cinema.reset()
		w.dlg = []
		w.pc_fade = null
		w.enter_at(a[i + 2], w.rooms[a[i + 2]].spawns.values()[0])


func tick() -> void:
	w.step(DT)
	w.after_step()


func tap(k: String) -> void:
	w.press(k, true)
	tick()
	w.press(k, false)


func still() -> void:
	for k in w.keys.keys():
		if w.keys[k]:
			w.press(k, false)


func play(lv: String) -> void:
	var idle := 0.0
	var saved_in := {}
	while w.level == lv and w.running:
		if goal and w.flags.get(goal) and w.cinema.cine == null and w.run == null and w.dlg.is_empty():
			still()
			return
		var now := mark()
		if not known.has(lv + now):
			known[lv + now] = true
			idle = 0.0
			if shots:
				for i in 24:
					tick()
				await draw(lv)
		idle += DT
		if idle > PATIENCE:
			ok("%s can be finished" % lv, false, "stuck in %s at %s, at %d,%d on the way to %s, goal %s, quests %s" % [w.rk, now, w.p.x, w.p.z, str(target()).left(160), w.goal, w.flags.keys().filter(func(k): return str(k).begins_with("quest:"))])
			return
		if not w.dlg.is_empty():
			still()
			read()
			tap("use")
			for i in 3:
				tick()
			continue
		if w.cinema.cine != null or w.run != null or w.pc_fade != null and w.pc_fade["v"] > 0.5:
			still()
			tick()
			continue
		if not saved_in.has(w.rk):
			saved_in[w.rk] = true
			trail.append(w.rk)
			fought = 0
		if saved_in.size() >= 2 and not saved_in.has("") and w.cp["room"] == w.rk:      # the game writes its save at checkpoints, so this one waits for one too
			saved_in[""] = true
			reload(lv)
			continue
		if w.popups.open != null:
			still()
			solve()
			continue
		if w.enc != null:
			fought += 1
			if fought < 30 * 300:
				idle = 0.0
			fight()
			continue
		var T = target()
		if T == null:
			still()
			tick()
			continue
		if T.has("hold"):
			sneak(T["hold"])
			continue
		if T.has("puzzle"):
			if walk(T, 24.0):
				still()
				tick()
				tap("utility")
				for i in 20:
					tick()
				tried[T["name"]] = tried.get(T["name"], 0) + 1
				if w.utilities.has("activated", T["name"]) or tried[T["name"]] > 30:
					done[T["name"]] = true
			continue
		if T.has("sense"):
			if walk(T, 60.0):
				w.press("sense", true)
				tick()
				if w.p.hurt_t > 0:
					w.press("sense", false)
			continue
		if walk(T):
			still()
			tick()
			if T.get("auto"):
				continue
			tap("use")
			if hub:
				done[T["name"]] = true
			done["%s/%s/%d" % [w.rk, T["name"], w.flags.size()]] = true
	still()
	if hub:
		var open := []
		for id in w.c.data["QUESTS"]:
			if w.nn(w.c.data["QUESTS"][id].get("scope"), {}).get("level") == lv and not w.flags.get("quest:%s:done" % id):
				open.append(id)
		ok("every quest of %s was offered and done" % lv, open.is_empty(), open)
	ok("%s can be finished" % lv, w.level != lv or not w.running, w.level)


## the game is closed in the level's second room and opened again: the rest is played from the save
func reload(lv: String) -> void:
	var had: Array = w.flags.keys().filter(func(k): return str(k).begins_with("quest:"))
	var sv = JSON.parse_string(JSON.stringify(w.serialize()))
	var c = w.c
	w.dispose()
	w = World.new(c)
	w.seeded = true
	ok("a save made in %s loads" % lv, w.load_game(sv) and w.level == lv and had.all(func(k): return w.flags.has(k)), [w.level, w.rk])
	for i in 10:
		tick()


## toward whoever is nearest and at him; to the way out when that is what the fight asks for
func fight() -> void:
	if fought == 40 and not downed.has(w.rk):        # beaten once in every room with a fight: unless it begins again the level cannot be finished
		downed[w.rk] = true
		w.combat.knocked_out()
		still()
		return
	w.p.hp = w.stat["max_hp"]
	if w.foresight.drill != null and fought % 30 == 0:        # lessons in timing have their own recordings; here they are passed
		w.foresight.count()
	var foes: Array = w.room.enemies.filter(func(e): return not e.dead and not e.gone and not e.yielded and w.allegiance.wants_hero(e))
	if foes.is_empty():                  # they are after somebody else
		foes = w.room.enemies.filter(func(e): return not e.dead and not e.gone and not e.yielded)
	var way = w.objectives.of(w.enc).get("area")
	if way != null:
		walk(spot(way, {}, "out"))
		return
	if foes.is_empty():
		still()
		tick()
		return
	foes.sort_custom(func(a, b): return absf(a.x - w.p.x) < absf(b.x - w.p.x))
	var e = foes[0]
	var side: float = -1.0 if e.x > w.p.x else 1.0
	if walk({"x": e.x + side * 46.0, "z": e.z}, 14.0):
		still()
		w.p.face = int(-side)
		tap("attack")
		for i in 4:
			tick()


## a glyph: read it, then turn each gap to its sign
func solve() -> void:
	var m: Dictionary = w.popups.open
	if m["kind"] != "arcane":
		tap("use")
		for i in 9:
			tick()
		return
	if m["stage"] == "interpret":
		tap("use")
		return
	for i in m["slots"].size():
		if m["slots"][i] != m["cfg"]["solution"][i]:
			tap("right" if m["sel"] != i else "utility")
			return
	tap("use")


## what counts as progress
func mark() -> String:
	var said = w.dlg[0].get("s") if not w.dlg.is_empty() else ""
	return "%s|%s|%s|%d|%s" % [w.rk, w.goal, said, w.flags.size(), w.cinema.cine["id"] if w.cinema.cine != null and w.cinema.cine is Dictionary and w.cinema.cine.has("id") else ""]


func read() -> void:
	var D: Dictionary = w.dlg[0]
	var s := "%s: %s" % [w.nn(D.get("who"), ""), w.nn(D.get("s"), "")]
	if lines.is_empty() or lines.back() != s:
		lines.append(s)


## where to go now: story places first, then minds, then ways on
func target():
	if hub:
		return errand()
	var auto = null
	for tr in w.room.triggers:
		var q: Dictionary = tr["d"]
		if (tr["fired"] and q.get("once") != false) or not w.cond(q.get("if")):
			continue
		if q.get("on") != "interact":
			auto = q if auto == null else auto
			continue
		if str(q.get("if")).contains("objective") or q.get("once") != false:
			if not done.has("%s/%s/%d" % [w.rk, q["id"], w.flags.size()]):
				return spot(q["area"], q, q["id"])
	for P in w.room.props:
		var K = P.data.get("telekinesis") if P.data.get("telekinesis") else P.data.get("arcane")
		if K and P.cond != null and w.cond(P.cond) and not P.hid and not done.has(P.id):
			return {"x": P.cx, "z": clampf(P.zf + 14.0, w.room.zr[0], w.room.zr[1]), "puzzle": true, "name": P.id}
	for n in w.npcs_here():
		if n.data.get("restrain") and not n.restrained:
			return {"hold": n}
	for m in w.senses.minds():
		if m.get("id") and not w.flags.get(w.terrain.flag("sensed", m["id"])):
			return {"x": m["x"], "z": m["z"], "sense": true, "at": m, "name": m["id"]}
	if auto != null:
		var s := spot(auto["area"], auto, auto["id"])
		s["auto"] = true
		return s
	for ex in w.room.exits:
		if not w.exit_locked(ex) and not trail.has(ex.get("to_room")):
			return spot(ex["area"], ex, ex["id"])
	return null


## what there is to do in a room: [how late it should come, what]. The region's own mission closes the region, so it comes last
func jobs(room) -> Array:
	var out := []
	for tr in room.triggers:
		var q: Dictionary = tr["d"]
		if (tr["fired"] and q.get("once") != false) or not w.cond(q.get("if")):
			continue
		var late := 1 if str(q).contains("_q1") or str(q).contains("end_level") else 0
		if q.get("on") != "interact":
			if room == w.room or late or str(q).contains("objective"):
				var s := spot(q["area"], q, q["id"])
				s["auto"] = true
				out.append([late, s])
		elif str(q["effects"]).contains("start_dialogue") and not str(q.get("if")).contains("objective"):
			said(out, q["effects"].filter(func(e): return e.has("start_dialogue"))[0]["start_dialogue"], spot(q["area"], q, q["id"]))
		elif not done.has("%s/%s/%d" % [room.id, q["id"], w.flags.size()]) and (str(q.get("if")).contains("objective") or not done.has(q["id"])):
			out.append([late, spot(q["area"], q, q["id"])])
	for P in room.props:
		var K = P.data.get("telekinesis") if P.data.get("telekinesis") else P.data.get("arcane")
		if K and P.cond != null and w.cond(P.cond) and not P.hid and not done.has(P.id):
			out.append([0, {"x": P.cx, "z": clampf(P.zf + 14.0, room.zr[0], room.zr[1]), "puzzle": true, "name": P.id}])
	for n in room.npcs:
		if n.cond == null or w.cond(n.cond):
			said(out, n.data.get("dialogue"), {"x": n.x, "z": clampf(n.z + 8.0, room.zr[0], room.zr[1])})
	return out


## a conversation counts once for each way it can begin
func said(out: Array, id, at: Dictionary) -> void:
	var J = w.c.data["dialogue"].get(id)
	for e in J["entry"] if J != null else []:
		if w.cond(e.get("if")):
			var key := "%s:%s" % [id, e["node"]]
			if not done.has(key):
				at["name"] = key
				out.append([1 if str(J["nodes"][e["node"]]).contains("_q1") else 0, at])
			return


## the nearest thing to do in the region, or the way out that leads to it
func errand():
	for late in [0, 1]:
		var seen := {w.rk: null}
		var queue := [w.rk]
		while not queue.is_empty():
			var r: String = queue.pop_front()
			for j in jobs(w.rooms[r]):
				if j[0] == late:
					return j[1] if r == w.rk else way(seen, r)
			for ex in w.rooms[r].exits:
				if ex.get("to_room") and not seen.has(ex["to_room"]) and not w.exit_locked(ex):
					seen[ex["to_room"]] = [r, ex]
					queue.append(ex["to_room"])
	return null


func way(seen: Dictionary, to: String) -> Dictionary:
	while seen[to][0] != w.rk:
		to = seen[to][0]
	return spot(seen[to][1]["area"], seen[to][1], "to " + to)


## up behind somebody who is looking the other way, hold him, and let go in time
func sneak(n) -> void:
	if w.watchers.hold != null:
		if w.watchers.hold["t"] > w.watchers.limits()[0] + 0.2:
			w.press("utility", false)
		tick()
		return
	var away: bool = (n.x - w.p.x) * n.face > 0
	if not away:
		still()
		tick()
		return
	if walk({"x": n.x - n.face * w.jx(14.0), "z": n.z}, 12.0):
		still()
		w.press("utility", true)
		tick()


func spot(a: Dictionary, at: Dictionary, name: String) -> Dictionary:
	return {"x": w.jx(a["x"] + a["w"] / 2.0), "z": clampf(w.jz(a["y"] + a["h"] / 2.0), w.room.zr[0], w.room.zr[1]), "a": a, "at": at, "name": name}


## one step toward it, on foot. true: there
func walk(T: Dictionary, near := 6.0) -> bool:
	var dx: float = T["x"] - w.p.x
	var dz: float = T["z"] - w.p.z
	var there: bool = absf(dx) < near and absf(dz) < maxf(near, 5.0)
	var go := [["left", dx < -near], ["right", dx > near], ["up", dz < -4.0], ["down", dz > 4.0]]
	stall = stall + 1 if absf(w.p.x - was.x) + absf(w.p.z - was.y) < 0.2 and not there else 0
	was = Vector2(w.p.x, w.p.z)
	if stall > 12:                       # something stands in the way: around it, on one side and then the other
		stall = 0
		turns += 1
		detour = 26
	if detour > 0:
		detour -= 1
		go[2][1] = turns % 2 == 0
		go[3][1] = turns % 2 == 1
		if detour > 13:
			go[0][1] = false
			go[1][1] = false
	for k in go:
		var want: bool = k[1] and not there
		if bool(w.keys.get(k[0], false)) != want:
			w.last_tap["k"] = ""         # no accidental double tap (dash)
			w.press(k[0], want)
	tick()
	return there


func draw(lv: String) -> void:
	var holder := Node2D.new()
	holder.scale = Vector2(2, 2)
	root.add_child(holder)
	var L := []
	for V in [Stage, Overlay, Hud]:
		var v = V.new()
		holder.add_child(v)
		v.setup(w, assets)
		L.append(v)
	L[0].render()
	L[1].render()
	L[2].queue_redraw()
	await process_frame
	await process_frame
	shot_n += 1
	root.get_texture().get_image().save_jpg("%s/%03d_%s.jpg" % [shots, shot_n, lv], 0.8)
	holder.queue_free()
	await process_frame
