extends RefCounted
## Precognition shows blows before they come; it never moves the hero. Here too: noticing an evade, striking a marked shot out of the
## air, and the drills that count both (room "drills"; design/rules/act2-systems.md "Precognition", "Training").

const E := preload("res://runtime/entities.gd")

var w                       ## World
var drill = null            ## {d, i, n, t}: the lesson under way
var blind := false
var seen := {}              ## enemy -> {ph, atk, hit, near, ev}: the attack being watched


func _init(world) -> void:
	w = world


func reset() -> void:
	drill = null
	room_enter()


func room_enter() -> void:
	blind = false
	seen = {}


func _watch(e: E.Enemy) -> Dictionary:
	if not seen.has(e):
		seen[e] = {"ph": null, "atk": null, "hit": false, "near": false, "ev": -9.0}
	return seen[e]


# ------------------------------------------------------------------ evades
func evaded(e, how: String) -> void:
	var pc: bool = w.arts.precognition()
	w.events.hook("evade", {"how": how, "foreseen": pc})
	if e != null:
		_watch(e)["ev"] = w.t
	if drill != null and step()["kind"] == "evade" and (not step().get("foreseen") or pc):
		count()


func struck(e) -> void:
	if e != null:
		_watch(e)["hit"] = true


func parried(e) -> void:
	_watch(e)["ev"] = w.t
	w.events.hook("parry")
	if drill != null and step()["kind"] == "parry":
		count()


func landed() -> void:                                 ## a blow of the hero's reached someone
	if drill != null and step()["kind"] == "hit":
		count()


func tick(dt: float) -> void:
	for e in w.room.enemies:
		if e.ai == null:
			continue
		var q := _watch(e)
		var was = q["ph"]
		q["ph"] = e.ph
		if was == "active" and e.ph != "active" and not e.dead:       # it struck at someone near, missed, and no dodge was counted already
			var a = e.ai["attacks"].get(q["atk"])
			var A = a.get("active") if a else null
			if not q["hit"] and A and (A.get("hit") or w.nn(A.get("events"), []).any(func(h): return h.get("multiplier") != null)) and q["ev"] < w.t - 0.5 and q["near"]:
				evaded(e, "step")
		if e.ph == "active":
			if was != "active":
				q["hit"] = false
				q["atk"] = e.atk_id
				q["near"] = false
			if w.combat.dist(e) < 150:
				q["near"] = true
	for s in w.shots:
		var d := sqrt((s["x"] - w.p.x) ** 2 + (s["z"] - w.p.z) ** 2)
		s["close"] = minf(s.get("close", 1e9), d)
		if not s.get("passed") and s["close"] < w.jx(w.c.data["ACT2R"]["precognition"]["evade_window_px"]) and d > s["close"] + 26:
			s["passed"] = true
			evaded(s["owner"], "shot")
	if drill != null:
		drill["t"] += dt
		if step()["kind"] == "survive" and drill["t"] >= step()["seconds"]:
			_next()


## a shot marked "deflect" is struck out of the air by a basic attack; "foreseen" ones only while Precognition is on
func deflect() -> bool:
	var C: Dictionary = w.c.data["ACT2R"]["deflect"]
	for s in w.shots:
		if not s.get("deflect") or s["life"] <= 0:
			continue
		var f: float = (s["x"] - w.p.x) * w.p.face
		if f < -6 or f > C["reach_px"] or absf(s["z"] - w.p.z) > C["depth_px"] or (s["deflect"] is String and s["deflect"] == "foreseen" and not w.arts.precognition()):
			continue
		s["life"] = 0.0
		w.combat.sparks(s["x"], s["z"], s["y"], 12, "#e8e8f0")
		w.combat.pop(w.p.x, w.p.z, w.p.y + 84, "Deflect", "#d9c8ff")
		w.events.hook("deflect")
		if s["owner"] != null and not s["owner"].dead:
			w.combat._fire(s["owner"], "shot_deflected")
		if drill != null and step()["kind"] == "deflect":
			count()
		return true
	return false


# ------------------------------------------------------------------ drills: {id, title, blindfold, steps: [{kind: evade|deflect|hit|parry|survive, n, seconds, foreseen}], on_start, on_step, on_done}
func step() -> Dictionary:
	return drill["d"]["steps"][drill["i"]]


