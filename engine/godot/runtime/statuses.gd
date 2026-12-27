extends RefCounted
## Status effect rules: a port of engine/shared/statusfx.js. Definitions are data (content/rules/status_effects.statuses.json).
## A target holds a plain map {id: {t, T, acc, mag}}. The same status never stacks: equal refreshes, stronger replaces, weaker is
## ignored; different ones coexist. ctx describes the target: {warlock, eldritch, mechanical, mana, boss, imm, resist, immune}.

const KEYS := ["move", "attack_speed", "physical_out", "magic_out", "eldritch_out", "damage_out", "damage_in", "eldritch_in",
	"accuracy", "dodge", "sanity_regen", "sanity_cost", "mana_cost", "resource_cost"]


static func _side(d: Dictionary, ctx: Dictionary) -> Dictionary:
	var s = d.get("warlock") if ctx.get("warlock") else d.get("other")
	return s if s else {}


static func _tags(d: Dictionary) -> Array:
	return d["tags"] if d.get("tags") else []


static func refuses(d: Dictionary, id: String, ctx: Dictionary) -> String:
	var im: Array = d["immune"] if d.get("immune") else []
	if (ctx.get("immune") and ctx["immune"].has(id)) or (im.has("mechanical") and ctx.get("mechanical")) or (im.has("warlock") and ctx.get("warlock")):
		return "immune"
	if d.get("requires") == "mana" and not ctx.get("mana"):
		return "no_mana"
	if d.get("requires") == "eldritch_user" and not (ctx.get("warlock") or ctx.get("eldritch")):
		return "not_eldritch"
	if _tags(d).has("hard_control") and ctx.get("imm", 0.0) > 0:
		return "control_immunity"
	return ""


## returns "" when applied, "refreshed" when it was already there, else the reason it was refused
static func apply(R: Dictionary, map: Dictionary, id: String, o := {}, ctx := {}) -> String:
	var d = R["statuses"].get(id)
	if d == null:
		return "unknown"
	var no := refuses(d, id, ctx)
	if no:
		return no
	if d.get("needs_magnitude") and not (o.get("magnitude") != null and o["magnitude"] > 0):
		return "needs_magnitude"
	var T = o["duration"] if o.get("duration") != null else d.get("duration_s")
	if T == null or not T > 0:
		return "needs_duration"
	if ctx.get("resist") and (_tags(d).has("control") or _tags(d).has("hard_control") or id == "slowed"):
		T *= 1 - minf(1.0, ctx["resist"].call({"rooted": "root", "slowed": "slow"}.get(id, "stun")))
		if T <= 1e-6:
			return "resisted"
	var mag: float = o["magnitude"] if o.get("magnitude") != null else 1.0
	var cur = map.get(id)
	if cur != null:
		if cur["mag"] > mag + 1e-9:
			return "weaker"
		cur["t"] = T if cur["mag"] < mag else maxf(cur["t"], T)
		cur["T"] = cur["t"]
		cur["mag"] = mag
		return "refreshed"
	map[id] = {"t": T, "T": T, "acc": 0.0, "mag": mag}
	if id == "intoxicated":           # drinking again replaces the hangover
		map.erase("hangover")
	return ""


## host: {dot(id, share of max HP), heal(share), sanity(amount), mana(share), expired(id)}, each optional
static func tick(R: Dictionary, map: Dictionary, dt: float, ctx: Dictionary, host: Dictionary) -> void:
	var step: float = R["tick_s"] if R.get("tick_s") else 1.0
	for id in map.keys():
		var s = map.get(id)
		if s == null:
			continue
		var d = R["statuses"].get(id)
		if d == null:
			map.erase(id)
			continue
		var on: float = minf(dt, s["t"])
		s["t"] -= dt
		s["acc"] += on
		var S := _side(d, ctx)
		var dot = d["dot"] if d.get("dot") else S.get("dot")
		while s["acc"] >= step - 1e-6:
			s["acc"] -= step
			if dot:
				var f: float = dot["hp_fraction_per_s"] * step
				if ctx.get("boss"):
					f = minf(f, R["boss_dot_cap_fraction_per_s"] * step)
				if host.has("dot"):
					host["dot"].call(id, f)
			if d.get("heal_from_magnitude") and host.has("heal"):
				host["heal"].call(s["mag"] * step)
			if S.get("sanity_per_s") and host.has("sanity"):
				host["sanity"].call(S["sanity_per_s"] * step)
			if d.get("mana") and host.has("mana"):
				host["mana"].call(d["mana"]["fraction_per_s"] * step)
		if s["t"] <= 1e-6 and is_same(map.get(id), s):
			map.erase(id)
			if host.has("expired"):
				host["expired"].call(id)
			if d.get("then"):
				apply(R, map, d["then"], {}, ctx)


static func mods(R: Dictionary, map: Dictionary, ctx := {}) -> Dictionary:       ## everything the statuses of one target multiply or forbid
	var m := {"no_move": false, "no_act": false, "no_conventional_cast": false}
	for k in KEYS:
		m[k] = 1.0
	for id in map:
		var d = R["statuses"].get(id)
		if d == null:
			continue
		for src in [d.get("mods"), _side(d, ctx).get("mods")]:
			for k in (src if src else {}):
				m[k] *= src[k]
		var q = d.get("magnitude_mod")
		if q:
			m[q["key"]] *= maxf(0.0, 1 + q["sign"] * map[id]["mag"])
		for k in ["no_move", "no_act", "no_conventional_cast"]:
			if d.get(k):
				m[k] = true
	return m


## by id or by tag. A purification (tag "magical") never removes "bound": that status carries the tag "chain".
static func cure(R: Dictionary, map: Dictionary, v: Dictionary) -> Array:
	var ids: Array = v["ids"] if v.get("ids") else []
	var tags: Array = v["tags"] if v.get("tags") else []
	var out := []
	for id in map.keys():
		var d = R["statuses"].get(id)
		if ids.has(id) or (d != null and tags.any(func(q): return _tags(d).has(q))):
			map.erase(id)
			out.append(id)
	return out
