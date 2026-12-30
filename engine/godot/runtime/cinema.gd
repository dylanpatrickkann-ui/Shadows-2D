extends RefCounted
## Scripted beats, cinematics and the transitions between shots (design/rules/cinematics.md, content-format.md "script").
## Plays the output of tools/cinefx.py, the compiler the Studio's Director previews with, so a cinematic authored there needs
## no Godot step. Not an AnimationPlayer: steps wait for dialogue, player input and conditions, and can branch.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const SKIP_HOLD := 0.6
const WATCHDOG := 180.0

var w                       ## World
var cine = null
var queued = null
var cx = null               ## running transition


func reset() -> void:
	cine = null
	queued = null
	cx = null


static func timeline(steps) -> Dictionary:
	return {"q": steps.duplicate() if steps else [], "cur": null, "t": 0.0, "dt": 0.0, "started": false, "posed": false}


# ------------------------------------------------------------------ scripts (effect "script")
func script_step(dt: float) -> void:
	var Q = w.run
	Q["t"] += dt
	Q["dt"] = dt
	_script_run(Q, Q)


func script_cleanup() -> void:
	w.run = null
	w.cam_shot = null
	if w.p.pose != null and w.p.pose["hold"]:
		w.p.pose = null
	w.p.kin = false
	w.p.hidden = false
	w.wardrobe.release_owner("script")


func _script_run(Q: Dictionary, R) -> bool:
	while is_same(w.run, R):
		if Q["cur"] == null:
			if Q["q"].is_empty():
				if is_same(Q, R):
					script_cleanup()
				return true
			Q["cur"] = Q["q"].pop_front()
			Q["t"] = 0.0
			Q["started"] = false
			Q["lanes_t"] = false
		var k: String = Q["cur"].keys()[0]
		if not _script_do(Q, R, k, Q["cur"][k]):
			return false
		Q["cur"] = null
		Q["t"] = 0.0
		Q["started"] = false
	return true


func _script_do(Q: Dictionary, R: Dictionary, k: String, v) -> bool:
	var p: E.Hero = w.p
	var first: bool = not Q["started"]
	match k:
		"wait":
			return Q["t"] >= v
		"walk_to":
			var dx: float = w.jx(v["x"]) - p.x
			var dz: float = w.jz(v["y"]) - p.z if v.get("y") != null else 0.0
			var d := sqrt(dx * dx + dz * dz)
			if d > 3 and Q["t"] < w.nn(v.get("max"), 4.0):
				Q["ax"] = dx / d
				Q["az"] = dz / d
				return false
			Q["ax"] = 0.0
			Q["az"] = 0.0
			p.vx = 0.0
			p.vz = 0.0
			if v.get("face"):
				p.face = -1 if v["face"] == "left" else 1
		"move_to":
			if first:
				Q["started"] = true
				Q["from"] = [p.x, p.z, p.y]
				if v.get("pose"):
					p.pose = {"n": v["pose"], "t": 0.0, "hold": true, "once": false, "live": false}
			var u: float = minf(1.0, Q["t"] / (v["t"] if v.get("t") else 0.5))
			var f: Array = Q["from"]
			var ty: float = v["h"] * RB.K if v.get("h") != null else f[2]
			var e: float = u * u if v.get("ease") == "fall" else (1 - (1 - u) * (1 - u) if v.get("ease") == "out" else u)
			p.kin = u < 1 or v.get("hold") == true
			p.x = f[0] + ((w.jx(v["x"]) if v.get("x") != null else f[0]) - f[0]) * u
			p.z = f[1] + ((w.jz(v["y"]) if v.get("y") != null else f[1]) - f[1]) * u
			p.y = f[2] + (ty - f[2]) * e + (sin(u * PI) * v["arc"] * RB.K if v.get("arc") else 0.0)
			_still()
			if v.get("face"):
				p.face = -1 if v["face"] == "left" else 1
			return u >= 1
		"pose":
			p.pose = w.make_pose(v, true) if v != null else null
		"face":
			var f := -1 if v == "left" else 1
			if w.hero == "alex" and f != p.face and p.on and not p.board:
				w.turn_fx = {"t0": w.t, "to": f}
			p.face = f
		"go":
			var sp = w.rooms[v["room"]].spawns.get(v["spawn"]) if w.rooms.has(v["room"]) else null
			if sp:
				w.fade = 0.5
				w.enter_at(v["room"], sp, w.nn(v.get("h"), 0.0) * RB.K)
				w.snap_cam()
		"prop_move":
			var P = w.prop(v["id"])
			if P and first:
				Q["started"] = true
				w.prop_move(P, v)
			return not (P and v.get("wait") and P.mv != null)
		"hide_hero":
			p.hidden = RB.yes(v)
		"hide_below":
			p.hide_below = null
			if v:
				var P = w.prop(v["prop"])
				if P:
					p.hide_below = {"z": P.zf, "h": v["h"] * RB.K}
		"coast_stop":
			Q["ax"] = 0.0
			Q["az"] = 0.0
			var br: float = w.nn(v.get("brake"), 0.0) * RB.K * R["dt"]
			var sp := sqrt(p.vx * p.vx + p.vz * p.vz)
			if br:
				var f := (sp - br) / sp if sp > br else 0.0
				p.vx *= f
				p.vz *= f
				sp *= f
			if sp > 6 and Q["t"] < w.nn(v.get("max"), 5.0):
				return false
			p.vx = 0.0
			p.vz = 0.0
		"say":
			if first:
				Q["started"] = true
				w.talk_tree(v)
				return false
			return w.dlg.is_empty()
		"bark":
			if first:
				Q["started"] = true
				w.queue_bark(v.get("speaker"), v["text"])
				return false
			return w.bcur == null and w.bq.is_empty()
		"branch":
			var L = v.get("then") if w.cond(v.get("if")) else v.get("else")
			Q["q"] = (L.duplicate() if L else []) + Q["q"]
		"sequence":
			Q["q"] = (v.duplicate() if v else []) + Q["q"]
		"parallel":
			if first:
				Q["started"] = true
				Q["lanes"] = v.map(func(l): return {"q": l.duplicate(), "cur": null, "t": 0.0, "ax": 0.0, "az": 0.0, "done": false, "started": false})
			var d: float = R["dt"] if Q["lanes_t"] else 0.0
			Q["lanes_t"] = true
			var all := true
			Q["ax"] = 0.0
			Q["az"] = 0.0
			for L in Q["lanes"]:
				if L["done"]:
					continue
				L["t"] += d
				L["done"] = _script_run(L, R)
				if not is_same(w.run, R):
					return true
				if L["ax"] or L["az"]:
					Q["ax"] = L["ax"]
					Q["az"] = L["az"]
				all = all and L["done"]
			return all
		"wait_until":
			return w.cond(v.get("if")) or Q["t"] >= w.nn(v.get("max"), 10.0)
		"play":
			if first:
				Q["started"] = true
				return not start(v["cinematic"] if v is Dictionary else v, {"from_script": true})
			return cine == null
		"camera_reveal":
			return _camera_reveal(Q, v)
		"marker":
			pass
		"music", "ambience", "sfx", "volume":
			w.audio.command(k, v, "room")
		"event":
			w.events.queue(v)
		"__ev_done":
			w.events.done(v)
		"action":
			var who = v.get("actor")
			if first:
				Q["started"] = true
				Q["ok"] = w.wardrobe.act(who, v["action"], v, "script")
			return not (v.get("wait") and Q["ok"] and w.wardrobe.busy(who))
		"paired_action":
			if first:
				Q["started"] = true
				w.wardrobe.join(v)
			return not (v.get("wait") and w.wardrobe.pair != null and w.wardrobe.pair["id"] == v["id"])
		_:
			w.run_effects([Q["cur"]])
	return true


