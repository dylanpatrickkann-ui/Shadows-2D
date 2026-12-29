extends RefCounted
## Who wears what, and which drawing that gives: engine/shared/charfx.js in Godot, checked by the same vectors (tests/charfx/vectors.json).
## A character (stats, abilities, progress) is not a costume (sheet, animations, portraits, anchors, held objects). Animations are found
## inside the costume, through its own substitutions or a listed inheritance, never in another costume by accident.
## Rules only: nothing here knows the world. wardrobe.gd applies it.

const PRIORITY := {"idle": 0, "locomotion": 0, "interaction": 10, "emote": 15, "combat": 20, "cast": 20, "reaction": 30, "cinematic": 40, "incapacitated": 50, "death": 60}
const DEFAULT_FPS := {"hero": 7.0, "npc": 4.0, "cast": 4.0}

var meta := {}              ## sheet descriptions as art/atlases/prototype/atlas_meta.json has them
var costumes := {}
var actions := {}
var paired := {}
var attach := {}
var port := {}
var chars := {}
var by_char := {}           ## character -> [costume ids]
var actors := {}            ## actor id of a level -> {character, costume}
var sheets := {}
var diagnostics := []
var seen := {}
static var runs: RegEx


func _init(d: Dictionary) -> void:
	meta = d.get("META", {})
	costumes = d.get("COSTUMES", {})
	actions = d.get("ACTIONS", {})
	paired = d.get("PAIRED", {})
	attach = d.get("ATTACH", {})
	port = d.get("PORT", {})
	chars = d.get("CHARS", {})
	for id in costumes:
		var ch: String = costumes[id]["character"]
		if not by_char.has(ch):
			by_char[ch] = []
		by_char[ch].append(id)
		for a in _d(_d(costumes[id], "legacy"), "actors", []):
			actors[a] = {"character": ch, "costume": id}


static func nn(v, d) -> Variant:
	return d if v == null else v


## a sub-dictionary (or list) that may be missing or null
static func _d(o: Dictionary, k: String, none = {}) -> Variant:
	var v = o.get(k)
	return none if v == null else v


static func yes(v) -> bool:
	return not (v == null or (v is bool and not v) or (v is String and v == "") or ((v is float or v is int) and v == 0))


func diag(d: Dictionary) -> Dictionary:
	var key := "|".join(["code", "costume", "anim", "action", "character", "attachment", "paired"].map(func(k): return str(d.get(k))))
	if not seen.has(key):
		seen[key] = true
		diagnostics.append(d)
	return d


# ------------------------------------------------------------------ animations
## {id, frames: [{f, ms, anchors?}], loop, hold_last, speed, mirror, interruptible, priority, markers, anchors, attachments, total_ms, shadow}
static func normalize(id: String, raw: Dictionary, x: Dictionary) -> Dictionary:
	var fps: float = raw["fps"] if yes(raw.get("fps")) else (x["fps"] if yes(x.get("fps")) else DEFAULT_FPS[nn(x.get("kind"), "hero")])
	var dur = raw.get("durations")
	var holds: Dictionary = _d(raw, "hold_frames")
	var frames := []
	var total := 0.0
	for fr in _d(raw, "frames", []):
		var i := frames.size()
		var o: Dictionary = {"f": fr} if fr is String else fr.duplicate()
		if o.get("ms") == null:
			o["ms"] = dur[i] if dur != null and i < dur.size() and dur[i] != null else 1000.0 / fps
		o["ms"] += nn(holds.get(str(i)), 0.0)
		total += o["ms"]
		frames.append(o)
	var hold: bool = yes(raw["hold_last"]) if raw.get("hold_last") != null else yes(x.get("hold_last"))
	var pr = raw.get("priority")
	return {"id": id, "frames": frames, "loop": yes(raw["loop"]) if raw.get("loop") != null else not (hold or yes(raw.get("once"))), "hold_last": hold,
		"speed": raw["speed"] if yes(raw.get("speed")) else 1.0, "mirror": raw["mirror"] if yes(raw.get("mirror")) else ("never" if yes(x.get("no_mirror")) else "auto"),
		"interruptible": yes(nn(raw.get("interruptible"), true)), "priority": pr if pr is float or pr is int else PRIORITY.get(pr, 0),
		"markers": _d(raw, "markers"), "anchors": _d(raw, "anchors"), "attachments": raw.get("attachments"), "total_ms": total,
		"shadow": yes(raw["shadow"]) if raw.get("shadow") != null else not yes(x.get("no_shadow"))}


