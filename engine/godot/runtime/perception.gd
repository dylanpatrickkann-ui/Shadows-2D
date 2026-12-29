extends RefCounted
## Perception and light changes: named timelines that colour what a character sees, figures at the edge of the frame, and the
## "lighting" effect (design/rules/animated-backgrounds-and-perception.md, room-lighting.md). State only, and presentation only: it
## never touches Sanity, input, physics or saves. view/overlay.gd and view/lighting.gd draw it.

const RB := preload("res://runtime/room_builder.gd")
const CHANNELS := ["vignette", "tint", "desaturate", "haze", "distortion", "whispers_gain", "muffle", "intrusion_alpha"]
const SILENT := ["whispers_gain", "muffle"]      ## mixed for the audio to come
const CAP := 0.85

var w                       ## World
var distortion := 1.0       ## accessibility: 0 turns screen distortion off
var cur := {}
var col := [0.42, 0.29, 0.54]
var cues := []
var ents := []
var last := {}
var seed_ := 20261129
var band = null
var hold_t := 0.0
var ev_t = null
var light := {}             ## overridden light values: path -> {v, scope}; "light.<id>.intensity", "ambient" ...
var light_tw := []


func reset() -> void:
	col = [0.42, 0.29, 0.54]
	cues = []
	ents = []
	last = {}
	seed_ = 20261129
	band = null
	hold_t = 0.0
	ev_t = null
	for k in CHANNELS:
		cur[k] = 0.0


func room_enter() -> void:
	light = {}
	light_tw = []
	for q in cues:
		if q["scope"] == "room":
			_release(q)
	for e in ents:
		if e["scope"] == "room" and e["rel"] == null:
			e["rel"] = e["t"]


func _rand() -> float:      ## its own stream: the same run shows the same figures, and the game's numbers stay untouched
	seed_ = (seed_ * 1664525 + 1013904223) & 0xFFFFFFFF
	return seed_ / 4294967296.0


func _range(r) -> float:
	return r[0] + (r[1] - r[0]) * _rand() if r is Array else (float(r) if r else 10.0)


func _def(id):
	var P = w.LV.get("perc")
	if P and P.get("cues") and P["cues"].get(id):
		return P["cues"][id]
	return w.nn(w.c.data["PERC"].get("cues"), {}).get(id)


func level(q: Dictionary) -> float:
	var D: Dictionary = q["D"]
	if q["rel"] != null:
		var r: float = w.nn(D.get("release_s"), 1.0)
		return maxf(0.0, q["rel"]["from"] * (1 - (q["t"] - q["rel"]["t"]) / r)) if r > 0 else 0.0
	var a: float = w.nn(D.get("attack_s"), 0.0)
	var u: float = minf(1.0, q["t"] / a) if a > 0 else 1.0
	return q["from"] + (1 - q["from"]) * u * u * (3 - 2 * u)


func _release(q: Dictionary) -> void:
	if q["rel"] == null:
		q["rel"] = {"t": q["t"], "from": level(q)}


func _scope(o: Dictionary, D: Dictionary) -> String:
	var s: String = o["scope"] if o.get("scope") else (D["scope"] if D.get("scope") else "script")
	return "scene" if s == "script" and w.run == null else s


func cue(v, scope = null) -> void:
	var o: Dictionary = v.duplicate() if v is Dictionary else {"cue": v}
	if scope:
		o["scope"] = scope
	var D: Variant = _def(o.get("cue"))
	if D == null:
		w.gap("perception cue", o.get("cue"))
		return
	var id: String = o["cue"]
	if D.get("cooldown_s") and last.has(id) and w.t - last[id] < D["cooldown_s"]:
		return
	last[id] = w.t
	var from := 0.0
	for q in cues.duplicate():
		if q["id"] == id:
			from = level(q)
			cues.erase(q)
			break
	var c := {"id": id, "D": D, "t": 0.0, "from": from, "int": clampf(w.nn(o.get("intensity"), 1.0), 0, 1), "hold": o["duration"] if o.get("duration") != null else D.get("hold_s"), "scope": _scope(o, D), "owner": w.run,
		"rel": null, "prio": w.nn(D.get("priority"), 0.0)}
	cues.append(c)
	for e in w.nn(D.get("intrusions"), []):
		intrusion(e, c)