func _still() -> void:
	w.p.vx = 0.0
	w.p.vz = 0.0
	w.p.vy = 0.0
	w.p.on = true


func _camera_reveal(Q: Dictionary, v: Dictionary) -> bool:
	var C = w.room.cam
	var z: float = C["zoom"] if C else 1.0
	if not Q["started"]:
		Q["started"] = true
		var x: float = w.jx(v["x"]) - w.W / z / 2
		var y: float = RB.FT + w.jz(v["y"]) - w.H / z / 2
		if C:
			x = w.cam_axis(C["x0"], C["x1"], w.W / z, x)
			y = w.cam_axis(C["y0"], C["y1"], w.H / z, y)
		Q["camera"] = [w.cam_x, w.cam_y, x, y]
	var rise := maxf(0.01, w.nn(v.get("rise_s"), 7.0))
	var hold := maxf(0.0, w.nn(v.get("hold_s"), 2.0))
	var back := maxf(0.01, w.nn(v.get("return_s"), 5.0))
	var sm := func(u): u = clampf(u, 0.0, 1.0); return u * u * (3 - 2 * u)
	var tt: float = Q["t"]
	var f: float = sm.call(tt / rise) if tt < rise else (1.0 if tt < rise + hold else 1 - sm.call((tt - rise - hold) / back))
	var q: Array = Q["camera"]
	w.cam_shot = {"room": w.rk, "x": q[0] + (q[2] - q[0]) * f, "y": q[1] + (q[3] - q[1]) * f}
	w.cam_x = w.cam_shot["x"]
	w.cam_y = w.cam_shot["y"]
	_still()
	Q["ax"] = 0.0
	Q["az"] = 0.0
	w.p.kin = true
	if tt < rise + hold + back:
		return false
	w.cam_shot = null
	w.p.kin = false
	w.snap_cam()
	return true


# ------------------------------------------------------------------ cinematics
func start(id: String, o := {}) -> bool:
	var J = w.c.data["CINE"].get(id)
	if J != null and w.run != null and not o.get("from_script") and cine == null and queued == null:
		queued = id
		return true
	if J != null and J.get("once") and w.seen.get("cine:" + id):
		return false
	if J == null or cine != null or (w.run != null and not o.get("from_script")) or (J.get("room") and J["room"] != w.rk):
		if J == null:
			w.gap("cinematic", id)
		return false
	var p: E.Hero = w.p
	var lb0: float = o["handoff"]["lb"] if o.get("handoff") else (1.0 if w.pc_fade != null and w.pc_fade["v"] >= 0.99 else 0.0)
	cine = {"id": id, "J": J, "room": w.rk, "phase": "dialogue" if J.get("attach") else "intro", "T": timeline(J.get("intro")), "cue": null, "line": null, "actors": {}, "npc0": {},
		"lb": lb0 if J.get("letterbox") != false else 0.0, "lb_on": J.get("letterbox") != false, "portraits": J.get("portraits") != false, "skipping": false, "skip_hold": 0.0,
		"owned": not J.get("attach"), "cam": null, "hero_moved": false, "block": false, "end_req": false, "p0": {"x": p.x, "z": p.z, "y": p.y, "face": p.face},
		"clock": 0.0, "busy": 0.0, "talk": null, "follow": null, "shake": null, "reveal": 0.0, "prop_frame": null, "card": null, "beams": [], "rigs": {}, "own": {"hid": {}, "props": {}, "prop_pos": {}, "appearance": {}, "expressions": {}, "attach": [], "pair": false}}
	for k in w.nn(J.get("actors"), {}):
		var a: Dictionary = J["actors"][k]
		cine["actors"][k] = {"key": k, "ref": "hero" if a.get("ref") == "hero" else a.get("npc"), "scale": w.nn(a.get("scale"), 1.0), "pose": null, "pt": 0.0}
	p.vx = 0.0
	p.vz = 0.0
	p.vy = 0.0
	p.atk = null
	p.dash = null
	p.lurch = null
	w.bq = []
	w.bcur = null
	w.keys = {}
	w.toast["t"] = 0.0
	for n in w.room.npcs:
		n.bub = null
		n.walking = false          # a follower caught in mid-stride stands still while the scene plays
	return true


func actor_obj(k):
	var a = cine["actors"].get(k)
	if a == null:
		return null
	return w.p if a["ref"] == "hero" else w.npc(a["ref"])


func actor_for(ref):   ## the running cinematic's actor that plays an entity, for drawing
	if cine != null:
		for k in cine["actors"]:
			if cine["actors"][k]["ref"] == ref:
				return cine["actors"][k]
	return null


func _keep(k, o) -> void:
	if o == w.p:
		cine["hero_moved"] = true
	elif not cine["npc0"].has(o.id):
		cine["npc0"][o.id] = [o.x, o.z, o.y, o.face]


