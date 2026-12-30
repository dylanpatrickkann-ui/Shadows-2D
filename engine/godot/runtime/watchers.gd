extends RefCounted
## People who watch a room (room "stealth"), and taking one of them out without killing (design/rules/act2-systems.md "Stealth", "Restraint").
## room.stealth: {watchers: [{ref: "npc:<id>" | "enemy:<id>", range, slope, suspicion_s, recovery_s, turn_s, patrol: [x0, x1, speed]}],
## hide: [areas], on_spotted: [effects], reset, only: "magick"}. With `only` they do not mind him being there, just things that move by themselves. The Level 6 guard and lockpicking are older and live in stealth.gd.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Sight := preload("res://runtime/stealth.gd")

var w                       ## World
var watch := {}             ## ref -> {v: suspicion 0..1, t, cool, sees}
var hold = null             ## the restraint in progress {o, t, late}


func _init(world) -> void:
	w = world


func _tune(k: String) -> Dictionary:
	return w.c.data["ACT2R"][k]


func data() -> Dictionary:
	return w.nn(w.room.data.get("stealth"), {})


func room_enter() -> void:
	watch = {}
	hold = null
	for n in w.room.npcs:       # someone restrained earlier stays that way after a save is loaded
		if n.data.get("restrain") and w.utilities.has("restrained", n.id):
			n.restrained = true


func who(q: Dictionary) -> Variant:                               ## the watcher, while able to watch
	var id: String = q["ref"].get_slice(":", 1)
	if q["ref"].begins_with("npc:"):
		for n in w.npcs_here():
			if n.id == id:
				return n if not n.restrained else null
		return null
	var e = w.combat.enemy_by_id(id)
	return e if e != null and not e.dead and not e.yielded else null


func hidden() -> bool:
	return w.p.dash == null and w.p.atk == null and w.p.cast == null and w.nn(data().get("hide"), []).any(func(h): return w.terrain.inside(w.terrain.rect(h), w.p.x, w.p.z))


func _sees(o, q: Dictionary) -> bool:
	var C := _tune("stealth")
	var dx: float = w.p.x - o.x
	var dz: float = w.p.z - o.z
	var d := sqrt(dx * dx + dz * dz)
	if d < w.jx(C["close_px"]) and dx * o.face >= 0:
		return true
	if hidden():
		return false
	return dx * o.face > 0 and absf(dz) < absf(dx) * w.nn(q.get("slope"), C["arc_slope"]) and d < w.jx(w.nn(q.get("range"), C["range"])) \
		and not w.solids().any(func(b): return b.h >= 40 and Sight._crosses(o.x, o.z, dx, dz, b))


func _state(ref: String) -> Dictionary:
	if not watch.has(ref):
		watch[ref] = {"v": 0.0, "t": 0.0, "cool": 0.0, "sees": false}
	return watch[ref]


## magick is about to be worked in front of somebody who must not see it. true: it was seen, and nothing comes of it
func notice() -> bool:
	if data().get("only") != "magick":
		return false
	for q in w.nn(data().get("watchers"), []):
		var o = who(q)
		if o != null and _sees(o, q):
			_spotted(q, o)
			return true
	return false


func tick(dt: float) -> void:
	var D := data()
	var C := _tune("stealth")
	for q in w.nn(D.get("watchers"), []):
		var o = who(q)
		var st := _state(q["ref"])
		if o == null:
			st["v"] = 0.0
			continue
		st["t"] += dt
		if st["cool"] > 0:
			st["cool"] -= dt
		var calm: bool = D.get("only") == "magick"
		if q.get("turn_s") and st["t"] >= q["turn_s"] and (st["v"] <= 0 or calm):
			st["t"] = 0.0
			o.face = -o.face
		if q.get("patrol"):
			var go: bool = st["v"] <= 0.3
			if o is E.Npc:
				o.walking = go
			if go:
				var a: float = w.jx(q["patrol"][0])
				var b: float = w.jx(q["patrol"][1])
				o.x += o.face * w.jx(q["patrol"][2] if q["patrol"].size() > 2 and q["patrol"][2] else 40.0) * dt
				if o.x >= b:
					o.x = b
					o.face = -1
				elif o.x <= a:
					o.x = a
					o.face = 1
		st["sees"] = _sees(o, q)
		if calm:
			st["v"] = 0.6 if st["sees"] else 0.0        # the sign over his head: he would see it
			continue
		st["v"] = clampf(st["v"] + (dt / w.nn(q.get("suspicion_s"), C["suspicion_s"]) if st["sees"] else -dt / w.nn(q.get("recovery_s"), C["recovery_s"])), 0.0, 1.0)
		if st["v"] < 1 or st["cool"] > 0:
			continue
		_spotted(q, o)
		if D.get("reset"):
			return


