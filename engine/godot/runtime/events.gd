extends RefCounted
## Named, conditioned event sequences (shadows2d.event/1, compiled by tools/cinefx.py). Steps run on the script runner.
## State: once-only completion in seen["ev:<id>"], as in the page's save.

var w
var waiting := []
var last := {}


func reset() -> void:
	waiting = []
	last = {}


func queue(id: String) -> void:
	if not w.c.data["EVENTS"].has(id):
		w.gap("event", id)
	elif not waiting.has(id):
		waiting.append(id)


## something happened in the game: quests hear it first, then events queue themselves
func hook(type: String, data := {}) -> void:
	if type != "quest":
		w.quests.hook(type, data)
	for id in w.c.data["EVENTS"]:
		var ev: Dictionary = w.c.data["EVENTS"][id]
		if ev.get("level") and ev["level"] != w.level:
			continue
		for tr in ev.get("on", []):
			if tr[0] == type and _match(tr, data):
				queue(id)
				break


static func _match(tr: Array, data: Dictionary) -> bool:
	var P: Dictionary = tr[1] if tr.size() > 1 and tr[1] else {}
	for k in P:
		if k != "area" and k != "clear" and P[k] != data.get(k):
			return false
	return (P.get("clear") == true) == (data.get("clear") == true)


func _ready_to_run(id: String) -> bool:
	var ev: Dictionary = w.c.data["EVENTS"][id]
	var n: float = w.seen.get("ev:" + id, 0)
	var R: Dictionary = ev["repeat"] if ev.get("repeat") else {}
	if (ev.get("level") and ev["level"] != w.level) or (ev.get("once") != false and n) or (R.get("max") and n >= R["max"]):
		return false
	if R.get("cooldown_s") and last.has(id) and w.t - last[id] < R["cooldown_s"]:
		return false
	return w.cond(ev.get("if"))


func tick() -> void:
	if waiting.is_empty() or w.run != null or w.cinema.cine != null or not w.dlg.is_empty():
		return
	while not waiting.is_empty():
		var id: String = waiting.pop_front()
		if _ready_to_run(id):
			_start(id)
			return


func _start(id: String) -> void:
	var ev: Dictionary = w.c.data["EVENTS"][id]
	last[id] = w.t
	if ev.get("checkpoint") == "before":
		w.run_effects([{"checkpoint": true}])
	w.run = {"q": w.nn(ev.get("steps"), []) + [{"__ev_done": id}], "cur": null, "t": 0.0, "ax": 0.0, "az": 0.0, "started": false, "dt": 0.0, "ev": id}
	w.p.vx = 0.0
	w.p.vz = 0.0


func done(id: String) -> void:
	var ev: Dictionary = w.c.data["EVENTS"][id]
	w.seen["ev:" + id] = w.seen.get("ev:" + id, 0) + 1
	w.run_effects(ev.get("on_complete"))
	if ev.get("checkpoint") == "after":
		w.run_effects([{"checkpoint": true}])
	hook("event_end", {"event": id})


func room_change() -> void:
	if w.run == null or not w.run.get("ev"):
		return
	var ev: Dictionary = w.c.data["EVENTS"][w.run["ev"]]
	if w.nn(ev.get("interrupt"), []).has("room_change") and not (w.run["cur"] != null and w.run["cur"].has("go")):
		w.cinema.script_cleanup()
		w.run_effects(ev.get("on_cancel"))


## an event started by talking to this NPC, in place of the NPC's own dialogue
func npc(id: String) -> bool:
	var took := false
	w.quests.hook("npc", {"npc": id})
	for k in w.c.data["EVENTS"]:
		var ev: Dictionary = w.c.data["EVENTS"][k]
		if ev.get("level") and ev["level"] != w.level:
			continue
		if not ev.get("on", []).any(func(x): return x[0] == "npc" and _match(x, {"npc": id})):
			continue
		if ev.get("consume"):
			if not took and w.run == null and _ready_to_run(k):
				took = true
				_start(k)
		else:
			queue(k)
	return took