func _face(k, dir) -> void:
	var o = actor_obj(k)
	if o:
		_keep(k, o)
		o.face = -1 if dir == "left" else 1


func _run(T: Dictionary, dt: float, instant: bool) -> bool:
	var C = cine
	T["t"] += dt
	T["dt"] = dt
	while true:
		if T["cur"] == null:
			if T["q"].is_empty():
				return true
			T["cur"] = T["q"].pop_front()
			T["t"] = 0.0
			T["started"] = false
			T["posed"] = false
		var k: String = T["cur"].keys()[0]
		if not _do(C, T, k, T["cur"][k], instant):
			return false
		if not is_same(cine, C):
			return true
		T["cur"] = null
		T["t"] = 0.0
		T["started"] = false
	return true


func _do(C: Dictionary, T: Dictionary, k: String, v, instant: bool) -> bool:
	var first: bool = not T["started"]
	T["started"] = true
	match k:
		"wait", "hold":
			return instant or T["t"] >= v
		"shot":
			if first:
				_shot(w.jx(v["x"]), RB.FT + w.jz(v["y"]) - w.nn(v.get("h"), 0.0) * RB.K, v, instant)
			return _cam_done(v, instant)
		"focus", "focus_between":
			var os := []
			for q in ([v["actor"]] if k == "focus" else v.get("actors", [])):
				var o = actor_obj(q)
				if o:
					os.append(o)
			if os.is_empty():
				return true
			if first:
				C["follow"] = null
				var pt := _point_of(os, v.get("h"))
				_shot(pt[0], pt[1], v, instant)
			return _cam_done(v, instant)
		"follow":
			if actor_obj(v["actor"]):
				C["follow"] = v
				_follow()
		"walk":
			return _walk(C, T, v, instant, first)
		"move":
			return _move(T, v, instant, first)
		"place":
			var q: Dictionary = v.duplicate()
			q["t"] = 0.0
			return _move(T, q, true, first)
		"path":
			return _path(T, v, instant, first)
		"pose":
			var a = C["actors"].get(v["actor"])
			if a:
				a["pose"] = v["pose"] if v.get("pose") else null
				a["pt"] = 0.0
		"face":
			if v.get("target"):
				var me = actor_obj(v["actor"])
				var o = actor_obj(v["target"])
				if me and o:
					_face(v["actor"], "left" if o.x < me.x else "right")
			else:
				_face(v["actor"], v.get("dir"))
		"prop_frame":
			C["prop_frame"] = v
			w.p.hidden = RB.yes(v.get("includes_hero"))
		"letterbox":
			C["lb_on"] = RB.yes(v)
		"portraits":
			C["portraits"] = RB.yes(v)
		"effects":
			w.run_effects(v)
		"end":
			C["end_req"] = true
		"sequence", "branch":
			if first:
				T["sub"] = timeline(v if k == "sequence" else (v.get("then") if w.cond(v.get("if")) else v.get("else")))
			return _run(T["sub"], 0.0 if first else T["dt"], instant)
		"parallel":
			if first:
				T["lanes"] = v.map(func(l): return {"T": timeline(l), "done": false})
			var all := true
			for L in T["lanes"]:
				if L["done"]:
					continue
				L["done"] = _run(L["T"], 0.0 if first else T["dt"], instant)
				if not is_same(cine, C):
					return true
				all = all and L["done"]
			return all
		"wait_until":
			return w.cond(v.get("if")) or instant or T["t"] >= w.nn(v.get("max"), 10.0)
		"dialogue":
			if first:
				var tree: String = v["tree"] if v.get("tree") else C["J"]["dialogue"]
				w.dlg = []
				C["talk"] = {"tree": tree, "until": v.get("until"), "reached": false}
				C["line"] = null
				if v.get("node"):
					w.enter_node(tree, v["node"])
				else:
					w.talk_tree(tree)
				return false
			if C["talk"] != null and (C["talk"]["reached"] or w.dlg.is_empty()):
				if C["talk"]["reached"]:
					w.dlg = []
				C["talk"] = null
				return true
			return false
		"shake":
			if first:
				if C["cam"] == null:
					C["cam"] = _cam_now()
				C["shake"] = {"amp": v["amp"], "d": 0.0 if instant else v["t"], "t": 0.0}
			return not (v.get("wait") and not instant and C["shake"] != null and C["shake"]["t"] < C["shake"]["d"])
		"strokes":                 # drawn line by line, held, then blown away; waiting for it is waiting for the last line
			if first and not instant:
				C["beams"].append({"v": v, "k": k, "t": 0.0, "d": w.nn(v.get("t"), 1.0) + w.nn(v.get("hold"), 1.0) + w.nn(v.get("fade"), 0.6)})
			return instant or not v.get("wait") or T["t"] >= w.nn(v.get("t"), 1.0)
		"beam", "motes":
			var d: float = w.nn(v.get("t"), 0.4 if k == "beam" else 1.0)
			if first and not instant:
				C["beams"].append({"v": v, "k": k, "t": 0.0, "d": d})
			return instant or not v.get("wait") or T["t"] >= d
		"rig":
			if first:
				T["d"] = _rig(C, v, instant)
			return instant or not v.get("wait") or T["t"] >= T["d"]
		"rope":
			if first:
				w.tackle.command(v, instant)
			return instant or not v.get("wait") or T["t"] >= w.nn(v.get("t"), 0.0)
		"traverse":
			return _traverse(C, T, v, instant)
		"light":
			if v.get("on") == null:
				w.light_switch.erase(v["id"])
			else:
				w.light_switch[v["id"]] = RB.yes(v["on"])
		"card":
			var d: float = w.nn(v.get("t"), 2.5)
			if first:
				C["card"] = null if instant else {"v": v, "t": 0.0, "d": d}
			return instant or v.get("wait") == false or T["t"] >= d
		"restore_camera":
			return _restore_camera(C, T, v, instant, first)
		"hide", "show":
			var o = actor_obj(v["actor"])
			var h := k == "hide"
			if o == w.p or v["actor"] == "hero":
				w.p.hidden = h
			else:
				if o == null:
					o = w.npc(v["actor"])
				if o:
					if not C["own"]["hid"].has(o.id):
						C["own"]["hid"][o.id] = o.cine_hid
					o.cine_hid = h
		"prop":
			var P = w.prop(v["id"])
			if P:
				var own: Dictionary = C["own"]["props"]
				if v.get("restore"):
					if own.has(v["id"]):
						P.hid = own[v["id"]][0]
						P.anim_name = own[v["id"]][1]
						P.anim_t = own[v["id"]][2]
					return true
				if not own.has(v["id"]):
					own[v["id"]] = [P.hid, P.anim_name, P.anim_t]
				if v.get("visible") != null:
					P.hid = not v["visible"]
				if v.has("anim"):
					P.anim_name = v["anim"]
					P.anim_t = w.t
		"prop_move":
			var P = w.prop(v["id"])
			if P == null:
				return true
			if first:
				if not C["own"]["prop_pos"].has(v["id"]):
					C["own"]["prop_pos"][v["id"]] = [P.cx, P.zf, P.wy, P.elev, P.rot, P.alpha, P.hid]
				w.prop_move(P, v)
				if instant:
					P.mv["t"] = P.mv["d"]
					w._prop_moves(0.0)
			return not (v.get("wait") and not instant and P.mv != null)
		"fade":
			if first:
				var q: Dictionary = v.duplicate() if v is Dictionary else {"to": v}
				if instant:
					q["duration"] = 0.0
				w.set_fade(q)
			return not (v is Dictionary and v.get("wait") and not instant and w.pc_fade != null and w.pc_fade["t"] < w.pc_fade["dur"])
		"transition":
			if cx != null and is_same(cx["C"], C) and cx["handing"]:
				return true
			if C["skipping"] and C["J"].get("skip_end"):
				if cx != null and is_same(cx["C"], C):
					_cancel("skip")
				return true
			if first:
				if cx != null and cx["phase"] == "in" and not instant:
					T["started"] = false
					return false
				_begin(C, v, instant and not C["skipping"])
			return false
		"marker":
			pass
		"music", "ambience", "sfx", "volume":
			if not (instant and k == "sfx"):
				w.audio.command(k, v, "cine")
		"event":
			w.events.queue(v)
		"perception":
			w.perception.cue(v, "cinematic")
		"intrusion":
			w.perception.intrusion(v, null, "cinematic")
		"perception_clear":
			w.perception.clear(v)
		"lighting":
			w.perception.lighting(v.merged({"t": 0.0}, true) if instant else v, "cinematic")
		"action", "stop_action", "paired", "end_paired", "appearance", "expression", "attach", "detach":
			return _people(C, T, k, v, instant, first)
		"fog":
			w.fog = maxf(0.0, v["alpha"])
		"ambient":
			w.pres_ambient = w.perception.rgb(v) if v else null
		_:
			w.gap("cinematic_step", k)
	return true


