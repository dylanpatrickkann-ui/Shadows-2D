extends RefCounted
## Moments that stop the world until they are over: reading a mind, charming, repair and glyph puzzles, scrying, memories
## (design/rules/utilities-alpha.md, act2-systems.md). `open` is the one that shows; world.gd steps nothing else meanwhile.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")

var w                       ## World
var open = null             ## {kind: telepathy|charm_result|repair|arcane|scry|memory, ...}
var waiting := []           ## memories to show once the fight, the scene or the talk is over


func _init(world) -> void:
	w = world


func reset() -> void:
	open = null
	waiting = []


func _show(m: Dictionary) -> bool:
	open = m
	w.p.vx = 0.0
	w.p.vz = 0.0
	return true


func _press(L: Array) -> bool:
	return L.any(func(k): return RB.yes(w.pressed.get(k)))


func step(dt: float) -> void:
	match open["kind"]:
		"telepathy": _telepathy(dt)
		"charm_result":
			if _press(["utility", "use", "jump"]):
				_charmed()
		"repair", "arcane": _puzzle()
		"scry":
			open["t"] += dt
			if _press(["use", "utility", "jump", "attack"]) and open["t"] >= w.c.data["ACT2R"]["scry"]["settle_s"]:
				_scried()
			elif w.pressed.get("inv"):
				open = null
		"memory": _memory(dt)


func _say(n: E.Npc, s: String) -> void:
	w.dlg.append({"who": n.name, "s": s})


# ------------------------------------------------------------------ telepathy: stop the moving mark inside the window
func telepathy(n) -> bool:
	if n == null or not w.npcs_here().has(n) or not w.near_npc(n) or not n.data.get("telepathy") or w.utilities.refuses(n) or w.utilities.has("mind_read", n.id) \
			or not w.c.data["dialogue"].has(n.data["telepathy"].get("dialogue")):
		return false
	var q: float = w.nn(n.data["telepathy"].get("window_fraction"), w.c.data["UTILITIES"]["telepathy"]["tuning"]["window_fraction"])
	w.dlg = []
	return _show({"kind": "telepathy", "npc": n, "hero": w.hero, "pos": 0.0, "t": 0.0, "width": q, "start": w.rnd() * (1 - q)})


func _telepathy(dt: float) -> void:
	var T: Dictionary = w.c.data["UTILITIES"]["telepathy"]["tuning"]
	if not w.pressed.get("utility"):
		open["t"] += dt
		var q := fmod(open["t"] * T["speed_per_s"], 2.0)
		open["pos"] = q if q <= 1 else 2 - q
		return
	var m: Dictionary = open
	var n: E.Npc = m["npc"]
	var tp: Dictionary = n.data["telepathy"]
	open = null
	w.dlg = []
	if m["pos"] >= m["start"] and m["pos"] <= m["start"] + m["width"]:
		w.flags[w.utilities.key("mind_read", n.id)] = 1
		w.run_effects(tp.get("effects"))
		if tp.get("memory"):
			w.run_effects([{"memory": tp["memory"]}])
		w.talk_tree(tp["dialogue"])
	else:
		w.flags[w.utilities.key("mind_failed", n.id)] = 1
		w.arts.sanity_change(m["hero"], -T["failure_sanity"], "external")
		_say(n, "What was that? Stay out of my head. Neither of you is getting another word out of me.")
	w.talk_npc = null


# ------------------------------------------------------------------ charm: one roll per person, difficulty never shown
func charm(n) -> bool:
	if n == null or not w.npcs_here().has(n) or not w.near_npc(n) or not n.data.get("charm") or w.utilities.has("charm_attempted", n.id) or not w.c.data["dialogue"].has(n.data["charm"].get("dialogue")):
		return false
	w.flags[w.utilities.key("charm_attempted", n.id)] = 1
	var roll: int = 1 + int(floor(w.rnd() * w.c.data["UTILITIES"]["charm"]["tuning"]["die_sides"]))
	w.dlg = []
	return _show({"kind": "charm_result", "roll": roll, "success": roll >= n.data["charm"]["difficulty"], "npc": n})


func _charmed() -> void:
	var m: Dictionary = open
	open = null
	if m["success"]:
		w.run_effects(m["npc"].data["charm"].get("effects"))
		w.talk_tree(m["npc"].data["charm"]["dialogue"])
	else:
		_say(m["npc"], "Nice try. Anything else you wanted to talk about?")
	w.talk_npc = null


