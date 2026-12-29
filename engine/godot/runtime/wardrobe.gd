extends RefCounted
## Costumes, semantic actions, held objects, expressions and actions two people share, applied to the people of the room
## (design/rules/character-appearance.md; the page's cfx functions). charfx.gd decides what a costume can show; this keeps who wears,
## holds and does what. Never touches stats, inventory or progress.

const CharFX := preload("res://runtime/charfx.gd")
const E := preload("res://runtime/entities.gd")
const EFFECTS := ["appearance", "prefetch_appearance", "expression", "action", "stop_action", "attach", "detach", "paired_action", "end_paired_action"]

var w                       ## World
var fx                      ## CharFX library
var appearance := {}        ## character -> costume a story gave them (saved)
var expr := {}              ## character -> expression (saved)
var attach := {}            ## "hero" or npc id -> [attachment ids]
var pair = null             ## {id, plan, acts, anchor, sheet, t, owner, saved, walk}


func _init(world) -> void:
	w = world
	var d: Dictionary = w.c.data
	fx = CharFX.new({"META": d.get("SHEETS", {}), "COSTUMES": d["COSTUMES"], "ACTIONS": d["SACTIONS"], "PAIRED": d["PAIRED"], "ATTACH": d["ATTACH"], "PORT": d["PORT"], "CHARS": d["CHARS"]})


func reset(carry) -> void:
	appearance = {}
	expr = {}
	attach = {}
	pair = null
	if carry == null:
		return
	var A: Dictionary = w.nn(carry.get("appearance"), {})
	for ch in A:
		if fx.costumes.has(A[ch]) and fx.costumes[A[ch]]["character"] == ch:
			appearance[ch] = A[ch]
	var X: Dictionary = w.nn(carry.get("expressions"), {})
	for ch in X:
		if X[ch] is String:
			expr[ch] = X[ch]


## what a save keeps: never what a running cinematic only borrowed
func saved() -> Dictionary:
	var C = w.cinema.cine
	var out := {}
	for q in [["appearance", appearance], ["expressions", expr]]:
		var L: Dictionary = q[1].duplicate()
		var own: Dictionary = C["own"][q[0]] if C != null else {}
		for ch in own:
			if own[ch] == null:
				L.erase(ch)
			else:
				L[ch] = own[ch]
		if not L.is_empty():
			out[q[0]] = L
	return out


# ------------------------------------------------------------------ which costume
func outfit() -> Variant:                  ## the level's rule for the hero (player.appearance)
	for r in w.nn(w.LV.get("appearance"), []):
		if (not r.get("character") or r["character"] == w.hero) and r.has("outfit") and w.cond(r.get("if")):
			return r["outfit"]
	return null


func _legacy(field: String, v) -> Variant:
	if v:
		for id in fx.costumes:
			if w.nn(fx.costumes[id].get("legacy"), {}).get(field) == v:
				return id
	return null


func hero_costume() -> Variant:
	if fx.costumes.has(appearance.get(w.hero)):
		return appearance[w.hero]
	var R = w.room
	var id = _legacy("hero_sprite", null if R.hero_outfit_until and w.flags.get(R.hero_outfit_until) else R.hero_sprite)
	if id == null:
		id = _legacy("hero_outfit", R.hero_outfit)
	if id != null and fx.costumes[id]["character"] == w.hero:
		return id
	return fx.costume(w.hero, {"outfit": outfit()})


func costume_of(a: Dictionary) -> Variant:
	if a["hero"]:
		return hero_costume()
	return appearance[a["ch"]] if appearance.has(a["ch"]) else fx.costume(a["ch"], {"actor": a["o"].actor})


## the costume a portrait shows; null: the character's plain set. Someone else in the room only when their costume asks for it.
func portrait_costume(who: String) -> Variant:
	if fx.costumes.has(appearance.get(who)):
		return appearance[who]
	if who == w.hero:
		return hero_costume() if fx.by_char.has(who) else null
	for n in w.npcs_here():
		for id in (fx.by_char.get(who, []) if n.actor else []):
			var c: Dictionary = fx.costumes[id]
			if w.nn(c.get("portraits"), {}).get("from_npc") and w.nn(w.nn(c.get("legacy"), {}).get("actors"), []).has(n.actor):
				return id
	return null


