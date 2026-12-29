extends RefCounted
## Statuses on the hero and on enemies, and the one place where damage to an enemy is adjusted (statuses, damage types, exposure,
## barriers, false images). Rules: statuses.gd; numbers: content/rules/status_effects.statuses.json. What is left of a status is saved
## and goes along to the next level; a knockout clears it.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Rules := preload("res://runtime/statuses.gd")

var w                       ## World
var by_hero := {}           ## {character: {status: {t, T, acc, mag}}}
var hero_immune := 0.0      ## seconds left before hard control can take the hero again
var none: Dictionary        ## nothing changed


func _init(world) -> void:
	w = world
	none = Rules.mods({"statuses": {}}, {})


func reset(carry = null) -> void:
	by_hero = held(carry.get("statuses")) if carry else {}
	hero_immune = 0.0


## the statuses worth keeping, as plain data; also what a save may bring back (an unknown status or hero is left out)
func held(m = null) -> Dictionary:
	if m == null:
		return {}
	var o := {}
	for id in m:
		if not w.c.data["CHARS"].has(id):
			continue
		for k in m[id]:
			var s = m[id][k]
			if table()["statuses"].has(k) and s and s["t"] > 0:
				if not o.has(id):
					o[id] = {}
				o[id][k] = {"t": s["t"], "T": w.nn(s.get("T"), s["t"]), "acc": w.nn(s.get("acc"), 0.0), "mag": w.nn(s.get("mag"), 1.0)}
	return o


func table() -> Dictionary:
	return w.c.data["STATUSES"]


func hero_map() -> Dictionary:
	if not by_hero.has(w.hero):
		by_hero[w.hero] = {}
	return by_hero[w.hero]


func _hero_ctx() -> Dictionary:
	return {"warlock": w.combat.is_warlock(w.hero), "mana": w.nn(w.c.data["CHARS"][w.hero].get("max_mana"), 0.0) > 0, "imm": hero_immune}


func _foe_ctx(e: E.Enemy) -> Dictionary:
	var d: Dictionary = w.nn(w.c.enemy(e.k), {})
	return {"warlock": false, "eldritch": RB.yes(d.get("eldritch")), "mechanical": d.get("family") == "construct", "mana": RB.yes(d.get("uses_mana")), "boss": e.boss != null,
		"imm": e.ctl_imm, "resist": func(kind): return w.arts.resist(e, kind), "immune": w.nn(d.get("status_immune"), [])}


func hero_mods() -> Dictionary:
	var m = by_hero.get(w.hero)
	return Rules.mods(table(), m, _hero_ctx()) if m else none


func foe_mods(e: E.Enemy) -> Dictionary:
	return Rules.mods(table(), e.status, _foe_ctx(e)) if not e.status.is_empty() else none


## target: "hero" or an Enemy; v: a status id or {apply, duration, magnitude}
func apply(target, v) -> void:
	var o: Dictionary = v if v is Dictionary else {"apply": v}
	var id: String = o["apply"]
	var d = table()["statuses"].get(id)
	var on_hero: bool = target is String
	if d == null or (on_hero and d.get("owner") and d["owner"] != w.hero):
		return
	if Rules.apply(table(), hero_map() if on_hero else target.status, id, o, _hero_ctx() if on_hero else _foe_ctx(target)) != "":
		return
	var p: E.Hero = w.p
	var x = p if on_hero else target
	w.combat.pop(x.x, x.z, p.y + 92 if on_hero else target.y + 40, d["name"], w.nn(d.get("color"), "#dddddd"))
	if not d.get("no_act"):
		return
	if on_hero:
		p.atk = null
		p.cast = null
		p.channel = null
		p.dash = null
	elif target.ai != null and target.ph != null:
		target.ph = null
		target.atk_id = null
		w.combat._goto(target, target.ai["engage"] if target.ai.get("engage") else target.ai.get("start"))


func apply_all(list, target) -> void:
	for v in (list if list is Array else ([list] if list else [])):
		apply(target, v)


func effect(v) -> void:                       ## {"status": id} or {"status": {apply | cure, target}}
	if not v is Dictionary:
		apply("hero", v)
		return
	var to = "hero"
	if v.get("target") and v["target"] != "hero":
		to = w.combat.enemy_by_id(v["target"])
		if to == null:
			return
	if v.get("cure"):
		Rules.cure(table(), hero_map() if to is String else to.status, {"ids": v["cure"]} if v["cure"] is Array else v["cure"])
	else:
		apply(to, v)


func has(id: String) -> bool:
	return by_hero.get(w.hero, {}).has(id)