# --- camera
static func _cam_at(q: Dictionary) -> Array:
	var u: float = minf(1.0, q["t"] / q["d"]) if q["d"] > 0 else 1.0
	var e: float = u if q["ease"] == "linear" else u * u * (3 - 2 * u)
	var out := []
	for i in 4:
		out.append(q["from"][i] + (q["to"][i] - q["from"][i]) * e)
	return out


func _view() -> Array:
	var z: float = w.V["zoom"]
	return [w.cam_x + w.W / z / 2, w.cam_y + w.H / z / 2, z, 0.5]


func _cam_now() -> Dictionary:
	return {"from": _view(), "to": _view(), "t": 0.0, "d": 0.0, "ease": "smooth"}


func _shot(x: float, y: float, v: Dictionary, instant: bool) -> void:
	var cfg = w.room.cam
	cine["cam"] = {"from": _cam_at(cine["cam"]) if cine["cam"] != null else _view(), "to": [x, y, v["zoom"] if v.get("zoom") else (cfg["zoom"] if cfg else 1.0), w.nn(v.get("frame_y"), 0.5)],
		"t": 0.0, "d": 0.0 if instant or not v.get("move") else v["move"], "ease": v["ease"] if v.get("ease") else "smooth"}
	_cam_apply()


func _cam_done(v: Dictionary, instant: bool) -> bool:
	return not (v.get("wait") and not instant and cine["cam"]["t"] < cine["cam"]["d"])


func _cam_apply() -> void:
	if cine == null or cine["cam"] == null:
		return
	var q := _cam_at(cine["cam"])
	var cfg = w.room.cam
	var sw: float = w.W / q[2]
	var sh: float = w.H / q[2]
	var x: float = q[0] - sw / 2
	var y: float = q[1] - sh * q[3]
	if cfg:
		x = w.cam_axis(cfg["x0"], cfg["x1"], sw, x)
		y = w.cam_axis(cfg["y0"], cfg["y1"], sh, y)
	else:
		x = maxf(0.0, minf(w.room.w - sw, x))
		y = maxf(0.0, minf(w.H - sh, y))
	w.cam_shot = {"room": w.rk, "x": x, "y": y, "zoom": q[2]}
	w.cam_x = x
	w.cam_y = y
	w.cam_room = w.rk


## centre of the actors, h (JSON px) above their feet
func _point_of(os: Array, h) -> Array:
	var x := 0.0
	var y := 0.0
	for o in os:
		x += o.x
		y += w.sy(o.z, o.y)
	return [x / os.size(), y / os.size() - w.nn(h, 30.0) * RB.K]


func _follow() -> void:
	var F: Dictionary = cine["follow"]
	var o = actor_obj(F["actor"])
	if o == null:
		cine["follow"] = null
		return
	var q := _point_of([o], F.get("h"))
	var z: float = F["zoom"] if F.get("zoom") else (cine["cam"]["to"][2] if cine["cam"] != null else (w.room.cam["zoom"] if w.room.cam else 1.0))
	var to := [q[0], q[1], z, w.nn(F.get("frame_y"), 0.5)]
	cine["cam"] = {"from": to, "to": to, "t": 0.0, "d": 0.0, "ease": "smooth"}
	_cam_apply()