## Animations of an atlas: the listed ones; a hero sheet also has one per run of numbered frames (idle0..6, walk0..7)
static func sheet_anims(m: Dictionary, actor, kind: String) -> Dictionary:
	var A: Dictionary = _d(_d(m, "chars"), actor) if actor else m
	var fps: Dictionary = _d(A, "fps")
	var nm = A.get("no_mirror")
	var mk := func(id: String, frames: Array) -> Dictionary:
		return normalize(id, {"frames": frames, "fps": fps.get(id)}, {"kind": kind, "hold_last": _d(A, "hold_last", []).has(id),
			"no_mirror": nm.has(id) if nm is Array else (nm is bool and nm), "no_shadow": _d(A, "no_shadow", []).has(id)})
	var out := {}
	if not actor and kind == "hero":
		if runs == null:
			runs = RegEx.create_from_string("^([a-z].*?[a-z_])(\\d+)$")
		var groups := {}
		for n in _d(m, "names", []):
			var q := runs.search(n)
			var id: String = q.get_string(1).trim_suffix("_") if q else n
			if not groups.has(id):
				groups[id] = []
			groups[id].append([int(q.get_string(2)) if q else 0, n])
		for id in groups:
			groups[id].sort_custom(func(a, b): return a[0] < b[0])
			out[id] = mk.call(id, groups[id].map(func(q): return q[1]))
	for id in _d(A, "anims"):
		out[id] = mk.call(id, A["anims"][id])
	return out


## a costume's animations by id, from its sheet, the sheets merged into it and its own overrides: {kind, atlas, actor, anims, frames, present}
func sheet_of(id) -> Variant:
	if sheets.has(id):
		return sheets[id]
	if not costumes.has(id):
		return null
	var c: Dictionary = costumes[id]
	var s: Dictionary = _d(c, "sheet")
	var kind: String = nn(s.get("kind"), "hero")
	var m = meta.get(s.get("atlas"))
	var r := {"kind": kind, "atlas": s.get("atlas"), "actor": s.get("actor"), "anims": {}, "frames": {}, "present": m != null}
	if m != null:
		for n in _d(m, "names", []):
			r["frames"][n] = true
		r["anims"].merge(sheet_anims(m, s.get("actor"), kind), true)
		for k in _d(s, "merge", []):
			if meta.has(k):
				for n in _d(meta[k], "names", []):
					r["frames"][n] = true
				r["anims"].merge(sheet_anims(meta[k], null, "hero"), true)
	for a in _d(c, "animations"):
		var v = c["animations"][a]
		var base = r["anims"].get(a)
		var raw: Dictionary = {"frames": v} if v is Array else v.duplicate()
		if not v is Array and not v.get("frames"):
			raw["frames"] = base["frames"].map(func(f): return f["f"]) if base else []
			if base and not yes(v.get("fps")) and not v.get("durations"):
				raw["durations"] = base["frames"].map(func(f): return f["ms"])
		r["anims"][a] = normalize(a, raw, {"kind": kind, "hold_last": base["hold_last"] if base else false, "no_mirror": base["mirror"] == "never" if base else false,
			"no_shadow": not base["shadow"] if base else false})
	sheets[id] = r
	return r


# ------------------------------------------------------------------ who, and in which costume
func identity(actor) -> Variant:
	if actors.has(actor):
		return actors[actor]["character"]
	return actor if chars.has(actor) or by_char.has(actor) else null


func default_costume(ch) -> Variant:
	var L: Array = by_char.get(ch, [])
	for id in L:
		if yes(costumes[id].get("default")):
			return id
	return L[0] if not L.is_empty() else null


## state: {costume?, outfit? (a level's appearance rule), actor? (an actor id)}
func costume(ch, state := {}) -> Variant:
	var want = state.get("costume")
	if want:
		if costumes.has(want) and costumes[want]["character"] == ch:
			return want
		diag({"code": "unknown_costume", "character": ch, "costume": want})
	if state.get("outfit"):
		for id in by_char.get(ch, []):
			if _d(costumes[id], "legacy").get("outfit") == state["outfit"]:
				return id
	var a = actors.get(state.get("actor"))
	return a["costume"] if a and a["character"] == ch else default_costume(ch)