## {kind: spr | nsh, sheet, hero: made for the player's own moves} of a costume, or null when this build has no such sheet
func sheet(cid) -> Variant:
	var s = fx.costumes[cid].get("sheet") if fx.costumes.has(cid) else null
	if not s:
		return null
	var hero: bool = w.nn(s.get("kind"), "hero") == "hero"
	var k = s["actor"] if s.get("kind") == "cast" else s.get("atlas")
	var S: Dictionary = w.c.sheet("spr" if hero else "nsh", k)
	return null if S.is_empty() or (hero and not S.has("idle0")) else {"kind": "spr" if hero else "nsh", "sheet": k, "hero": hero}


## the player's sheet while a story dresses them; null: the room's and level's own rules
func hero_sheet() -> Variant:
	var q: Variant = sheet(appearance[w.hero]) if appearance.has(w.hero) else null
	return q["sheet"] if q and q["hero"] else null


func npc_sheet(n) -> Variant:
	var ch: Variant = fx.identity(n.actor) if n.actor and not appearance.is_empty() else null
	var q: Variant = sheet(appearance[ch]) if appearance.has(ch) else null
	if not q or q["hero"] or q["sheet"] == n.sheet:
		return null
	if not w.nn(w.nn(w.c.meta(q["sheet"]), {}).get("anims"), {}).has("idle"):       # scene poses only: they keep their own drawings
		fx.diag({"code": "costume_cannot_stand", "costume": appearance[ch], "character": ch})
		return null
	return q["sheet"]


# ------------------------------------------------------------------ actions
func actor(ref) -> Variant:
	if not ref or ref == "hero" or ref == w.hero:
		return {"hero": true, "o": w.p, "ch": w.hero, "key": "hero"}
	for n in w.room.npcs:
		if n.id == ref:
			var ch = fx.identity(n.actor)
			return {"hero": false, "o": n, "ch": ch if ch else n.actor, "key": n.id}
	return null


func _controller(o, key: String):
	if o.ctl == null:
		o.ctl = CharFX.Controller.new()
		var who: WeakRef = weakref(o)
		o.ctl.on = func(type: String, e: Dictionary) -> void:
			var q = who.get_ref()
			if type in ["complete", "end", "interrupted"] and q and q.act != null and q.act["state"] == e.get("state"):
				_done(q, key)
	return o.ctl


func act(ref, id: String, v: Dictionary, owner = null) -> bool:
	var a = actor(ref)
	var cid = costume_of(a) if a else null
	if cid == null:
		return false
	var r: Dictionary = fx.action(a["ch"], cid, id, v)
	var sh = sheet(r["sourceCostume"]) if r["ok"] else null
	if sh == null:
		return false
	var o = a["o"]
	if not _controller(o, a["key"]).request({"state": id, "anim": r["anim"], "priority": r["priority"], "once": r["once"], "hold": r["hold"], "interruptible": r["interruptible"], "owner": owner, "duration": r["duration"]}):
		return false
	o.act = {"state": id, "costume": r["sourceCostume"], "anim": r["anim"], "sheet": sh, "lock": a["hero"] and r["lock"], "owner": owner, "fx": r["fx"], "prop": null}
	if r["facing"] == "target":
		var tg = actor(r["target"]) if r["target"] else null
		if tg:
			o.face = -1 if tg["o"].x < o.x else 1
	elif r["facing"]:
		o.face = -1 if r["facing"] == "left" else 1
	if r["expression"]:
		expr[a["ch"]] = r["expression"]
	if fx.attach.has(r["prop"]) and _hold(a["key"], r["prop"]):
		o.act["prop"] = r["prop"]
	if a["hero"]:
		w.p.vx = 0.0
		w.p.vz = 0.0
		w.p.pose = null
	return true


func _done(o, key: String) -> void:
	var A = o.act
	o.act = null
	if A != null and A.get("prop") and attach.has(key):
		attach[key].erase(A["prop"])


func _hold(key: String, id: String) -> bool:       ## true when it was not held yet
	if not attach.has(key):
		attach[key] = []
	if attach[key].has(id):
		return false
	attach[key].append(id)
	return true


func stop(ref, owner = null) -> void:
	var a = actor(ref)
	if a and a["o"].ctl:
		if owner:
			a["o"].ctl.release(owner)
		else:
			a["o"].ctl.interrupt()