func _restore_camera(C: Dictionary, T: Dictionary, v, instant: bool, first: bool) -> bool:
	C["follow"] = null
	C["shake"] = null
	if first:
		var mv: float = 0.0 if instant or not (v is Dictionary) else w.nn(v.get("move"), 0.0)
		if not mv:
			C["cam"] = null
			w.cam_shot = null
			w.snap_cam()
			return true
		var z: float = w.room.cam["zoom"] if w.room.cam else 1.0
		var cs = w.cam_shot
		w.cam_shot = null
		var to := [w.cam_target() + w.W / z / 2, w.cam_target_y() + w.H / z / 2, z, 0.5]
		w.cam_shot = cs
		C["cam"] = {"from": _cam_at(C["cam"]) if C["cam"] != null else _view(), "to": to, "t": 0.0, "d": mv, "ease": "smooth", "restore": true}
	if C["cam"] != null and C["cam"]["t"] < C["cam"]["d"] and not instant and v is Dictionary and v.get("wait"):
		return false
	if C["cam"] != null and C["cam"].get("restore") and (C["cam"]["t"] >= C["cam"]["d"] or instant):
		C["cam"] = null
		w.cam_shot = null
		w.snap_cam()
	return true


# --- actors
func _walk(C: Dictionary, T: Dictionary, v: Dictionary, instant: bool, _first: bool) -> bool:
	var p: E.Hero = w.p
	var dt: float = T["dt"] if T["dt"] else 1.0 / 60
	var tx: float = w.jx(v["x"])
	var tz: float = w.jz(v["y"]) if v.get("y") != null else p.z
	var dx := tx - p.x
	var dz := tz - p.z
	var d := sqrt(dx * dx + dz * dz)
	var sp: float = (v["speed"] if v.get("speed") else 80.0) * RB.K
	C["hero_moved"] = true
	if instant or d <= sp * maxf(dt, 0.001) * 1.5 or T["t"] > w.nn(v.get("max"), 8.0):
		p.x = tx
		p.z = tz
		p.vx = 0.0
		p.vz = 0.0
		if v.get("face"):
			p.face = -1 if v["face"] == "left" else 1
		return true
	p.vx = dx / d * sp
	p.vz = dz / d * sp
	p.x += p.vx * dt
	p.z += p.vz * dt
	if absf(dx) > 2:
		p.face = 1 if dx > 0 else -1
	p.anim += dt * sp * 0.05
	return false


func _move(T: Dictionary, v: Dictionary, instant: bool, first: bool) -> bool:
	var o = actor_obj(v["actor"])
	if o == null:
		return true
	if first:
		_keep(v["actor"], o)
		_let_go(v["actor"])
		T["from"] = [o.x, o.z, o.y]
	var u: float = 1.0 if instant or not w.nn(v.get("t"), 0.0) > 0 else minf(1.0, T["t"] / v["t"])
	var f: Array = T["from"]
	var e: float = u if v.get("ease") == "linear" else u * u * (3 - 2 * u)
	o.x = f[0] + ((w.jx(v["x"]) if v.get("x") != null else f[0]) - f[0]) * e
	o.z = f[1] + ((w.jz(v["y"]) if v.get("y") != null else f[1]) - f[1]) * e
	o.y = f[2] + ((v["h"] * RB.K if v.get("h") != null else f[2]) - f[2]) * e + (sin(u * PI) * v["arc"] * RB.K if v.get("arc") and u < 1 else 0.0)
	if o == w.p:
		_still()
		w.p.kin = true
	if v.get("pose") and not T["posed"]:
		T["posed"] = true
		cine["actors"][v["actor"]]["pose"] = v["pose"]
		cine["actors"][v["actor"]]["pt"] = 0.0
	if v.get("face"):
		_face(v["actor"], v["face"])
	return u >= 1


func _path(T: Dictionary, v: Dictionary, instant: bool, first: bool) -> bool:
	var o = actor_obj(v["actor"])
	if o == null:
		return true
	if first:
		T["leg"] = 0
		T["sub"] = null
	var pts: Array = w.nn(v.get("points"), [])
	while T["leg"] < pts.size():
		var fresh: bool = T["sub"] == null
		if fresh:
			var q: Array = pts[T["leg"]]
			var dx: float = w.jx(q[0]) - o.x
			var dz: float = w.jz(q[1]) - o.z
			T["sub"] = {"t": 0.0, "dt": 0.0, "posed": false, "started": true}
			T["subv"] = {"actor": v["actor"], "x": q[0], "y": q[1], "t": sqrt(dx * dx + dz * dz) / RB.K / (v["speed"] if v.get("speed") else 80.0), "ease": "linear",
				"face": "left" if dx < -1 else ("right" if dx > 1 else null), "pose": v.get("pose") if T["leg"] == 0 else null}
		else:
			T["sub"]["t"] += T["dt"]
		if not _move(T["sub"], T["subv"], instant, fresh):
			return false
		T["sub"] = null
		T["leg"] += 1
	if v.get("face"):
		_face(v["actor"], v["face"])
	return true


## along a rope: tackle.gd puts the hands and the ankle of every drawing on it, view/pose.gd asks
func _traverse(C: Dictionary, T: Dictionary, v: Dictionary, instant: bool) -> bool:
	var a = C["actors"].get(v["actor"])
	var o = actor_obj(v["actor"])
	if a == null or o == null:
		return true
	var d: float = maxf(0.01, w.nn(v.get("t"), 1.0))
	var u: float = 1.0 if instant else minf(1.0, T["t"] / d)
	var e: float = u if v.get("ease") == "linear" else u * u * (3 - 2 * u)
	var at: float = lerpf(v["from"], v["to"], e)
	if not T.get("posed"):
		T["posed"] = true
		_keep(v["actor"], o)
		if v.get("pose"):
			a["pose"] = v["pose"]
			a["pt"] = 0.0
		if v.get("face"):
			_face(v["actor"], v["face"])
	a["rope"] = {"id": v["rope"], "u": at, "turn": clampf(T["t"] / v["turn"], 0.0, 1.0) if v.get("turn") and not instant else 1.0}
	var q = w.tackle.ropes.get(v["rope"])
	if q != null:
		q["load"] = {"u": at, "kg": w.nn(v.get("weight"), 2.2)}
	var P: Variant = w.tackle.at(v["rope"], at)
	if P != null:
		o.x = P.x
		o.y = RB.FT + o.z - P.y
		if o == w.p:
			_still()
			w.p.kin = true
	return u >= 1.0


func _let_go(k: String) -> void:
	var a = cine["actors"].get(k)
	if a != null and a.get("rope") != null:
		var q = w.tackle.ropes.get(a["rope"]["id"])
		if q != null:
			q["load"] = {}
		a["rope"] = null