# ------------------------------------------------------------------ puzzles: no clock, free retries, can be left
func repair(P) -> bool:
	if not w.dlg.is_empty() or P == null or not P.data.get("repair") or w.utilities.has("repaired", P.id):
		return false
	return _show({"kind": "repair", "prop": P, "cfg": P.data["repair"], "sel": 0, "message": "",
		"cells": P.data["repair"]["cells"].map(func(q): return q.merged({"rotation": int(w.nn(q.get("rotation"), 0))}, true))})


func arcane(P) -> bool:
	if not w.dlg.is_empty() or P == null or not P.data.get("arcane"):
		return false
	var L: Array = w.nn(P.data["arcane"].get("slots"), [])
	return _show({"kind": "arcane", "prop": P, "cfg": P.data["arcane"], "stage": "interpret", "sel": maxi(0, L.find(null)), "slots": L.duplicate(), "message": ""})


func arcane_done() -> bool:
	return w.utilities.has("arcane_done", open["prop"].id)


static func mask(cell: Dictionary) -> int:             ## open sides of a turned cell: 1 up, 2 right, 4 down, 8 left
	var m := int(cell["mask"])
	for i in cell["rotation"]:
		m = ((m << 1) & 15) | (m >> 3)
	return m


func _connected() -> bool:
	var C: Array = open["cells"]
	var cols := int(open["cfg"]["cols"])
	var src := int(open["cfg"]["source"])
	var sink := int(open["cfg"]["sink"])
	if not mask(C[src]) & 8 or not mask(C[sink]) & 2:
		return false
	var seen := {src: true}
	var L := [src]
	while not L.is_empty():
		var i: int = L.pop_front()
		for q in [[0, -1, 1, 4], [1, 0, 2, 8], [0, 1, 4, 1], [-1, 0, 8, 2]]:
			var x: int = i % cols + q[0]
			var y: int = i / cols + q[1]
			var j := y * cols + x
			if x < 0 or x >= cols or y < 0 or j >= C.size() or seen.has(j) or not mask(C[i]) & q[2] or not mask(C[j]) & q[3]:
				continue
			seen[j] = true
			L.append(j)
	return seen.has(sink)


func submit() -> void:
	var m: Dictionary = open
	if m["kind"] == "arcane" and m["stage"] == "interpret":
		if m["slots"].is_empty() or arcane_done():
			open = null
		else:
			m["stage"] = "edit"
		return
	if not (_connected() if m["kind"] == "repair" else m["slots"] == m["cfg"]["solution"]):
		m["message"] = "The circuit is still open. Keep adjusting." if m["kind"] == "repair" else "The inscription is incomplete. Check the clues."
		return
	open = null
	w.audio.emit("puzzle_done")
	w.flags[w.utilities.key("repaired" if m["kind"] == "repair" else "arcane_done", m["prop"].id)] = 1
	w.run_effects(m["cfg"].get("effects"))
	w.say_toast("Repair complete." if m["kind"] == "repair" else "The glyph responds.", 2.5)


func change() -> void:                                 ## turn the chosen cell, or put the next glyph in the chosen gap
	var m: Dictionary = open
	w.audio.emit("puzzle_turn")
	if m["kind"] == "repair":
		if not m["cells"][m["sel"]].get("fixed"):
			m["cells"][m["sel"]]["rotation"] = (m["cells"][m["sel"]]["rotation"] + 1) % 4
	elif m["stage"] == "edit" and m["cfg"]["slots"][m["sel"]] == null:
		var G: Array = w.c.data["UTILITIES"]["arcane"]["glyphs"].map(func(g): return g["id"])
		m["slots"][m["sel"]] = G[(G.find(m["slots"][m["sel"]]) + 1) % G.size()]
	m["message"] = ""


func _puzzle() -> void:
	var m: Dictionary = open
	if w.pressed.get("inv"):
		open = null
		return
	if m["kind"] == "arcane" and m["stage"] == "interpret":
		if _press(["utility", "use", "jump"]):
			submit()
		return
	var n: int = m["cells"].size() if m["kind"] == "repair" else m["slots"].size()
	var cols: int = int(m["cfg"]["cols"]) if m["kind"] == "repair" else n
	for q in [["left", n - 1], ["right", 1], ["up", n - cols], ["down", cols]]:
		if w.pressed.get(q[0]):
			m["sel"] = (m["sel"] + q[1]) % n
	if _press(["utility", "jump"]):
		change()
	if w.pressed.get("use"):
		submit()