static func _found(sh, id) -> Variant:
	if sh == null or not sh["anims"].has(id):
		return null
	var a: Dictionary = sh["anims"][id]
	if a["frames"].is_empty() or (sh["present"] and a["frames"].any(func(f): return not sh["frames"].has(f["f"]))):
		return null
	return a


## {ok, anim, costume (whose sheet it is), via: own | substitute | inherit | fallback, fallback?, hold?}. strict: no fallback
func animation(cid, id, strict := false) -> Dictionary:
	var out := {"ok": false, "anim": null, "costume": cid, "via": null}
	if not costumes.has(cid):
		diag({"code": "unknown_costume", "costume": cid, "anim": id})
		return out
	var c: Dictionary = costumes[cid]
	var own = sheet_of(cid)
	var a = _found(own, id)
	if a:
		return out.merged({"ok": true, "anim": a, "via": "own"}, true)
	var sub = _d(c, "substitute").get(id)
	a = _found(own, sub) if sub and sub != id else null
	if a:
		return out.merged({"ok": true, "anim": a, "via": "substitute"}, true)
	for q in _d(c, "inherits", []):
		if not _d(q, "animations", []).has(id):
			continue
		if not costumes.has(q["from"]) or costumes[q["from"]]["character"] != c["character"]:
			diag({"code": "invalid_inheritance", "costume": cid, "anim": id})
			continue
		a = _found(sheet_of(q["from"]), id)
		if a:
			return out.merged({"ok": true, "anim": a, "costume": q["from"], "via": "inherit"}, true)
	diag({"code": "missing_animation", "costume": cid, "character": c["character"], "anim": id})
	if strict:
		return out
	var policy: String = nn(_d(c, "fallback").get("missing_animation"), "idle")
	a = _found(own, "idle") if policy == "idle" and id != "idle" else null
	if a:
		return out.merged({"ok": true, "anim": a, "via": "fallback", "fallback": "idle"}, true)
	if policy == "hold":
		return out.merged({"ok": true, "via": "fallback", "fallback": "hold", "hold": true}, true)
	return out


## a semantic action ("sit", "pick_up") in this costume: the costume's own choice, else the action's candidates in order
func action(ch, cid, id, v := {}) -> Dictionary:
	var out := {"ok": false, "action": id, "character": ch, "costume": cid, "anim": null, "via": null}
	if not actions.has(id) or not costumes.has(cid):
		diag({"code": "unknown_costume" if actions.has(id) else "unknown_action", "action": id, "costume": cid, "character": ch})
		return out
	var A: Dictionary = actions[id]
	var c: Dictionary = costumes[cid]
	var m = _d(c, "actions").get(id)
	var spec = {"anim": m} if m is String else m
	for q in ([spec["anim"]] if spec else _d(A, "candidates", [id])):
		var r := animation(cid, q, true)
		if not r["ok"]:
			continue
		var kind: String = v["kind"] if v.get("kind") else (A["kind"] if A.get("kind") else "one_shot")
		var S: Dictionary = spec if spec else {}
		var pr = A.get("priority")
		return out.merged({"ok": true, "anim": r["anim"], "animId": q, "via": "costume" if spec else "candidate", "source": r["via"], "sourceCostume": r["costume"], "kind": kind,
			"once": kind != "loop", "hold": kind == "hold" or v.get("complete") == "hold", "priority": PRIORITY.get(pr, pr if pr is float else PRIORITY["interaction"]),
			"interruptible": not (A.get("interruptible") is bool and not A["interruptible"]), "lock": yes(nn(v.get("lock"), nn(A.get("lock_control"), kind != "loop"))),
			"prop": nn(v.get("prop"), S.get("prop")), "fx": nn(S.get("fx"), _d(c, "action_fx").get(id)), "expression": nn(nn(v.get("expression"), S.get("expression")), A.get("expression")),
			"facing": v.get("facing"), "target": v.get("target"), "duration": nn(v.get("duration"), A.get("duration"))}, true)
	diag({"code": "unresolved_action", "action": id, "character": ch, "costume": cid})
	return out


## [key, entry] of a portrait, or null. Entries marked explicit appear only when that expression is asked for.
func portrait(ch, cid, expr = null) -> Variant:
	var P: Dictionary = _d(costumes[cid], "portraits") if costumes.has(cid) else {}
	var S = _d(port, "chars").get(nn(P.get("set"), ch))
	if S == null:
		return null
	var pick := func(k, named: bool) -> Variant: return [k, S[k]] if k and S.has(k) and (named or not yes(S[k].get("explicit"))) else null
	var e = expr if expr else null
	var pre: String = nn(P.get("prefix"), "")
	var r = pick.call(P["map"].get(e), true) if e and P.get("map") else null
	if r == null and pre:
		r = pick.call(pre + str(nn(e, "neutral")), true)
	if r != null:
		return r
	match P.get("fallback"):
		"none": return null
		"costume_neutral": return pick.call(pre + "neutral", false)
	r = pick.call(e, true)
	return r if r != null else pick.call("neutral", false)


