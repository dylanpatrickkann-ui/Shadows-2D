extends RefCounted
## Quest runtime (shadows2d.quest/1): a port of engine/shared/questfx.js, checked by the same vectors (tests/questfx/vectors.json).
## All state lives in story flags quest:<id>:...; this file keeps none. The game is reached only through `h`, the host:
##   quests, flags, party, level (values)   cond(c), run_effects(list), has_item(id), take_item(id), put(flag), drop(flag), notify(kind, data)

const RB := preload("res://runtime/room_builder.gd")
const OVER := ["completed", "failed", "archived"]

var h
var depth := 0
var scoped := false        ## the host knows which hub a quest belongs to
var listed := {}            ## quest id -> objectives_of(): the quest files never change while the game runs


func _init(host) -> void:
	h = host
	scoped = host.has_method("here")


static func key(q: String, k: String) -> String:
	return "quest:" + q + ":" + k


func _on(f: String) -> bool:
	return RB.yes(h.flags.get(f))


static func _nn(v, d):
	return d if v == null else v


static func stages(q: Dictionary) -> Array:
	return q["stages"] if q.get("stages") else [{"id": "main", "objectives": _nn(q.get("objectives"), [])}]


## every objective with the number of its stage: [[stage index, stage id, objective], ...]
static func objectives_of(q: Dictionary) -> Array:
	var out := []
	var S := stages(q)
	for i in S.size():
		for o in _nn(S[i].get("objectives"), []):
			out.append([i, S[i].get("id"), o])
	return out


func _all(q: Dictionary) -> Array:
	if not listed.has(q["id"]):
		listed[q["id"]] = objectives_of(q)
	return listed[q["id"]]


## Quests run in their own hub only (author, 2026-12-28). Flags of the others stay, so coming back resumes them.
## A host without here() (tests) runs every quest.
func _here(q: Dictionary) -> bool:
	return not scoped or h.here(q)


func _lead_ok(q: Dictionary) -> bool:
	return not q.get("lead") or h.party == null or h.party.has(q["lead"])


func _done(q: Dictionary, oid: String) -> bool:
	return _on(key(q["id"], "obj:" + oid))


# ------------------------------------------------------------------ what an objective type implies when it only names a target
static func _pick(t: Dictionary, names: Array) -> Dictionary:
	var o := {}
	for n in names:
		if t.get(n):
			o[n] = t[n]
	return o


static func trigger_of(o: Dictionary) -> Variant:        ## [event type, matching data] or null
	if o.get("on"):
		return o["on"]
	var t = o.get("target")
	if not t:
		return null
	match o.get("type"):
		"talk":
			if t.get("npc"):
				return ["npc", {"npc": t["npc"]}]
			return ["dialogue_node", _pick(t, ["dialogue", "node"])] if t.get("dialogue") else null
		"reach": return ["room_enter", _pick(t, ["room", "level"])] if t.get("room") else null
		"use_utility": return ["utility", {"utility": t["utility"]}] if t.get("utility") else null
		"defeat", "clear_encounter", "survive", "protect": return ["encounter_clear", _pick(t, ["room", "encounter"])] if t.get("room") else null
		"complete_dialogue": return ["dialogue_node", _pick(t, ["dialogue", "node"])] if t.get("dialogue") else null
		"complete_cinematic": return ["cinematic_end", {"cinematic": t["cinematic"]}] if t.get("cinematic") else null
		"escort": return ["follower_arrive", _pick(t, ["npc", "room", "marker"])] if t.get("npc") and t.get("room") else null
	return null


static func cond_of(o: Dictionary):
	if o.get("complete_if"):
		return o["complete_if"]
	var t = o.get("target")
	if not t:
		return null
	match o.get("type"):
		"discover": return {"flag": t["flag"]} if t.get("flag") else null
		"acquire": return {"has_item": t["item"]} if t.get("item") else null
		"complete_quest": return {"quest": {"id": t["quest"], "state": "completed"}} if t.get("quest") else null
	return null


static func guard_of(o: Dictionary):          ## a trigger completes the objective only while this holds
	if o.get("while"):
		return o["while"]
	var t = o.get("target")
	return {"follower": {"id": t["npc"], "with_leader": true}} if o.get("type") == "protect" and t and t.get("npc") else null


