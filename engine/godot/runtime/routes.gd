extends RefCounted
## Campaign routes: a port of engine/shared/routefx.js (design/rules/act2-systems.md "Routes"). Each lead keeps their own place, pockets,
## money, goal and followers; levels and Arts already live per character. Pure bookkeeping on plain data; the world takes and
## restores the snapshots. Which hub order is allowed is author decision A1 (open), so `order` is data.

const FIELDS := ["level", "cp", "goal", "inv", "marks", "earned", "roster", "rosters", "party", "followers"]


static func make(leads: Array, o := {}) -> Dictionary:
	var L := {}
	for l in leads:
		L[l] = {"hub": 0, "hubs": int(o["hubs"]) if o.get("hubs") else 5, "done": false, "snap": null}
	return {"v": 1, "active": null, "order": o["order"] if o.get("order") else "free", "leads": L}


## may this lead be played now? "tiered": nobody starts hub N + 1 before every lead has finished hub N
static func can_play(R: Dictionary, lead: String) -> bool:
	var L = R["leads"].get(lead)
	if L == null or L["done"]:
		return false
	return R["order"] != "tiered" or R["leads"].values().all(func(x): return x["done"] or L["hub"] <= x["hub"])


static func store(R: Dictionary, lead: String, save: Dictionary) -> void:
	if not R["leads"].has(lead):
		return
	var s := {}
	for k in FIELDS:
		if save.has(k):
			s[k] = save[k]
	R["leads"][lead]["snap"] = s.duplicate(true)


## the save that puts `lead` in control: shared flags and characters from `save`, everything else from the lead's own snapshot, or
## from `entry` where their route starts. Another lead's items, money, party or goal never come along.
static func resume(R: Dictionary, lead: String, save: Dictionary, entry = null):
	var L = R["leads"].get(lead)
	var src = L["snap"] if L != null and L["snap"] else entry
	if not src or not src.get("level"):
		return null
	var out := save.duplicate(true)
	for k in FIELDS:
		out.erase(k)
	out.merge({"inv": [], "marks": 0.0, "earned": 0.0, "party": [lead], "cp": null, "goal": null}, true)
	out.merge(src.duplicate(true), true)
	out["hero"] = lead
	return out


## false when there was nothing to finish
static func finish_hub(R: Dictionary, lead: String) -> bool:
	var L = R["leads"].get(lead)
	if L == null or L["done"]:
		return false
	L["hub"] += 1
	if L["hub"] >= L["hubs"]:
		L["done"] = true
		L["snap"] = null
	return true


static func all_done(R: Dictionary) -> bool:
	return R["leads"].values().all(func(l): return l["done"])


## condition {"route": {all_done} | {lead, done, hub_gte, playable, active}}
static func cond(R, v: Dictionary) -> bool:
	if not R:
		return false
	if v.get("all_done") != null:
		return all_done(R) == bool(v["all_done"])
	var L = R["leads"].get(v.get("lead"))
	if L == null:
		return false
	return (v.get("done") == null or L["done"] == bool(v["done"])) and (v.get("hub_gte") == null or L["hub"] >= v["hub_gte"]) \
		and (v.get("playable") == null or can_play(R, v["lead"]) == bool(v["playable"])) and (v.get("active") == null or (R["active"] == v["lead"]) == bool(v["active"]))
