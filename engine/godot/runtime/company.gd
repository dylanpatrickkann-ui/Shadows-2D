extends RefCounted
## People beside the hero: followers (rules in followers.gd), authored ally actions (content/ally_actions/), the three leads' routes
## (rules in routes.gd) and the level catch-up. design/rules/followers.md, act2-systems.md "Ally actions", "Routes".

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Rules := preload("res://runtime/followers.gd")
const Routes := preload("res://runtime/routes.gd")

var w                       ## World
var list := []              ## follower records: saved
var routes = null           ## route bookkeeping: saved
var switch_to = null        ## the lead who takes over before the next step
var cooldown := {}          ## ally action -> seconds
var tracers := []           ## {x0, y0, x1, y1, t, T}: an ally's shot, for the picture
var quiet := false          ## while a level or a save is being set up, rooms change without anyone following
var made := {}              ## follower -> the person they were made from


func _init(world) -> void:
	w = world


## a loaded save puts followers where they stood; a hand-over brings only those allowed to travel
func reset(carry, at: Dictionary, start: String) -> void:
	list = []
	made = {}
	cooldown = {}
	tracers = []
	switch_to = null
	routes = carry["routes"].duplicate(true) if carry != null and carry.get("routes") else null
	for f0 in (w.nn(carry.get("followers"), []) if carry != null else []):
		var f: Dictionary = f0.duplicate(true)
		f["stuck"] = 0.0
		if carry.get("restore"):
			if w.rooms.has(f["room"]) and _person(f) != null:
				list.append(f)
		elif f["state"] == "follow" and f["transitions"] is bool and f["transitions"] and _person(f) != null:
			f["room"] = start
			f["x"] = at["x"] - f["dist"]
			f["z"] = at["z"]
			list.append(f)


func save() -> Array:
	return list.map(func(f):
		var q: Dictionary = f.duplicate(true)
		q["stuck"] = 0.0
		q.erase("side")
		return q)


# ------------------------------------------------------------------ followers
func leader() -> Dictionary:
	return {"x": w.p.x, "z": w.p.z, "face": w.p.face, "room": w.rk}


func _blocked(x: float, z: float) -> bool:
	return x < w.FW or x > w.room.w - w.FW or z < w.room.zr[0] or z > w.room.zr[1] or w.blocker(x, z, 0.0) != null


func _env(dt := 1.0 / 60) -> Dictionary:
	return {"blocked": _blocked, "dt": dt, "cond": w.cond}


func _record(id) -> Variant:
	for f in list:
		if f["id"] == id:
			return f
	return null


## the person a record stands for: as last seen in this level, else built from the level they come from
func _person(f: Dictionary) -> Variant:
	if made.has(f["id"]):
		return made[f["id"]]
	var L: Dictionary = w.c.data["levels"]
	var order := [w.level, f.get("level")] + L.keys()
	for l in order:
		for r in (L[l]["rooms"] if L.has(l) else []):
			for q in w.nn(r.get("npcs"), []):
				if q["id"] == f["id"]:
					var R := E.Room.new()
					w.builder._npc(R, q)
					f["level"] = l
					made[f["id"]] = R.npcs[0]
					return R.npcs[0]
	w.gap("follower", f["id"])
	return null


