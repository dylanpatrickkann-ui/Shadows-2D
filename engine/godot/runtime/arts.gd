extends RefCounted
## Arts: casting, the eighteen deliveries, toggles, Sanity and level-up choices (design/rules/combat.md "Arts"). An ability names a
## delivery and carries its numbers (content/abilities); this file resolves the character's own modifiers and passives, takes the
## cost once and runs the delivery. New abilities are data; a new delivery is one entry in _fire. Same order as the page's code.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const MAGICAL := ["eldritch", "light", "spell"]
const DELIVERIES := ["strike", "projectile", "beam", "channel", "zone", "lunge", "pull", "parry", "teleport", "time_stop", "barrier", "restrain", "field", "shield",
	"reflect", "decoy", "dispel", "prism"]

var w                       ## World
var AB: Dictionary
var RU: Dictionary
var TILE := 0.0
var DS := 0.6
# what Arts put into the room; cleared on a room change, never saved
var shots := []
var zones := []
var fields := []
var beams := []
var decoys := []
var prisms := []
var barriers := []
var freeze = null           ## {t, T, aid, cd, deaths, hero}
var decoy_t = null          ## the decoy an enemy is fighting while it updates
var fx := []                ## sprite effects for the view: {n, x, z, y, face, t}


func _init(world) -> void:
	w = world
	AB = w.c.data["ABILITIES"]
	RU = w.c.data["RULES"]
	TILE = RU["units"]["tile_px"] * w.K
	DS = RU["arts"]["depth_scale"]


# ------------------------------------------------------------------ what a character knows
func ch() -> Dictionary:
	return w.chars[w.hero]


func cls(id: String) -> Dictionary:
	return w.c.data["CLASSES"].get(w.c.data["CHARS"][id].get("class"), {})


static func owns(a: Dictionary, id: String) -> bool:
	return a["owner"].has(id) if a["owner"] is Array else a["owner"] == id


func knows(id: String, aid) -> bool:
	return w.chars[id]["learned"].has(aid) or w.chars[id]["story"].has(aid)


func is_open(id: String) -> bool:
	var f = w.c.data["CHARS"][id].get("art_requires_flag")
	return not RB.yes(cls(id).get("art_requires_unlock")) or (f != null and RB.yes(w.flags.get(f)))


func tree_of(aid: String, id: String):
	for t in w.nn(w.c.data["CHARS"][id].get("trees"), []):
		if w.c.data["ARTTREES"].has(t) and w.c.data["ARTTREES"][t]["nodes"].has(aid):
			return t
	return null


func options(id: String) -> Array:
	var out := []
	for aid in AB:
		var a: Dictionary = AB[aid]
		if owns(a, id) and not knows(id, aid) and tree_of(aid, id) != null and w.nn(a.get("prerequisites"), []).all(func(q): return knows(id, q)) \
				and not (a.get("unlock") and a["unlock"].get("art") is bool and a["unlock"]["art"] == false):
			out.append(aid)
	return out


func learn(id: String, aid: String, story: bool) -> bool:
	var q: Dictionary = w.chars[id]
	var a: Variant = AB.get(aid)
	if a == null or knows(id, aid):
		return false
	q["story" if story else "learned"].append(aid)
	if a["kind"] == "modifier":
		if a.get("exclusive"):
			q["mods"] = q["mods"].filter(func(m): return AB[m].get("exclusive") != a["exclusive"])
		q["mods"].append(aid)
	elif a["kind"] == "active" and not q["loadout"].has(aid):
		var i: int = q["loadout"].find(null)
		if i >= 0:
			q["loadout"][i] = aid
	return true


func choice_gain(id: String, kind: String) -> Dictionary:
	var P: Dictionary = RU["progression"]["choices"]
	return P["body"] if kind == "body" else w.nn(cls(id).get("mind_choice"), P["mind"])


func recompute(id: String) -> void:
	var inv := {}
	for q in w.chars[id]["choices"]:
		if q["kind"] in ["body", "mind"]:
			var add := choice_gain(id, q["kind"])
			for k in add:
				inv[k] = inv.get(k, 0.0) + add[k]
	w.chars[id]["inv"] = inv


func apply_choice(id: String, kind: String, aid = null) -> bool:
	var q: Variant = w.chars.get(id)
	if q == null or q["pending"] <= 0:
		return false
	if kind == "art":
		if not is_open(id) or not options(id).has(aid):
			return false
		learn(id, aid, false)
	elif not kind in ["body", "mind"]:
		return false
	q["choices"].append({"kind": kind, "ability": aid, "level": q["level"]} if kind == "art" else {"kind": kind, "level": q["level"]})
	q["pending"] -= 1
	recompute(id)
	if id == w.hero:
		w.combat.refresh_stat()
	return true


func _gain_text(o: Dictionary) -> String:
	return ", ".join(o.keys().map(func(k): return "+%s %s" % [w.num(o[k]), str(k).capitalize()]))


## A waiting level-up opens as a dialogue, the way the page does it: Body, Mind, or an Art when there is one to learn.
func choice_prompt() -> bool:
	if not w.dlg.is_empty() or w.pc_fade != null and w.pc_fade["v"] > 0.05 and w.run != null:      # never behind a black screen
		return false
	for id in w.party:
		var q: Dictionary = w.chars[id]
		if q["ko"] or q["pending"] <= 0:
			continue
		var nm: String = w.c.data["CHARS"][id]["name"]
		var arts: Array = options(id) if is_open(id) else []
		var rows := [["Body: " + _gain_text(choice_gain(id, "body")), func(): _chosen(id, "body", null, "%s: %s." % [nm, _gain_text(choice_gain(id, "body"))])],
			["Mind: " + _gain_text(choice_gain(id, "mind")), func(): _chosen(id, "mind", null, "%s: %s." % [nm, _gain_text(choice_gain(id, "mind"))])]]
		if not arts.is_empty():
			rows.append(["Art: learn an ability", func(): w.menu.talents.choose(w.menu, id) if w.menu.has_own() else _ask("Which Art?", arts.map(func(a): return [_art_label(a), func(): _chosen(id, "art", a, "%s learned %s." % [nm, AB[a]["name"]])]))])
		_ask("%s reached level %d. Choose one." % [nm, q["level"]], rows)
		return true
	return false


func _art_label(aid: String) -> String:
	var a: Dictionary = AB[aid]
	return a["name"] + ((" (form)" if a.get("exclusive") else " (upgrade)") if a["kind"] == "modifier" else {"toggle": " (toggle)", "passive": " (passive)"}.get(a["kind"], ""))


func _ask(s: String, rows: Array) -> void:
	w.dlg.append({"who": "", "s": s, "sel": 0, "tree": "__levelup", "node": "q", "ch": rows.map(func(r): return {"text": r[0], "next": null, "action": true, "call": r[1]})})


func _chosen(id: String, kind: String, aid, line: String) -> void:
	apply_choice(id, kind, aid)
	w.dlg.append({"who": "", "s": line, "tree": "__levelup", "node": kind})


# ------------------------------------------------------------------ Sanity, mana, costs
func san_state(v: float):
	for s in RU["sanity"]["states"]:
		if (v <= 0 and s["id"] == "breakdown") or (v > 0 and s["id"] != "breakdown" and v >= s["min"]):
			return s
	return null


func sanity_change(id: String, amt: float, kind := "external") -> void:
	if not w.combat.is_warlock(id) or not w.chars.has(id):
		return
	var q: Dictionary = w.chars[id]
	if amt < 0 and kind != "signature" and kind != "regen":
		var R: Dictionary = w.nn(cls(id).get("resilience"), {})
		var res: float = w.combat.char_stat(id)["res"]
		var ext: float = res / (res + R["external_loss_k"])
		amt *= 1 - (minf(R["self_cost_cap"], ext * R["self_cost_factor"]) if kind == "self" else ext)
	if id == w.hero and kind == "regen" and amt > 0:
		amt *= w.ailments.hero_mods()["sanity_regen"]
	var before: float = q["sanity"]
	q["sanity"] = maxf(0.0, minf(w.nn(w.c.data["CHARS"][id].get("max_sanity"), RU["sanity"]["max"]), before + amt))
	if before > 0 and q["sanity"] <= 0 and q["bdLock"] <= 0 and q["bd"] <= 0:
		q["bd"] = RU["sanity"]["breakdown"]["duration_s"]
		if RU["sanity"]["breakdown"]["disables_toggles"]:
			q["toggles"] = {}
		if id == w.hero:
			w.audio.emit("sanity_breaks")
			w.say_toast(w.c.data["CHARS"][id]["name"] + " breaks down.", 2.4)


