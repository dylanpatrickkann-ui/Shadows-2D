extends RefCounted
## Who fights whom: factions, an enemy's disposition toward the hero, and hits meant for someone other than the hero.
## Rules: factions.gd; relations: content/rules/factions.factions.json; per enemy: ai.disposition, ai.targeting, `faction`.
## While an enemy goes for someone else, the hero's position stands in for that target during the enemy's own update (as decoys do),
## so every movement type, condition and attack works on it without knowing.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Rules := preload("res://runtime/factions.gd")

var w                       ## World
var story := []             ## [{from, toward, is}]: saved
var proxy = null            ## {type: "npc"|"enemy", o} the enemy being updated goes for, else null
var proxy_e = null          ## that enemy


func _init(world) -> void:
	w = world


func reset(carry) -> void:
	story = carry["allegiance"].duplicate(true) if carry != null and carry.get("allegiance") else []
	proxy = null
	proxy_e = null


func effect(v: Dictionary) -> void:
	var L = Rules.change(w.c.data["FACTIONS"], story, v)
	if L == null:
		w.gap("faction", "%s, %s" % [v.get("from"), v.get("toward")])
	else:
		story = L


func hero_side():
	return Rules.hero_faction(w.c.data["FACTIONS"], w.hero, w.cond)


func relation(v: Dictionary) -> bool:                  ## condition {"relation": {from, toward, is}}
	return Rules.relation(w.c.data["FACTIONS"], v["from"], v["toward"] if v.get("toward") else hero_side(), story) == v["is"]


func faction_of(e: E.Enemy):                           ## its own file says it; one spawn may say otherwise; either can depend on conditions
	var f = e.spawn_cfg.get("faction") if e.spawn_cfg else null
	return Rules.pick(f if f else w.nn(w.c.enemy(e.k), {}).get("faction"), w.cond)


func to_hero(e: E.Enemy) -> String:
	return Rules.toward_hero(w.c.data["FACTIONS"], faction_of(e), w.hero, w.combat.is_warlock(w.hero), w.nn(e.ai.get("targeting"), {}).get("warlock_kin") == false, w.cond, story)


func _hates(e: E.Enemy, f) -> bool:
	return Rules.relation(w.c.data["FACTIONS"], faction_of(e), f, story) == "hostile"


# ------------------------------------------------------------------ disposition: hostile, neutral, afraid, friendly
func disposition(e: E.Enemy) -> String:
	if proxy != null and proxy_e == e:
		return "hostile"
	if e.disp_force:
		return e.disp_force
	var D = e.ai.get("disposition")
	if not D:
		return "hostile"
	var L: Array = w.nn(D.get("rules"), {}).values().filter(func(r): return r and r.get("is"))
	for r in w.arts._sorted(L, func(r): return w.nn(r.get("order"), 50.0)):
		if w.combat._cond(e, r.get("if")):
			return r["is"]
	if D.get("table"):
		return to_hero(e)
	return D["default"] if D.get("default") else "hostile"


func state_for(e: E.Enemy, d: String) -> String:       ## the state an enemy goes to when its disposition becomes d
	var m = w.nn(w.nn(e.ai.get("disposition"), {}).get("states"), {}).get(d)
	var id = m if m != null else ("flee" if d == "afraid" else (e.ai.get("engage") if d == "hostile" else e.ai.get("start")))
	if id and (e.ai["states"].has(id) or id == "@attack"):
		return id
	return e.ai["start"] if e.ai.get("start") else "idle"


func update(e: E.Enemy) -> void:
	var was: String = e.disp if e.disp else "hostile"
	var now := disposition(e)
	if now == was:
		return
	e.disp = now
	if now == "hostile":
		w.combat._aggro(e)
	else:
		e.aggro = false
		e.ph = null
		e.atk_id = null
		e.mv = null
		if e.hidden and e.emerge == null:
			w.combat.more.emerge(e, {"at": "self", "warn": 0.3})
		w.combat._goto(e, state_for(e, now))
	w.combat._fire(e, "disposition", {"from": was, "to": now})


func wants_hero(e: E.Enemy) -> bool:                   ## hostile to the hero, whoever it is going for right now
	var keep = proxy
	proxy = null
	var r: bool = not e.ai.get("disposition") or disposition(e) == "hostile"
	proxy = keep
	return r