## where a held object sits: logical pixels from the feet, of a frame facing right (x forward, y down), mirrored with the facing
func attachment(q: Dictionary) -> Dictionary:
	var out := {"ok": false, "hidden": false, "code": ""}
	var id = q["attachment"]
	var no := func(code: String) -> Dictionary:
		diag({"code": code, "attachment": id, "costume": q.get("costume"), "anim": q["anim"]["id"] if q.get("anim") else null})
		out["code"] = code
		return out
	if not attach.has(id) or not costumes.has(q.get("costume")):
		return no.call("unknown_costume" if attach.has(id) else "unknown_attachment")
	var A: Dictionary = attach[id]
	var c: Dictionary = costumes[q["costume"]]
	if not yes(A.get("any_costume")) and not _d(c, "held_objects", []).has(id):
		return no.call("incompatible_attachment")
	var anim: Dictionary = q["anim"] if q.get("anim") else {}
	var i := int(nn(q.get("frame"), 0))
	var fr: Dictionary = anim["frames"][i] if anim and i < anim["frames"].size() else {}
	var cfg: Dictionary = _d(anim, "attachments")
	var hide: Array = _d(cfg, "hide", [])
	if hide.has("*") or hide.has(id):
		out.merge({"ok": true, "hidden": true}, true)
		return out
	var ov: Dictionary = _d(_d(cfg, "override"), id)
	var at: String = nn(ov.get("anchor"), A.get("anchor"))
	var pt = nn(nn(_d(fr, "anchors").get(at), _d(anim, "anchors").get(at)), _d(c, "anchors").get(at))
	if pt == null:
		return no.call("missing_anchor")
	var off: Array = nn(ov.get("offset"), nn(A.get("offset"), [0.0, 0.0]))
	var f: int = 1 if nn(q.get("face"), 1) > 0 else -1
	out.merge({"ok": true, "x": (pt[0] + off[0]) * f, "y": pt[1] + off[1], "flip": f < 0, "rotate": nn(ov.get("rotate"), nn(A.get("rotate"), 0.0)) * f,
		"draw": nn(ov.get("draw"), nn(A.get("draw"), "front")), "sprite": A.get("sprite"), "scale": A["scale"] if yes(A.get("scale")) else 1.0}, true)
	return out


# ------------------------------------------------------------------ one actor's animation: priorities, one-shots, holds, a watchdog
static func frame_at(a, ms: float, once: bool) -> Variant:
	if a == null or a["frames"].is_empty():
		return null
	var total: float = a["total_ms"] if a["total_ms"] else 1.0
	var t: float = minf(ms, total - 1e-6) if once or not a["loop"] else fposmod(ms, total)
	var i := 0
	while i < a["frames"].size() - 1 and t >= a["frames"][i]["ms"]:
		t -= a["frames"][i]["ms"]
		i += 1
	return [i, a["frames"][i]["f"]]


