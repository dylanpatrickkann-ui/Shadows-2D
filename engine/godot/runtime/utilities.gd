extends RefCounted
## The innate utility of each character (design/rules/utilities-alpha.md): one key, what is near decides. Telekinesis, strength, theft,
## sketch sites and looking at things live here; what stops the world to be played (telepathy, charm, puzzles, scrying) is in popups.gd.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")

var w
var flights := []
var mash := {}              ## how far a barrier has given way; it recovers


func key(kind: String, id) -> String:
	return "utility:%s:%s:%s:%s" % [w.level, w.rk, id, kind]


func has(kind: String, id) -> bool:
	return RB.yes(w.flags.get(key(kind, id)))


func room_enter() -> void:
	flights = []
	for P in w.room.props:
		var tk = _tk(P)
		if has("removed", P.id):
			P.hid = true
			_no_block(P)
		elif tk and tk.get("placement") and has("placed", P.id):
			var a = w.prop(tk["target"])
			if a:
				P.cx = a.cx
				P.zf = a.zf
				P.wy = RB.FT + P.zf
				P.elev = a.elev
				_no_block(P)


func _tk(P: E.Prop):
	return P.data.get("telekinesis")


func _no_block(P: E.Prop) -> void:
	w.room.blocks = w.room.blocks.filter(func(b): return b.prop != P)


func _closest() -> E.Prop:
	var reach: float = w.c.data["UTILITIES"]["telekinesis"]["tuning"]["range_px"] * RB.K
	var best: E.Prop = null
	var bd := reach
	for P in w.room.props:
		var tk = _tk(P)
		if not tk or not w.nn(P.data.get("tags"), []).has("telekinesis") or P.hid or (P.cond != null and not w.cond(P.cond)) or P.top != null or has("removed", P.id) or has("placed", P.id):
			continue
		if tk.get("activate") and not tk.get("repeat") and has("activated", P.id):
			continue
		if flights.any(func(f): return f["prop"] == P):
			continue
		var d := sqrt((P.cx - w.p.x) ** 2 + (P.zf - w.p.z) ** 2)
		if d < bd or (best == null and d <= bd):
			bd = d
			best = P
	return best


## the utility key: what it does depends on who is in control and what is near
func use() -> bool:
	var p: E.Hero = w.p
	if w.stealth.lock != null or w.menu.is_open or p.atk != null or p.cast != null or p.dash != null or p.hurt_t > 0:
		return false
	var free: bool = w.dlg.is_empty()
	if free and w.watchers.start():
		return true
	var Y = w.popups.scry_prop() if free else null
	if Y != null:
		return w.popups.scry(Y)
	var n = _person() if free else w.talk_npc
	if w.combat.is_warlock(w.hero):
		if n != null and n.data.get("telepathy"):
			return apply("telepathy", n)
		var P = _authored("sketch") if free and w.hero == "evan" else null
		if P != null:
			return _draw_at(P)
		return free and apply("telekinesis", _closest())
	match w.hero:
		"gretta": return free and apply("strength_utility", _heavy())
		"tulio": return n != null and n.data.get("charm") != null and apply("charm", n)
		"emera": return free and apply("repair", _authored("repair"))
		"sophetia": return free and apply("arcane", _authored("arcane"))
		"veraken": return apply("steal", n if n != null and n.data.get("steal") and not has("stolen", n.id) else _authored("steal"))
		"rose": return w.at_door != null and apply("lockpick", w.at_door)
	return false


## one utility on one target, when this character has it, has learned it and may use it now
func apply(id: String, target) -> bool:
	var q: Dictionary = w.c.data["CHARS"][w.hero]
	if not w.nn(q.get("utilities"), []).has(id) or w.popups.open != null or w.run != null or w.p.hp <= 0 or RB.yes(w.chars[w.hero]["ko"]):
		return false
	if w.combat.is_warlock(w.hero) and (w.arts.blocked() or not w.arts.is_open(w.hero)):
		return false
	var need = w.nn(q.get("utility_requires"), {}).get(id)
	if need and not RB.yes(w.flags.get(need)):
		return false
	var ok := false
	match id:
		"telekinesis": ok = _telekinesis(target)
		"telepathy": ok = w.popups.telepathy(target)
		"charm": ok = w.popups.charm(target)
		"repair": ok = w.popups.repair(target)
		"arcane": ok = w.popups.arcane(target)
		"steal": ok = _steal(target)
		"strength_utility": ok = _strike_open(target)
		"lockpick": ok = w.stealth.start_lockpick(target)
	if ok:
		w.events.hook("utility", {"utility": id})
	return ok