func update_resources(dt: float) -> void:
	var SAN: Dictionary = RU["sanity"]
	for id in w.party:
		if not w.combat.is_warlock(id):
			continue
		var q: Dictionary = w.chars[id]
		if q["bdLock"] > 0:
			q["bdLock"] = maxf(0.0, q["bdLock"] - dt)
		if q["bd"] > 0:
			q["bd"] -= dt
			if q["bd"] <= 0:
				q["bd"] = 0.0
				q["sanity"] = maxf(q["sanity"], SAN["breakdown"]["recover_to"])
				q["bdLock"] = SAN["breakdown"]["retrigger_lockout_s"]
			continue
		if id != w.hero:
			continue
		for k in ([] if w.terrain.suppressed() else q["toggles"].keys()):
			var a := effective(k, id)
			if a.get("periodic") and a["periodic"].get("sanity_self_per_s"):
				sanity_change(id, a["periodic"]["sanity_self_per_s"] * cost_scale(a, "sanity", id) * dt, "self")
		if not (freeze != null and RU["time_freeze"]["pauses_caster_regen"]):
			sanity_change(id, (SAN["regen_in_combat_per_s"] if w.in_combat else SAN["regen_out_of_combat_per_s"]) * dt, "regen")
	var C: Dictionary = w.c.data["CHARS"][w.hero]
	if C.get("class") == "wizard" and freeze == null:
		var R: Dictionary = cls(w.hero)["resilience"]
		ch()["mana"] = minf(w.nn(C.get("max_mana"), 0.0), ch()["mana"] + (R["mana_regen_base"] + w.stat["res"] * R["mana_regen_per_res"]) * dt)


func _chainer_cdr() -> float:
	var R = cls(w.hero).get("resilience")
	return minf(R["cdr_cap"], w.stat["res"] / (w.stat["res"] + R["cdr_k"])) if w.c.data["CHARS"][w.hero].get("class") == "chainer" and R else 0.0


func passives(id: String) -> Array:
	var q: Dictionary = w.chars[id]
	return (q["story"] + q["learned"]).map(func(x): return AB.get(x)).filter(func(a): return a != null and a["kind"] == "passive" and a.get("passive"))


func cost_scale(a: Dictionary, res: String, id: String) -> float:
	var k := 1.0
	for P in passives(id):
		var q: Variant = P["passive"].get("cost_scale")
		if q and q["resource"] == res and not (q.get("tree") and tree_of(a["id"], id) != q["tree"]):
			k *= q["value"]
	return k


func _cast_scale(a: Dictionary) -> float:
	var k := 1.0
	for P in passives(w.hero):
		var q: Variant = P["passive"].get("cast_scale")
		if q and w.nn(q.get("tags"), []).any(func(t): return w.nn(a.get("tags"), []).has(t)):
			k *= q["value"]
	return k


# ------------------------------------------------------------------ the effective ability: base plus this character's modifiers
static func _get_at(o, path: String):
	for k in path.split("."):
		if o == null:
			return null
		o = o.get(k) if o is Dictionary else null
	return o


static func _set_at(o: Dictionary, path: String, v) -> void:
	var ks := path.split(".")
	for i in ks.size() - 1:
		if not o.get(ks[i]) is Dictionary:
			o[ks[i]] = {}
		o = o[ks[i]]
	o[ks[-1]] = v


func effective(aid: String, id := "") -> Dictionary:
	id = id if id else w.hero
	var o: Dictionary = AB[aid].duplicate(true)
	o["hit"] = w.nn(o.get("hit"), {})
	o["hit"]["speed"] = 1.0
	for m in w.chars[id]["mods"]:
		var M = AB.get(m)
		if M == null or M.get("modifies") != aid or not owns(M, id):
			continue
		var q: Dictionary = w.nn(M.get("changes"), {})
		if q.get("reach_add"):
			o["hit"]["reach"] = w.nn(o["hit"].get("reach"), 0.0) + q["reach_add"]
		if q.get("stagger_add"):
			o["hit"]["stagger_s"] = maxf(0.0, w.nn(o["hit"].get("stagger_s"), 0.0) + q["stagger_add"])
		if q.get("speed_scale"):
			o["hit"]["speed"] *= q["speed_scale"]
		for k in w.nn(q.get("set"), {}):
			_set_at(o, k, q["set"][k].duplicate(true) if q["set"][k] is Dictionary or q["set"][k] is Array else q["set"][k])
		for k in w.nn(q.get("add"), {}):
			_set_at(o, k, w.nn(_get_at(o, k), 0.0) + q["add"][k])
		for k in w.nn(q.get("scale"), {}):
			_set_at(o, k, w.nn(_get_at(o, k), 0.0) * q["scale"][k])
	return o


func _reach(h: Dictionary) -> float:
	return h["reach_tiles"] * TILE if h.get("reach_tiles") != null else w.nn(h.get("reach"), 0.0)


# ------------------------------------------------------------------ one-use and timed bonuses
func grant_buff(b, quiet := false) -> void:
	if not b:
		return
	var q: Dictionary = b.duplicate()
	q["t"] = b["duration_s"]
	w.p.buffs[b["id"]] = q
	if not quiet:
		var s: String = b["id"].replace("_", " ")
		w.say_toast(s.substr(0, 1).to_upper() + s.substr(1) + ".", 1.2)


func buff_for(kind, a):
	for k in w.p.buffs:
		var b: Dictionary = w.p.buffs[k]
		if not w.nn(b.get("uses"), 0.0) > 0:
			continue
		var to: Array = w.nn(b.get("applies_to"), [])
		if (kind == "basic_melee" and to.has("basic_melee")) or (a and (to.has(a["id"]) or w.nn(b.get("applies_to_tags"), []).any(func(t): return w.nn(a.get("tags"), []).has(t)))):
			return b
	return null


func _spend(b) -> void:
	if b:
		w.p.buffs.erase(b["id"])


func attack_speed() -> float:
	var k: float = w.stat["aspd"]
	for b in w.p.buffs.values():
		k *= b["attack_speed"] if b.get("attack_speed") else 1.0
	return k * w.ailments.hero_mods()["attack_speed"]


func move_speed() -> float:
	var k: float = w.stat["mspd"]
	for b in w.p.buffs.values():
		k *= b["move_speed"] if b.get("move_speed") else 1.0
	var M: Dictionary = w.ailments.hero_mods()
	return 0.0 if M["no_move"] or M["no_act"] else k * M["move"] * (w.c.data["ACT2R"]["sense"]["move_scale"] if w.senses.sweep != null else 1.0)


# ------------------------------------------------------------------ casting
func blocked() -> bool:
	return w.dis.has("powers") or w.terrain.suppressed() or (w.LV["key"] == "maintenance" and not RB.yes(w.flags.get("mr_awakened")))


func _tip() -> void:
	if w.terrain.suppressed():
		w.say_toast("Nothing answers. The Chain has it.", 1.4)
		return
	if not w.seen.get("disTip"):
		w.seen["disTip"] = 1
		w.say_toast("No need for that in here.", 1.8)


func busy() -> bool:
	var p: E.Hero = w.p
	return p.cast != null or p.channel != null or p.lunge != null or p.tp != null


func precognition() -> bool:                       ## Evan sees blows coming
	return not w.terrain.suppressed() and ch()["toggles"].keys().any(func(k): return AB.has(k) and AB[k].get("predict"))