# --- rigs: one transform (offset, rotation, scale about a pivot, sway) for a set of props and actors. Drawing only.
func _rig(C: Dictionary, v: Dictionary, instant: bool) -> float:
	if v.get("release"):
		C["rigs"].erase(v["id"])
		return 0.0
	if not C["rigs"].has(v["id"]):
		C["rigs"][v["id"]] = {"props": {}, "actors": {}, "pv": [0.0, 0.0], "cur": [0.0, 0.0, 0.0, 1.0], "sw": null, "st": 0.0, "t": 0.0, "d": 0.0, "s": [0.0, 0.0, 0.0]}
	var q: Dictionary = C["rigs"][v["id"]]
	for m in w.nn(v.get("props"), []):
		if m.ends_with("*"):
			for P in w.room.props:
				if str(P.id).begins_with(m.trim_suffix("*")):
					q["props"][P.id] = true
		else:
			q["props"][m] = true
	var ref := func(k): return C["actors"][k]["ref"] if C["actors"].has(k) else k
	for a in w.nn(v.get("actors"), []):
		q["actors"][ref.call(a)] = true
	for m in w.nn(v.get("drop"), []):
		q["props"].erase(m)
		q["actors"].erase(ref.call(m))
	if v.get("pivot"):
		q["pv"] = [w.jx(v["pivot"]["x"]), RB.FT + w.jz(v["pivot"]["y"]) - w.nn(v["pivot"].get("h"), 0.0) * RB.K]
	if v.has("sway"):
		q["sw"] = v["sway"]
		q["st"] = 0.0
	q["from"] = q["cur"].duplicate()
	q["to"] = [w.nn(v.get("x"), q["cur"][0]), w.nn(v.get("h"), q["cur"][1]), w.nn(v.get("rot"), q["cur"][2]), w.nn(v.get("scale"), q["cur"][3])]
	q["ease"] = v.get("ease")
	q["t"] = 0.0
	q["d"] = 0.0 if instant else w.nn(v.get("t"), 0.0)
	if not q["d"]:
		q["cur"] = q["to"].duplicate()
	return q["d"]


func _rig_tick(q: Dictionary, dt: float) -> void:
	if q["t"] < q["d"]:
		q["t"] = minf(q["d"], q["t"] + dt)
		var u: float = q["t"] / q["d"]
		var e: float = {"linear": u, "fall": u * u, "out": 1 - (1 - u) * (1 - u)}.get(q["ease"], u * u * (3 - 2 * u))
		for i in 4:
			q["cur"][i] = q["from"][i] + (q["to"][i] - q["from"][i]) * e
	q["st"] += dt
	var s = q["sw"]
	if s:
		var a: float = q["st"] * 2 * PI / (s["period"] if s.get("period") else 3.0)
		q["s"] = [w.nn(s.get("x"), 0.0) * sin(a * 0.8), w.nn(s.get("h"), 0.0) * sin(a), w.nn(s.get("rot"), 0.0) * sin(a * 0.9 + 0.7)]
	else:
		q["s"] = [0.0, 0.0, 0.0]


## transform of the rig that carries a prop or an actor, or null
func rig_of(kind: String, id) -> Variant:
	if cine != null:
		for k in cine["rigs"]:
			if cine["rigs"][k][kind].has(id):
				return rig_transform(cine["rigs"][k])
	return w.tackle.vessel_of(kind, id)


func rig_transform(q: Dictionary) -> Transform2D:
	var pv := Vector2(q["pv"][0], q["pv"][1])
	var sc: float = q["cur"][3]
	return Transform2D(deg_to_rad(q["cur"][2] + q["s"][2]), Vector2(sc, sc), 0.0, pv + Vector2(q["cur"][0] + q["s"][0], -(q["cur"][1] + q["s"][1])) * RB.K) * Transform2D(0.0, -pv)


## a beam's end or a mote's centre on screen: a point, an actor's hand, or a point aboard a rig
func beam_point(o) -> Variant:
	if not o:
		return null
	if o.get("actor"):
		var a = cine["actors"].get(o["actor"])
		var q = actor_obj(o["actor"])
		if q == null:
			return null
		var at := Vector2(q.x + w.jx(w.nn(o.get("x"), 0.0)) * (1 if q.face > 0 else -1), RB.FT + q.z - q.y - w.nn(o.get("h"), 0.0) * RB.K)
		var r: Variant = rig_of("actors", a["ref"])
		return r * at if r != null else at
	var at := Vector2(w.jx(o["x"]), RB.FT + w.jz(o["y"]) - w.nn(o.get("h"), 0.0) * RB.K)
	return rig_transform(cine["rigs"][o["rig"]]) * at if o.get("rig") and cine["rigs"].has(o["rig"]) else at