# ------------------------------------------------------------------ who and what is in reach
## someone whose mind a warlock failed to read: neither warlock gets another word out of them
func refuses(n: E.Npc) -> bool:
	return w.combat.is_warlock(w.hero) and has("mind_failed", n.id)


func _person() -> Variant:
	var L: Array = w.npcs_here().filter(func(n): return n.id != w.stealth.guard_id() and w.near_npc(n))
	L = w.arts._sorted(L, func(n): return sqrt((n.x - w.p.x) ** 2 + (n.z - w.p.z) ** 2))
	return L[0] if not L.is_empty() else null


func _spot(P: E.Prop) -> Array:                        ## where one stands to reach it: something on a table is at the table
	if P.top != null:
		var B = w.prop(P.top["of"])
		if B != null:
			return [B.cx + P.top["dx"], B.zf]
	return [P.cx, P.zf]


func _reach(P: E.Prop) -> float:
	var at := _spot(P)
	return sqrt((at[0] - w.p.x) ** 2 + (at[1] - w.p.z) ** 2)


func _in_reach(P: E.Prop) -> bool:
	return not P.hid and (P.cond == null or w.cond(P.cond)) and not has("removed", P.id) and _reach(P) < 80 * w.K and w.p.y < 40


## the nearest object made for this use (a prop's "repair", "arcane", "steal", "sketch", "examine")
func _authored(kind: String) -> Variant:
	var L: Array = w.room.props.filter(func(P): return P.data.get(kind) and _in_reach(P))
	L = w.arts._sorted(L, _reach)
	return L[0] if not L.is_empty() else null


## E on something worth a look; true when there was something to say
func examine() -> bool:
	var L: Array = w.room.props.filter(func(P): return P.data.get("examine") and _in_reach(P))
	if L.is_empty():
		return false
	var P: E.Prop = w.arts._sorted(L, func(q): return sqrt((q.cx - w.p.x) ** 2 + (q.zf - w.p.z) ** 2))[0]
	var s: String = P.data["examine"]
	if P.data.get("repair") and has("repaired", P.id):
		s = "The machinery is working."
	elif P.data.get("arcane") and has("arcane_done", P.id):
		s = "The inscription is complete."
	w.dlg.append({"who": w.hero_name(), "s": s})
	return true


## what the utility key would do to something near: [[words, x, z]]
func offers() -> Array:
	if w.run != null or w.popups.open != null:
		return []
	var out := []
	var q = {"emera": ["repair", "repaired", "Repair"], "sophetia": ["arcane", "arcane_done", "Interpret"], "veraken": ["steal", "stolen", "Steal"]}.get(w.hero)
	var P = _authored(q[0]) if q else null
	if P != null and not has(q[1], P.id):
		out.append(["{key:utility} · " + q[2], _spot(P)[0], _spot(P)[1]])
	if w.hero == "veraken":
		var n = _person()
		if n != null and n.data.get("steal") and not has("stolen", n.id):
			out.append(["{key:utility} · Steal", n.x, n.z])
	if w.hero == "gretta":
		var H = _heavy()
		if H != null:
			out.append(["Tap {key:utility} repeatedly" if H.data["strength"].get("mode") == "mash" else "Walk against to push", H.cx, H.zf])
	return out


func _take_away(P: E.Prop) -> void:
	w.flags[key("removed", P.id)] = 1
	P.hid = true
	_no_block(P)


# ------------------------------------------------------------------ Veraken: only what is made to be taken; it stays gone
func _steal(o) -> bool:
	if o == null or not o.data.get("steal") or has("stolen", o.id) or not (_in_reach(o) if o is E.Prop else w.near_npc(o)):
		return false
	var it = w.c.data["ITEMS"].get(o.data["steal"]["item"])
	if it == null:
		return false
	w.flags[key("stolen", o.id)] = 1
	if o is E.Prop:
		_take_away(o)
	w.add_item(o.data["steal"]["item"], it["name"], it.get("description"), key("loot", o.id))
	w.run_effects(o.data["steal"].get("effects"))
	return true