func toggles(id: String) -> Array:
	return (w.chars[id]["story"] + w.chars[id]["learned"]).filter(func(a): return AB.has(a) and AB[a]["kind"] == "toggle")


func toggle(aid: String) -> bool:
	if w.dis.has("offense") or not AB.has(aid) or AB[aid]["kind"] != "toggle" or not knows(w.hero, aid):
		return false
	if blocked():
		_tip()
		return false
	if ch()["bd"] > 0 and RU["sanity"]["breakdown"]["disables_toggles"]:
		w.say_toast("Can't focus.", 1.6)
		return false
	if ch()["toggles"].has(aid):
		ch()["toggles"].erase(aid)
	else:
		ch()["toggles"][aid] = 1
	w.say_toast(AB[aid]["name"] + (" on" if ch()["toggles"].has(aid) else " off"), 1.4)
	return true


func use(slot: int) -> bool:
	var p: E.Hero = w.p
	if w.dis.has("offense"):
		return false
	var q := ch()
	var aid: Variant = q["loadout"][slot] if slot < q["loadout"].size() else null
	if not aid or not AB.has(aid) or AB[aid]["kind"] != "active" or not knows(w.hero, aid):
		return false
	if blocked():
		_tip()
		return false
	var M: Dictionary = w.ailments.hero_mods()
	if M["no_act"] or (M["no_conventional_cast"] and not w.combat.is_warlock(w.hero)):
		w.say_toast("Stunned." if M["no_act"] else "No words come.", 1.2)
		return false
	if busy() or p.atk != null or p.hurt_t > 0 or p.dash != null or q["cds"].get(aid, 0.0) > 1e-6:
		return false
	var a := effective(aid)
	if not _can(a):
		return false
	var bonus: Variant = buff_for(null, a)
	var cost: Dictionary = w.nn(a.get("cost"), {})
	var mana: float = w.nn(cost.get("mana"), 0.0) * cost_scale(a, "mana", w.hero) * M["mana_cost"] * M["resource_cost"] * (bonus["mana_mult"] if bonus and bonus.get("mana_mult") else 1.0)
	var san: float = w.nn(cost.get("sanity"), 0.0) * cost_scale(a, "sanity", w.hero) * M["sanity_cost"] * M["resource_cost"]
	if mana:
		if q["mana"] < mana:
			w.say_toast("Not enough mana.", 1.2)
			w.audio.emit("refused")
			return false
		q["mana"] -= mana
	if san:
		sanity_change(w.hero, -san, "signature" if w.nn(a.get("tier"), 0.0) >= 4 else "self")
	_spend(bonus)
	if a.get("cooldown_starts") != "on_thaw":
		q["cds"][aid] = w.nn(a.get("cooldown_s"), 0.0) * (1 - _chainer_cdr())
	var hit: Dictionary = a["hit"].duplicate()
	hit["reach"] = _reach(a["hit"])
	p.cast = {"aid": aid, "a": a, "t": 0.0, "ph": "wind", "hit": hit, "done": false, "wind": w.nn(a.get("cast_s"), 0.0) * _cast_scale(a), "act": a["active_s"] if a.get("active_s") else 0.1,
		"rec": a["recovery_s"] if a.get("recovery_s") else 0.2, "bonus": bonus["damage_mult"] if bonus and bonus.get("damage_mult") else 1.0}
	w.audio.emit("cast", p, [aid, a["hit"].get("damage_type")], a.get("sounds"))
	p.board = false
	if p.on:
		p.vx *= 0.3
		p.vz *= 0.3
	if a.get("pre_pull") and w.nn(a.get("delivery"), "strike") == "strike":
		_pre_pull(p.cast)
	return true


func update_cast(dt: float) -> void:
	var C: Variant = w.p.cast
	if C == null:
		return
	C["t"] += dt * attack_speed() * C["hit"]["speed"]
	var t: float = C["t"]
	C["ph"] = "wind" if t < C["wind"] else ("act" if t < C["wind"] + C["act"] else ("rec" if t < C["wind"] + C["act"] + C["rec"] else "done"))
	if C["ph"] == "act" and not C["done"]:
		C["done"] = true
		_fire(w.nn(C["a"].get("delivery"), "strike"), C)
	if C["ph"] == "done":
		w.p.cast = null


func _can(a: Dictionary) -> bool:
	var d: String = w.nn(a.get("delivery"), "strike")
	if not DELIVERIES.has(d):
		w.gap("delivery", d)
		return false
	if d == "time_stop":
		if freeze != null:
			return false
		if a["time_stop"].get("blocked_in_breakdown") and ch()["bd"] > 0:
			w.say_toast("Can't hold the moment.", 1.4)
			return false
	if d == "dispel" and nearest(a["dispel"]["range_tiles"] * TILE) == null:
		w.say_toast("No target in range.", 1.0)
		w.audio.emit("refused")
		return false
	return true


# ------------------------------------------------------------------ targets and geometry
func _alive() -> Array:
	return w.room.enemies.filter(func(e): return not e.dead)


func _flat(e, x: float, z: float) -> float:       ## distance on the floor, depth stretched to match the look
	var dz: float = (e.z - z) / DS
	return sqrt((e.x - x) ** 2 + dz * dz)


static func _far(ax: float, az: float, bx: float, bz: float) -> float:
	return sqrt((ax - bx) ** 2 + (az - bz) ** 2)


## stable, like the page's sort: equal keys keep their order
static func _sorted(L: Array, key: Callable) -> Array:
	var q := []
	for i in L.size():
		q.append([key.call(L[i]), i, L[i]])
	q.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	return q.map(func(a): return a[2])


func resist(e: E.Enemy, kind: String) -> float:
	var d: Dictionary = w.nn(w.c.enemy(e.k), {})
	if d.get("resist") and d["resist"].get(kind) != null:
		return d["resist"][kind]
	if e.boss:
		return w.nn(RU["control"]["boss_resist"].get(kind), 0.0)
	if d.get("size") == "large":
		return w.nn(RU["control"]["large_resist"].get(kind), 0.0)
	return 0.0


func _sees_through(e: E.Enemy) -> bool:
	var d: Dictionary = w.nn(w.c.enemy(e.k), {})
	return RB.yes(_get_at(d, "ai.senses.sees_through_illusion")) or RB.yes(d.get("sees_through_illusion")) or RB.yes(d.get("eldritch"))


func _shape(e: E.Enemy, h: Dictionary) -> float:      ## distance of a target inside the hit shape, or -1
	var p: E.Hero = w.p
	if absf(e.y - (p.y + 38)) >= w.nn(h.get("height"), RU["arts"]["hit_height"]):
		return -1.0
	var dx: float = e.x - p.x
	var dz: float = e.z - p.z
	var reach := _reach(h)
	var sh: String = h["shape"] if h.get("shape") else "box"
	if sh == "box" or sh == "line":
		var f := dx * p.face
		return maxf(0.0, f) if f > -8 and f < reach and absf(dz) < (h["depth"] if h.get("depth") else 22.0) else -1.0
	var zz := dz / DS
	var d := sqrt(dx * dx + zz * zz)
	if d > reach:
		return -1.0
	if sh == "radius" or d < 12:
		return d
	return d if absf(atan2(zz, dx * p.face)) * 180 / PI <= (h["arc_deg"] if h.get("arc_deg") else 180.0) / 2 else -1.0


func _solid_at(x: float, z: float, y: float):
	for b in w.solids():
		if not b.pass_player and b.h > 12 and y < b.h - 5 and w.ov(x, z, b):
			return b
	return null


func _clear(x0: float, z0: float, x1: float, z1: float, y: float) -> bool:
	var n := maxi(1, ceili(_far(x0, z0, x1, z1) / 8))
	for i in range(1, n):
		if _solid_at(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, y) != null:
			return false
	return true


