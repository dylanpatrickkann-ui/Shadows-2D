extends RefCounted
## What a room does to whoever stands in it: ward fields, Mist, traps, breakable objects, pressure plates (design/rules/act2-systems.md).
## All of it is data on the room ("wards", "mist", "hazards", "plates", a prop's "breakable"); enemies and allies add fields of their own.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Rules := preload("res://runtime/statuses.gd")

var w                       ## World
var fields := []            ## {kind: chain|mist, x, z, t, T, r | w, d, owner, attached, suppress, d_: authored data}
var hazards := []           ## {d: authored data, x, z, w, d, live, clock, armed, hit_t, was}
var plates := {}            ## id -> pressed
var visit := 0              ## counts room entries: a trap that sends the hero elsewhere ends the step it was in
var in_ward := false
var ward_t := 0.0
var in_mist := false
var mist_t := 0.0


func _init(world) -> void:
	w = world


func reset() -> void:
	in_ward = false
	ward_t = 0.0
	in_mist = false
	mist_t = 0.0


func _tune(k: String) -> Dictionary:
	return w.c.data["ACT2R"][k]


func rect(a: Dictionary) -> Dictionary:
	return {"x": w.jx(a["x"]), "z": w.jz(a["y"]), "w": w.jx(a["w"]), "d": w.jx(a["h"])}


static func inside(r: Dictionary, x: float, z: float) -> bool:
	return x >= r["x"] and x <= r["x"] + r["w"] and z >= r["z"] and z <= r["z"] + r["d"]


func flag(kind: String, id) -> String:                 ## outcomes that last
	return "a2:%s:%s:%s:%s" % [w.level, w.rk, id, kind]


func room_enter() -> void:
	visit += 1
	fields = []
	hazards = []
	plates = {}
	var D: Dictionary = w.room.data
	for q in w.nn(D.get("wards"), []):
		add_field(q, w.jx(q["pos"]["x"]), w.jz(q["pos"]["y"]))
	for m in w.nn(D.get("mist"), []):
		fields.append(rect(m["area"]).merged({"kind": "mist", "t": INF, "T": INF, "owner": null, "attached": false, "suppress": false, "src": m}))
	for h in w.nn(D.get("hazards"), []):
		hazards.append(rect(h["area"]).merged({"src": h, "live": 0.0, "clock": 0.0, "armed": null, "hit_t": 0.0, "was": false}))


# ------------------------------------------------------------------ fields
func add_field(v: Dictionary, x: float, z: float, owner = null, attached := false) -> void:
	var kind: String = w.nn(v.get("kind"), "chain")
	var T: float = w.nn(v.get("duration_s"), INF)
	fields.append({"kind": kind, "x": x, "z": z, "t": T, "T": T, "r": w.jx(w.nn(v.get("radius"), w.nn(v.get("r"), 90.0))), "owner": owner, "attached": attached,
		"suppress": RB.yes(v["suppress"]) if v.get("suppress") != null else kind == "chain", "src": v})


func effect(v: Dictionary) -> void:                    ## {"ward": {pos, radius, ...}} or {"ward": {"remove": id}}
	if v.get("remove"):
		fields = fields.filter(func(f): return f["src"].get("id") != v["remove"])
	else:
		add_field(v, w.jx(v["pos"]["x"]), w.jz(v["pos"]["y"]))


func drop_owned(e = null) -> void:                     ## the fields of one owner, or of every owner
	fields = fields.filter(func(f): return f["owner"] != e if e != null else f["owner"] == null)


func at(f: Dictionary) -> Array:
	return [f["owner"].x, f["owner"].z] if f["owner"] != null and f["attached"] else [f["x"], f["z"]]


func on(f: Dictionary) -> bool:
	var q: Dictionary = f["src"]
	return f["t"] > 0 and w.cond(q.get("if")) and not (f["owner"] is E.Enemy and (f["owner"].dead or f["owner"].yielded)) and not (q.get("disarm") and RB.yes(w.flags.get(q["disarm"])))


func _far(ax: float, az: float, bx: float, bz: float) -> float:       ## on the floor, depth stretched to match the look
	var dz: float = (az - bz) / w.arts.DS
	return sqrt((ax - bx) ** 2 + dz * dz)


func ward_at(x: float, z: float) -> Variant:
	for f in fields:
		if f["kind"] == "chain" and on(f):
			var q := at(f)
			if _far(x, z, q[0], q[1]) <= f["r"]:
				return f
	return null


## a ward stops shadow magick at its edge; never an ordinary object thrown by telekinesis
func warded(x: float, z: float, dtype) -> bool:
	return dtype == "eldritch" and not fields.is_empty() and ward_at(x, z) != null