# ------------------------------------------------------------------ state, derived from the flags
func _satisfied(q: Dictionary, s: Dictionary) -> bool:
	var groups := {}
	for o in _nn(s.get("objectives"), []):
		var d := _done(q, o["id"])
		if o.get("group"):
			groups[o["group"]] = groups.get(o["group"], false) or d
		elif not o.get("optional") and not d:
			return false
	return not groups.values().has(false)


func _current(q: Dictionary) -> int:
	var S := stages(q)
	for i in S.size():
		if not _satisfied(q, S[i]):
			return i
	return S.size()


func _required_done(q: Dictionary) -> bool:
	return _current(q) >= stages(q).size()


func is_open(q: Dictionary, e: Array) -> bool:
	var o: Dictionary = e[2]
	if _done(q, o["id"]) or e[0] > _current(q):
		return false
	for r in _nn(o.get("requires"), []):
		if not _done(q, r):
			return false
	if o.get("group"):          # an alternative already chosen
		for x in _nn(stages(q)[e[0]].get("objectives"), []):
			if x.get("group") == o["group"] and x["id"] != o["id"] and _done(q, x["id"]):
				return false
	return true


func state(id: String) -> String:
	var q = h.quests.get(id)
	if q == null:
		return "unavailable"
	if _on(key(id, "archived")):
		return "archived"
	if _on(key(id, "done")):
		return "completed"
	if _on(key(id, "failed")):
		return "failed"
	if _on(key(id, "active")):
		return "ready" if q.get("turn_in") and _required_done(q) else "active"
	return "unavailable" if q.get("available_if") and not h.cond(q["available_if"]) else "available"


func _running(id: String) -> bool:            ## active or ready: cheaper than state()
	return _on(key(id, "active")) and not (_on(key(id, "archived")) or _on(key(id, "done")) or _on(key(id, "failed")))


func _effects(list) -> void:
	if list:
		h.run_effects(list)


# ------------------------------------------------------------------ changes
func start(id: String) -> bool:
	var q = h.quests.get(id)
	if q == null or state(id) != "available":
		return false
	h.put(key(id, "active"))
	h.notify("quest", {"quest": id, "state": "active"})
	_effects(q.get("on_start"))
	_progress(q)
	return true


func complete_objective(id: String, oid: String, force := false) -> bool:
	var q = h.quests.get(id)
	if q == null or not _running(id):
		return false
	var L := _all(q)
	for e in L:
		var o: Dictionary = e[2]
		if o["id"] != oid:
			continue
		if _done(q, oid) or (not force and not is_open(q, e)):
			return false
		h.put(key(id, "obj:" + oid))
		h.notify("objective", {"quest": id, "objective": oid})
		_effects(o.get("on_complete"))
		if o.get("group"):
			for x in L:
				if x[2].get("group") == o["group"] and x[2]["id"] != oid:
					_effects(x[2].get("on_skip"))
		return true
	return false


func _cleanup(q: Dictionary) -> void:
	for it in _nn(q.get("items"), []):
		var o: Dictionary = it if it is Dictionary else {"id": it}
		var to = o.get("transfer_to")
		if to and h.quests.has(to) and not OVER.has(state(to)):      # ownership moves to the successor
			continue
		if h.has_item(o["id"]):
			if o.get("evidence"):
				h.put(key(q["id"], "ev:" + o["id"]))
			h.take_item(o["id"])


func complete(id: String, force := false) -> bool:      ## rewards exactly once per run; quest items leave with it
	var q = h.quests.get(id)
	if q == null or not _running(id) or (not force and not _required_done(q)):
		return false
	h.put(key(id, "done"))
	_cleanup(q)
	if not _on(key(id, "paid")):
		h.put(key(id, "paid"))
		_effects(q.get("rewards"))
	var n := 1
	while _on(key(id, "run:%d" % n)):
		n += 1
	h.put(key(id, "run:%d" % n))
	_effects(q.get("on_complete"))
	h.notify("quest", {"quest": id, "state": "completed"})
	return true


