extends RefCounted
## Which encounters are over: a port of engine/shared/encounterfx.js (design/rules/encounter-persistence.md). State lives only in
## story flags enc:<level>:<room>:<id>:cleared|paid. Host `h`: flags, level, put(flag), drop(flag), run_effects(list), fighting(room, id).

const RB := preload("res://runtime/room_builder.gd")
const MODES := ["legacy", "once", "repeatable", "resettable", "permanent"]

var h


func _init(host) -> void:
	h = host


func key(room: String, id: String) -> String:
	return "enc:%s:%s:%s" % [h.level, room, id]


static func mode_of(en) -> String:
	return en["persistence"] if en and MODES.has(en.get("persistence")) else "legacy"


func state(en: Dictionary, room: String) -> String:
	if h.fighting(room, en["id"]):
		return "active"
	if not RB.yes(h.flags.get(key(room, en["id"]) + ":cleared")):
		return "unstarted"
	return {"permanent": "completed", "resettable": "resettable", "once": "cleared"}.get(mode_of(en), "repeatable")


func can_start(en: Dictionary, room: String) -> bool:
	return state(en, room) in ["unstarted", "repeatable"]


func clear(en: Dictionary, room: String) -> void:       ## recorded every time; `rewards` pay once per save in every mode
	var k := key(room, en["id"])
	h.put(k + ":cleared")
	if en.get("rewards") and not RB.yes(h.flags.get(k + ":paid")):
		h.put(k + ":paid")
		h.run_effects(en["rewards"])


func reset(en: Dictionary, room: String) -> bool:
	if mode_of(en) != "resettable":
		return false
	h.drop(key(room, en["id"]) + ":cleared")
	return true


func level_start(rooms: Dictionary) -> void:            ## rooms: {id: [encounter data]}
	for r in rooms:
		for en in rooms[r]:
			if en.get("reset_on") and en["reset_on"].has("level_start"):
				reset(en, r)


static func _find(rooms: Dictionary, room, id):
	for en in rooms.get(room, []):
		if en["id"] == id:
			return en
	return null


func effect(v, rooms: Dictionary) -> bool:              ## {"reset": "<room>/<id>"} or {"clear": "<room>/<id>"}
	var which = (v["reset"] if v.get("reset") else v.get("clear")) if v is Dictionary else null
	if not which is String:
		return false
	var room: String = which.get_slice("/", 0)
	var en = _find(rooms, room, which.get_slice("/", 1))
	if en == null:
		return false
	if v.get("reset"):
		return reset(en, room)
	clear(en, room)
	return true


func cond(v: Dictionary, rooms: Dictionary) -> bool:    ## "cleared" also matches every state that follows a clear
	var en = _find(rooms, v["room"], v["id"])
	var s := state(en if en != null else {"id": v["id"]}, v["room"])
	var want = v["state"] if v.get("state") != null else "cleared"
	for q in (want if want is Array else [want]):
		if q == s or (q == "cleared" and s in ["cleared", "completed", "repeatable", "resettable"]):
			return true
	return false