func suppressed() -> bool:                             ## the hero's powers are smothered
	if fields.is_empty() or not w.combat.is_warlock(w.hero):
		return false
	var f = ward_at(w.p.x, w.p.z)
	return f != null and f["suppress"]


func mist_at(x: float, z: float) -> Variant:
	for f in fields:
		if f["kind"] == "mist" and on(f) and inside(f, x, z) and ward_at(x, z) == null:
			return f
	return null


func _bind(map: Dictionary, ctx: Dictionary) -> void:  ## refreshed while it stands there, without a message every time
	Rules.apply(w.ailments.table(), map, "bound", {"duration": _tune("ward")["bound_refresh_s"]}, ctx)


func tick_fields(dt: float) -> void:
	var p: E.Hero = w.p
	var mine = ward_at(p.x, p.z)
	for f in fields:
		f["t"] -= dt
		var q: Dictionary = f["src"]
		if f["kind"] == "chain" and on(f):
			var c := at(f)
			for e in w.room.enemies.duplicate():
				if e.dead or not RB.yes(w.nn(w.c.enemy(e.k), {}).get("eldritch")) or _far(e.x, e.z, c[0], c[1]) > f["r"]:
					continue
				_bind(e.status, w.ailments._foe_ctx(e))
				if q.get("beyond_hp_fraction_per_s"):
					f["beat"] = f.get("beat", 0.0) + dt
					if f["beat"] >= 1:
						f["beat"] -= 1
						e.hp -= maxf(1.0, RB.jsround(e.max_hp * q["beyond_hp_fraction_per_s"]))
						if e.hp <= 0:
							w.combat.kill(e)
		if f["kind"] == "mist" and q.get("speed") and on(f):
			_advance(f, dt)
	fields = fields.filter(func(f): return f["t"] > 0)
	if mine != null:
		var fresh := not in_ward
		in_ward = true
		if w.combat.is_warlock(w.hero):
			if mine["suppress"]:
				_bind(w.ailments.hero_map(), w.ailments._hero_ctx())
				if fresh:
					w.say_toast("The Chain smothers it.", 1.8)
					w.events.hook("ward", {"event": "enter"})
			var burn = mine["src"].get("warlock_hp_fraction_per_s")
			if burn:
				ward_t += dt
				if ward_t >= 1:
					ward_t -= 1
					var d := maxf(1.0, RB.jsround(w.stat["max_hp"] * burn))
					p.hp -= d
					w.combat.pop(p.x, p.z, p.y + 70, "-" + w.num(d), "#e8d9a0")
					if p.hp <= 0:
						w.combat.knocked_out()
						return
	elif in_ward:
		in_ward = false
		w.events.hook("ward", {"event": "leave"})
	var m = mist_at(p.x, p.z)
	if (m != null) != in_mist:
		in_mist = m != null
		mist_t = 0.0
		w.events.hook("mist", {"event": "enter" if in_mist else "leave"})
	if m != null and not (w.combat.is_warlock(w.hero) and m["src"].get("affects") != "all"):
		mist_t -= dt
		if mist_t <= 0:
			mist_t = _tune("mist")["status_every_s"]
			w.ailments.apply_all(m["src"]["status"] if m["src"].get("status") else ["dread"], "hero")


## an advancing front grows from its own edge; a ward holds it back
func _advance(f: Dictionary, dt: float) -> void:
	var q: Dictionary = f["src"]
	var dir := -1 if q.get("toward") == "left" else 1
	var edge: float = f["x"] + f["w"] if dir > 0 else f["x"]
	var lim: float = w.jx(q["limit"]) if q.get("limit") != null else (w.room.w if dir > 0 else 0.0)
	var step: float = w.jx(q["speed"]) * dt
	var margin: float = w.jx(_tune("mist")["ward_margin_px"])
	if fields.any(func(o): return o["kind"] == "chain" and on(o) and absf(at(o)[0] - dir * (o["r"] + margin) - edge) <= step * 1.5 + 1):
		return
	if edge < lim if dir > 0 else edge > lim:
		f["w"] += step
		if dir < 0:
			f["x"] -= step


## an order to the Beyond (a story beat, never an ability): creatures without "defies_warlocks" obey
func command(v: Dictionary) -> void:
	for e in w.room.enemies.duplicate():
		if e.dead or e.ai == null or not RB.yes(w.nn(w.c.enemy(e.k), {}).get("eldritch")) or (v.get("target") and e.id != v["target"]):
			continue
		if e.ai.get("defies_warlocks"):
			w.combat._fire(e, "command_refused", {"order": v.get("order")})
			continue
		e.disp_force = null if v.get("order") == "release" else "neutral"
		w.allegiance.update(e)
		if v.get("order") == "retreat" and e.ai["states"].get("flee"):
			w.combat._goto(e, "flee")
		w.combat._fire(e, "warlock_command", {"order": v.get("order")})
	w.events.hook("mist", {"event": "command"})