func fail(id: String) -> bool:                          ## only where the quest was designed to fail
	var q = h.quests.get(id)
	if q == null or not q.get("can_fail") or not _running(id):
		return false
	h.put(key(id, "failed"))
	_cleanup(q)
	_effects(q.get("on_fail"))
	h.notify("quest", {"quest": id, "state": "failed"})
	return true


func archive(id: String) -> bool:
	if not state(id) in ["completed", "failed"]:
		return false
	h.put(key(id, "archived"))
	return true


func reset(id: String) -> bool:                         ## a repeatable quest is available again; its runs stay recorded
	var q = h.quests.get(id)
	if q == null or not q.get("repeatable") or not state(id) in ["completed", "archived"]:
		return false
	var runs := 0
	while _on(key(id, "run:%d" % (runs + 1))):
		runs += 1
	var top = q["repeatable"].get("max") if q["repeatable"] is Dictionary else null
	if top and runs >= top:
		return false
	for f in h.flags.keys():
		if f.begins_with(key(id, "")) and not (f.get_slice(":", f.get_slice_count(":") - 2) == "run" and f.get_slice(":", f.get_slice_count(":") - 1).is_valid_int()) and not f.contains(":ev:"):
			h.drop(f)
	return true


# ------------------------------------------------------------------ progress
func _progress(q: Dictionary) -> void:
	var id: String = q["id"]
	if not _lead_ok(q) or not _running(id):
		return
	if q.get("fail_if") and h.cond(q["fail_if"]):
		fail(id)
		return
	var L := _all(q)
	for e in L:                   # `retry` runs on_fail once per failure and keeps the objective open
		var o: Dictionary = e[2]
		if not o.get("fail_if"):
			continue
		var rk := key(id, "retry:" + o["id"])
		if not is_open(q, e) or not h.cond(o["fail_if"]):
			if _on(rk):
				h.drop(rk)
			continue
		if _on(rk):
			continue
		h.put(rk)
		h.notify("objective_failed", {"quest": id, "objective": o["id"], "retry": RB.yes(o.get("retry"))})
		_effects(o.get("on_fail"))
		if not o.get("retry") and fail(id):
			return
	var changed := true
	var guard := 0
	while changed and guard < 32:
		guard += 1
		changed = false
		for e in L:
			var q1 = cond_of(e[2])
			if q1 and is_open(q, e) and h.cond(q1):
				complete_objective(id, e[2]["id"])
				changed = true
	if not q.get("turn_in") and _required_done(q) and (not q.get("complete_if") or h.cond(q["complete_if"])):
		complete(id)


func tick() -> void:
	for id in h.quests:
		var q: Dictionary = h.quests[id]
		if not _here(q):
			continue
		var s = q.get("start")
		if s and s.get("when") and _lead_ok(q) and state(id) == "available" and h.cond(s["when"]):
			start(id)
		_progress(q)


## something happened (the names of World.events.hook): objectives that wait for it complete
func hook(type: String, data := {}) -> void:
	if depth > 6:
		return
	depth += 1
	data = {"level": h.level}.merged(data, true)
	for id in h.quests:
		var q: Dictionary = h.quests[id]
		if not _running(id) or not _here(q) or not _lead_ok(q):
			continue
		for e in _all(q):
			var on: Variant = trigger_of(e[2])
			if on == null or on[0] != type or not _match(on, data) or not is_open(q, e):
				continue
			var g = guard_of(e[2])
			if not g or h.cond(g):
				complete_objective(id, e[2]["id"])
		_progress(q)
	depth -= 1


static func _match(tr: Array, data: Dictionary) -> bool:
	var P: Dictionary = tr[1] if tr.size() > 1 and tr[1] else {}
	for k in P:
		if P[k] != data.get(k):
			return false
	return true


func effect(v) -> bool:
	if not v is Dictionary:
		return false
	if v.get("start"):
		return start(v["start"])
	if v.get("objective"):
		return complete_objective(_nn(v.get("quest"), ""), v["objective"], RB.yes(v.get("force")))
	if v.get("complete"):
		return complete(v["complete"], RB.yes(v.get("force")))
	if v.get("fail"):
		return fail(v["fail"])
	if v.get("archive"):
		return archive(v["archive"])
	return reset(v["reset"]) if v.get("reset") else false