# --- one step
func step(dt: float) -> void:
	var C = cine
	var J: Dictionary = C["J"]
	w._clock(dt)
	w.update_presentation(dt)
	for k in C["actors"]:
		C["actors"][k]["pt"] += dt
	C["clock"] += dt
	for b in C["beams"]:
		b["t"] += dt
	for k in C["rigs"]:
		_rig_tick(C["rigs"][k], dt)
	if C["card"] != null:
		C["card"]["t"] += dt
	if w.dlg.is_empty() and C["cue"] == null:
		C["busy"] += dt
		if C["busy"] > w.nn(J.get("max_s"), WATCHDOG):
			w.gap("cinematic_watchdog", C["id"])
			end_cine("abort")
			return
	C["lb"] = clampf(C["lb"] + (dt if C["lb_on"] else -dt) * 3, 0.0, 1.0)
	if C["cam"] != null and C["cam"]["t"] < C["cam"]["d"]:
		C["cam"]["t"] = minf(C["cam"]["d"], C["cam"]["t"] + dt)
		_cam_apply()
	if C["follow"] != null:
		_follow()
	if C["shake"] != null:
		_shake(dt)
	if J.get("skippable") != false and not C["skipping"]:
		C["skip_hold"] = C["skip_hold"] + dt if w.keys.get("inv") else 0.0
		if C["skip_hold"] >= SKIP_HOLD:
			C["skipping"] = true
			C["skip_hold"] = 0.0
			if C["cam"] != null:
				C["cam"]["t"] = C["cam"]["d"]
				_cam_apply()
			if cx != null and cx["phase"] == "in":
				cx = null
	if not w.dlg.is_empty() and not is_same(w.dlg[0], C["line"]):
		C["line"] = w.dlg[0]
		var cue = _cue(C, w.dlg[0])
		C["cue"] = timeline(cue) if cue else null
		if not cue and J.get("speaker_shots"):
			_speaker_shot(C, w.dlg[0])
	if C["cue"] != null:
		if _run(C["cue"], dt, C["skipping"]):
			C["cue"] = null
		else:
			C["block"] = true
			return
		if not is_same(cine, C):
			return
	C["block"] = false
	if C["end_req"]:
		if C["owned"]:
			w.dlg = []
		_run(timeline(J.get("outro")), 0.0, true)
		end_cine("complete")
		return
	if C["phase"] == "intro":
		if C["talk"] != null and not w.dlg.is_empty():
			_dialogue_input(C)
			if not is_same(cine, C):
				return
		if not _run(C["T"], dt, C["skipping"]) or not is_same(cine, C):
			return
		if not C["skipping"] and ((C["reveal"] and C["clock"] < C["reveal"]) or (cx != null and cx["phase"] == "in")):
			return
		if C["owned"] and J.get("dialogue") and J.get("auto_dialogue") != false:
			C["phase"] = "dialogue"
			if J.get("start_node"):
				w.enter_node(J["dialogue"], J["start_node"])
			else:
				w.talk_tree(J["dialogue"])
		else:
			C["phase"] = "outro"
			C["T"] = timeline(J.get("outro"))
		return
	if C["phase"] == "dialogue":
		if not w.dlg.is_empty():
			_dialogue_input(C)
			return
		if not C["owned"]:
			end_cine("complete")
			return
		C["phase"] = "outro"
		C["T"] = timeline(J.get("outro"))
	if C["phase"] == "outro" and _run(C["T"], dt, C["skipping"]) and is_same(cine, C):
		end_cine("complete")


func _speaker_shot(C: Dictionary, d: Dictionary) -> void:
	var M: Dictionary = C["J"]["speaker_shots"]
	var k = d["pc"] if d.get("pc") and M.has(d["pc"]) else d["who"]
	if not M.has(k) or k == C.get("spk"):
		return
	C["spk"] = k
	_run(timeline([M[k]]), 0.0, C["skipping"])


func _shake(dt: float) -> void:
	var q: Dictionary = cine["shake"]
	q["t"] += dt
	if q["t"] >= q["d"] or w.cam_shot == null:
		cine["shake"] = null
		_cam_apply()
		return
	var a: float = q["amp"] * (1 - q["t"] / q["d"])
	_cam_apply()
	w.cam_shot["x"] += sin(q["t"] * 71.3) * a
	w.cam_shot["y"] += sin(q["t"] * 53.7 + 1.3) * a
	w.cam_x = w.cam_shot["x"]
	w.cam_y = w.cam_shot["y"]


func _cue(C: Dictionary, d: Dictionary):
	var cues = C["J"].get("cues")
	if not cues or not d.get("node") or d["tree"] != C["J"].get("dialogue"):
		return null
	var a = cues.get(d["node"]) if d["li"] == 1 else null
	var b = cues.get("%s#%d" % [d["node"], d["li"]])
	return a + b if a and b else (a if a else b)


func _dialogue_input(C: Dictionary) -> void:
	if C["block"] or w.dlg.is_empty():
		return
	if C["skipping"] and w.dlg[0].get("ch") == null:
		w.dlg_next()
		w.dlg_ended()
		return
	w.dlg_input()


func end_cine(how: String) -> void:
	var C = cine
	if C == null:
		return
	cine = null
	w.audio.drop("cine")
	w.light_switch = {}
	w.fog = 1.0
	w.pres_ambient = null
	w.cam_shot = null
	if cx != null and is_same(cx["C"], C) and not cx["handing"]:
		if how == "abort":
			_cancel("abort")
		elif C["skipping"] and C["J"].get("skip_end"):
			_cancel("skip")
		else:
			cx["ended"] = true
	elif cx != null and cx["phase"] == "in" and how == "abort":
		cx = null
	_undress(C)
	w.tackle.release()
	var R: E.Room = w.rooms[C["room"]]
	for n in R.npcs:
		if C["own"]["hid"].has(n.id):
			n.cine_hid = C["own"]["hid"][n.id]
		if C["npc0"].has(n.id):
			var q: Array = C["npc0"][n.id]
			n.x = q[0]
			n.z = q[1]
			n.y = q[2]
			n.face = q[3]
	for P in R.props:
		if C["own"]["prop_pos"].has(P.id):
			var q: Array = C["own"]["prop_pos"][P.id]
			P.mv = null
			P.cx = q[0]
			P.zf = q[1]
			P.wy = q[2]
			P.elev = q[3]
			P.rot = q[4]
			P.alpha = q[5]
			P.hid = q[6]
		if C["own"]["props"].has(P.id):
			var q: Array = C["own"]["props"][P.id]
			P.hid = q[0]
			P.anim_name = q[1]
			P.anim_t = q[2]
	var p: E.Hero = w.p
	if C["hero_moved"] or how == "abort":
		var r = C["J"].get("release") if how != "abort" else null
		p.x = w.jx(r["x"]) if r else C["p0"]["x"]
		p.z = w.jz(r["y"]) if r else C["p0"]["z"]
		p.y = 0.0 if r else C["p0"]["y"]
		p.face = (-1 if r["face"] == "left" else 1) if r and r.get("face") else C["p0"]["face"]
	_still()
	p.kin = false
	p.pose = null
	p.hidden = false
	w.keys = {}
	if how == "abort":
		if C["owned"]:
			w.dlg = []
		return
	if w.rk == C["room"]:
		w.snap_cam()
	if C["J"].get("once"):
		w.seen["cine:" + C["id"]] = 1
	w.run_effects(C["J"]["skip_end"] if C["skipping"] and C["J"].get("skip_end") else C["J"].get("end"))
	w.events.hook("cinematic_end", {"cinematic": C["id"]})
	if w.finish_after and w.dlg.is_empty() and cine == null:
		w.finish()


## engine key of a cinematic's actor: "hero", an npc id, or the word itself
func _ref(k) -> Variant:
	return cine["actors"][k]["ref"] if cine["actors"].has(k) else k