# ------------------------------------------------------------------ targets
func _protected() -> Array:                            ## people the running encounter asks the hero to keep safe
	var en = w.enc
	var R = en["d"].get("resolution") if en != null and en["room"] == w.rk else null
	if not R or not R.get("npcs"):
		return []
	return w.npcs_here().filter(func(n): return R["npcs"].has(n.id))


func pick(e: E.Enemy):
	var T = e.ai.get("targeting")
	if not T or e.dead or e.yielded or e.illusion:
		return null
	if e.tgt != null:
		e.tgt_t -= w.fdt
		if e.tgt_t > 0 and not (e.tgt["type"] == "enemy" and (e.tgt["o"].dead or e.tgt["o"].yielded or e.tgt["o"].hidden)):
			return e.tgt
	var best = null
	var bd := 1e9
	var see: float = w.jx(w.nn(T.get("range"), 420.0))
	if wants_hero(e):
		bd = w.combat.dist(e)
	for n in _protected():
		if not _hates(e, w.nn(n.data.get("faction"), "civilian")) and not T.get("npcs"):
			continue
		var d := sqrt((n.x - e.x) ** 2 + (n.z - e.z) ** 2) * (0.4 if T.get("prefer") == "npc" else 1.0)
		if d < minf(bd, see):
			bd = d
			best = {"type": "npc", "o": n}
	if not (T.get("enemies") is bool and T["enemies"] == false):
		for o in w.room.enemies:
			if o == e or o.dead or o.yielded or o.hidden or not _hates(e, faction_of(o)):
				continue
			var d := sqrt((o.x - e.x) ** 2 + (o.z - e.z) ** 2)
			if d < minf(bd, see):
				bd = d
				best = {"type": "enemy", "o": o}
	e.tgt = best
	e.tgt_t = 0.5
	return best


## a hit meant for someone else: a protected person raises the encounter's threat, a rival takes ordinary damage (no credit to the hero)
func strike(e: E.Enemy, mult: float, target = null) -> void:
	var T = target if target != null else proxy
	if T == null:
		return
	if T["type"] == "npc":
		var n = T["o"]
		var R = w.enc["d"].get("resolution") if w.enc != null else null
		if not R:
			return
		var k := mult
		for f in w.arts.fields:
			if f["ally"] and w.arts._flat(n, f["x"], f["z"]) <= f["r"]:
				k *= 1 - w.nn(f["ally"].get("damage_reduction"), 0.0)
		w.enc["threat"] = minf(1.0, w.enc["threat"] + w.nn(R.get("threat_per_hit"), w.c.data["ACT2R"]["threat"]["per_hit"]) * k)
		if w.enc["threat"] >= 1 - 1e-9:
			w.enc["overrun"] = true
		n.flash = 0.15
		w.combat.sparks(n.x, n.z, 34.0, 8, "#ff9070")
		w.combat.pop(n.x, n.z, 74.0, "!", "#ff9070")
		return
	var o: E.Enemy = T["o"]
	if o.dead or o.invuln > 0:
		return
	var a: Dictionary = w.combat.enemy_stats(e)
	var d: float = w.ailments.foe_takes(o, w.combat.damage(a["atk"], mult, w.combat.enemy_stats(o)["armor"], a["pierce"]), "physical", true)
	if not d:
		return
	o.hp -= d
	o.flash = 0.12
	w.combat.pop(o.x, o.z, o.y + 26, w.num(d), "#b8b8b8")
	if o.ai != null and not o.aggro:
		o.tgt = {"type": "enemy", "o": e}
		o.tgt_t = 1.5
	if o.hp <= 0:
		o.kill_credited = true
		o.dead = true
		o.spared = w.combat.spares(o)
		o.dead_t = 0.0
		w.combat.on_death(o)
	else:
		w.combat._fire(o, "hurt", {"damage": d})


func shot_hits(s: Dictionary) -> bool:                 ## a projectile aimed at someone else reaches them
	var T = s["px"]
	if T["type"] == "enemy" and T["o"].dead:
		return false
	var o = T["o"]
	if absf(o.x - s["x"]) < s["r"] + 12 and absf(o.z - s["z"]) < s["r"] * 0.7 + 12 and absf((30.0 if T["type"] == "npc" else o.y) - s["y"]) < s["r"] + 34:
		strike(s["owner"], s["mult"], T)
		w.combat.sparks(s["x"], s["z"], s["y"], 6, s["col"])
		s["life"] = 0.0
		return true
	return false