# ------------------------------------------------------------------ scrying: Sophetia reads a direction, never a place
func scry_prop() -> Variant:
	if w.hero != "sophetia" or w.p.y >= 40:
		return null
	for P in w.room.props:
		if P.data.get("scry") and not P.hid and (P.cond == null or w.cond(P.cond)) and sqrt((P.cx - w.p.x) ** 2 + (P.zf - w.p.z) ** 2) < 80 * w.K:
			return P
	return null


func scry(P: E.Prop) -> bool:
	var Y: Dictionary = P.data["scry"]
	var D = w.c.data["ACT2R"]["scry"]["devices"].get(Y.get("device"))
	if D == null:
		return false
	if D.get("requires") and not RB.yes(w.flags.get(D["requires"])):
		w.say_toast("She hasn't learned to read this one.", 1.8)
		return true
	var B = w.senses.bearing(Y["target"]["room"], Y["target"].get("marker")) if Y.get("target") else null
	return _show({"kind": "scry", "prop": P, "t": 0.0, "conf": clampf(w.nn(Y.get("confidence"), 0.6) - w.nn(Y.get("noise"), 0.0), 0.0, 1.0),
		"dir": Y["direction"] if Y.get("direction") else (("right" if B["x"] >= P.cx else "left") if B != null else "still")})


func _scried() -> void:
	var P: E.Prop = open["prop"]
	var Y: Dictionary = P.data["scry"]
	open = null
	var f: String = w.terrain.flag("scried", P.id)
	var first: bool = not w.flags.get(f)
	w.flags[f] = 1
	if first:
		w.run_effects(Y.get("effects"))
	w.events.hook("scry", {"prop": P.id})
	var S = Y.get("set")          # several readings that only mean something together
	if S and first:
		var k := "a2:scryset:%s:" % S["id"]
		var n: int = w.flags.keys().filter(func(q): return q.begins_with(k)).size() + 1
		w.flags["%s%s/%s" % [k, w.rk, P.id]] = 1
		if n >= S["of"]:
			w.run_effects(S.get("effects"))


# ------------------------------------------------------------------ memories: can be skipped; the outcome is the same and is given once
func remember(id: String) -> void:
	waiting.append(id)


func next_memory() -> void:
	if waiting.is_empty() or open != null or w.combat.busy() or w.run != null or w.cinema.cine != null or not w.dlg.is_empty():
		return
	var id: String = waiting.pop_front()
	if w.c.data["MEMORIES"].has(id):
		_show({"kind": "memory", "id": id, "i": 0, "t": 0.0, "pos": 0.0, "miss": 0})


## what Devour took with the body: a spawn may carry "devour_memory"
func devoured(e: E.Enemy) -> void:
	var M = e.spawn_cfg.get("devour_memory") if e.spawn_cfg else null
	w.events.hook("devour", {"enemy": e.k, "spawn": e.id})
	if M and w.c.data["MEMORIES"].has(M) and not w.flags.get("memory:" + M) and not waiting.has(M):
		waiting.append(M)


func _memory(dt: float) -> void:
	var m: Dictionary = open
	var F: Array = w.c.data["MEMORIES"][m["id"]]["fragments"]
	m["t"] += dt
	m["pos"] = fmod(m["t"] * 0.55, 1.0)
	if w.pressed.get("inv"):
		_remembered()
		return
	if m["t"] <= 0.25 or not _press(["use", "utility", "jump", "attack"]):
		return
	if F[m["i"]].get("focus") and absf(m["pos"] - 0.5) > 0.2:       # out of focus: look again, once
		m["miss"] += 1
		m["t"] = 0.0
		if m["miss"] < 2:
			return
	m["miss"] = 0
	m["t"] = 0.0
	m["i"] += 1
	if m["i"] >= F.size():
		_remembered()


func _remembered() -> void:
	var id: String = open["id"]
	open = null
	if not w.flags.get("memory:" + id):
		w.flags["memory:" + id] = 1
		w.run_effects(w.c.data["MEMORIES"][id].get("effects"))
	w.events.hook("memory", {"memory": id})