## costumes, faces, held things, actions and pairs. Returns whether the step is over.
func _people(C: Dictionary, T: Dictionary, k: String, v, instant: bool, first: bool) -> bool:
	var W = w.wardrobe
	var own: Dictionary = C["own"]
	match k:
		"action":
			var r = _ref(v.get("actor", "hero"))
			if first:
				T["ok"] = W.act(r, v["action"], v, "cine")
			if v.get("wait") and T["ok"] and W.busy(r) and not W.holding(r):        # a pose that is held has been played once it holds
				if not instant and T["t"] < w.nn(v.get("max"), 10.0):
					return false
				W.stop(r)
		"stop_action":
			W.stop(_ref(v["actor"]))
		"paired":
			if first:
				var A := {}
				for role in w.nn(v.get("actors"), {}):
					A[role] = _ref(v["actors"][role])
				var q: Dictionary = v.duplicate()
				q["actors"] = A
				W.join(q)
				own["pair"] = true
			return not (v.get("wait") and W.pair != null and W.pair["id"] == v["id"] and not instant)
		"end_paired":
			W.end_pair("cinematic")
		"appearance", "expression":
			var a = W.actor(_ref(v["actor"])) if k == "appearance" else null
			if k == "appearance" and a == null:
				return true
			var ch: String = a["ch"] if a else v["character"]
			var kept: Dictionary = own["appearance" if a else "expressions"]
			var now: Dictionary = W.appearance if a else W.expr
			if v.get("restore"):
				_give_back(kept, now, ch)
				return true
			if not v.get("persist") and not kept.has(ch):
				kept[ch] = now.get(ch)
			W.effect(k, {"character": ch, "costume": v.get("costume"), "expression": v.get("expression")})
		"attach", "detach":
			var q: Dictionary = v.duplicate()
			q["actor"] = _ref(v.get("actor"))
			if k == "attach":
				own["attach"].append([q["actor"], v["attachment"]])
			W.effect(k, q)
	return true


static func _give_back(kept: Dictionary, now: Dictionary, ch: String) -> void:
	if kept.get(ch) != null:
		now[ch] = kept[ch]
	elif kept.has(ch):
		now.erase(ch)


## what a cinematic borrowed from its people goes back when it ends, however it ends
func _undress(C: Dictionary) -> void:
	var W = w.wardrobe
	W.release_owner("cine")
	if C["own"]["pair"]:
		W.end_pair("cinematic")
	for ch in C["own"]["appearance"]:
		_give_back(C["own"]["appearance"], W.appearance, ch)
	for ch in C["own"]["expressions"]:
		_give_back(C["own"]["expressions"], W.expr, ch)
	for q in C["own"]["attach"]:
		W.effect("detach", {"actor": q[0], "attachment": q[1]})


# ------------------------------------------------------------------ transitions between shots
func _begin(C: Dictionary, v: Dictionary, instant: bool) -> void:
	var style: String = "cut" if instant else (v["style"] if v.get("style") in ["fade", "dissolve", "cut"] else "fade")
	var f := maxf(0.0, w.nn(v.get("fade"), 0.5))
	cx = {"C": C, "v": v, "style": style, "phase": "out", "t": 0.0, "out": f if style == "fade" else 0.0, "hold": maxf(0.0, w.nn(v.get("hold"), 0.0)) if style == "fade" else 0.0,
		"din": maxf(0.0, w.nn(v.get("fade_in"), f)), "want": style == "dissolve", "snap": false, "handing": false, "ended": false, "lb": C["lb"], "steps": 0}
	if style == "fade":
		w.set_fade({"to": 1.0, "duration": cx["out"], "color": v.get("color")})


func transition_tick(dt: float) -> void:
	var X = cx
	if X == null:
		return
	if X["phase"] == "out":
		X["t"] += dt
		X["steps"] += 1
		var ready: bool = X["ended"] or X["style"] == "cut" or (X["t"] >= X["out"] + X["hold"] if X["style"] == "fade" else (X["snap"] or X["steps"] > 2))
		if ready and (X["ended"] or is_same(cine, X["C"])):
			_handoff()
		return
	X["t"] += dt
	if X["t"] >= X["din"]:
		cx = null


## after_step(): the view keeps a picture of the outgoing shot the first time it is asked to
func after_draw() -> void:
	if cx != null and cx["phase"] == "out" and cx["want"] and not cx["snap"] and is_same(cine, cx["C"]):
		cx["snap"] = true


func _handoff() -> void:
	var X = cx
	var C: Dictionary = X["C"]
	var v: Dictionary = X["v"]
	X["handing"] = true
	if is_same(cine, C):
		if C["owned"]:
			w.dlg = []
		X["lb"] = C["lb"]
		if C["phase"] == "outro":
			_run(C["T"], 0.0, true)
		else:
			_run(timeline(C["J"].get("outro")), 0.0, true)
		if is_same(cine, C):
			end_cine("complete")
	if not is_same(cx, X):
		return
	if v.get("room") and w.rooms.has(v["room"]):
		var sp = w.rooms[v["room"]].spawns.get(v.get("spawn"))
		if sp:
			w.enter_at(v["room"], sp, w.nn(v.get("h"), 0.0) * RB.K)
	w.snap_cam()
	if v.get("cinematic"):
		if start(v["cinematic"], {"from_script": true, "handoff": X}) and cine != null:
			cine["reveal"] = 0.0 if X["style"] == "cut" else X["din"]
			step(0.0)
	elif v.get("settle"):
		w.run_effects([{"script": [{"wait": v["settle"]}]}])
	if v.get("then"):
		w.run_effects(v["then"])
	if not is_same(cx, X):
		return
	if X["style"] == "fade":
		w.set_fade({"to": 0.0, "duration": X["din"], "color": v.get("color")})
	if X["style"] == "dissolve" and X["snap"] and X["din"] > 0:
		X["phase"] = "in"
		X["t"] = 0.0
		X["handing"] = false
	else:
		cx = null


func _cancel(how: String) -> void:
	if cx == null:
		return
	if cx["style"] == "fade" and cx["phase"] == "out" and w.pc_fade != null:
		w.set_fade({"to": 0.0, "duration": 0.0 if how == "skip" else 0.3})
	cx = null