func tick(dt: float) -> void:
	var R := table()
	for id in by_hero:                  # out of control: only the clock runs
		if id != w.hero:
			Rules.tick(R, by_hero[id], dt, {"warlock": w.combat.is_warlock(id), "mana": w.nn(w.c.data["CHARS"][id].get("max_mana"), 0.0) > 0}, {})
	var hard := func(id): return w.nn(R["statuses"][id].get("tags"), []).has("hard_control")
	if hero_immune > 0:
		hero_immune -= dt
	var p: E.Hero = w.p
	var m: Dictionary = by_hero.get(w.hero, {})
	if not m.is_empty():
		var down := [false]
		Rules.tick(R, m, dt, _hero_ctx(), {
			"dot": func(id, f):
				var d: float = maxf(1.0, RB.jsround(w.stat["max_hp"] * f))
				p.hp -= d
				w.regen_t = 0.0
				w.combat.pop(p.x, p.z, p.y + 70, "-" + w.num(d), R["statuses"][id]["color"])
				down[0] = down[0] or p.hp <= 0,
			"heal": func(f): p.hp = minf(w.stat["max_hp"], p.hp + w.stat["max_hp"] * f),
			"sanity": func(v): w.arts.sanity_change(w.hero, v),
			"mana": func(f):
				var q: Dictionary = w.chars[w.hero]
				q["mana"] = maxf(0.0, q["mana"] - w.nn(w.c.data["CHARS"][w.hero].get("max_mana"), 0.0) * f),
			"expired": func(id):
				if hard.call(id):
					hero_immune = R["post_control_immunity_s"]})
		if down[0]:
			w.combat.knocked_out()
	if w.arts.freeze != null:           # enemies' timers and periodic damage wait for the thaw
		return
	for e in w.room.enemies.duplicate():
		if e.ctl_imm > 0:
			e.ctl_imm -= dt
		if e.dead or e.status.is_empty():
			continue
		Rules.tick(R, e.status, dt, _foe_ctx(e), {
			"dot": func(id, f):
				if e.dead or e.yielded:
					return
				var d: float = maxf(1.0, RB.jsround(e.max_hp * f))
				e.hp -= d
				w.combat.pop(e.x, e.z, e.y + 26, w.num(d), R["statuses"][id]["color"])
				if e.hp <= 0:
					w.combat.kill(e),
			"heal": func(f): e.hp = minf(e.max_hp, e.hp + e.max_hp * f),
			"expired": func(id):
				if hard.call(id):
					e.ctl_imm = R["post_control_immunity_s"]})


## what a hit of d really takes from an enemy. ally: someone other than the hero struck, so the hero's own statuses don't count.
func foe_takes(e: E.Enemy, d: float, dtype: String, ally := false) -> float:
	if not d:
		return d
	if e.illusion:
		e.hp = 0.0
		e.dead = true
		e.dead_t = 1.4
		e.gone = true
		w.combat.sparks(e.x, e.z, e.y + 20, 14, "#5a4a78")
		w.combat._fire(e.illusion_of if e.illusion_of != null else e, "illusion_broken")
		return 0.0
	if not ally:
		var M := hero_mods()
		d *= M["damage_out"]
		if dtype == "physical":
			d *= M["physical_out"]
		else:
			d *= M["magic_out"]
			if dtype == "eldritch":
				d *= M["eldritch_out"]
	var F := foe_mods(e)
	d *= F["damage_in"]
	if dtype == "eldritch":
		d *= F["eldritch_in"]
	var q = w.nn(w.c.enemy(e.k), {}).get("damage_types")
	if q and q.get(dtype) != null:
		d *= q[dtype]
	if e.expose > 1:
		d *= e.expose
	d = maxf(1.0, RB.jsround(d))
	if dtype == "light":
		w.combat._fire(e, "hurt_light")
	if e.absorb != null and e.absorb["hp"] > 0:
		var a: float = minf(e.absorb["hp"], d)
		e.absorb["hp"] -= a
		d -= a
		w.combat.pop(e.x, e.z, e.y + 44, "(%s)" % w.num(RB.jsround(a)), "#a9c4dc")
		if e.absorb["hp"] <= 0:
			e.absorb = null
			w.combat.sparks(e.x, e.z, e.y + 20, 16, "#cfe2ff")
			w.combat._fire(e, "barrier_broken")
	return d


## timed support effects of one enemy, before its own update; false while it can't act
func before_update(e: E.Enemy, dt: float) -> bool:
	if e.absorb != null:
		e.absorb["t"] -= dt
		if e.absorb["t"] <= 0:
			e.absorb = null
	if e.rally != null:
		e.rally["t"] -= dt
		if e.rally["t"] <= 0:
			e.rally = null
	if e.illusion and not e.dead:
		e.ill_t -= dt
		if e.ill_t <= 0:
			e.dead = true
			e.dead_t = 9.0
			e.gone = true
	return not foe_mods(e)["no_act"]