func cond(k: String, v: Dictionary) -> bool:
	if k == "quest":
		var want = _nn(v.get("state"), "completed")
		var s := state(v["id"])
		return want.has(s) if want is Array else s == want
	var q = h.quests.get(v["quest"])
	var d: bool = q != null and _done(q, v["id"])
	return not d if v.get("done") is bool and v["done"] == false else d


## put a quest into a state: tests and Studio previews only
func force_state(id: String, st: String) -> bool:
	var q = h.quests.get(id)
	if q == null:
		return false
	for f in h.flags.keys():
		if f.begins_with(key(id, "")):
			h.drop(f)
	if st in ["available", "unavailable"]:
		return true
	h.put(key(id, "active"))
	var L := _all(q)
	if st in ["ready", "completed", "archived", "failed"]:
		for e in L:
			var o: Dictionary = e[2]
			if not o.get("optional") and (not o.get("group") or not L.any(func(x): return x[2].get("group") == o["group"] and x[2]["id"] < o["id"])):
				h.put(key(id, "obj:" + o["id"]))
	for f in {"completed": ["done", "paid", "run:1"], "archived": ["done", "paid", "run:1", "archived"], "failed": ["failed"]}.get(st, []):
		h.put(key(id, f))
	return true


# ------------------------------------------------------------------ what a journal would show (menu.gd, tab "Quests")
## started quests of leads in the party; never undiscovered ones, later stages, hidden objectives or the alternatives a choice closed
func journal(tracked = null) -> Array:
	var out := []
	for id in h.quests:
		var q: Dictionary = h.quests[id]
		var s := state(id)
		if s in ["available", "unavailable"] or not _lead_ok(q) or not _here(q):
			continue
		var cur := _current(q)
		var fin := OVER.has(s)
		var S := stages(q)
		var objs := []
		for e in _all(q):
			var o: Dictionary = e[2]
			var d := _done(q, o["id"])
			var op := not fin and is_open(q, e)
			if not d and (fin or e[0] > cur or o.get("hidden") or (not op and (o.get("group") or _nn(o.get("requires"), []).any(func(r): return not _done(q, r))))):
				continue
			objs.append({"id": o["id"], "title": _nn(o.get("title"), o["id"]), "stage": e[1], "done": d, "open": op, "optional": RB.yes(o.get("optional")), "type": o.get("type")})
		var J: Dictionary = _nn(q.get("journal"), {})
		var sc: Dictionary = _nn(q.get("scope"), {})
		var items: Array = _nn(q.get("items"), [])
		var here = null
		if not fin:
			here = S[mini(cur, S.size() - 1)].get("title")
		out.append({"id": id, "title": _nn(q.get("title"), id), "state": s, "section": "active" if s == "ready" else s, "category": _nn(q.get("category"), "side"),
			"mandatory": RB.yes(q.get("mandatory")) or q.get("category") == "main", "lead": q.get("lead"), "hub": sc.get("hub"), "level": sc.get("level"),
			"stage": here,
			"text": _nn(J.get({"completed": "completed", "archived": "completed", "failed": "failed"}.get(s, "summary")), _nn(J.get("summary"), "")),
			"objectives": objs, "items": items.map(func(i): return i["id"] if i is Dictionary else i).filter(func(i): return h.has_item(i)),
			"evidence": items.filter(func(i): return i is Dictionary and i.get("evidence") and _on(key(id, "ev:" + i["id"]))).map(func(i): return i["id"]),
			"tracked": tracked == id, "turn_in": s == "ready"})
	var rank := ["active", "completed", "failed", "archived"]
	var order := func(a): return [rank.find(a["section"]), 0 if a["mandatory"] else 1, str(_nn(a["hub"], "")), a["title"]]
	out.sort_custom(func(a, b):
		var x: Array = order.call(a)
		var y: Array = order.call(b)
		for i in x.size():
			if x[i] != y[i]:
				return x[i] < y[i]
		return false)
	return out