func strike_targets(h: Dictionary) -> Array:
	var p: E.Hero = w.p
	var L := _alive().filter(func(e): return e.invuln <= 0 and _shape(e, h) >= 0 and (h.get("shape") != "line" or _clear(p.x, p.z, e.x, e.z, p.y + 40)))
	return _sorted(L, func(e): return _shape(e, h)).slice(0, int(h["max_targets"]) if h.get("max_targets") else 99)


func nearest(rng: float, front := true):
	var p: E.Hero = w.p
	var best: Variant = null
	var bd := rng
	for e in _alive():
		if front and (e.x - p.x) * p.face < -8:
			continue
		var d := _flat(e, p.x, p.z)
		if d <= bd:
			bd = d
			best = e
	return best


func _ground_point(rng: float, anchor) -> Dictionary:
	var p: E.Hero = w.p
	var e: Variant = null if anchor == "self" else nearest(rng)
	if anchor == "self":
		return {"x": p.x, "z": p.z}
	if e != null:
		return {"x": e.x, "z": e.z}
	return {"x": maxf(14.0, minf(w.room.w - 14, p.x + p.face * rng)), "z": maxf(w.room.zr[0], minf(w.room.zr[1], p.z))}


# ------------------------------------------------------------------ one hit on one enemy
func vs_mult(e) -> float:
	var v = w.c.data["CHARS"][w.hero].get("damage_vs")
	return 1 + w.nn(v.get("eldritch"), 0.0) if v and w.combat.enemy_stats(e)["eldritch"] else 1.0


func hit(e: E.Enemy, h: Dictionary, o := {}) -> float:
	var p: E.Hero = w.p
	if e.dead or e.invuln > 0:
		return 0.0
	if w.terrain.warded(e.x, e.z, h.get("damage_type")):
		w.combat.pop(e.x, e.z, e.y + 40, "Warded", "#e8d9a0")
		return 0.0
	var es: Dictionary = w.combat.enemy_stats(e)
	var ty = h.get("damage_type")
	var d: float
	if h.get("fixed") != null:
		d = maxf(1.0, RB.jsround(h["fixed"]))
	else:
		var spell: bool = h.get("scaling") == "spell"
		var C: Dictionary = w.c.data["CHARS"][w.hero]
		var atk: float = C["base"]["attack"] * RU["spell_attack"]["base_attack"] + w.stat["res"] * RU["spell_attack"]["resilience"] if spell else w.stat["atk"]
		var band := 0.0
		if ty == "eldritch" and w.combat.is_warlock(w.hero):
			var st: Variant = san_state(ch()["sanity"])
			if st:
				band = w.nn(st.get("eldritch_bonus"), 0.0)
				for P in passives(w.hero):
					if P["passive"].get("eldritch_bands"):
						band = w.nn(P["passive"]["eldritch_bands"].get(st["id"]), 0.0)
						break
		var m: float = w.nn(w.nn(o.get("mult"), h.get("multiplier")), 1.0) * w.nn(o.get("bonus"), 1.0)
		if e.vuln != null and e.vuln["t"] > 0 and MAGICAL.has(ty):
			m *= e.vuln["mult"]
		d = w.combat.damage(atk * (1 + band) * vs_mult(e), m, es["armor"], minf(1.0, (0.0 if spell else w.stat["pierce"]) + w.nn(h.get("armor_ignore"), 0.0)))
	if e.ai != null:
		d = w.combat._guarded(e, d, p.x, ty)
	d = w.ailments.foe_takes(e, d, ty if ty else "physical")
	if e.illusion:
		return 0.0
	w.foresight.landed()
	e.hp -= d
	e.flash = 0.12
	var dir: float = w.sgn(e.x - p.x)
	dir = w.nn(o.get("dir"), dir if dir else p.face)
	var col = o.get("col")
	w.combat.pop(e.x, e.z, e.y + 26, w.num(d), col if col else ("#fff2b0" if ty == "light" else ("#dcdcdc" if ty == "physical" else "#c9a0ff")))
	w.combat.sparks(e.x - dir * 6, e.z, e.y, o.get("sparks", 8), col if col else ("#fff6c8" if ty == "light" else "#b48cff"))
	if not o.get("no_hitstop"):
		w.hitstop = o["hitstop"] if o.has("hitstop") else maxf(w.hitstop, 0.05)
	react(e, {"kb": dir * w.nn(o.get("kb"), w.nn(h.get("knockback"), 0.0)), "stagger": w.nn(h.get("stagger_s"), 0.0), "hurt": d})
	w.alex.hit(e, h)
	w.audio.emit("hit", e, [ty, "magick" if ty != "physical" else ""])
	if e.hp <= 0:
		w.combat.kill(e)
	return d


func react(e: E.Enemy, r: Dictionary) -> void:        ## while time is stopped, reactions wait for the thaw
	if freeze != null and resist(e, "time") < 1:
		if e.deferred == null:
			e.deferred = {"kb": 0.0, "stagger": 0.0, "hurt": 0.0, "pull": null}
		var q: Variant = e.deferred
		if r.get("kb"):
			q["kb"] = r["kb"]
		q["stagger"] = maxf(q["stagger"], r.get("stagger", 0.0))
		q["hurt"] += r.get("hurt", 0.0)
		if r.get("pull"):
			q["pull"] = r["pull"]
		return
	if r.get("kb"):
		e.kb = r["kb"]
	if r.get("stagger") and not e.dead:
		w.combat._stagger(e, r["stagger"])
	if r.get("pull") and not e.dead:
		e.pull = r["pull"]
	if r.get("hurt") and not e.dead and e.hp > 0:
		w.combat._hurt(e, r["hurt"])


# ------------------------------------------------------------------ deliveries
func _pre_pull(C: Dictionary) -> void:
	var p: E.Hero = w.p
	var pp: Dictionary = C["a"]["pre_pull"]
	var h: Dictionary = C["hit"].duplicate()
	h["reach"] += pp["tiles"] * TILE
	h["shape"] = "radius"
	h.erase("reach_tiles")
	for e in _alive():
		if (C["hit"].get("reach_tiles") != null and _shape(e, C["hit"].merged({"shape": "radius"}, true)) < 0) or (C["hit"].get("reach_tiles") == null and _shape(e, h) < 0) or resist(e, "displace") >= 1:
			continue
		var d := _far(e.x, e.z, p.x, p.z)
		d = d if d else 1.0
		var k: float = minf(pp["tiles"] * TILE, maxf(0.0, d - 24)) / d
		react(e, {"pull": {"tx": e.x + (p.x - e.x) * k, "tz": e.z + (p.z - e.z) * k, "t": 0.0, "T": maxf(0.05, C["wind"])}})


func shoot(a: Dictionary, h: Dictionary, bonus := 1.0, col = null) -> void:
	var p: E.Hero = w.p
	var P: Dictionary = a["projectile"]
	var sp: float = P["speed_px_s"] if P.get("speed_px_s") else 600.0
	var n := int(P["count"]) if P.get("count") else 1
	var spread: float = w.nn(P.get("spread_deg"), 0.0) * PI / 180
	for i in n:
		var ang: float = (0.0 if p.face > 0 else PI) + ((float(i) / (n - 1) - 0.5) * spread if n > 1 else 0.0)
		shots.append({"x": p.x + p.face * 16, "z": p.z, "y": p.y + 40, "vx": cos(ang) * sp, "vz": sin(ang) * sp * 0.7, "left": P["range_tiles"] * TILE, "r": P["radius"] if P.get("radius") else 8.0, "h": h,
			"hits": {}, "max": int(h["max_targets"]) if h.get("max_targets") else 1, "homing": P.get("homing"), "blocked": not (P.get("blocked_by_solids") is bool and P["blocked_by_solids"] == false),
			"bonus": bonus, "col": col, "id": a["id"], "t": 0.0})