func start(v) -> void:                                 ## a drill id, or "stop"
	if v == null or v == "stop":
		drill = null
		blind = false
		return
	for d in w.nn(w.room.data.get("drills"), []):
		if d["id"] == v:
			drill = {"d": d, "i": 0, "n": 0, "t": 0.0}
			blind = w.RB.yes(d.get("blindfold"))
			w.run_effects(d.get("on_start"))
			return


func count() -> void:
	drill["n"] += 1
	if drill["n"] >= (step()["n"] if step().get("n") else 1):
		_next()


func _next() -> void:
	var d: Dictionary = drill["d"]
	w.events.hook("drill", {"drill": d["id"], "step": drill["i"]})
	if drill["i"] + 1 >= d["steps"].size():
		drill = null
		blind = false
		w.flags[w.terrain.flag("drilled", d["id"])] = 1
		w.run_effects(d.get("on_done"))
		return
	drill["i"] += 1
	drill["n"] = 0
	drill["t"] = 0.0
	w.run_effects(d.get("on_step"))


func line() -> String:
	var s := step()
	return "%s%s  %s" % [d_title(), {"evade": "evade", "deflect": "deflect", "hit": "land a hit", "parry": "parry", "survive": "hold on"}[s["kind"]],
		"%d s" % ceili(s["seconds"] - drill["t"]) if s["kind"] == "survive" else "%d / %d" % [drill["n"], s["n"] if s.get("n") else 1]]


func d_title() -> String:
	return drill["d"]["title"] + ": " if drill["d"].get("title") else ""


# ------------------------------------------------------------------ what Precognition shows (read by the view; no rule depends on it)
func power() -> Variant:                               ## its {lead_s, radius_tiles, show_areas}, or null while it is off
	if not w.arts.precognition():
		return null
	for k in w.arts.ch()["toggles"]:
		if w.arts.AB.has(k) and w.arts.AB[k].get("predict"):
			return w.arts.effective(k)["predict"]
	return null


## [seconds until it may start, seconds until it strikes], or null when no attack is coming
static func intent(e: E.Enemy) -> Variant:
	var t := maxf(0.0, e.t)
	if e.ai == null:
		return [0.0, e.t] if e.state == "windup" else ([t, t + 0.7] if e.state == "hover" else null)
	if e.ph == "tell":
		return [0.0, e.t]
	if e.ph != null or not e.aggro or e.st == e.ai["stagger"]["state"] or is_inf(e.t):
		return null
	var nx = e.ai["states"].get(e.st, {}).get("then") if e.ai["states"].get(e.st) else null
	var goes := func(q): return q is String and (q == "@attack" or q.begins_with("attack:"))
	var ok: bool = (not e.ai.get("engage") or e.ai["engage"] == e.st) if nx == null else (nx.any(func(x): return goes.call(x.get("to"))) if nx is Array else goes.call(nx))
	return [t, t + 0.6] if ok else null


## [[enemy, seconds until it strikes]]
func threats() -> Array:
	var P = power()
	if P == null:
		return []
	var R: float = P["radius_tiles"] * w.arts.TILE if P.get("radius_tiles") != null else P["radius_px"]
	var out := []
	for e in w.room.enemies:
		var q = intent(e) if not e.dead and not e.yielded and not e.hidden else null
		if q != null and q[0] <= P["lead_s"] and w.combat.dist(e) <= R and (e.ai != null or w.combat.dist(e) < 280):
			out.append([e, q[1]])
	return out


## what the room itself is about to do: [["trap", trap, seconds] | ["turn", watcher, seconds]]
func omens() -> Array:
	var P = power()
	if P == null:
		return []
	var lead: float = P["lead_s"] * w.c.data["ACT2R"]["precognition"]["environment_lead_scale"]
	var R: float = P["radius_tiles"] * w.arts.TILE if P.get("radius_tiles") != null else P["radius_px"]
	var out := []
	for h in w.terrain.hazards:
		var e = w.terrain.eta(h)
		if e != null and e <= lead and w.terrain._far(h["x"] + h["w"] / 2, h["z"] + h["d"] / 2, w.p.x, w.p.z) <= R + h["w"] / 2:
			out.append(["trap", h, e])
	for q in w.nn(w.watchers.data().get("watchers"), []):
		var o = w.watchers.who(q)
		var st = w.watchers.watch.get(q["ref"])
		if o != null and q.get("turn_s") and st != null and q["turn_s"] - st["t"] <= lead and sqrt((o.x - w.p.x) ** 2 + (o.z - w.p.z) ** 2) <= R:
			out.append(["turn", o, q["turn_s"] - st["t"]])
	return out