func clear(v) -> void:
	var all: bool = v == null or v is bool or v is String and v == "all"
	var o: Dictionary = {} if all else ({"cue": v} if v is String else v)
	for q in cues:
		if all or q["id"] == o.get("cue") or (o.get("scope") and q["scope"] == o["scope"]):
			_release(q)
	for e in ents:
		if all or (o.get("cue") and e["cue"] != null and e["cue"]["id"] == o["cue"]) or (o.get("scope") and e["scope"] == o["scope"]) or (o.get("intrusion") and e["id"] == o["intrusion"]):
			if e["rel"] == null:
				e["rel"] = e["t"]


func intrusion(v, of = null, scope = null, ambient := false) -> void:
	var o: Dictionary = v.duplicate() if v is Dictionary else {}
	if scope:
		o["scope"] = scope
	var edge = o.get("edge")
	if not edge:
		edge = ["left", "right"][int(floor(_rand() * 2))]
	var at: float = o["at"] if o.get("at") != null else 0.25 + _rand() * 0.5
	var sprite = o["sprite"] if o.get("sprite") else _pick(o)
	ents.append({"id": o.get("id"), "kind": o["kind"] if o.get("kind") else "silhouette", "space": "actor" if o.get("npc") != null else ("world" if o.get("x") != null else "edge"), "npc": o.get("npc"), "cue": of, "ambient": ambient,
		"x": RB.jx(w.nn(o.get("x"), 0.0)), "z": RB.jz(o["y"]) if o.get("y") != null else 0.0, "h": w.nn(o.get("h"), 0.0) * RB.K, "dy": w.nn(o.get("dy"), 40.0) * RB.K, "auto": o.get("dy") == null, "edge": edge, "at": at,
		"alpha": clampf(w.nn(o.get("alpha"), 0.8), 0, 1), "life": o.get("life_s"), "sprite": sprite, "attack": w.nn(o.get("attack_s"), 0.8), "release": w.nn(o.get("release_s"), 1.0), "vx": w.nn(o.get("drift"), 0.0) * RB.K, "dx": 0.0,
		"color": o.get("color"), "scale": o["scale"] if o.get("scale") else 1.0, "t": 0.0, "rel": null, "scope": of["scope"] if of != null else _scope(o, {}), "owner": of["owner"] if of != null else w.run, "seed": _rand() * 1000})


func _pick(o: Dictionary):
	if not o.get("pool"):
		return null
	var own: bool = o["pool"] == "viewpoint"
	var F: Dictionary = w.c.data["frames"]
	var L := F.keys().filter(func(k): return F[k].get("pool") and (F[k]["pool"] in ["shared", w.hero] if own else F[k]["pool"] == o["pool"]) and (not o.get("role") or F[k].get("kind") == o["role"]))
	L.sort()
	return L[int(floor(_rand() * L.size()))] if not L.is_empty() else null


func strength(e: Dictionary) -> float:       ## how visible a figure is now
	var a: float = minf(1.0, e["t"] / e["attack"]) if e["attack"] > 0 else 1.0
	var v := a * a * (3 - 2 * a)
	var r := maxf(0.001, e["release"])
	if e["life"] != null and e["t"] > e["life"] - e["release"]:
		v = minf(v, maxf(0.0, (e["life"] - e["t"]) / r))
	if e["rel"] != null:
		v = minf(v, maxf(0.0, 1 - (e["t"] - e["rel"]) / r))
	if e["cue"] != null and e["cue"]["rel"] != null:
		v = minf(v, level(e["cue"]) / maxf(0.001, e["cue"]["rel"]["from"]))
	return v * e["alpha"] * (cur["intrusion_alpha"] if e["ambient"] else (e["cue"]["int"] if e["cue"] != null else 1.0))