func _fire(kind: String, C: Dictionary) -> void:
	var p: E.Hero = w.p
	var a: Dictionary = C["a"]
	var h: Dictionary = C["hit"]
	match kind:
		"strike":
			w.terrain.swing(h["reach"], h["depth"] if h.get("depth") else 26.0)
			for e in strike_targets(h):
				hit(e, h, {"bonus": C["bonus"], "dir": p.face, "kb": w.nn(h.get("knockback"), 0.0), "sparks": 10, "hitstop": 0.06})
		"projectile":
			shoot(a, a["hit"].duplicate(), C["bonus"])
			if a["id"] == "shadow_bolt":
				w.combat.sparks(p.x + p.face * 16, p.z, p.y + 40, 6, "#b48cff")
		"beam":
			_beam(a, h, null, C["bonus"], 0.0)
		"channel":
			var q: Dictionary = a["channel"]
			p.channel = {"a": a, "h": h.duplicate(), "t": 0.0, "T": q["duration_s"], "every": q["duration_s"] / q["ticks"], "next": 0.0, "per": q["total_multiplier"] / q["ticks"], "dz": 0.0, "bonus": C["bonus"]}
		"zone":
			var Z: Dictionary = a["zone"]
			var pt := _ground_point(w.nn(Z.get("range_tiles"), 0.0) * TILE, Z.get("anchor"))
			zones.append({"x": pt["x"], "z": pt["z"], "r": Z["radius_tiles"] * TILE, "t": 0.0, "delay": w.nn(Z.get("delay_s"), 0.0), "h": h.duplicate(), "bonus": C["bonus"], "done": false, "id": a["id"]})
		"lunge":
			var L: Dictionary = a["lunge"]
			p.lunge = {"vx": p.face * (L["distance_tiles"] * TILE) / L["duration_s"], "t": 0.0, "T": L["duration_s"], "pulses": int(L["pulses"]) if L.get("pulses") else 1, "sets": {}, "h": h.duplicate(),
				"w": L["width_px"] if L.get("width_px") else 40.0, "bonus": C["bonus"], "hold": RB.yes(L.get("hold_on_contact")), "held": false, "tc": 0.0}
		"pull":
			_pull(a["pull"], h, C["bonus"])
		"parry":
			p.parry = {"t": a["parry"]["window_s"], "a": a}
		"teleport":
			var T: Dictionary = a["teleport"]
			var to := _landing(T["distance_tiles"] * TILE)
			w.combat.sparks(p.x, p.z, p.y + 30, 14, "#3b1f5c")
			p.tp = {"t": T["transition_s"], "inv": T["invuln_s"], "x": to["x"], "z": to["z"], "buff": a.get("grants_buff")}
		"time_stop":
			freeze = {"t": 0.0, "T": a["time_stop"]["duration_s"], "aid": a["id"], "cd": a["cooldown_s"], "deaths": [], "hero": w.hero}
			w.say_toast("Time stops.", 1.0)
		"barrier":
			var B: Dictionary = a["barrier"]
			var dd: float = B["depth_tiles"] * TILE
			var b := E.Block.new()
			b.kind = "sketch_ward"
			b.pass_player = true
			b.blocks_drone = true
			b.x = p.x + p.face * B["offset_tiles"] * TILE - B["width_px"] / 2
			b.z = maxf(w.room.zr[0], p.z - dd / 2)
			b.w = B["width_px"]
			b.d = minf(dd, w.room.zr[1] - w.room.zr[0])
			b.h = B["height_px"]
			b.art = {"hits": B["hits"], "heavy": B.get("heavy_hit_multiplier"), "t": B["duration_s"], "T": B["duration_s"], "room": w.room}
			w.room.blocks.append(b)
			barriers.append(b)
		"restrain":
			var R: Dictionary = a["restrain"]
			var first: Variant = nearest(R["range_tiles"] * TILE)
			if first == null:
				w.say_toast("Nothing to bind.", 1.0)
				return
			var tg := [first] + _alive().filter(func(e): return e != first and _far(e.x, e.z, first.x, first.z) <= w.nn(R.get("cluster_radius_tiles"), 0.0) * TILE)
			for e in tg.slice(0, int(R["max_targets"]) if R.get("max_targets") else 1):
				if w.terrain.warded(e.x, e.z, "eldritch"):
					w.combat.pop(e.x, e.z, e.y + 30, "Warded", "#e8d9a0")
					continue
				var k := 1 - resist(e, "root")
				if k <= 0:
					w.combat.pop(e.x, e.z, e.y + 30, "Resists", "#bbbbbb")
					continue
				e.root = {"t": R["duration_s"] * k, "T": R["duration_s"] * k}
		"field":
			var F: Dictionary = a["field"]
			var pt2 := _ground_point(w.nn(F.get("range_tiles"), 0.0) * TILE, F.get("anchor"))
			fields.append({"x": pt2["x"], "z": pt2["z"], "r": F["radius_tiles"] * TILE, "t": F["duration_s"], "T": F["duration_s"], "enemy": F.get("enemy"), "ally": F.get("ally"), "visual": RB.yes(F.get("visual")),
				"resist": F["resist"] if F.get("resist") else "slow", "id": a["id"]})
			grant_buff(a.get("grants_buff"))
		"shield":
			var q3: Dictionary = a["shield"]
			var amt: float = w.stat["max_hp"] * q3["fraction_of_max_hp"]
			p.shield = {"hp": amt, "max": amt, "t": q3["duration_s"], "stag": RB.yes(q3.get("absorb_first_stagger"))}
		"reflect":
			p.reflect = {"t": a["reflect"]["duration_s"], "left": a["reflect"]["max"], "mult": a["reflect"]["damage_mult"]}
		"decoy":
			var D: Dictionary = a["decoy"]
			var o: float = D["offset_px"]
			var at := [[-o, 0.0], [o, -26.0], [-o * 0.5, 30.0], [o * 0.5, 30.0], [-o, -26.0], [o, 0.0]]
			decoys = []
			for i in int(D["count"]):
				decoys.append({"ox": at[i % 6][0] * p.face, "oz": at[i % 6][1], "x": p.x + at[i % 6][0] * p.face, "z": p.z + at[i % 6][1], "t": D["duration_s"]})
		"dispel":
			var e: Variant = nearest(a["dispel"]["range_tiles"] * TILE)
			if e == null:
				return
			var done := _dispel(e)
			w.combat.sparks(e.x, e.z, e.y + 20, 12, "#e8f0ff")
			w.combat.pop(e.x, e.z, e.y + 44, "Dispelled" if done else "No effect", "#e8f0ff" if done else "#999999")
			var U = a["dispel"].get("on_success")
			if done and U:
				e.vuln = {"mult": U["magical_damage_taken"], "t": U["duration_s"]}
		"prism":
			var P: Dictionary = a["prism"]
			var ctr := _ground_point(P["place_range_tiles"] * TILE, "target")
			var beads := []
			for i in int(P["beads"]):
				var ang: float = i / P["beads"] * PI * 2 + PI / 2
				beads.append({"x": ctr["x"] + cos(ang) * P["spread_tiles"] * TILE, "z": ctr["z"] + sin(ang) * P["spread_tiles"] * TILE * DS})
			prisms.append({"beads": beads, "t": P["duration_s"], "T": P["duration_s"], "h": h.duplicate(), "max": P["max_hits_per_target"], "rehit": P["rehit_s"], "hits": {}, "last": {}, "age": 0.0, "bonus": C["bonus"]})


func _pull(P: Dictionary, h: Dictionary, bonus: float) -> void:
	var p: E.Hero = w.p
	var R: float = P["range_tiles"] * TILE
	var tg := []
	if P.get("select") == "nearest":
		tg = _sorted(_alive().filter(func(e): return _flat(e, p.x, p.z) <= R), func(e): return _far(e.x, e.z, p.x, p.z))
	else:
		var e: Variant = nearest(R)
		if e != null and _clear(p.x, p.z, e.x, e.z, p.y + 40):
			tg = [e]
	var mx := int(P["max_targets"]) if P.get("max_targets") else 1
	var n := mini(tg.size(), mx)
	for i in n:
		var e: E.Enemy = tg[i]
		hit(e, h, {"bonus": bonus, "kb": 0.0})
		if e.dead or resist(e, "displace") >= 1 or w.terrain.warded(e.x, e.z, h.get("damage_type")):
			continue
		var ang := (i - (n - 1) / 2.0) * 0.8
		react(e, {"pull": {"tx": p.x + p.face * cos(ang) * P["to_px"], "tz": p.z + sin(ang) * P["to_px"] * 0.5, "t": 0.0, "T": P["duration_s"] if P.get("duration_s") else 0.25}})