# ------------------------------------------------------------------ traps
## authored: {id, kind, area, cycle: {period_s, warn_s, active_s, phase_s}} or {trigger: "enter" | "flag:<id>", warn_s, active_s, once, rearm};
## damage_fraction, status, stagger_s, hits: ["hero", "enemies"], disarm: flag, height, re_hit_s, shake, on_trigger, on_spent
func off(h: Dictionary) -> bool:
	var q: Dictionary = h["src"]
	return RB.yes(w.flags.get(q["disarm"] if q.get("disarm") else flag("disarmed", q["id"]))) or (RB.yes(q.get("once")) and RB.yes(w.flags.get(flag("spent", q["id"])))) or not w.cond(q.get("if"))


func eta(h: Dictionary) -> Variant:                               ## seconds until it next hurts: 0 = now, null = nothing coming
	if off(h):
		return null
	var c = h["src"].get("cycle")
	if c:
		var u := fmod(h["clock"] + w.nn(c.get("phase_s"), 0.0), c["period_s"])
		return 0.0 if u < c["active_s"] else c["period_s"] - u
	if h["live"] > 0:
		return 0.0
	return maxf(0.0, h["armed"]) if h["armed"] != null else null


func warns(h: Dictionary) -> bool:
	var e = eta(h)
	return e != null and e > 0 and e <= (h["src"]["cycle"]["warn_s"] if h["src"].get("cycle") else w.nn(h["src"].get("warn_s"), 0.0))


func tick_hazards(dt: float) -> void:
	var p: E.Hero = w.p
	var here := visit
	for h in hazards:
		if off(h):
			h["live"] = 0.0
			h["armed"] = null
			continue
		var q: Dictionary = h["src"]
		var on_it: bool = inside(h, p.x, p.z) and p.y < w.nn(q.get("height"), 40.0)
		var trig: String = w.nn(q.get("trigger"), "")
		h["clock"] += dt
		if h["hit_t"] > 0:
			h["hit_t"] -= dt
		if q.get("cycle"):
			h["live"] = 1.0 if eta(h) == 0 else 0.0
		elif h["live"] > 0:
			h["live"] -= dt
			if h["live"] <= 0:
				h["live"] = 0.0
				if q.get("once"):
					w.flags[flag("spent", q["id"])] = 1
					w.run_effects(q.get("on_spent"))
		elif h["armed"] != null:
			h["armed"] -= dt
			if h["armed"] <= 0:
				h["armed"] = null
				h["live"] = q["active_s"] if q.get("active_s") else 0.3
				w.combat.sparks(h["x"] + h["w"] / 2, h["z"] + h["d"] / 2, 10.0, 14)
				if q.get("shake"):
					w.shake(q["shake"], 0.3)
				w.run_effects(q.get("on_trigger"))
		elif (on_it and (not q.get("rearm") or not h["was"])) if trig == "enter" else (trig.begins_with("flag:") and RB.yes(w.flags.get(trig.substr(5)))):
			h["armed"] = w.nn(q.get("warn_s"), 0.0)
		h["was"] = on_it
		if h["live"] <= 0 or h["hit_t"] > 0:
			continue
		var hits: Array = q["hits"] if q.get("hits") else ["hero"]
		var struck := false
		if on_it and hits.has("hero") and not (p.inv > 0 or (p.dash != null and p.dash["inv"] > 0) or (p.tp != null and p.tp["inv"] > 0)):
			struck = true
			harm(w.nn(q.get("damage_fraction"), 0.0), q.get("status"), q.get("stagger_s"))
			if visit != here:
				return
		if hits.has("enemies"):
			for e in w.room.enemies.duplicate():
				if not e.dead and e.invuln <= 0 and not e.fly and inside(h, e.x, e.z):
					struck = true
					harm_foe(e, w.nn(q.get("damage_fraction"), 0.0), q.get("status"), q.get("stagger_s"))
		if struck:
			h["hit_t"] = w.nn(q.get("re_hit_s"), _tune("hazard")["re_hit_s"])


