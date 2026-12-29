extends RefCounted
## Enemy vocabulary beyond the basic set of combat.gd: allegiance, guard, vanish, support, statuses, barriers, false images, flight
## (design/rules/enemy-ai.md). combat.gd asks here for any name it does not know; an archetype composes these in content/ai/ and
## content/enemies/, so a new archetype needs no code. Add a name here and in support.gd in the same change.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const UNKNOWN := -1

var w                       ## World
var c                       ## Combat


func _init(combat) -> void:
	c = combat
	w = combat.w


# ------------------------------------------------------------------ conditions: 1 holds, 0 does not, UNKNOWN is not ours
func cond(e: E.Enemy, k: String, v) -> int:
	match k:
		"hero_warlock": return int(c.is_warlock(w.hero) == RB.yes(v))
		"provoked": return int((e.provoked_by != "") == RB.yes(v))
		"provoked_by": return int(e.provoked_by == v)
		"disposition": return int((e.disp if e.disp else "hostile") == v)
		"hidden": return int(e.hidden == RB.yes(v))
		"guarding": return int(guarding(e) == RB.yes(v))
		"airborne": return int(e.fly == RB.yes(v))
		"target_is": return int((w.allegiance.proxy["type"] if w.allegiance.proxy != null else "hero") == v)
		"ally_hp_below": return int(c._allies(e).any(func(o): return o.hp < o.max_hp * v))
		"has_status": return int(e.status.has(v))
		"player_status": return int(w.ailments.has(v))
		"has_barrier": return int((e.absorb != null and e.absorb["hp"] > 0) == RB.yes(v))
		"in_ward": return int((w.terrain.ward_at(e.x, e.z) != null) == RB.yes(v))
		"player_in_ward": return int((w.terrain.ward_at(w.p.x, w.p.z) != null) == RB.yes(v))
		"has_ward": return int(w.terrain.fields.any(func(f): return f["owner"] == e) == RB.yes(v))
		"foreseen": return int(w.arts.precognition() == RB.yes(v))
		"relation_to_hero": return int(w.allegiance.to_hero(e) == v)
	return UNKNOWN


# ------------------------------------------------------------------ movement: false when the type is not ours
func move(e: E.Enemy, m: Dictionary, dt: float) -> bool:
	var p: E.Hero = w.p
	match m["type"]:
		"flee":             # with leave (the default) it runs off the edge of the room and out of the fight
			var s: int = w.sgn(e.x - p.x)
			var dir: int = s if s else (e.face if e.face else 1)
			var sp: float = c._spd(e, m, 170.0)
			var out: bool = not (m.get("leave") is bool and m["leave"] == false)
			e.face = dir
			if out:
				e.x0 = -140.0
				e.x1 = w.room.w + 140
			c._move_by(e, dir * sp * dt, w.sgn(e.z - p.z if e.z != p.z else 1.0) * sp * dt * 0.15)
			if out and not e.fled and (e.x < -70 or e.x > w.room.w + 70):
				e.fled = true
				c._fire(e, "fled")
				if not e.dead:
					c._act(e, "leave", true)
		"follow":           # trails the hero on the side away from where they face; catches up at once when left far behind
			var r: float = w.nn(m.get("range"), 70.0)
			var tx: float = p.x - p.face * r
			var tz: float = p.z + (fmod(e.seed_ * 7, 1.0) - 0.5) * w.nn(m.get("spread"), 40.0)
			var d := sqrt((tx - e.x) ** 2 + (tz - e.z) ** 2)
			if d > w.nn(m.get("leash"), 700.0):
				e.x = tx
				e.z = tz
			elif d > r * 0.4:
				c._step_to(e, tx, tz, c._spd(e, m, 210.0 if d > r * 2 else 110.0), dt)
				var s: int = w.sgn(tx - e.x)
				e.face = s if s else e.face
			else:
				e.face = c._toward(e)
		"orbit":
			e.orb = (e.orb if e.orb != null else e.seed_) + dt * w.nn(m.get("rate"), 0.7)
			var r: float = w.nn(m.get("range"), 170.0)
			c._step_to(e, p.x + cos(e.orb) * r, maxf(w.room.zr[0], minf(w.room.zr[1], p.z + sin(e.orb) * w.nn(m.get("depth"), 36.0))), c._spd(e, m, 120.0), dt)
		"shield_line":      # between the ally it protects (spawn id in "ally", else the nearest) and its target
			var L: Array = c._allies(e)
			var o = null
			for q in L:
				if q.id != null and q.id == m.get("ally"):
					o = q
					break
			if o == null and not L.is_empty():
				o = w.arts._sorted(L, func(a): return sqrt((a.x - e.x) ** 2 + (a.z - e.z) ** 2))[0]
			if o == null:
				c._move(e, m.merged({"type": "approach"}, true), dt)
				return true
			var k: float = w.nn(m.get("at"), 0.4)
			c._step_to(e, o.x + (p.x - o.x) * k, o.z + (p.z - o.z) * k, c._spd(e, m, 90.0), dt)
		"to_ward":          # back to the middle of its own ward
			for f in w.terrain.fields:
				if f["owner"] == e and not f["attached"]:
					c._step_to(e, f["x"], f["z"], c._spd(e, m, 90.0), dt)
					return true
			c._move(e, m.merged({"type": "approach"}, true), dt)
		_:
			return false
	return true