# ------------------------------------------------------------------ Evan: a drawing that becomes solid where the story left room for it
func _draw_at(P: E.Prop) -> bool:
	var q: Dictionary = P.data["sketch"]
	var need: String = q["requires"] if q.get("requires") else ("evan_sketch_platform" if q.get("construct") in ["platform", "bridge", "steps"] else "evan_sketch_creation")
	if not w.arts.knows(w.hero, need):
		w.say_toast("Evan can't draw that yet.", 1.6)
		return false
	if w.arts.blocked():
		w.arts._tip()
		return false
	if has("sketched", P.id):
		w.say_toast("Already drawn.", 1.2)
		return false
	var a: Dictionary = w.arts.AB[need]
	var cost: float = w.nn(w.nn(a.get("cost"), {}).get("sanity"), 0.0) * w.arts.cost_scale(a, "sanity", w.hero)
	if cost:
		w.arts.sanity_change(w.hero, -cost, "self")
	w.flags[key("sketched", P.id)] = 1
	w.p.pose = w.make_pose({"name": "sketch", "once": true})
	w.combat.sparks(P.cx, P.zf, 30.0, 14, "#cfcfcf")
	w.run_effects(q.get("effects"), P)
	return true


# ------------------------------------------------------------------ Gretta: "push" moves while she walks against it, "mash" gives way to repeated presses
func _heavy() -> Variant:
	var T: Dictionary = w.c.data["UTILITIES"]["strength_utility"]["tuning"]
	var far := func(P): return sqrt((P.cx - w.p.x) ** 2 + (P.zf - w.p.z) ** 2)
	var L: Array = w.room.props.filter(func(P): return P.data.get("strength") and not P.hid and (P.cond == null or w.cond(P.cond)) and not has("removed", P.id) and P.top == null and far.call(P) <= w.nn(T.get("range_px"), 80.0) * w.K)
	L = w.arts._sorted(L, far)
	return L[0] if not L.is_empty() else null


func _strike_open(P) -> bool:
	if not w.dlg.is_empty() or P == null or P.data["strength"].get("mode") != "mash":
		return false
	var T: Dictionary = w.c.data["UTILITIES"]["strength_utility"]["tuning"]
	var k := key("mash", P.id)
	mash[k] = mash.get(k, 0.0) + 1
	if mash[k] >= (P.data["strength"]["mash_presses"] if P.data["strength"].get("mash_presses") else T["mash_presses"]):
		_take_away(P)
		w.run_effects(P.data["strength"].get("effects"))
		mash.erase(k)
	return true


func _fits(b: E.Block, dx: float, dz: float) -> bool:
	var x := b.x + dx
	var z := b.z + dz
	if x < 0 or x + b.w > w.room.w or z < w.room.zr[0] - w.FD or z + b.d > w.room.zr[1] + w.FD:
		return false
	return not w.solids().any(func(o): return o != b and x < o.x + o.w and x + b.w > o.x and z < o.z + o.d and z + b.d > o.z)


func push(b: E.Block, along_x: bool, d: float, dt: float) -> void:
	var p: E.Hero = w.p
	if w.hero != "gretta" or not w.c.data["CHARS"][w.hero]["utilities"].has("strength_utility") or b.prop.data["strength"].get("mode") != "push" or p.atk != null or p.cast != null or p.hurt_t > 0 or p.dash != null:
		return
	var mv: float = w.sgn(d) * minf(absf(d), w.c.data["UTILITIES"]["strength_utility"]["tuning"]["push_speed_px_s"] * w.K * dt)
	var dx := mv if along_x else 0.0
	var dz := 0.0 if along_x else mv
	if not _fits(b, dx, dz):
		return
	b.x += dx
	b.z += dz
	b.prop.cx += dx
	b.prop.zf += dz
	b.prop.wy += dz
	if w.blocker(p.x + dx, p.z + dz, p.y) == null:
		p.x += dx
		p.z += dz