static func _copy(n: E.Npc) -> E.Npc:
	var o := E.Npc.new()
	for q in n.get_property_list():
		if q["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			o.set(q["name"], n.get(q["name"]))
	o.follower = true
	o.wr = null
	return o


## the only code that moves people between rooms: each follower stands once, in the room of their record
func sync() -> void:
	for f in list:
		var there = null
		for k in w.rooms:
			var R: E.Room = w.rooms[k]
			for n in R.npcs.duplicate():
				if n.id != f["id"]:
					continue
				if k == f["room"] and n.follower and there == null:
					there = n
				else:
					R.npcs.erase(n)
		if not w.rooms.has(f["room"]):
			continue
		if there == null:
			var q = _person(f)
			if q == null:
				continue
			there = _copy(q)
			w.rooms[f["room"]].npcs.append(there)
		made[f["id"]] = there
		there.x = f["x"]
		there.z = f["z"]
		there.face = int(f["face"])


func _spot(R: E.Room, v: Dictionary) -> Variant:
	if v.get("marker") != null:
		var m = w.nn(R.data.get("markers"), {}).get(v["marker"])
		if m:
			return {"x": w.jx(m["x"]), "z": w.jz(m["y"]), "marker": v["marker"]}
		if R.spawns.has(v["marker"]):
			return {"x": R.spawns[v["marker"]]["x"], "z": R.spawns[v["marker"]]["z"], "marker": v["marker"]}
	if v.get("x") != null:
		return {"x": w.jx(v["x"]), "z": w.jz(v["y"]) if v.get("y") != null else w.p.z, "marker": null}
	return null


## effect {"follower": {add, distance, speed, transitions, if} | {dismiss | wait | follow: id} | {goto | place: id, room, marker | x, y}}
func effect(v: Dictionary) -> void:
	if v.get("add"):
		_add(v)
		return
	for cmd in ["dismiss", "wait", "follow", "goto", "place"]:
		if v.get(cmd) == null:
			continue
		var f = _record(v[cmd])
		if f == null:
			w.gap("follower", v[cmd])
			return
		var arg = null
		if cmd in ["goto", "place"]:
			var r: String = v["room"] if v.get("room") else (f["room"] if cmd == "goto" else w.rk)
			var d = _spot(w.rooms[r], v) if w.rooms.has(r) else null
			if d == null:
				w.gap("follower_place", v)
				return
			arg = d.merged({"room": r})
		Rules.command(f, cmd, arg)
		sync()
		w.events.hook("follower", {"npc": v[cmd], "event": cmd})
		return


func _add(v: Dictionary) -> void:
	var id: String = v["add"]
	var f = _record(id)
	if f == null:
		var src: E.Npc = null
		var at := ""
		for k in w.rooms:
			for n in w.rooms[k].npcs:
				if n.id == id and (src == null or k == w.rk):
					src = n
					at = k
					break
		if src == null:
			w.gap("follower", id)
			return
		f = Rules.make(id, {"room": at, "x": src.x, "z": src.z, "face": src.face}, {"distance": v["distance"] * w.K if v.get("distance") != null else null,
			"speed": v["speed"] * w.K if v.get("speed") != null else null, "transitions": v.get("transitions"), "if": v.get("if")})
		f["level"] = w.level
		made[id] = src
		list.append(f)
	else:
		if v.get("distance") != null:
			f["dist"] = v["distance"] * w.K
		if v.get("transitions") != null:
			f["transitions"] = v["transitions"]
		Rules.command(f, "follow")
	sync()
	w.events.hook("follower", {"npc": id, "event": "add"})


func room_change(from, to: String) -> void:
	if quiet or list.is_empty() or not from or from == to:
		return
	var L := Rules.transition(list, from, to, leader(), _env())
	sync()
	for q in L:
		if q[1]:
			w.events.hook("follower_arrive", {"npc": q[0], "room": to})
		else:
			w.events.hook("follower", {"npc": q[0], "event": "separated"})


func update(dt: float) -> void:
	if list.is_empty():
		return
	var L := leader()
	var env := _env(dt)
	for f in list.duplicate():
		if f["room"] != w.rk or f["state"] == "dismissed":
			continue
		var n: E.Npc = null
		for q in w.room.npcs:
			if q.id == f["id"] and q.follower:
				n = q
		if n == null:
			sync()
			n = made.get(f["id"])
			if n == null:
				continue
		f["x"] = n.x            # a cinematic or a script moved the person: its result wins
		f["z"] = n.z
		if Rules.reunite(f, L):
			w.events.hook("follower", {"npc": f["id"], "event": "reunite"})
		var ev := Rules.step(f, L, env)
		n.x = f["x"]
		n.z = f["z"]
		n.face = int(f["face"])
		n.walking = ev["walking"]
		if n.flash > 0:
			n.flash -= dt
		if ev.get("arrived"):
			w.events.hook("follower_arrive", {"npc": f["id"], "room": w.rk}.merged({"marker": ev["arrived"]} if ev["arrived"] is String else {}))
		var at = null
		var ms: Dictionary = w.nn(w.room.data.get("markers"), {})
		for m in ms:
			if sqrt((w.jx(ms[m]["x"]) - f["x"]) ** 2 + (w.jz(ms[m]["y"]) - f["z"]) ** 2) <= 28 * w.K / 1.2:
				at = m
				break
		if at != f.get("at"):
			f["at"] = at
			if at and f["state"] == "follow":
				w.events.hook("follower_arrive", {"npc": f["id"], "room": w.rk, "marker": at})


# ------------------------------------------------------------------ ally actions: authored help that never switches control
func _ally(a: Dictionary) -> Variant:
	for n in w.npcs_here():
		if (n.actor == a["actor"] or n.id == a["actor"]) and not n.restrained:
			return n
	return null


func _ready(a: Dictionary) -> bool:
	return w.cond(a.get("requires")) and cooldown.get(a["id"], 0.0) <= 0 and _ally(a) != null


static func casting(e: E.Enemy) -> bool:
	var a = e.ai["attacks"].get(e.atk_id) if e.ai != null and e.ph == "tell" else null
	return a != null and (RB.yes(a.get("magical")) or RB.yes(a.get("interruptible")))


func _target(a: Dictionary) -> Variant:
	var n = _ally(a)
	if n == null or a["effect"]["type"] == "ward":
		return n
	var r: float = w.jx(w.c.data["ACT2R"]["ally"]["range_px"])
	var far := func(e): return sqrt((e.x - n.x) ** 2 + (e.z - n.z) ** 2)
	var L: Array = w.room.enemies.filter(func(e): return not e.dead and not e.yielded and e.invuln <= 0 and (e.ai == null or e.aggro) and (e.disp == null or e.disp == "hostile") and far.call(e) <= r)
	L = w.arts._sorted(L, far)
	if a.get("prefer") == "casting":
		L = w.arts._sorted(L, func(e): return 0 if casting(e) else 1)
	return L[0] if not L.is_empty() else null


## the ally action the player may call now, or null
func prompt() -> Variant:
	for a in w.c.data["ALLYACT"].values():
		if a["trigger"]["type"] == "prompt" and _ready(a) and _target(a) != null:
			return a
	return null


func act(id: String) -> void:
	var a = w.c.data["ALLYACT"].get(id)
	if a == null or not _ready(a) or w.dis.has("offense"):
		return
	var n: E.Npc = _ally(a)
	var e = _target(a)
	if e == null:
		return
	cooldown[id] = w.nn(a["trigger"].get("cooldown_s"), 0.0)
	var X: Dictionary = a["effect"]
	if a.get("bark"):
		n.bub = {"s": a["bark"], "t": 2.0}
	if X["type"] == "ward":
		w.terrain.add_field(X["ward"], n.x, n.z, n, true)
		w.events.hook("ally", {"ally": id})
		return
	var s: int = w.sgn(e.x - n.x)
	n.face = s if s else n.face
	var was := casting(e)
	var d: float = w.combat.damage(w.combat.attack_of(a["actor"]), w.nn(X.get("multiplier"), 1.0), w.combat.enemy_stats(e)["armor"], 0.0)
	d = w.ailments.foe_takes(e, w.combat._guarded(e, d, n.x, "physical") if e.ai != null else d, "physical", true)
	tracers.append({"x0": n.x + n.face * 12, "y0": w.sy(n.z, 40.0), "x1": e.x, "y1": w.sy(e.z, e.y), "t": 0.14, "T": 0.14})
	e.hp -= d
	e.flash = 0.12
	if d:
		w.combat.pop(e.x, e.z, e.y + 26, w.num(d), "#9fd0ff")
	w.combat.sparks(e.x, e.z, e.y, 8)
	if X.get("interrupts") and was and e.ph != null:
		e.ph = null
		e.atk_id = null
		w.combat._goto(e, e.ai["stagger"]["state"])
		e.t = 0.6
		w.combat.pop(e.x, e.z, e.y + 52, "Interrupted", "#e8f0ff")
		w.combat._fire(e, "interrupted", {"by": "ally"})
	if e.hp <= 0 and not e.dead:
		w.combat.kill(e, false)
	elif not e.dead:
		w.combat._hurt(e, d)
	w.events.hook("ally", {"ally": id})


# Encounter-local support, never party members. The data lives on the encounter and the timers
# live on its runtime record, so retries, room changes and the story split cannot carry them forward.
func support_spec(id: String) -> Variant:
	if w.enc == null or w.enc["room"] != w.rk:
		return null
	for a in w.nn(w.enc["d"].get("support"), {}).get("actors", []):
		if a["npc"] == id:
			return a
	return null


func end_support(en: Dictionary, retry := false) -> void:
	if not en["d"].get("support"):
		return
	for a in en["d"]["support"]["actors"]:
		var n: E.Npc = w.npc(a["npc"])
		if n == null:
			continue
		w.wardrobe.stop(n.id, "encounter_support")
		n.walking = false
		n.running = false
		if retry:
			n.x = w.jx(n.data["pos"]["x"])
			n.z = w.jz(n.data["pos"]["y"])
			n.face = 1 if n.data.get("facing") == "right" else -1
	en["support_state"] = {}
	tracers = tracers.filter(func(t): return not t.get("support"))


func support_pose(id: String) -> Variant:
	var a = support_spec(id)
	if a == null:
		return null
	var S = w.enc.get("support_state", {}).get(id)
	if S == null or S["pose_t"] <= 0:
		return null
	return S.get("pose")


func _support_state(a: Dictionary) -> Dictionary:
	var states: Dictionary = w.enc["support_state"]
	if not states.has(a["npc"]):
		states[a["npc"]] = {"cd": a.get("delay", 0.0), "guard_cd": 4.0, "pose_t": 0.0, "pose": null}
	return states[a["npc"]]


func _support_trace(n: E.Npc, x: float, z: float, h: float, col: String, width: float) -> void:
	tracers.append({"x0": n.x + n.face * 12, "y0": w.sy(n.z, 40.0), "x1": x, "y1": w.sy(z, h),
		"t": 0.22, "T": 0.22, "color": col, "width": width, "support": true})


func _support_move(n: E.Npc, tx: float, tz: float, speed: float, dt: float) -> void:
	tx = clampf(tx, w.FW, w.room.w - w.FW)
	tz = clampf(tz, w.room.zr[0], w.room.zr[1])
	var dx: float = tx - n.x
	var dz: float = tz - n.z
	var dist := sqrt(dx * dx + dz * dz)
	n.walking = false
	n.running = false
	if dist < 5.0:
		return
	var step := minf(dist, speed * dt)
	var nx := n.x + dx / dist * step
	var nz := n.z + dz / dist * step
	var old_x: float = n.x
	var old_z: float = n.z
	if w.blocker(nx, n.z, 0.0) == null:
		n.x = nx
	if w.blocker(n.x, nz, 0.0) == null:
		n.z = nz
	# A crate in the direct lane: try the other edge of the floor before giving up.
	if absf(n.x - old_x) < 0.01 and absf(dx) > 5.0:
		for edge in [w.room.zr[1], w.room.zr[0]]:
			var slide := move_toward(n.z, float(edge), step)
			if absf(slide - n.z) > 0.01 and w.blocker(n.x, slide, 0.0) == null:
				n.z = slide
				break
	n.walking = absf(n.x - old_x) + absf(n.z - old_z) > 0.01
	n.running = n.walking and speed > 150.0


func _support_tick(dt: float) -> void:
	var en = w.enc
	if en == null or en["room"] != w.rk or not en["d"].get("support") or w.arts.freeze != null or w.p.hp <= 0 or w.cinema.cine != null:
		return
	var boss: E.Enemy = null
	for e in en["mobs"]:
		if e.boss != null and not e.dead and not e.yielded:
			boss = e
			break
	if boss == null:
		return
	for a in en["d"]["support"]["actors"]:
		var n: E.Npc = w.npc(a["npc"])
		if n == null or not w.npcs_here().has(n):
			continue
		var S := _support_state(a)
		S["cd"] -= dt
		S["guard_cd"] -= dt
		S["pose_t"] -= dt
		var danger: bool = boss.ph in ["tell", "active"]
		var side := -1 if n.x < boss.x else 1
		var melee: bool = a["kind"] == "shadow"
		var distance: float = w.jx(a["distance"] + (75 if melee and danger else 0))
		var tx: float = boss.x + side * distance
		# Stay on a playable side of the boss near either wall.
		if tx < w.FW or tx > w.room.w - w.FW:
			tx = boss.x - side * distance
		var tz: float = boss.z + w.jx(a["lane"])
		if S["pose_t"] <= 0:
			_support_move(n, tx, tz, w.jx(a["speed"]), dt)
		else:
			n.walking = false
			n.running = false
		n.face = -1 if boss.x < n.x else 1
		var far := sqrt((boss.x - n.x) ** 2 + (boss.z - n.z) ** 2)
		if S["cd"] > 0 or S["pose_t"] > 0 or boss.invuln > 0 or not boss.aggro or far > w.jx(a["range"]) or (melee and danger):
			continue
		S["cd"] = a["cooldown"]
		S["pose_t"] = 0.35
		S["pose"] = a.get("pose")
		n.walking = false
		n.running = false
		if a.get("action"):
			w.wardrobe.act(n.id, a["action"], {"duration": 0.35}, "encounter_support")
		# Support contributes damage without interrupting boss tells or farming the hero's on-kill effects.
		var d: float = w.combat.damage(w.combat.attack_of(a["character"]), a["multiplier"], w.combat.enemy_stats(boss)["armor"], 0.0)
		d = w.ailments.foe_takes(boss, d, "physical" if a["kind"] == "shot" else ("eldritch" if melee else "light"), true)
		boss.hp -= d
		boss.flash = 0.12
		_support_trace(n, boss.x, boss.z, boss.y, a["color"], a["width"])
		w.combat.sparks(boss.x, boss.z, boss.y, 6, a["color"])
		if d > 0:
			w.combat.pop(boss.x, boss.z, boss.y + 26, w.num(d), a["color"])
		if boss.hp <= 0:
			w.combat.kill(boss, false)
			break


## A nearby support caster can soften one blow, then must recover. This is light magick, not a Chain ward.
func support_guard(e: E.Enemy, d: float) -> float:
	if d <= 0 or w.enc == null or w.enc["room"] != w.rk or not w.enc["mobs"].has(e) or not w.enc["d"].get("support"):
		return d
	for a in w.enc["d"]["support"]["actors"]:
		var G = a.get("guard")
		if G == null:
			continue
		var n: E.Npc = w.npc(a["npc"])
		if n == null or not w.npcs_here().has(n):
			continue
		var S := _support_state(a)
		if S["guard_cd"] > 0 or sqrt((n.x - w.p.x) ** 2 + (n.z - w.p.z) ** 2) > w.jx(G["range"]):
			continue
		S["guard_cd"] = G["cooldown"]
		S["pose_t"] = 0.5
		S["pose"] = G.get("pose", a.get("pose"))
		n.face = -1 if w.p.x < n.x else 1
		_support_trace(n, w.p.x, w.p.z, w.p.y + 42, "#fff0ae", 7.0)
		w.combat.pop(w.p.x, w.p.z, w.p.y + 80, "Ward", "#fff0ae")
		return maxf(1.0, RB.jsround(d * G["multiplier"]))
	return d


func tick(dt: float) -> void:
	_support_tick(dt)
	for f in tracers:
		f["t"] -= dt
	tracers = tracers.filter(func(f): return f["t"] > 0)
	for k in cooldown:
		if cooldown[k] > 0:
			cooldown[k] -= dt


# ------------------------------------------------------------------ routes
## effect {"route": {begin: [leads], order, hubs, entries} | {finish_hub: true | lead} | {switch: lead}}
func route(v: Dictionary) -> void:
	if v.get("begin"):
		routes = Routes.make(v["begin"], v)
		routes["active"] = w.hero
		routes["entries"] = w.nn(v.get("entries"), {}).duplicate(true)
		for l in routes["entries"]:          # "pockets": the group whose belongings that lead brings from before the routes opened
			var q: Dictionary = routes["entries"][l]
			var r = w.rosters.get(q["pockets"]) if q.get("pockets") else null
			if r:
				q.merge({"inv": w.nn(r.get("inv"), []).duplicate(true), "marks": w.nn(r.get("marks"), 0.0), "earned": w.nn(r.get("earned"), 0.0)}, true)
	elif routes != null and v.get("finish_hub"):
		var who: String = v["finish_hub"] if v["finish_hub"] is String else w.hero
		if Routes.finish_hub(routes, who) and routes["leads"][who]["done"] and who == w.hero:
			routes["leads"][who]["pockets"] = {"inv": w.inv.duplicate(true), "marks": w.marks, "earned": w.earned, "roster": w.roster}
		w.events.hook("route", {"event": "hub"})
	elif routes != null and v.get("switch"):
		if Routes.can_play(routes, v["switch"]) and v["switch"] != w.hero and w.run == null and w.cinema.cine == null and not w.combat.busy():
			switch_to = v["switch"]


## between steps, because it replaces the whole level
func switch_route() -> void:
	var to: String = switch_to
	switch_to = null
	w.cp = {"room": w.rk, "x": w.p.x, "z": w.p.z}
	var now: Dictionary = w.serialize()
	if not routes["leads"][w.hero]["done"]:
		Routes.store(routes, w.hero, now)
	routes["active"] = to
	now["routes"] = routes.duplicate(true)
	var sv = Routes.resume(routes, to, now, w.nn(routes.get("entries"), {}).get(to))
	if sv != null and w.load_game(sv):
		w.fade = 1.0
		w.save_game()
		w.events.hook("route", {"event": "switch", "lead": to})


## once per lead and id: up to the bottom of a level band, never above it; the choices stay with the player
func catch_up(v: Dictionary) -> void:
	var k := "catchup:%s:%s" % [w.hero, v["id"]]
	if w.flags.get(k):
		return
	w.flags[k] = 1
	var ch: Dictionary = w.chars[w.hero]
	var to: float = minf(v["level"], w.c.data["CAMPAIGN"]["level_cap"])
	if ch["level"] >= to:
		return
	ch["pending"] += to - ch["level"]
	ch["level"] = to
	ch["xp"] = 0.0
	w.combat.refresh_stat()
