extends SceneTree
## godot --headless --path engine/godot -s tests/story.gd -- <repo root> <out.json> [--shots <dir>] [--from <level>] [--until <level>]
## Plays the finished Act II levels in the campaign's own order, from Act I's end card, with the player's keys only: it walks to whatever
## can be done now (a place, a person, a mind to sense, a way out), presses the key and reads every line. Fails when a level cannot be
## finished on foot, when it reads placeholder text, or when a save made on the way does not come back.
## --shots draws every new line with the real stage (run it with xvfb-run, without --headless).

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Overlay := preload("res://view/overlay.gd")

const DT := 1.0 / 30
const PATIENCE := 45.0       ## seconds without anything new before the walk counts as stuck

var w
var assets
var checks := 0
var bad := []
var lines := []
var trail := []
var shots := ""
var shot_n := 0
var done := {}               ## places that answered without anything changing: read once, not again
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
	if from:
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
			ok("%s can be finished" % lv, false, "stuck in %s at %s, goal %s, quests %s" % [w.rk, now, w.goal, w.flags.keys().filter(func(k): return str(k).begins_with("quest:"))])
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
			if saved_in.size() == 2:
				reload(lv)
				continue
		var T = target()
		if T == null:
			still()
			tick()
			continue
		if T.has("hold"):
			sneak(T["hold"])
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
			done["%s/%s/%d" % [w.rk, T["name"], w.flags.size()]] = true
	still()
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
	for k in [["left", dx < -near], ["right", dx > near], ["up", dz < -4.0], ["down", dz > 4.0]]:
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