func _beam(a: Dictionary, h: Dictionary, mult, bonus: float, dz: float) -> void:
	var p: E.Hero = w.p
	var R: float = a["beam"]["range_tiles"] * TILE
	var wd: float = a["beam"]["width_px"]
	var y: float = p.y + 40
	var ln := R
	var n := ceili(R / 8)
	for i in range(1, n + 1):
		var x: float = p.x + p.face * i * 8
		if x < 0 or x > w.room.w or _solid_at(x, p.z + dz * i / n, y) != null:
			ln = i * 8 - 4.0
			break
	for e in w.room.enemies.duplicate():
		if e.dead or e.invuln > 0:
			continue
		var f: float = (e.x - p.x) * p.face
		if f > -6 and f < ln and absf(e.z - (p.z + dz * maxf(0.0, f) / R)) < wd and absf(e.y - y) < (h["height"] if h.get("height") else 50.0):
			hit(e, h, {"mult": mult, "bonus": bonus, "dir": p.face, "no_hitstop": RB.yes(mult)})
	beams.append({"x0": p.x + p.face * 14, "z0": p.z, "x1": p.x + p.face * ln, "z1": p.z + dz * ln / R, "y": y, "t": 0.12, "w": wd})


func _landing(dist: float) -> Dictionary:      ## Shadow Step: inside the room, never past a tall solid or a gate, onto free floor
	var p: E.Hero = w.p
	var dx: float = w.key("right") - w.key("left")
	var dz: float = (w.key("down") - w.key("up")) * 0.7
	if not dx and not dz:
		dx = p.face
	var m := sqrt(dx * dx + dz * dz)
	dx /= m
	dz /= m
	var pts := []
	var s := 4.0
	while s <= dist:
		var x: float = p.x + dx * s
		var z: float = p.z + dz * s
		if x < 14 or x > w.room.w - 14 or z < w.room.zr[0] or z > w.room.zr[1]:
			break
		var stop := false
		for b in w.solids():
			if not b.pass_player and w.ov(x, z, b) and p.y < b.h - 5:
				stop = b.h > RU["teleport"]["max_bypass_height_px"] or b.kind == "gate"
				break
		if stop:
			break
		pts.append([x, z])
		s += 4
	for i in range(pts.size() - 1, -1, -1):
		if w.blocker(pts[i][0], pts[i][1], p.y) == null and w.ground_at(pts[i][0], pts[i][1], p.y + 1) > -1e8:
			return {"x": pts[i][0], "z": pts[i][1]}
	return {"x": p.x, "z": p.z}


func _dispel(e: E.Enemy) -> bool:
	var at: Variant = e.ai["attacks"].get(e.atk_id) if e.ai != null and e.ph == "tell" else null
	if at and at.get("magical") and not (at.get("dispellable") is bool and at["dispellable"] == false):
		e.ph = null
		e.atk_id = null
		w.combat._goto(e, e.ai["engage"] if e.ai.get("engage") else e.ai["start"])
		return true
	return false


# ------------------------------------------------------------------ time
func update_freeze(dt: float) -> void:
	if freeze != null:
		freeze["t"] += dt
		if freeze["t"] >= freeze["T"] - 1e-6:
			thaw()


func thaw() -> void:
	var F: Variant = freeze
	if F == null:
		return
	freeze = null
	for e in w.room.enemies:
		if e.deferred != null:
			var q: Dictionary = e.deferred
			e.deferred = null
			react(e, q)
	for e in F["deaths"]:
		w.combat.on_death(e)
	if w.chars.has(F["hero"]):
		w.chars[F["hero"]]["cds"][F["aid"]] = w.nn(F["cd"], 0.0) * (1 - _chainer_cdr() if F["hero"] == w.hero else 1.0)


func clear_room() -> void:
	for b in barriers:
		b.art["room"].blocks.erase(b)
	shots = []
	zones = []
	fields = []
	beams = []
	decoys = []
	prisms = []
	barriers = []
	thaw()


func clear_hero() -> void:
	var p: E.Hero = w.p
	p.channel = null
	p.lunge = null
	p.parry = null
	p.tp = null
	p.shield = null
	p.buffs = {}


# ------------------------------------------------------------------ every step
func update_hero(dt: float) -> void:
	var p: E.Hero = w.p
	for k in p.buffs.keys():
		p.buffs[k]["t"] -= dt
		if p.buffs[k]["t"] <= 0:
			p.buffs.erase(k)
	for k in ["parry", "reflect", "shield"]:
		var q: Variant = p.get(k)
		if q != null:
			q["t"] -= dt
			if q["t"] <= 0:
				p.set(k, null)
	if p.tp != null:
		p.tp["t"] -= dt
		if p.tp["t"] <= 0:
			p.x = p.tp["x"]
			p.z = p.tp["z"]
			p.vx = 0.0
			p.vz = 0.0
			w.combat.sparks(p.x, p.z, p.y + 30, 14, "#3b1f5c")
			grant_buff(p.tp["buff"])
			p.tp = null
	var C: Variant = p.channel
	if C != null:
		C["t"] += dt
		var R: float = C["a"]["beam"]["range_tiles"] * TILE
		C["dz"] = maxf(-R * 0.35, minf(R * 0.35, C["dz"] + (w.key("down") - w.key("up")) * C["a"]["channel"]["turn_px_s"] * dt))
		while C["t"] >= C["next"] and C["next"] < C["T"] - 1e-9:
			_beam(C["a"], C["h"], C["per"], C["bonus"], C["dz"])
			C["next"] += C["every"]
		if C["t"] >= C["T"]:
			p.channel = null
	var L: Variant = p.lunge
	if L == null:
		return
	L["t"] += dt
	var iv: float = L["T"] / L["pulses"]
	var k: int = mini(L["pulses"] - 1, int(floor((L["t"] - L["tc"]) / iv + 1e-9))) if L["held"] else (0 if L["hold"] else mini(L["pulses"] - 1, int(floor(L["t"] / iv))))
	var got: Dictionary = L["sets"].get_or_add(k, {})
	for e in w.room.enemies.duplicate():
		if e.dead or got.has(e) or e.invuln > 0:
			continue
		if absf(e.x - p.x) < L["w"] and absf(e.z - p.z) < 26 and absf(e.y - (p.y + 38)) < (L["h"]["height"] if L["h"].get("height") else 44.0):
			got[e] = true
			hit(e, L["h"], {"bonus": L["bonus"], "dir": w.sgn(L["vx"]) if L["vx"] else p.face, "sparks": 6})
			if L["hold"] and not L["held"]:
				L["held"] = true
				L["tc"] = L["t"]
	if (L["t"] - L["tc"] >= (L["pulses"] - 1) * iv + 1e-9) if L["held"] else L["t"] >= L["T"]:
		p.lunge = null