# ------------------------------------------------------------------ actions: false when the name is not ours
func act(e: E.Enemy, k: String, v) -> bool:
	match k:
		"disposition":
			e.disp_force = v if v else null
			w.allegiance.update(e)
		"guard":
			e.guard_on = RB.yes(v)
			if not e.guard_on:
				e.guard_hits = 0
		"hide":
			e.hidden = true
			e.ph = null
			e.atk_id = null
			e.invuln = maxf(e.invuln, 1e6)
			c.sparks(e.x, e.z, e.y + 16, 10, v["color"] if v is Dictionary and v.get("color") else "#2a1838")
			c._fire(e, "hidden")
		"emerge":
			emerge(e, v)
		"buff":             # kept for tools; no rule reads it in either engine
			e.buffs.append(v)
		"status": w.ailments.apply("hero", v)
		"self_status": w.ailments.apply(e, v)
		"ward":
			if v is bool and v == false:
				w.terrain.drop_owned(e)
			else:
				var a = c._anchor(e, v["at"] if v.get("at") else "self")
				if a == null:
					a = {"x": e.x, "z": e.z}
				w.terrain.add_field(v, a["x"], a["z"], e, RB.yes(v.get("attached")))
		"expose": e.expose = float(v) if not v is bool and v else 1.0
		"barrier": _barrier(e, v)
		"shield_ally":
			for o in _support(e, v):
				_barrier(o, v)
		"heal_ally":
			for o in _support(e, v):
				o.hp = minf(o.max_hp, o.hp + o.max_hp * w.nn(v.get("fraction"), 0.1))
		"rally":
			for o in _support(e, v, true):
				o.rally = {"t": w.nn(v.get("duration_s"), 6.0), "speed": w.nn(v.get("speed_mult"), 1.15), "rate": w.nn(v.get("rate_mult"), 1.3)}
				c._fire(o, "rallied")
		"order":
			for o in _support(e, v, true):
				c._fire(o, "order", {"order": v.get("order")})
		"fly":
			e.fly = not (v is bool and v == false)
			var h = v.get("hover_y") if v is Dictionary else null
			e.ty = w.nn(h, w.nn(e.ai.get("hover_y"), 70.0)) if e.fly else w.nn(e.ai.get("center_y"), 36.0)
			c._fire(e, "took_off" if e.fly else "landed")
		"illusions": _illusions(e, v if v is Dictionary else {})
		"end_illusions":
			if not e.illusion:
				for o in w.room.enemies:
					if o.illusion_of == e and not o.dead:
						o.dead = true
						o.dead_t = 9.0
						o.gone = true
		_:
			return false
	return true


func _barrier(o: E.Enemy, v: Dictionary) -> void:
	var hp: float = o.max_hp * w.nn(v.get("hp_fraction"), 0.15)
	o.absorb = {"hp": hp, "max": hp, "t": w.nn(v.get("duration_s"), 6.0)}