# ------------------------------------------------------------------ telekinesis
func _telekinesis(P) -> bool:
	var p: E.Hero = w.p
	if not w.dlg.is_empty() or P == null:
		return false
	if w.watchers.notice():
		return false
	var tk: Dictionary = _tk(P)
	w.audio.emit("telekinesis", [P.cx, P.zf, 0.0])
	var magick = w.room.data.get("first_magick")
	if tk.get("activate"):
		w.flags[key("activated", P.id)] = 1
		w.combat.sparks(P.cx, P.zf, 30.0, 10, "#2a1640")
		w.run_effects(tk.get("effects"))
		w.events.hook("prop", {"prop": P.id, "event": "activated"})
		return true
	if tk.get("placement"):
		var a = w.prop(tk["target"])
		if not flights.is_empty() or a == null:
			return false
		flights = [{"prop": P, "x": P.cx, "z": P.zf, "tx": a.cx, "tz": a.zf, "te": a.elev, "placement": true, "t": 0.0, "done": false}]
		if magick:
			if absf(P.cx - p.x) > 4:
				p.face = -1 if P.cx < p.x else 1
			p.pose = w.make_pose(magick["pose"])
			p.vx = 0.0
			p.vz = 0.0
		_no_block(P)
		return true
	if w.dis.has("offense"):
		return false
	var foe: E.Enemy = null
	var bd := INF
	for e in w.room.enemies:
		var d := sqrt((e.x - P.cx) ** 2 + (e.z - P.zf) ** 2)
		if not e.dead and (not tk.get("target") or e.id == tk["target"]) and d < bd:
			foe = e
			bd = d
	if foe == null:
		return false
	var es: Dictionary = w.combat.enemy_stats(foe)
	flights.append({"prop": P, "x": P.cx, "z": P.zf, "tx": foe.x, "tz": foe.z, "te": 0.0, "placement": false, "target": foe, "t": 0.0, "done": false,
		"damage": w.combat.damage(w.stat["atk"], w.c.data["RULES"]["basic_combo"]["hits"][0]["multiplier"], es["armor"], w.stat["pierce"])})
	_no_block(P)
	return true


func update(dt: float) -> void:
	for k in mash:
		mash[k] = maxf(0.0, mash[k] - w.c.data["UTILITIES"]["strength_utility"]["tuning"]["mash_decay_per_s"] * dt)
	var T: Dictionary = w.c.data["UTILITIES"]["telekinesis"]["tuning"]
	var magick = w.room.data.get("first_magick")
	var p: E.Hero = w.p
	for f in flights:
		f["t"] += dt
		var u: float = minf(1.0, f["t"] / T["flight_s"])
		var P: E.Prop = f["prop"]
		P.cx = f["x"] + (f["tx"] - f["x"]) * u
		P.zf = f["z"] + (f["tz"] - f["z"]) * u
		P.wy = RB.FT + P.zf
		P.elev = sin(u * PI) * 55 + u * f["te"]
		if magick and f["placement"] and absf(P.cx - p.x) > 14:
			p.face = -1 if P.cx < p.x else 1
		if u < 1:
			continue
		f["done"] = true
		if f["placement"]:
			P.elev = f["te"]
			w.flags[key("placed", P.id)] = 1
			w.run_effects(_tk(P).get("effects"))
			if w.LV["key"] == "maintenance" and not w.flags.get("mr_cabinet_down") and [1, 2, 3].filter(func(i): return w.flags.get("mr_part_%d" % i)).size() >= 2:
				w.run_effects([{"objective": "Talk to Alex."}, {"checkpoint": true}])
			if magick and p.pose != null and p.pose["n"] == magick["pose"]:
				p.pose = null
			continue
		P.hid = true
		w.flags[key("removed", P.id)] = 1
		var e: E.Enemy = f["target"]
		if not e.dead and sqrt((e.x - f["tx"]) ** 2 + (e.z - f["tz"]) ** 2) <= T["impact_radius_px"] * RB.K:
			var d: float = w.ailments.foe_takes(e, f["damage"], "physical", true)
			if e.illusion:
				w.run_effects(_tk(P).get("effects"))
				continue
			e.hp -= d
			e.flash = 0.12
			w.combat.pop(e.x, e.z, e.y + 26, w.num(d), "#c9a0ff")
			if _tk(P).get("stagger_s"):
				w.combat._stagger(e, _tk(P)["stagger_s"])
			if e.hp <= 0:
				w.combat.kill(e)
			else:
				w.combat._hurt(e, d)
		w.run_effects(_tk(P).get("effects"))
	flights = flights.filter(func(f): return not f["done"])