class Controller:
	var cur = null
	var terminal := false
	var on := Callable()            ## (type, {state, ...})
	const WATCHDOG := 6.0
	const MAX_HOLD := 600.0

	func request(q: Dictionary) -> bool:
		var a = q.get("anim")
		var pr = q["priority"] if q.get("priority") != null else (a["priority"] if a else 0)
		if not q.get("force"):
			if terminal or (cur != null and (cur["priority"] > pr or not cur["interruptible"])):
				return false
		if cur != null:
			_emit("interrupted", {"by": q.get("state")})
		var hold: bool = q.get("hold") == true
		var dur = q.get("duration")
		var total: float = a["total_ms"] / 1000 / a["speed"] if a else 0.0
		cur = {"state": q.get("state", "action"), "anim": a, "priority": pr, "once": q["once"] if q.get("once") != null else not (a and a["loop"]), "hold": hold,
			"interruptible": q.get("interruptible") != false, "owner": q.get("owner"), "t": 0.0, "fired": {}, "duration": dur, "holding": false,
			"max": MAX_HOLD if hold else ((dur if dur != null else total) + WATCHDOG)}
		if q.get("state") == "death":
			terminal = true
		_emit("start", {"state": cur["state"]})
		return true

	func update(dt: float) -> void:
		var s = cur
		if s == null:
			return
		var a = s["anim"]
		s["t"] += dt * (a["speed"] if a else 1.0)
		for m in (a["markers"] if a else {}):
			var at := 0.0
			for i in mini(int(a["markers"][m]), a["frames"].size()):
				at += a["frames"][i]["ms"]
			if not s["fired"].has(m) and s["t"] * 1000 >= at:
				s["fired"][m] = true
				_emit("marker", {"name": m, "state": s["state"]})
		if s["once"] and s["t"] >= (s["duration"] if s["duration"] != null else (a["total_ms"] / 1000 if a else 0.0)):
			if not s["hold"]:
				finish("complete")
				return
			s["holding"] = true
		if s["t"] > s["max"]:
			_emit("watchdog", {"state": s["state"]})
			finish("watchdog")

	func finish(reason: String) -> void:
		var s = cur
		if s != null:
			cur = null
			_emit("complete" if reason == "complete" else "end", {"state": s["state"], "reason": reason, "owner": s["owner"]})

	func release(owner = null) -> void:
		if cur != null and (owner == null or cur["owner"] == owner):
			finish("released")

	func interrupt() -> void:
		if cur != null:
			_emit("interrupted", {"state": cur["state"]})
			cur = null

	func reset() -> void:
		interrupt()
		terminal = false

	func _emit(type: String, e: Dictionary) -> void:
		if on.is_valid():
			on.call(type, e)


# ------------------------------------------------------------------ several people in one action
## bind: {role: actor}. {ok, participants: [{role, actor, character, costume, hidden, anim, offset, face, restore}], combined, loop, duration}
func plan(id, bind: Dictionary, anim_id = null) -> Dictionary:
	var out := {"ok": false, "id": id, "participants": [], "combined": null}
	if not paired.has(id):
		diag({"code": "unknown_paired_action", "paired": id})
		return out
	var P: Dictionary = paired[id]
	var joined: bool = P.get("mode") == "combined"
	var shown: Array = _d(P["combined"], "represents", P["participants"].keys()) if joined else []
	for role in P["participants"]:
		if not bind.get(role):
			diag({"code": "unbound_role", "paired": id})
			return out
	for role in P["participants"]:
		var R: Dictionary = P["participants"][role]
		var tr: Dictionary = _d(_d(P, "tracks"), role)
		var cid = R["costume"] if R.get("costume") else default_costume(R["character"])
		var an = null
		if not shown.has(role):
			var r: Dictionary = action(R["character"], cid, tr["action"]) if tr.get("action") else animation(cid, nn(nn(_d(tr, "animations").get(anim_id), tr.get("anim")), nn(anim_id, "idle")), true)
			if not r["ok"]:
				diag({"code": "paired_track_missing", "paired": id})
				return out
			an = r["anim"]
		out["participants"].append({"role": role, "actor": bind[role], "character": R["character"], "costume": cid, "hidden": shown.has(role), "anim": an,
			"offset": _d(tr, "offset", [0.0, 0.0]), "face": nn(tr.get("face"), "same"), "restore": _d(P, "restore").get(role)})
	if joined:
		var C: Dictionary = P["combined"]
		var want: String = nn(_d(C, "animations").get(nn(anim_id, "idle")), nn(anim_id, "idle"))
		var r := animation(C["costume"], want, true)
		if not r["ok"]:
			return out
		out["combined"] = {"costume": C["costume"], "anim": r["anim"], "animId": want, "anchor_role": nn(C.get("anchor_role"), P["participants"].keys()[0])}
	out.merge({"ok": true, "loop": P.get("loop") != false, "duration": P.get("duration")}, true)
	return out


## {role: [x, z, face]} around the person the others follow; restore: where each stands when it ends
static func positions(q: Dictionary, x: float, z: float, face: int, restore := false) -> Dictionary:
	var out := {}
	var f: int = 1 if face > 0 else -1
	for m in q["participants"]:
		var R: Dictionary = m["restore"] if restore and m["restore"] else {}
		var o: Array = nn(R.get("offset"), m["offset"])
		out[m["role"]] = [x + o[0] * f, z + (o[1] if o.size() > 1 else 0.0), -f if nn(R.get("face"), m["face"]) == "opposite" else f]
	return out
