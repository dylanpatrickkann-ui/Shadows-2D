extends RefCounted
## Utility powers used in Act I's playable scenes: telekinesis (move a part, throw a prop, work a switch).
## Telepathy, repair, charm, steal, arcane, strength and sketch are reported by World.gap() until they are ported.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")

var w
var flights := []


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


func use() -> bool:
	var p: E.Hero = w.p
	if w.stealth.lock != null or w.menu.is_open or p.atk != null or p.cast != null or p.dash != null or p.hurt_t > 0:
		return false
	if w.dlg.is_empty() and w.watchers.start():
		return true
	var ok := _use()
	if ok:
		w.events.hook("utility", {"utility": "telekinesis"})
	return ok


func _use() -> bool:
	var p: E.Hero = w.p
	if w.run != null:
		return false
	if not w.combat.is_warlock(w.hero):
		w.gap("utility", w.hero)
		return false
	for n in w.npcs_here():
		if w.near_npc(n) and w.npc_data(n).get("telepathy"):
			w.gap("utility", "telepathy")
			return false
	if not w.dlg.is_empty():
		return false
	var q: Dictionary = w.c.data["CHARS"][w.hero]
	if not w.nn(q.get("utilities"), []).has("telekinesis") or w.dis.has("powers") or (w.LV["key"] == "maintenance" and not w.flags.get("mr_awakened")) or not w.flags.get(q.get("art_requires_flag")):
		return false
	var P := _closest()
	if P == null:
		return false
	var tk: Dictionary = _tk(P)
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