func update(dt: float) -> void:
	for q in cues:
		q["t"] += dt
		if q["rel"] == null and ((q["scope"] == "script" and not is_same(q["owner"], w.run)) or (q["hold"] != null and q["t"] >= w.nn(q["D"].get("attack_s"), 0.0) + q["hold"])):
			_release(q)
	cues = cues.filter(func(q): return not (q["rel"] != null and level(q) <= 0))
	for e in ents:
		e["t"] += dt
		e["dx"] += e["vx"] * dt
		if e["rel"] == null and e["scope"] == "script" and not is_same(e["owner"], w.run):
			e["rel"] = e["t"]
	ents = ents.filter(func(e): return not ((e["life"] != null and e["t"] >= e["life"]) or (e["rel"] != null and e["t"] - e["rel"] >= e["release"]) \
		or (e["cue"] != null and e["rel"] == null and not cues.any(func(q): return is_same(q, e["cue"])))))
	var P = w.LV.get("perc")
	var now = null
	if P and not (P.get("ambient") is bool and P["ambient"] == false) and w.combat.is_warlock(w.hero) and w.arts.is_open(w.hero):
		var s: Variant = w.arts.san_state(w.arts.ch()["sanity"])
		now = "breakdown" if w.arts.ch()["bd"] > 0 else (s["id"] if s else null)
	var pr: Dictionary = w.nn(w.nn(w.c.data["PERC"].get("profiles"), {}).get(now), {}) if now else {}
	if now != band:
		band = now
		hold_t = 0.0
		ev_t = null
	else:
		hold_t += dt
	var ev: Variant = pr.get("events")
	if ev and w.dlg.is_empty() and w.run == null and hold_t >= w.nn(ev.get("min_hold_s"), 2.0):
		if ev_t == null:
			ev_t = _range(ev["every_s"])
		ev_t -= dt
		if ev_t <= 0:
			ev_t = _range(ev["every_s"])
			intrusion({"kind": ev["kind"] if ev.get("kind") else "silhouette", "life_s": ev["life_s"] if ev.get("life_s") else 2.5, "alpha": w.nn(ev.get("alpha"), 0.7)}, null, null, true)
	var base: Dictionary = w.nn(pr.get("channels"), {})
	var tg := {}
	for k in CHANNELS:
		tg[k] = w.nn(base.get(k), 0.0)
	var tcol: Variant = pr.get("tint_color")
	var tmax: float = tg["tint"]
	var L := cues.duplicate()
	L.sort_custom(func(a, b): return a["prio"] < b["prio"])
	for q in L:
		var l: float = level(q) * q["int"]
		for k in w.nn(q["D"].get("channels"), {}):
			if not tg.has(k):
				continue
			var v: float = q["D"]["channels"][k]
			tg[k] = tg[k] + (v - tg[k]) * minf(1.0, l) if q["D"].get("override") else maxf(tg[k], v * l)
			if k == "tint" and v * l >= tmax:
				tmax = v * l
				tcol = q["D"]["tint_color"] if q["D"].get("tint_color") else tcol
	tg["distortion"] *= distortion
	var f := 1 - exp(-dt / maxf(0.05, P["smoothing_s"] if P and P.get("smoothing_s") else w.nn(w.c.data["PERC"].get("smoothing_s"), 0.6)))
	for k in CHANNELS:
		cur[k] += (minf(1.0 if k in SILENT else CAP, maxf(0.0, tg[k])) - cur[k]) * f
	var tc := Color(tcol if tcol else "#6a4a8a")
	for i in 3:
		col[i] += (tc[i] - col[i]) * f


func visible() -> bool:
	return not ents.is_empty() or CHANNELS.any(func(k): return not k in SILENT and cur[k] > 0.003)


# ------------------------------------------------------------------ the "lighting" effect and cinematic step
static func rgb(h) -> Array:
	var q := Color(str(h))
	return [q.r, q.g, q.b]


func _light_base(path: String):
	var C = w.room.light
	if C == null:
		return null
	var q := path.split(".")
	match q[0]:
		"ambient": return w.pres_ambient if w.pres_ambient != null else rgb(w.nn(C.get("ambient"), "#ffffff"))
		"ambient_intensity": return w.nn(C.get("ambient_intensity"), 1.0)
		"gradient": return rgb(C["gradient"].get(q[1], "#ffffff")) if C.get("gradient") else [1.0, 1.0, 1.0]
		"influence":
			if not C.get("influence"):
				return null
			return w.nn(C["influence"].get(q[1]), w.nn(C["influence"].get("characters"), 1.0) if q[1] == "props" else 1.0)
	for L in w.nn(C.get({"light": "sources", "zone": "zones"}.get(q[0], "emissive")), []):
		if L.get("id") == q[1]:
			match q[2]:
				"on": return 1.0 if L.get("enabled") != false and w.cond(L.get("on_if")) else 0.0
				"color": return rgb(w.nn(L.get("tint"), "#000000") if q[0] == "zone" else w.nn(L.get("color"), "#ffffff"))
				"intensity": return w.nn(L.get("intensity"), 1.0)
				"radius": return w.nn(L.get("radius"), 80.0 if q[0] == "zone" else 10.0)
				"desaturate", "darken", "wash": return w.nn(L.get(q[2]), 0.0)
				"tint_amount": return w.nn(L.get("tint_amount"), 0.35)
	return null


