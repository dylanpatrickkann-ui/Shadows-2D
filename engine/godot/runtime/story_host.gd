extends RefCounted
## What the quest and encounter rules see of the game. They stay pure: tests give them a stand-in with the same members.

var w                       ## World
var hubs := {}              ## level -> hub

var quests: Dictionary:
	get: return w.c.data["QUESTS"]
var flags: Dictionary:
	get: return w.flags
var party: Array:
	get: return w.party
var level: String:
	get: return w.level


func _init(world) -> void:
	w = world


## a quest belongs to the levels of its hub (scope.hub; scope.level when it names no hub); without either it belongs everywhere
func here(q: Dictionary) -> bool:
	var s = q.get("scope")
	if not s or not s.get("level") or s["level"] == w.level:
		return true
	if not s.get("hub"):
		return false
	if hubs.is_empty():
		for o in quests.values():
			var c = o.get("scope")
			if c and c.get("hub") and c.get("level"):
				hubs[c["level"]] = c["hub"]
	return hubs.get(w.level) == s["hub"]


func cond(q) -> bool:
	return w.cond(q)


func run_effects(list) -> void:
	w.run_effects(list)


func has_item(id) -> bool:
	return w.inv.any(func(i): return i["id"] == id)


func take_item(id) -> void:
	w.inv = w.inv.filter(func(i): return i["id"] != id)


func put(f: String) -> void:
	w.flags[f] = 1
	w.events.hook("flag", {"flag": f})


func drop(f: String) -> void:
	w.flags.erase(f)


func fighting(room: String, id: String) -> bool:
	return w.enc != null and w.enc["room"] == room and w.enc["id"] == id


func notify(kind: String, d: Dictionary) -> void:
	if kind != "quest":
		return
	w.events.hook("quest", d)
	var q: Dictionary = quests[d["quest"]]
	if q.get("category") != "hidden" and not (q.get("notify") is bool and q["notify"] == false):
		w.audio.emit("quest_" + d["state"])
		w.say_toast({"active": "New quest: ", "completed": "Quest complete: "}.get(d["state"], "Quest failed: ") + (q["title"] if q.get("title") else d["quest"]), 2.6)