func _spotted(q: Dictionary, o) -> void:
	var D := data()
	_state(q["ref"])["cool"] = _tune("stealth")["alert_hold_s"]
	hold = null
	w.events.hook("stealth", {"event": "spotted", "watcher": q["ref"]})
	if o is E.Enemy and o.ai != null:
		o.disp_force = "hostile"
		w.allegiance.update(o)
		w.combat._aggro(o)
	w.run_effects(D.get("on_spotted"))
	if D.get("reset"):
		for k in watch:
			watch[k]["v"] = 0.0
		w.p.x = w.p.spawn["x"]
		w.p.z = w.p.spawn["z"]
		w.p.vx = 0.0
		w.p.vz = 0.0
		w.snap_cam()
		w.audio.emit("spotted")
		w.say_toast("Spotted. Back to the way in.", 2.2)


# ------------------------------------------------------------------ restraint: from behind, unseen, hold utility; let go between hold_s and limit_s. It never kills.
static func config(o) -> Dictionary:
	var q = o.data.get("restrain") if o is E.Npc else o.spawn_cfg.get("restrain")
	return q if q is Dictionary else {}


func _behind(o) -> bool:
	return absf(o.x - w.p.x) < w.jx(_tune("restrain")["reach_px"]) and absf(o.z - w.p.z) < 22 and (w.p.x - o.x) * o.face < 0


func target() -> Variant:
	if not _tune("restrain")["owners"].has(w.hero) or w.dis.has("restrain") or w.p.y > 8:
		return null
	for n in w.npcs_here():
		if n.data.get("restrain") and not n.restrained and _behind(n) and not w.utilities.has("restrained", n.id):
			return n
	for e in w.room.enemies:
		if e.spawn_cfg and e.spawn_cfg.get("restrain") and not e.dead and not e.yielded and not e.aggro and _behind(e):
			return e
	return null


func start() -> bool:
	if hold != null or w.combat.busy():
		return false
	var o = target()
	if o == null:
		return false
	hold = {"o": o, "t": 0.0, "late": false}
	w.p.vx = 0.0
	w.p.vz = 0.0
	var s: int = w.sgn(o.x - w.p.x)
	w.p.face = s if s else w.p.face
	return true


func limits() -> Array:                                ## [earliest, latest] moment to let go
	var q := config(hold["o"])
	return [w.nn(q.get("hold_s"), _tune("restrain")["hold_s"]), w.nn(q.get("limit_s"), _tune("restrain")["limit_s"])]


func tick_hold(dt: float) -> void:
	if hold == null:
		return
	if w.p.hurt_t > 0 or w.p.dash != null:
		_let_go(false)
		return
	hold["t"] += dt
	var L := limits()
	if hold["t"] >= L[1]:
		hold["late"] = true
		_let_go(true)
	elif not w.keys.get("utility"):
		_let_go(hold["t"] >= L[0])


func _let_go(ok: bool) -> void:
	var o = hold["o"]
	var late: bool = hold["late"]
	hold = null
	if not ok:
		w.say_toast("He breaks free.", 1.4)
		for q in w.nn(data().get("watchers"), []):
			if who(q) == o:
				_state(q["ref"])["v"] = 1.0
		if o is E.Enemy and o.ai != null:
			w.combat._aggro(o)
		w.events.hook("restrain", {"target": o.id, "event": "escaped"})
		return
	if o is E.Enemy:
		o.dead = true
		o.dead_t = 0.0
		o.spared = w.combat.spares(o)
		o.kill_credited = true
	else:
		o.restrained = true
		o.walking = false
		w.flags[w.utilities.key("restrained", o.id)] = 1
	var q := config(o)
	w.run_effects(q.get("effects"))
	if late:
		w.run_effects(q.get("on_late"))
	w.events.hook("restrain", {"target": o.id, "event": "late" if late else "released"})
