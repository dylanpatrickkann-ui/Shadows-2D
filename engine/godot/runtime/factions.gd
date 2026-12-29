extends RefCounted
## Faction rules: a port of engine/shared/factionfx.js. Relations are data (content/rules/factions.factions.json); what the story
## changed is a list of {from, toward, is} records that the game saves.

const RELATIONS := ["hostile", "neutral", "friendly", "afraid"]


static func relation(F: Dictionary, from, toward, story: Array) -> String:
	if not from or not toward:
		return F["default_relation"]
	for i in range(story.size() - 1, -1, -1):
		if story[i]["from"] == from and story[i]["toward"] == toward:
			return story[i]["is"]
	if from == toward:
		return "friendly"
	var q = F["relations"].get(from, {}).get(toward)
	return q if q else F["default_relation"]


## a faction is a name, or {default, rules: [{if, is}]} where the first rule that holds decides (who leads, what has happened)
static func pick(v, cond: Callable):
	if not v is Dictionary:
		return v if v else null
	for r in (v["rules"] if v.get("rules") else []):
		if cond.call(r.get("if")):
			return r["is"]
	return v.get("default")


static func hero_faction(F: Dictionary, hero: String, cond: Callable):
	return pick(F["heroes"].get(hero), cond)


## one record per pair; is: null forgets it. Returns the new list, or null when a name is unknown.
static func change(F: Dictionary, story: Array, v: Dictionary):
	if not F["factions"].has(v.get("from")) or not F["factions"].has(v.get("toward")) or (v.get("is") != null and not RELATIONS.has(v["is"])):
		return null
	var out := story.filter(func(r): return not (r["from"] == v["from"] and r["toward"] == v["toward"]))
	if v.get("is") != null:
		out.append({"from": v["from"], "toward": v["toward"], "is": v["is"]})
	return out


## how a member of faction f sees the controlled hero (kinship with warlocks is a locked rule, not a relation)
static func toward_hero(F: Dictionary, f, hero: String, warlock: bool, no_kin: bool, cond: Callable, story: Array) -> String:
	var K = F.get("warlock_kin")
	if warlock and K and K["factions"].has(f) and not no_kin:
		return K["is"]
	return relation(F, f, hero_faction(F, hero, cond), story)