func update_world(dt: float) -> void:
	var p: E.Hero = w.p
	for s in shots:
		s["t"] += dt
		var st := maxi(1, ceili(sqrt(s["vx"] ** 2 + s["vz"] ** 2) * dt / 6))
		if s["homing"]:
			_home(s, dt)
		for i in st:
			if s["left"] <= 0:
				break
			var dx: float = s["vx"] * dt / st
			var dz: float = s["vz"] * dt / st
			s["x"] += dx
			s["z"] += dz
			s["left"] -= sqrt(dx * dx + dz * dz)
			if w.terrain.warded(s["x"], s["z"], s["h"].get("damage_type")):
				s["left"] = 0.0
				w.combat.sparks(s["x"], s["z"], s["y"], 10, "#e8d9a0")
				break
			if w.terrain.shot(s):
				break
			if s["blocked"] and _solid_at(s["x"], s["z"], s["y"]) != null:
				s["left"] = 0.0
				w.combat.sparks(s["x"], s["z"], s["y"], 6, s["col"] if s["col"] else "#b48cff")
				break
			for e in w.room.enemies.duplicate():
				if e.dead or e.invuln > 0 or s["hits"].has(e):
					continue
				if absf(e.x - s["x"]) < s["r"] + 14 and absf(e.z - s["z"]) < s["r"] * 0.7 + 12 and absf(e.y - s["y"]) < (s["h"]["height"] if s["h"].get("height") else 44.0):
					s["hits"][e] = true
					hit(e, s["h"], {"bonus": s["bonus"], "dir": w.sgn(s["vx"]) if s["vx"] else p.face, "no_hitstop": true, "col": s["col"]})
					if s["hits"].size() >= s["max"]:
						s["left"] = 0.0
						break
		if s["x"] < 0 or s["x"] > w.room.w:
			s["left"] = 0.0
	shots = shots.filter(func(s): return s["left"] > 0)
	for z in zones:
		z["t"] += dt
		if not z["done"] and z["t"] >= z["delay"]:
			z["done"] = true
			w.combat.sparks(z["x"], z["z"], 4.0, 18, "#cfcfcf")
			for e in w.room.enemies.duplicate():
				if not e.dead and _flat(e, z["x"], z["z"]) <= z["r"] and e.y < (z["h"]["height"] if z["h"].get("height") else 120.0):
					var s: int = w.sgn(e.x - z["x"])
					hit(e, z["h"], {"bonus": z["bonus"], "dir": s if s else 1})
	zones = zones.filter(func(z): return z["t"] < z["delay"] + 0.35)
	for f in fields + beams:
		f["t"] -= dt
	fields = fields.filter(func(f): return f["t"] > 0)
	beams = beams.filter(func(b): return b["t"] > 0)
	for P in prisms:
		_prism(P, dt)
	prisms = prisms.filter(func(P): return P["t"] > 0)
	for b in barriers:
		b.art["t"] -= dt
		if b.art["t"] <= 0 or b.art["hits"] <= 0:
			_break(b)
	barriers = barriers.filter(func(b): return b.art["t"] > 0 and b.art["hits"] > 0)
	for d in decoys:
		d["t"] -= dt
		d["x"] = p.x + d["ox"]
		d["z"] = maxf(w.room.zr[0], minf(w.room.zr[1], p.z + d["oz"]))
	decoys = decoys.filter(func(d): return d["t"] > 0)
	for e in w.room.enemies:
		if e.vuln != null:
			e.vuln["t"] -= dt
			if e.vuln["t"] <= 0:
				e.vuln = null
		if e.root != null and freeze == null:
			e.root["t"] -= dt
			if e.root["t"] <= 0:
				e.root = null
		if e.pull != null and freeze == null:
			var P: Dictionary = e.pull
			P["t"] += dt
			var u: float = minf(1.0, P["t"] / P["T"])
			if not P.has("x0"):
				P["x0"] = e.x
				P["z0"] = e.z
			e.x = P["x0"] + (P["tx"] - P["x0"]) * u
			e.z = P["z0"] + (P["tz"] - P["z0"]) * u
			if u >= 1:
				e.pull = null


func _home(s: Dictionary, dt: float) -> void:
	var H: Dictionary = s["homing"]
	var L := _alive().filter(func(e): return not s["hits"].has(e) and (not H.get("moving_only") or e.speed > 8) and _far(e.x, e.z, s["x"], s["z"]) <= H["acquire_tiles"] * TILE \
		and (e.x - s["x"]) * w.sgn(s["vx"] if s["vx"] else 1.0) > -20)
	if L.is_empty():
		return
	var tg: E.Enemy = _sorted(L, func(e): return _far(e.x, e.z, s["x"], s["z"]))[0]
	var cur := atan2(s["vz"] / 0.7, s["vx"])
	var sp := sqrt(s["vx"] ** 2 + (s["vz"] / 0.7) ** 2)
	var d := atan2((tg.z - s["z"]) / 0.7, tg.x - s["x"]) - cur
	while d > PI:
		d -= 2 * PI
	while d < -PI:
		d += 2 * PI
	var mx: float = H["turn_deg_s"] * PI / 180 * dt
	var na := cur + maxf(-mx, minf(mx, d))
	s["vx"] = cos(na) * sp
	s["vz"] = sin(na) * sp * 0.7


func _prism(P: Dictionary, dt: float) -> void:
	P["t"] -= dt
	P["age"] += dt
	var B: Array = P["beads"]
	for e in w.room.enemies.duplicate():
		if e.dead or e.invuln > 0 or P["hits"].get(e, 0) >= P["max"] or P["age"] - P["last"].get(e, -99.0) < P["rehit"] - 1e-9 or e.y >= 70:
			continue
		var touch := false
		for i in B.size():
			for j in range(i + 1, B.size()):
				touch = touch or _seg(e.x, e.z / DS, B[i]["x"], B[i]["z"] / DS, B[j]["x"], B[j]["z"] / DS) < 14
		if touch:
			P["hits"][e] = P["hits"].get(e, 0) + 1
			P["last"][e] = P["age"]
			var s: int = w.sgn(e.x - w.p.x)
			hit(e, P["h"], {"bonus": P["bonus"], "no_hitstop": true, "dir": s if s else 1})


static func _seg(px: float, pz: float, ax: float, az: float, bx: float, bz: float) -> float:
	var vx := bx - ax
	var vz := bz - az
	var l := vx * vx + vz * vz
	var u := maxf(0.0, minf(1.0, ((px - ax) * vx + (pz - az) * vz) / (l if l else 1.0)))
	return sqrt((px - ax - u * vx) ** 2 + (pz - az - u * vz) ** 2)


# ------------------------------------------------------------------ constructs and enemies
func _break(b: E.Block) -> void:
	b.art["room"].blocks.erase(b)
	b.art["t"] = 0.0
	w.combat.sparks(b.x + b.w / 2, b.z + b.d / 2, 40.0, 12, "#cfcfcf")


func barrier_hit(b: E.Block, mult: float) -> void:
	b.art["hits"] -= 2 if mult >= (b.art["heavy"] if b.art["heavy"] else 1.5) else 1
	w.combat.sparks(b.x + b.w / 2, b.z + b.d / 2, 50.0, 8, "#d8d8d8")
	if b.art["hits"] <= 0:
		_break(b)


func barrier_between(e: E.Enemy):
	var p: E.Hero = w.p
	for b in barriers:
		if b.art["t"] <= 0 or b.art["hits"] <= 0:
			continue
		var n := maxi(1, ceili(absf(p.x - e.x) / 6))
		for i in n + 1:
			if w.ov(e.x + (p.x - e.x) * i / n, e.z + (p.z - e.z) * i / n, b):
				return b
	return null


func _field_mods(e: E.Enemy) -> Array:        ## [movement slow, attack slow, accuracy penalty]: the strongest of each kind
	var mv := 0.0
	var atk := 0.0
	var acc := 0.0
	for f in fields:
		var q: Variant = f["enemy"]
		if not q or _flat(e, f["x"], f["z"]) > f["r"]:
			continue
		var k := 1 - resist(e, f["resist"])
		mv = maxf(mv, w.nn(q.get("move_slow"), 0.0) * k)
		atk = maxf(atk, w.nn(q.get("attack_slow"), 0.0) * k)
		if q.get("eldritch_move_slow") and w.combat.enemy_stats(e)["eldritch"]:
			mv = maxf(mv, q["eldritch_move_slow"])
		if q.get("accuracy_penalty") and not (f["visual"] and _sees_through(e)):
			acc = maxf(acc, q["accuracy_penalty"])
	return [mv, atk, acc]