func busy(ref) -> bool:
	var a = actor(ref)
	return a != null and a["o"].act != null


func holding(ref) -> bool:       ## played to its end and kept there
	var a = actor(ref)
	return a != null and a["o"].ctl != null and a["o"].ctl.cur != null and a["o"].ctl.cur["holding"]


func locked() -> bool:
	return w.p.act != null and w.p.act["lock"]


## a new room, a reload, an aborted scene: nobody stays locked, held or joined
func interrupt_all() -> void:
	if pair != null:
		end_pair("interrupt")
	for q in [w.p] + (w.rooms.values().reduce(func(a, R): return a + R.npcs, []) if _any_acts() else []):
		if q.ctl:
			q.ctl.reset()
		if q.act != null:
			_done(q, "hero" if q == w.p else q.id)


func _any_acts() -> bool:
	return w.rooms.values().any(func(R): return R.npcs.any(func(n): return n.ctl != null))


func release_owner(owner: String) -> void:
	for q in [w.p] + (w.room.npcs if w.room else []):
		if q.ctl:
			q.ctl.release(owner)


func tick(dt: float) -> void:
	if w.p.ctl:
		w.p.ctl.update(dt)
	for n in w.room.npcs:
		if n.ctl and n.act != null:
			n.ctl.update(dt)
	if pair != null:
		_pair_tick(dt)


## what someone in an action shows now: {kind, sheet, frame, index, costume, anim} or null
func frame(o) -> Variant:
	var A = o.act
	var cur = o.ctl.cur if A != null and o.ctl else null
	var f = CharFX.frame_at(cur["anim"], cur["t"] * 1000, cur["once"]) if cur != null else null
	return {"kind": A["sheet"]["kind"], "sheet": A["sheet"]["sheet"], "frame": f[1], "index": f[0], "costume": A["costume"], "anim": A["anim"]} if f else null


# ------------------------------------------------------------------ two people, one action
func join(v: Dictionary) -> bool:
	if pair != null:
		end_pair("replaced")
	var q: Dictionary = fx.plan(v["id"], w.nn(v.get("actors"), {}), v.get("anim"))
	if not q["ok"]:
		return false
	var acts := {}
	for m in q["participants"]:
		acts[m["role"]] = actor(m["actor"])
		if acts[m["role"]] == null:
			return false
	var P: Dictionary = fx.paired[v["id"]]
	var C = q["combined"]
	var anchor: String = C["anchor_role"] if C else P["participants"].keys()[0]
	var sh = sheet(C["costume"]) if C else null
	if C and sh == null:
		return false
	var stride = w.nn(P["combined"].get("animations"), {}).get("walk") if C else null
	var r: Dictionary = fx.animation(C["costume"], stride, true) if stride else {}
	pair = {"id": v["id"], "plan": q, "acts": acts, "anchor": anchor, "sheet": sh, "t": 0.0, "owner": "pair:" + str(v["id"]), "saved": {}, "walk": r.get("anim")}
	for m in q["participants"]:
		var a: Dictionary = acts[m["role"]]
		var o = a["o"]
		pair["saved"][m["role"]] = [o.x, o.z, o.face]
		if m["hidden"]:
			o.pair_hidden = m["role"] != anchor
			continue
		_controller(o, a["key"]).request({"state": "pair", "anim": m["anim"], "priority": CharFX.PRIORITY["cinematic"], "once": not q["loop"], "hold": not q["loop"], "owner": pair["owner"]})
		o.act = {"state": "pair", "costume": m["costume"], "anim": m["anim"], "sheet": sheet(m["costume"]), "lock": a["hero"], "owner": pair["owner"], "prop": null}
	if acts[anchor]["hero"]:
		w.p.vx = 0.0
		w.p.vz = 0.0
		w.p.pose = null
	_pair_tick(0.0)
	return true


func _pair_tick(dt: float) -> void:
	pair["t"] += dt
	var A = pair["acts"][pair["anchor"]]["o"]
	var at := CharFX.positions(pair["plan"], A.x, A.z, A.face)
	for m in pair["plan"]["participants"]:
		if m["role"] != pair["anchor"]:
			var o = pair["acts"][m["role"]]["o"]
			o.x = at[m["role"]][0]
			o.z = at[m["role"]][1]
			if not m["hidden"]:
				o.face = at[m["role"]][2]
	if pair["plan"]["duration"] != null and pair["t"] >= pair["plan"]["duration"]:
		end_pair("complete")