func _support(e: E.Enemy, v: Dictionary, all := false) -> Array:       ## allies in reach, the weakest first
	var L: Array = c._allies(e).filter(func(o): return sqrt((o.x - e.x) ** 2 + (o.z - e.z) ** 2) <= w.nn(v.get("range"), 400.0) and not o.illusion and (not v.get("ally") or o.id == v["ally"]))
	L = w.arts._sorted(L, func(o): return o.hp / o.max_hp)
	return L if all or v.get("all") else L.slice(0, int(v["count"]) if v.get("count") else 1)


func _illusions(e: E.Enemy, v: Dictionary) -> void:
	if e.illusion:
		return
	for i in int(w.nn(v.get("count"), 2)):
		var m := E.Enemy.new()
		m.k = e.k
		m.sx = e.x + (1 if i % 2 else -1) * w.nn(v.get("spread"), 90.0) * (1 + (i >> 1))
		m.sz = e.z + (18 if i % 2 else -18)
		m.x1 = w.room.w - 30
		c.init_enemy(m, e.spawn_cfg.merged({"boss": null, "start_state": null}, true))
		m.illusion = true
		m.illusion_of = e
		m.hp = 1.0
		m.max_hp = 1.0
		m.boss = null
		m.ill_t = w.nn(v.get("duration_s"), 5.0)
		c._clamp(m)
		w.room.enemies.append(m)
		c._aggro(m)


# ------------------------------------------------------------------ guard: ai.guard {states, arc, reduce, break_after, break_state, reset_s, bypass}
func guarding(e: E.Enemy) -> bool:
	var G = e.ai.get("guard") if e.ai != null else null
	if not G or e.dead or e.yielded:
		return false
	return e.guard_on or (e.ph == null and w.nn(G.get("states"), []).has(e.st))


func guarded(e: E.Enemy, d: float, from_x: float, dtype) -> float:
	if not guarding(e):
		return d
	var G: Dictionary = e.ai["guard"]
	if (dtype and w.nn(G.get("bypass"), []).has(dtype)) or (G.get("arc") != "all" and w.sgn(from_x - e.x) != e.face):
		return d
	if w.t - e.guard_last > w.nn(G.get("reset_s"), 2.5):
		e.guard_hits = 0
	e.guard_last = w.t
	e.guard_hits += 1
	var k := RB.jsround(d * (1 - w.nn(G.get("reduce"), 0.75)))
	c.pop(e.x, e.z, e.y + 44, "Guard", "#a9c4dc")
	c.sparks(e.x + e.face * 10, e.z, e.y + 10, 5, "#cfe2ff")
	c._fire(e, "guarded")
	if G.get("break_after") and e.guard_hits >= G["break_after"] and not e.dead:
		e.guard_hits = 0
		e.guard_on = false
		c._fire(e, "guard_break")
		if G.get("break_state") and e.ai["states"].has(G["break_state"]):
			c._goto(e, G["break_state"])
	return k


# ------------------------------------------------------------------ vanish and emerge: a cue shows the exit point first
func emerge(e: E.Enemy, v) -> void:
	var o: Dictionary = v if v is Dictionary else {}
	var at = o["at"] if o.get("at") else (o["to"] if o.get("to") else (v if v is String and v else "behind_player"))
	var a = c._anchor(e, at)
	if a == null:
		a = {"x": e.x, "z": e.z}
	var T: float = w.nn(o.get("warn"), 0.7)
	e.emerge = {"x": a["x"], "z": a["z"], "t": T, "T": T, "col": o["color"] if o.get("color") else "#3a1848"}


func emerge_now(e: E.Enemy) -> void:
	var m: Dictionary = e.emerge
	e.emerge = null
	e.x = m["x"]
	e.z = m["z"]
	c._clamp(e)
	e.hidden = false
	e.invuln = 0.0
	e.face = c._toward(e)
	c.sparks(e.x, e.z, e.y + 16, 12, m["col"])
	c._fire(e, "emerged")