func ally_mods() -> Array:        ## [damage reduction, stagger reduction]
	var dr := 0.0
	var sr := 0.0
	for f in fields:
		var dz: float = (w.p.z - f["z"]) / DS
		if f["ally"] and sqrt((w.p.x - f["x"]) ** 2 + dz * dz) <= f["r"]:
			dr = maxf(dr, w.nn(f["ally"].get("damage_reduction"), 0.0))
			sr = maxf(sr, w.nn(f["ally"].get("stagger_reduction"), 0.0))
	return [dr, sr]


## one enemy's own update, slowed, rooted, frozen or fooled by a decoy
func update_enemy(e: E.Enemy, dt: float, step: Callable) -> void:
	if freeze != null and resist(e, "time") < 1 and not e.dead:
		return
	if not w.ailments.before_update(e, dt) and not e.dead:
		e.flash -= dt
		e.speed = 0.0
		return
	var x0 := e.x
	var z0 := e.z
	var F: Dictionary = w.ailments.foe_mods(e)
	var rl = e.rally
	var m: Array = [0.0, 0.0, 0.0] if e.dead or fields.is_empty() else _field_mods(e)
	var ta: float = (1 - m[1]) * F["attack_speed"] * (rl["rate"] if rl != null else 1.0)
	var tm: float = (1 - m[0]) * (0.0 if F["no_move"] else F["move"]) * (rl["speed"] if rl != null else 1.0)
	var p: E.Hero = w.p
	var keep := []
	if not e.dead and not decoys.is_empty() and not _sees_through(e):
		decoy_t = _sorted(decoys, func(d): return _far(d["x"], d["z"], e.x, e.z))[0]
		keep = [p.x, p.z, p.y, p.vx, p.vz]
		p.x = decoy_t["x"]
		p.z = decoy_t["z"]
		p.y = 0.0
		p.vx = 0.0
		p.vz = 0.0
	elif e.ai != null:
		var A = w.allegiance
		A.proxy = A.pick(e)
		if A.proxy != null:
			A.proxy_e = e
			keep = [p.x, p.z, p.y, p.vx, p.vz]
			p.x = A.proxy["o"].x
			p.z = A.proxy["o"].z
			p.y = 0.0
			p.vx = 0.0
			p.vz = 0.0
	step.call(e, dt * ta)
	w.allegiance.proxy = null
	w.allegiance.proxy_e = null
	if not keep.is_empty():
		p.x = keep[0]
		p.z = keep[1]
		p.y = keep[2]
		p.vx = keep[3]
		p.vz = keep[4]
		decoy_t = null
	if not e.dead:
		if e.root != null:
			e.x = x0
			e.z = z0
		elif ta > 0 and tm != ta:
			e.x = x0 + (e.x - x0) * tm / ta
			e.z = z0 + (e.z - z0) * tm / ta
	e.speed = _far(e.x, e.z, x0, z0) / maxf(dt, 1e-6)


func strike_decoy(d: Dictionary) -> void:
	w.combat.sparks(d["x"], d["z"], 40.0, 14, "#e8f0ff")
	d["t"] = 0.0
	decoys = decoys.filter(func(x): return not is_same(x, d))


## a hit on its way to the hero; true when an Art dealt with it
func incoming(e: E.Enemy, mult: float, kind: String, src) -> bool:
	var p: E.Hero = w.p
	if decoy_t != null:
		strike_decoy(decoy_t)
		return true
	if p.parry != null and w.nn(p.parry["a"]["parry"].get("eligible"), []).has("melee" if kind == "contact" else kind):
		var P: Dictionary = p.parry["a"]["parry"]
		p.parry = null
		w.foresight.parried(e)
		w.combat.sparks(p.x + p.face * 16, p.z, p.y + 44, 16, "#d9c8ff")
		w.combat.pop(p.x, p.z, p.y + 80, "Parry", "#d9c8ff")
		if not e.dead:
			react(e, {"stagger": P["stagger_s"]})
		if P.get("riposte") and not e.dead:
			var s: int = w.sgn(e.x - p.x)
			p.face = s if s else p.face
			var h: Dictionary = P["riposte"].duplicate()
			h["stagger_s"] = 0.0
			for q in strike_targets(h):
				hit(q, h, {"dir": p.face})
		p.inv = maxf(p.inv, 0.15)
		return true
	if p.reflect != null and kind == "projectile" and src != null and p.reflect["left"] > 0:
		p.reflect["left"] -= 1
		var es: Dictionary = w.combat.enemy_stats(e)
		shots.append({"x": src["x"], "z": src["z"], "y": src["y"], "vx": -src["vx"], "vz": -src["vz"], "left": 600.0, "r": src["r"], "h": {"fixed": w.combat.damage(es["atk"], src["mult"], 0.0, es["pierce"]) * p.reflect["mult"],
			"damage_type": "light", "knockback": 60.0}, "hits": {}, "max": 1, "homing": null, "blocked": true, "bonus": 1.0, "col": "#e8f0ff", "id": "reflect", "t": 0.0})
		w.combat.sparks(p.x + p.face * 12, p.z, p.y + 40, 10, "#e8f0ff")
		return true
	if kind in ["melee", "projectile"]:
		var acc: float = 1 - (1 - (_field_mods(e)[2] if not fields.is_empty() else 0.0)) * w.ailments.foe_mods(e)["accuracy"]
		if acc > 0 and w.rnd() < acc:
			w.combat.pop(p.x, p.z, p.y + 70, "Miss", "#9fb0c8")
			return true
	return false


func mitigate(d: float) -> float:
	var dr: float = ally_mods()[0]
	return maxf(1.0, RB.jsround(d * (1 - dr))) if dr else d


func absorb(d: float) -> Array:        ## [damage left, does it stagger]
	var p: E.Hero = w.p
	var s: Variant = p.shield
	if s == null:
		return [d, true]
	var a: float = minf(s["hp"], d)
	s["hp"] -= a
	var stag := true
	if s["stag"]:
		s["stag"] = false
		stag = false
	if s["hp"] <= 0:
		p.shield = null
		w.combat.sparks(p.x, p.z, p.y + 40, 16, "#fff2b0")
	if a:
		w.combat.pop(p.x, p.z, p.y + 86, "(%s)" % w.num(RB.jsround(a)), "#fff2b0")
	return [d - a, stag]


## Sophetia: Light Bolt replaces the melee combo while her powers are allowed
func basic():
	if blocked() or w.dis.has("offense"):
		return null
	for id in ch()["story"] + ch()["learned"]:
		if AB.has(id) and AB[id]["kind"] == "basic":
			return effective(id)
	return null


## the scripted first Devour: one named enemy, at any health, whatever Alex has learned; nothing else comes of it
func devour(id: String) -> void:
	var e = w.combat.enemy_by_id(id)
	if e == null or e.dead or w.hero != "alex":
		return
	var ok: Dictionary = effective("devour")["on_kill"]
	e.kill_credited = true
	e.dead = true
	e.dead_t = 0.0
	w.combat.on_death(e)
	w.combat.sparks(e.x, e.z, e.y, 26, "#7a1020")
	w.p.hp = minf(w.stat["max_hp"], w.p.hp + w.stat["max_hp"] * ok["heal_fraction_of_max"])
	sanity_change(w.hero, ok["sanity_self"], "self")
	w.popups.devoured(e)


func on_kill(e: E.Enemy) -> void:
	var p: E.Hero = w.p
	for k in ch()["toggles"].keys():
		var a := effective(k)
		var ok = a.get("on_kill")
		if not ok:
			continue
		if k == "devour":
			w.popups.devoured(e)
		if ok.get("heal_fraction_of_max"):
			p.hp = minf(w.stat["max_hp"], p.hp + w.stat["max_hp"] * ok["heal_fraction_of_max"])
		if ok.get("sanity_self"):
			sanity_change(w.hero, ok["sanity_self"] * cost_scale(a, "sanity", w.hero), "self")
		for P in passives(w.hero):
			grant_buff(P["passive"].get("on_devour_buff"), true)