func end_pair(reason: String) -> void:
	var P = pair
	if P == null:
		return
	pair = null
	var A = P["acts"][P["anchor"]]["o"]
	var at := CharFX.positions(P["plan"], A.x, A.z, A.face, true)
	for m in P["plan"]["participants"]:
		var a: Dictionary = P["acts"][m["role"]]
		var o = a["o"]
		o.pair_hidden = false
		if o.ctl:
			o.ctl.release(P["owner"])
		if o.act != null and o.act["owner"] == P["owner"]:
			_done(o, a["key"])
		if m["role"] != P["anchor"]:
			var q: Array = P["saved"][m["role"]] if reason == "interrupt" else at[m["role"]]
			o.x = q[0]
			o.z = q[1]
			o.face = q[2]
	if P["acts"][P["anchor"]]["hero"]:
		w.p.kin = false


## the shared drawing, when this person carries it: {kind, sheet, frame, mirror} or null
func pair_frame(o) -> Variant:
	var C = pair["plan"]["combined"] if pair != null else null
	if C == null or pair["acts"][pair["anchor"]]["o"] != o:
		return null
	var mv: bool = pair["walk"] != null and o is E.Hero and o.vx * o.vx + o.vz * o.vz > 400
	var f = CharFX.frame_at(pair["walk"] if mv else C["anim"], pair["t"] * 1000, not mv and not pair["plan"]["loop"])
	return {"kind": pair["sheet"]["kind"], "sheet": pair["sheet"]["sheet"], "frame": f[1], "anim": C["anim"]} if f else null


# ------------------------------------------------------------------ effects
func effect(k: String, v) -> void:
	match k:
		"appearance":
			var a = actor(v["actor"]) if v.get("actor") and not v.get("character") else null
			var ch = v["character"] if v.get("character") else (a["ch"] if a else w.hero)
			var id = v.get("costume")
			if not id:
				appearance.erase(ch)
			elif fx.costume(ch, {"costume": id}) == id:
				appearance[ch] = id
		"expression":
			if v.get("expression"):
				expr[v["character"]] = v["expression"]
			else:
				expr.erase(v["character"])
		"action":
			act(v.get("actor"), v["action"], v, v.get("owner"))
		"stop_action":
			stop(v.get("actor") if v is Dictionary else v)
		"attach":
			var a = actor(v.get("actor"))
			if a and fx.attach.has(v["attachment"]):
				_hold(a["key"], v["attachment"])
		"detach":
			var a = actor(v.get("actor"))
			if a and attach.has(a["key"]):
				if v.get("attachment"):
					attach[a["key"]].erase(v["attachment"])
				else:
					attach[a["key"]] = []
		"paired_action":
			join(v)
		"end_paired_action":
			end_pair("complete")
		"prefetch_appearance":
			pass        # sheets are read when they are first shown; the view asks for those of "appearance" early (assets.gd)


# ------------------------------------------------------------------ the player's drawings
## the sheet the player's own moves use now
func look_sheet() -> String:
	var own = hero_sheet()
	if own:
		return own
	var S: Dictionary = w.c.tables["spr"]
	var R = w.room
	if R.hero_sprite and not (R.hero_outfit_until and w.flags.get(R.hero_outfit_until)) and S.has(R.hero_sprite):
		return R.hero_sprite
	var o = outfit()
	if o and S.has(w.hero + "_" + o):
		return w.hero + "_" + o
	return "rose_hospital" if w.hero == "rose" and R.hero_outfit == "rose_hospital" else w.hero


## a story pose drawn in a scene cast: [sheet, its description, the pose] or null
func scene_pose() -> Variant:
	var p = w.p
	var R = w.room
	var po = p.pose
	if po == null and R.hero_idle and p.vx * p.vx + p.vz * p.vz <= 400 and not w.flags.get(R.hero_outfit_until):
		po = {"n": R.hero_idle, "t": 0.0, "once": false, "hold": false}
	for k in ([R.hero_scene, w.hero + "_scene", w.hero + "_scene_b"] if po != null else []):
		var A = w.c.meta(k) if k else null
		if A and A.get("anims") and A["anims"].get(po["n"]):
			return [k, A, po]
	return null