func value(path: String, base):
	return light[path]["v"] if light.has(path) else base


func _target(path: String, to, dur: float, ease_: String, scope: String) -> void:
	var from: Variant = value(path, _light_base(path))
	if from == null or to == null:
		return
	light_tw = light_tw.filter(func(q): return q["path"] != path)
	light[path] = {"v": from if dur > 0 else to, "scope": scope}
	if dur > 0:
		light_tw.append({"path": path, "from": from, "to": to, "d": dur, "t": 0.0, "ease": ease_, "del": false})


func _targets(o: Dictionary, scope: String, dur: float, ease_: String) -> void:
	if o.get("ambient"):
		_target("ambient", rgb(o["ambient"]), dur, ease_, scope)
	if o.get("ambient_intensity") != null:
		_target("ambient_intensity", o["ambient_intensity"], dur, ease_, scope)
	for k in w.nn(o.get("influence"), {}):
		_target("influence." + k, o["influence"][k], dur, ease_, scope)
	for k in w.nn(o.get("gradient"), {}):
		if k in ["top", "bottom"]:
			_target("gradient." + k, rgb(o["gradient"][k]), dur, ease_, scope)
	var some := {}
	for kind in ["light", "zone", "emissive"]:
		for id in w.nn(o.get(kind + "s"), {}):
			some[kind + "." + id] = o[kind + "s"][id]
		if o.get(kind):
			some[kind + "." + o[kind]] = o
	for at in some:
		var v = some[at]
		if not v is Dictionary:
			continue
		if v.get("on") != null:
			_target(at + ".on", 1.0 if v["on"] else 0.0, dur, ease_, scope)
		for k in ["intensity", "radius", "desaturate", "darken", "tint_amount", "wash"]:
			if v.get(k) != null:
				_target("%s.%s" % [at, k], v[k], dur, ease_, scope)
		if v.get("color"):
			_target(at + ".color", rgb(v["color"]), dur, ease_, scope)


func lighting(v: Dictionary, scope := "room") -> void:
	if w.room.light == null or not v:
		return
	var dur: float = w.nn(v.get("t"), w.nn(v.get("duration"), 0.8))
	var ease_: String = v["ease"] if v.get("ease") else "smooth"
	if v.get("reset"):
		light_reset(null if v["reset"] is bool else v["reset"], dur)
		return
	if v.get("preset"):
		var P = w.nn(w.room.light.get("presets"), {}).get(v["preset"])
		if P == null:
			w.gap("lighting preset", v["preset"])
			return
		_targets(P, scope, dur, ease_)
	_targets(v, scope, dur, ease_)


func light_reset(scope, dur := 0.0) -> void:
	for path in light.keys():
		if scope and light[path]["scope"] != scope:
			continue
		light_tw = light_tw.filter(func(q): return q["path"] != path)
		var base: Variant = _light_base(path)
		if dur <= 0 or base == null:
			light.erase(path)
		else:
			light_tw.append({"path": path, "from": light[path]["v"], "to": base, "d": dur, "t": 0.0, "ease": "smooth", "del": true})


func update_light(dt: float) -> void:
	for q in light_tw:
		q["t"] += dt
		var u: float = minf(1.0, q["t"] / q["d"])
		if q["ease"] != "linear":
			u = u * u * (3 - 2 * u)
		light[q["path"]]["v"] = [0, 1, 2].map(func(i): return lerpf(q["from"][i], q["to"][i], u)) if q["to"] is Array else lerpf(q["from"], q["to"], u)
		if q["t"] >= q["d"] and q["del"]:
			light.erase(q["path"])
	light_tw = light_tw.filter(func(q): return q["t"] < q["d"])