func harm(share: float, status, stagger) -> void:      ## the hero, by a share of their maximum HP
	var p: E.Hero = w.p
	if share:
		var d: float = w.arts.absorb(w.arts.mitigate(maxf(1.0, RB.jsround(w.stat["max_hp"] * share * w.ailments.hero_mods()["damage_in"]))))[0]
		p.hp -= d
		w.regen_t = 0.0
		w.audio.emit("trap", p)
		if d:
			w.combat.pop(p.x, p.z, p.y + 70, "-" + w.num(d), "#ff7060")
	p.inv = maxf(p.inv, 0.5)
	w.combat.sparks(p.x, p.z, p.y + 30, 8)
	if stagger:
		p.hurt_t = stagger
		p.atk = null
		p.cast = null
		p.kbx = -p.face * 80.0
		p.kbz = 0.0
	if p.hp <= 0:
		w.combat.knocked_out()
		return
	w.ailments.apply_all(status, "hero")


func harm_foe(e: E.Enemy, share: float, status, stagger) -> void:
	if share:
		var d := maxf(1.0, RB.jsround(e.max_hp * share * (0.25 if e.boss else 1.0)))
		e.hp -= d
		e.flash = 0.12
		w.combat.pop(e.x, e.z, e.y + 26, w.num(d), "#ffd060")
	if e.hp <= 0:
		w.combat.kill(e, false)
		return
	if stagger:
		w.combat._stagger(e, stagger)
	w.ailments.apply_all(status, e)


# ------------------------------------------------------------------ breakable objects: {hits, effects, explode: {radius, damage_fraction, status, stagger_s, shake}}
func breakables() -> Array:
	return w.room.props.filter(func(P): return P.data.get("breakable") and not P.hid and (P.cond == null or w.cond(P.cond)))


func smash(P: E.Prop, n := 1) -> void:                 ## broken stays broken
	var B = P.data.get("breakable")
	if not B or P.hid or w.utilities.has("removed", P.id):
		return
	P.brk += n
	w.audio.emit("smash" if P.brk >= w.nn(B.get("hits"), 1) else "hit", [P.cx, P.zf, 0.0])
	w.combat.sparks(P.cx, P.zf, 24.0, 8, "#c8a878")
	if P.brk < (B["hits"] if B.get("hits") else 1):
		return
	w.flags[w.utilities.key("removed", P.id)] = 1
	P.hid = true
	w.utilities._no_block(P)
	w.combat.sparks(P.cx, P.zf, 20.0, 22, "#c8a878")
	w.run_effects(B.get("effects"), P)
	w.events.hook("prop", {"prop": P.id, "event": "broken"})
	var X = B.get("explode")
	if not X:
		return
	w.shake(X["shake"] if X.get("shake") else 5.0, 0.25)
	var p: E.Hero = w.p
	var r: float = w.jx(X["radius"])
	var share: float = w.nn(X.get("damage_fraction"), 0.0)
	if _far(p.x, p.z, P.cx, P.zf) <= r and not (p.inv > 0 or (p.dash != null and p.dash["inv"] > 0)):
		harm(share, X.get("status"), X.get("stagger_s"))
	for e in w.room.enemies.duplicate():
		if not e.dead and e.invuln <= 0 and _far(e.x, e.z, P.cx, P.zf) <= r:
			harm_foe(e, share, X.get("status"), X.get("stagger_s"))
	for q in w.room.props:
		if q != P and not q.hid and q.data.get("breakable") and q.data["breakable"].get("explode") and _far(q.cx, q.zf, P.cx, P.zf) <= r:
			smash(q, 99)


func swing(reach: float, depth := 26.0) -> void:       ## a blow of the hero's
	var p: E.Hero = w.p
	for P in breakables():
		var f: float = (P.cx - p.x) * p.face
		if f > -10 and f < reach + 14 and absf(P.zf - p.z) < depth + 10 and p.y < 50:
			smash(P)


func shot(s: Dictionary) -> bool:                      ## one of the hero's projectiles
	for P in breakables():
		if absf(P.cx - s["x"]) < s["r"] + 18 and absf(P.zf - s["z"]) < s["r"] * 0.7 + 16:
			smash(P)
			s["left"] = 0.0
			return true
	return false


# ------------------------------------------------------------------ pressure plates: held by the hero, a follower or an object put there
func tick_plates() -> void:
	for q in w.nn(w.room.data.get("plates"), []):
		var r := rect(q["area"])
		var down: bool = (inside(r, w.p.x, w.p.z) and w.p.y < 4) \
			or w.room.props.any(func(P): return not P.hid and w.nn(P.data.get("tags"), []).has("telekinesis") and w.utilities.has("placed", P.id) and inside(r, P.cx, P.zf)) \
			or w.npcs_here().any(func(n): return n.follower and inside(r, n.x, n.z))
		if down == plates.get(q["id"], false):
			continue
		plates[q["id"]] = down
		if q.get("latch") and not down:
			continue
		w.run_effects(q.get("on_press") if down else q.get("on_release"))
		w.events.hook("prop", {"prop": q["id"], "event": "pressed" if down else "released"})
