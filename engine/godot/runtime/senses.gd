extends RefCounted
## Finding what can't be seen: the mind sweep (hold), trails only it shows, and the bearing toward another room
## (design/rules/act2-systems.md "Mind sweep", "Tracking"). Rooms: minds, trails; levels: tracks.

const RB := preload("res://runtime/room_builder.gd")

var w                       ## World
var sweep = null            ## {t, r} while it is held


func _init(world) -> void:
	w = world


func _tune(k: String) -> Dictionary:
	return w.c.data["ACT2R"][k]


func _can() -> bool:
	var C := _tune("sense")
	var D: Dictionary = w.c.data["CHARS"][w.hero]
	var need = w.nn(D.get("utility_requires"), {}).get(C["utility"])
	return w.combat.is_warlock(w.hero) and w.nn(D.get("utilities"), []).has(C["utility"]) and w.arts.is_open(w.hero) and not w.arts.blocked() \
		and (not need or RB.yes(w.flags.get(need))) and not (C.get("blocked_in_combat") and w.combat.busy())


## everyone within reach of a sweep: what the room names, then living enemies
func minds() -> Array:
	var out := []
	for m in w.nn(w.room.data.get("minds"), []):
		if not w.cond(m.get("if")):
			continue
		if m.get("npc"):
			for n in w.npcs_here():
				if n.id == m["npc"]:
					out.append(m.merged({"x": n.x, "z": n.z}, true))
					break
		else:
			out.append(m.merged({"x": w.jx(m["pos"]["x"]), "z": w.jz(m["pos"]["y"])}, true))
	for e in w.room.enemies:
		var D: Dictionary = w.nn(w.c.enemy(e.k), {})
		if not e.dead and D.get("family") != "construct":
			out.append({"id": null, "x": e.x, "z": e.z, "kind": "mist" if D.get("eldritch") else ("animal" if D.get("family") == "beast" else "human")})
	return out


func trails() -> Array:
	return w.nn(w.room.data.get("trails"), []).filter(func(T): return w.cond(T.get("if")))


func followed(T: Dictionary) -> int:                   ## how many of its points have been found
	return int(w.nn(w.flags.get(w.terrain.flag("trail", T["id"])), 0))


func tick(dt: float) -> void:
	var p = w.p
	if not w.keys.get("sense") or not _can() or p.atk != null or p.cast != null or p.dash != null or p.hurt_t > 0 or w.watchers.hold != null:
		sweep = null
		return
	if sweep == null:
		sweep = {"t": 0.0, "r": 0.0}
	var C := _tune("sense")
	sweep["t"] += dt
	sweep["r"] = w.jx(C["radius_px"]) * (0.5 if w.terrain.mist_at(p.x, p.z) != null else 1.0) * minf(1.0, sweep["t"] / 0.5)
	var ready: bool = sweep["t"] >= C["reveal_s"]
	for m in minds():
		var d: float = w.terrain._far(m["x"], m["z"], p.x, p.z)
		if not m.get("id") or d > sweep["r"] or not ready:
			continue
		var f: String = w.terrain.flag("sensed", m["id"])
		if not w.flags.get(f):
			w.flags[f] = 1
			w.run_effects(m.get("effects"))
			w.events.hook("sense", {"mind": m["id"]})
		if m.get("kind") == "repel" and d <= w.jx(w.nn(m.get("range"), C["repel_px"])):
			sweep = null
			p.hurt_t = 0.3
			var s: int = w.sgn(p.x - m["x"])
			p.kbx = (s if s else -1) * 90.0
			p.kbz = 0.0
			w.say_toast("Something pushes back.", 2.0)
			return
	for T in trails():
		var i := followed(T)
		if i >= T["points"].size() or not ready:
			continue
		var q: Dictionary = T["points"][i]
		if w.terrain._far(w.jx(q["x"]), w.jz(q["y"]), p.x, p.z) <= w.jx(_tune("tracking")["near_px"]):
			w.flags[w.terrain.flag("trail", T["id"])] = i + 1
			w.events.hook("trail", {"trail": T["id"], "point": i + 1})
			if i + 1 == T["points"].size():
				w.run_effects(T.get("effects"))


## the way toward a room: the first exit of the shortest path, or the marker itself when it is here. null: no way
func bearing(to: String, marker = null) -> Variant:
	if to == w.rk:
		var m = w.company._spot(w.room, {"marker": marker}) if marker else null
		return {"x": m["x"], "z": m["z"], "rooms": 0} if m != null else null
	var seen := {w.rk: true}
	var L: Array = w.room.exits.map(func(q): return [q.get("to_room"), q])
	var n := 1
	while not L.is_empty():
		var far := []
		for q in L:
			var a: Dictionary = q[1]["area"]
			if q[0] == to:
				return {"x": w.jx(a["x"] + a["w"] / 2), "z": w.jz(a["y"] + a["h"] / 2), "rooms": n}
			if seen.has(q[0]) or not w.rooms.has(q[0]):
				continue
			seen[q[0]] = true
			far += w.rooms[q[0]].exits.map(func(x): return [x.get("to_room"), q[1]])
		L = far
		n += 1
	return null


## the pull this lead feels now {dir, near, kind, confidence}, or null (level "tracks")
func track() -> Variant:
	for T in w.nn(w.c.data["levels"][w.level].get("tracks"), []):
		if (T.get("owner") and T["owner"] != w.hero) or not w.cond(T.get("if")):
			continue
		var B = bearing(T["room"], T.get("marker"))
		if B != null:
			var s: int = w.sgn(B["x"] - w.p.x)
			return {"dir": s if s else 1, "near": B["rooms"] == 0 and w.terrain._far(B["x"], B["z"], w.p.x, w.p.z) < w.jx(_tune("tracking")["near_px"]), "kind": T.get("kind"), "confidence": w.nn(T.get("confidence"), 0.7)}
	return null
