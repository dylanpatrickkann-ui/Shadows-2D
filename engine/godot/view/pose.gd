extends RefCounted
## Which frame an actor shows, from the state of the simulation. Presentation only: nothing here writes to the world,
## except the walked distance that drives an enemy's stride.

const SRC_COMBAT := "art/atlases/prototype/alex_combat_atlas.webp"

var w
var c
var assets


func setup(world, a) -> void:
	w = world
	c = world.c
	assets = a


func count(kind: String, sheet: String, b: String) -> int:
	var n := 0
	var S: Dictionary = c.sheet(kind, sheet)
	while S.has(b + str(n)):
		n += 1
	return maxi(1, n)


## {src, rect, w, h, ax, ay, flip} or {} when the sheet or frame does not exist
func make(kind: String, sheet: String, frame, face: int, m = null) -> Dictionary:
	if frame == null:
		return {}
	var q: Array = assets.cell(kind, sheet, frame)
	if q.is_empty():
		return {}
	var ax: float = m["ax"] if m and m.get("ax") != null else 56.0
	var ay: float = m["ay"] if m and m.get("ay") != null else 108.0
	var flip: bool = face <= 0 and not (m and m.get("no_mirror") is bool and m["no_mirror"])
	return {"src": q[0], "rect": q[1], "w": q[2], "h": q[3], "ax": ax, "ay": ay, "flip": flip, "kind": kind, "sheet": sheet, "frame": frame, "left": _left(sheet, frame) if flip else null}


func _left(sheet: String, frame: String):   # casts with their own left-facing drawing
	for i in c.tables["nsh"].get(sheet, []):
		var l = c.atlas(int(i))["left"].get(frame)
		if l:
			return l
	return null


## Alex keeps one gesture per line: the page's 32-bit hash of the text
static func _gesture(s: String, k: int) -> int:
	var h := 0
	for i in s.length():
		var c := s.unicode_at(i)
		for u in ([c] if c < 0x10000 else [0xD800 + ((c - 0x10000) >> 10), 0xDC00 + ((c - 0x10000) & 0x3FF)]):
			h = (h * 31 + u) & 0xFFFFFFFF
	return absi(h - 0x100000000 if h >= 0x80000000 else h) % k


func _carry() -> bool:      ## level rule player.appearance: the board under the arm
	for r in w.nn(w.LV.get("appearance"), []):
		if (not r.get("character") or r["character"] == w.hero) and r.has("carry") and w.cond(r.get("if")):
			return r["carry"] == "board"
	return false


func hero() -> Dictionary:
	var p = w.p
	var ca = cine_pose(w.cinema.actor_for("hero"), p.face)
	if not ca.is_empty():
		return ca
	var ac := acting(p)
	if not ac.is_empty():
		return ac
	var sheet: String = w.wardrobe.look_sheet()
	var R = w.room
	if R.hero_sprite and p.pose == null and not (R.hero_outfit_until and w.flags.get(R.hero_outfit_until)) and not c.tables["spr"].has(R.hero_sprite):
		var A = c.meta(R.hero_sprite)      # a cast sheet with the role "hero": hospital clothes
		if A and A.get("role") == "hero":
			var walking: bool = p.vx * p.vx + p.vz * p.vz > 400 and p.on
			var fr: Array = A["anims"]["walk" if walking else "idle"]
			return make("nsh", R.hero_sprite, fr[int(floor(p.anim)) % fr.size() if walking else 0], p.face, A)
	var S: Dictionary = c.sheet("spr", sheet)
	var lent: bool = R.hero_sprite == "sophetia_standin" and sheet == w.hero
	if S.is_empty() or lent:
		return _lent("sophetia" if lent else w.hero)
	var mv: bool = sqrt(p.vx * p.vx + p.vz * p.vz) > 20
	var t: float = w.t
	var po = p.pose
	var sc = w.wardrobe.scene_pose()
	if sc != null:
		var HS: Dictionary = sc[1]
		var fr: Array = HS["anims"][sc[2]["n"]]
		var i := int(floor(sc[2]["t"] * w.nn(w.nn(HS.get("fps"), {}).get(sc[2]["n"]), 4.0)))
		return make("nsh", sc[0], fr[mini(i, fr.size() - 1) if w.nn(HS.get("hold_last"), []).has(sc[2]["n"]) else i % fr.size()], p.face, HS)
	if po == null and R.hero_idle and not mv and not w.flags.get(R.hero_outfit_until):
		po = {"n": R.hero_idle, "t": 0.0, "once": false, "hold": false}
	if w.alex.frame != null:
		return combat_frame(w.alex.frame, p.face)
	var n := "idle%d" % (int(floor(t * 5)) % 7)
	if w.hero == "alex" and po != null and po["hold"] and (S.has(po["n"]) or S.has(po["n"] + "0")):   # scripted story poses win over board and air states
		n = _posed(sheet, po) if S.has(po["n"] + "0") else po["n"]
	elif w.board_fx != null and p.on and S.has(w.board_fx["n"] + "0") and t - w.board_fx["t0"] < 0.4 and p.vx * p.vx + p.vz * p.vz < 3600:      # board down or up
		n = w.board_fx["n"] + str(mini(count("spr", sheet, w.board_fx["n"]) - 1, int(floor((t - w.board_fx["t0"]) / 0.2))))
	elif w.turn_fx != null and S.has("turn0") and not mv and not p.board and p.on and t - w.turn_fx["t0"] < count("spr", sheet, "turn") / 8.0:
		return make("spr", sheet, "turn%d" % mini(count("spr", sheet, "turn") - 1, int(floor((t - w.turn_fx["t0"]) * 8))), w.turn_fx["to"])
	elif p.board and w.room.data.get("skate") and not w.sk.is_empty():
		if not p.on:
			n = "ollie%d" % (1 if p.vy > 320 else (2 if p.vy > 60 else (3 if p.vy > -200 else 4)))
		elif p.land > 0 or w.sk["brake"]:
			n = "ollie5"
		elif w.sk["push"]:
			var k := count("spr", sheet, "push")
			n = "push%d" % (int(floor(fmod(w.sk["ph"], 1.0) * k)) % k)
		else:
			n = "ride%d" % (int(floor(t * 5)) % count("spr", sheet, "ride"))
	elif p.board:
		n = "ride%d" % (int(floor(t * 5)) % count("spr", sheet, "ride")) if p.on else "ollie2"
	elif p.hurt_t > 0:
		n = ("hurt0" if p.hurt_t > 0.18 else "hurt1") if w.hero == "evan" else ("stagger0" if S.has("stagger0") else ("hurt0" if S.has("hurt0") else "hurt"))
	elif p.atk != null and w.hero == "evan":
		n = ["jab1_", "jab2_", "cross"][p.atk["n"]] + str({"wind": 1, "act": 2}.get(p.atk["ph"], 3))
	elif p.atk != null:
		n = {"wind": "talk", "act": "interact"}.get(p.atk["ph"], "walk0")
	elif p.cast != null or p.channel != null or p.lunge != null:
		var C = p.cast if p.cast != null else p.channel
		var key = w.nn(C["a"].get("art"), {}).get("hero_anim") if C != null else null
		if key is Dictionary:
			key = key.get(w.hero)
		var ct: float = C["t"] if C != null else 1.0
		if key and S.has(key + "0"):
			n = key + str(mini(count("spr", sheet, key) - 1, int(floor(ct * 12))))
		elif p.lunge != null:
			n = "run%d" % (int(floor(t * 22)) % 8)
		elif S.has("cast0"):
			n = "cast" + str(mini((6 if w.hero == "evan" else count("spr", sheet, "cast")) - 1, int(floor((p.cast["t"] if p.cast != null else 1.0) * 24))))
		else:
			n = "interact"
	elif p.dash != null:
		n = "run%d" % (int(floor(t * 22)) % 8)
	elif not p.on:
		n = "jump%d" % (1 if p.vy > 250 else (2 if p.vy > -150 else 3))
	elif p.land > 0:
		n = "land0"
	elif mv and w.hero == "alex" and _carry() and S.has("carry_walk0"):
		n = "carry_walk%d" % (int(floor(p.anim / 2)) % count("spr", sheet, "carry_walk"))
	elif mv and w.drunk and S.has("drunk_walk0"):
		n = "drunk_walk%d" % (int(floor(p.anim * 0.75)) % count("spr", sheet, "drunk_walk"))
	elif mv:
		n = "walk%d" % (int(floor(p.anim)) % count("spr", sheet, "walk"))
	elif po != null and not S.has(po["n"] + "0") and S.has(po["n"]):
		n = po["n"]
	elif po != null and S.has(po["n"] + "0"):
		n = _posed(sheet, po)
	elif not w.dlg.is_empty() and w.dlg[0]["who"] == w.hero_name() and S.has("talk0"):
		var k := count("spr", sheet, "talk")
		n = "talk%d" % (_gesture(w.dlg[0]["s"], k) if w.hero == "alex" else int(floor(t * 6)) % k)
	elif w.hero == "alex" and _carry() and S.has("carry_idle0"):
		n = "carry_idle%d" % (int(floor(t * 0.5)) % count("spr", sheet, "carry_idle"))
	if w.hero == "evan" and c.sheet("spr", "evan_attacks").has(n):
		return make("spr", "evan_attacks", n, p.face)
	return make("spr", sheet, n if S.has(n) else "idle0", p.face)


## A lead without a hero sheet yet (Sophetia, approved for this use): her cast under the hero's frame names. Idle, walk, run, reach and
## hurt; anything else stands. The page does the same under the name "sophetia_standin".
func _lent(who: String) -> Dictionary:
	var A = c.meta(who)
	if A == null or not A.get("anims"):
		return {}
	var p = w.p
	var an := "idle"
	var i := int(floor(w.t * 5))
	if p.hurt_t > 0:
		an = "hurt"
		i = 0 if p.hurt_t > 0.18 else 1
	elif p.atk != null:
		an = {"wind": "idle", "act": "reach"}.get(p.atk["ph"], "walk")
		i = 0
	elif p.cast != null or p.channel != null:
		an = "reach"
	elif p.dash != null or p.lunge != null:
		an = "run"
		i = int(floor(w.t * 22)) % 8
	elif p.on and p.vx * p.vx + p.vz * p.vz > 400:
		an = "walk"
		i = int(floor(p.anim))
	elif not p.on:
		i = 0
	var L: Array = w.nn(A["anims"].get(an), A["anims"]["idle"])
	return make("nsh", who, L[i % L.size()], p.face, A)


## frame of a looping, one-shot or held pose; Alex's scene actions keep their timing in the scene atlas
func _posed(sheet: String, po: Dictionary) -> String:
	var k := count("spr", sheet, po["n"])
	var fps = null
	var hold: bool = po["once"]
	for m in [c.meta(sheet), c.meta("alex_scenes") if w.hero == "alex" else null]:
		if m:
			if fps == null:
				fps = w.nn(m.get("fps"), {}).get(po["n"])
			hold = hold or w.nn(m.get("hold_last"), []).has(po["n"])
	var i := int(floor(po["t"] * w.nn(fps, 7.0)))
	return po["n"] + str(mini(i, k - 1) if hold else i % k)


## Where somebody is drawn who sits, lies or leans on something: room "seating" (design/rules/content-format.md). The drawing moves, the
## person does not, so walking, talking and saves know nothing of it. Returns the entry that applies, with its offsets added to `q`.
func seat(who: String, q: Dictionary) -> Dictionary:
	if q.is_empty() or not q.has("frame"):
		return {}
	for S in w.nn(w.room.data.get("seating"), []):
		if S.get("prop") or (S.get("who") and S["who"] != who and not (who == "hero" and S["who"] == w.hero)):
			continue
		var F = S.get("frames")
		if F == null or (F.any(func(f): return str(q["frame"]).begins_with(f)) if F is Array else str(q["frame"]).begins_with(F)):
			q["dx"] = q.get("dx", 0.0) + w.nn(S.get("x"), 0.0) * w.K
			q["dy"] = q.get("dy", 0.0) + (w.nn(S.get("y"), 0.0) - w.nn(S.get("h"), 0.0)) * w.K
			q["turn"] = deg_to_rad(w.nn(S.get("turn"), 0.0))
			return S
	return {}


## a cinematic pose replaces the actor and brings its own shadow, if any
func staged(ref) -> bool:
	var a = w.cinema.actor_for(ref)
	return a != null and a["pose"] != null


## a semantic or shared action (wardrobe.gd) takes the place of what the actor would show
func acting(o) -> Dictionary:
	var W = w.wardrobe
	var f = W.pair_frame(o)
	if f == null:
		f = W.frame(o) if o.act != null else null
	if f == null:
		return {}
	var m = c.meta(f["sheet"])
	var q := make(f["kind"], f["sheet"], f["frame"], 1 if f["anim"]["mirror"] == "never" else o.face, m.merged({"no_mirror": false}, true) if m else null)
	if not q.is_empty() and f.has("index"):
		q["held"] = [f["costume"], f["anim"], f["index"]]
	return q


## the animation a frame of the player's sheet belongs to, for what they hold: [costume, animation, index]
func drawn(n: String) -> Variant:
	var id := n.rstrip("0123456789").trim_suffix("_")
	var cid = w.wardrobe.hero_costume()
	var r: Dictionary = w.wardrobe.fx.animation(cid, id if id != "" else n, true) if cid else {"ok": false}
	return [cid, r["anim"], n.trim_prefix(n.rstrip("0123456789")).to_int()] if r["ok"] else [cid, null, 0]


## one of Alex's combat frames: cut to its drawing, placed between pixels
func combat_frame(n: String, face: int) -> Dictionary:
	var f: Dictionary = w.alex.frames[n]
	var r: float = w.nn(f.get("res"), 1.0)
	return {"src": SRC_COMBAT, "rect": Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), "w": f["w"], "h": f["h"], "ax": -f["ox"] if face > 0 else f["ox"] + f["w"], "ay": -f["oy"], "flip": face <= 0,
		"nearest": false, "exact": true, "mip": true}


func npc(n) -> Dictionary:
	if n.pair_hidden:
		return {}
	var ac := acting(n)
	if not ac.is_empty():
		return ac
	var booth = w.prop(n.booth_prop) if n.booth_prop else null
	if booth and booth.composite:       # painted together with his booth
		return {}
	var ca := cine_pose(w.cinema.actor_for(n.id), n.face)
	if not ca.is_empty():
		return ca
	var support = w.company.support_pose(n.id)
	if support != null:
		var sh: String = support["atlas"]
		var face: int = -n.face if support.get("mirror") else n.face
		var draw := make("nsh", sh, support["frame"], face, c.meta(sh))
		if not draw.is_empty():
			return draw
	var talking: bool = not w.dlg.is_empty() and w.dlg[0]["who"] == n.name
	var t: float = w.t
	var worn = w.wardrobe.npc_sheet(n)
	if n.sheet or worn:
		var sh: String = worn if worn else n.sheet
		if not worn and n.idle_sheet and n.anim == "idle" and not n.walking and c.meta(n.idle_sheet):
			sh = n.idle_sheet
		var A = c.meta(sh)
		if A == null or not A.get("anims"):
			return {}
		var mode: String = n.anim
		for st in w.nn(n.anim_states, []):
			if w.cond(st.get("if")):
				mode = st["anim"]
				break
		if talking and A["anims"].has(mode + "_talk"):
			mode += "_talk"
		elif talking and mode == "idle":
			mode = "talk"
		if n.walking and A["anims"].has(w.nn(n.walk_anim, "walk")):
			mode = "run" if n.running and A["anims"].has("run") else w.nn(n.walk_anim, "walk")
		var fr: Array = A["anims"].get(mode, A["anims"].get("idle", []))
		if fr.is_empty():
			return {}
		var once: bool = mode == "spray" or mode == "fold" or w.nn(A.get("hold_last"), []).has(mode)
		var restart: bool = w.truthy_meta(A.get("restart_on_change"))
		if restart and n.mode_ != mode:
			n.mode_ = mode
			n.mode_t = t
		var i := int(floor((t - (n.mode_t if restart else n.anim_t)) * w.nn(w.nn(A.get("fps"), {}).get(mode), 4.0) + (fmod(n.x * 0.013, fr.size()) if restart and not once else 0.0)))
		return make("nsh", sh, fr[mini(i, fr.size() - 1) if once else posmod(i, fr.size())], n.face, A)
	if n.seated_pose:
		return make("spr", n.seated_pose["atlas"], n.seated_pose["frame"], 1)
	var S: Dictionary = c.sheet("ns", "npc")
	if n.code == "chuck":
		return make("chk", "chk", ("seated_talk%d" % (int(floor(t * 5)) % 3)) if talking else ("seated_idle%d" % (int(floor(t * 0.8)) % 4)), n.face)
	if n.code[0] == "x":
		return make("ns", "npc", n.code, n.face)
	if n.code[0] == "a":
		var m := "talk" if talking else ("walk" if n.walking else "idle")
		var k := 0
		while S.has("%s_%s%d" % [n.code, m, k]):
			k += 1
		return make("ns", "npc", "%s_%s%d" % [n.code, m, int(floor(t * (7.0 if m == "walk" else (6.0 if m == "talk" else 2.2)) + n.x * 0.013)) % maxi(1, k)], n.face)
	var m: String = "talk" if talking else ("walk" if n.walking else w.nn(n.idle_anim, "idle"))
	var fps: float = {"walk": 6.0, "dance": 4.0, "talk": 5.0}.get(m, 1.3)
	return make("ns", "npc", "%s_%s%d" % [n.code, m, int(floor(t * fps + n.x * 0.013)) % 2], n.face)


func cine_pose(a, face: int) -> Dictionary:
	if a == null or a["pose"] == null:
		return {}
	var P = w.nn(w.cinema.cine["J"].get("poses"), {}).get(a["pose"])
	if not P or P.get("booth") or w.nn(P.get("frames"), []).is_empty():
		return {}
	var fr: Array = P["frames"]
	var i := int(floor(a["pt"] * P["fps"])) if P.get("fps") else 0
	var f: String = fr[mini(i, fr.size() - 1) if P.get("once") else i % fr.size()]
	var kind := "spr" if c.tables["spr"].has(P["atlas"]) else "nsh"
	var out := make(kind, P["atlas"], f, 1, c.meta(P["atlas"]))
	if out.is_empty():
		return out
	var d: float = w.nn(P.get("density"), 1.0)
	if P.get("anchor"):
		out["ax"] = P["anchor"][0]
		out["ay"] = P["anchor"][1]
	var right: bool = (face > 0) != w.truthy_meta(P.get("mirror"))
	out["flip"] = not right
	out["ax"] = out["ax"] if right else out["w"] - out["ax"]
	out["left"] = null
	out["scale"] = a["scale"] / d
	var o: Array = w.nn(P.get("offset"), [0, 0])
	out["dx"] = o[0] * w.K * face
	out["dy"] = -o[1] * w.K
	if a.get("rope") != null:            # the drawing's own hands and ankle on the rope; feet on the ground count for nothing here
		var held = c.data["CONTACTS"].get(P["atlas"], {}).get(f)
		var turn: float = a["rope"]["turn"]
		if turn < 0.5:                   # rolling over: he still shows his other side
			out["flip"] = not out["flip"]
			out["ax"] = out["w"] - out["ax"]
		if held:
			var H: Dictionary = w.tackle.hang(a["rope"]["id"], a["rope"]["u"], held, out["flip"], out["scale"])
			if not H.is_empty():
				out["hang"] = H
				out["squash"] = maxf(0.3, absf(cos(PI * turn)))
	return out


func enemy(e) -> Dictionary:
	var R: Dictionary = w.combat.look(e)
	if R.get("kind") != "sprite":
		return {}
	var C = c.meta(R.get("char"))
	if C == null or not C.get("anims"):
		return {}
	var A: Dictionary = C["anims"]
	var fps: Dictionary = w.nn(C.get("fps"), {})
	var t: float = w.t
	var L := func(k): return A.get(k, A["idle"])
	var once := func(k, u): var l: Array = L.call(k); return l[clampi(int(floor(u * l.size())), 0, l.size() - 1)]
	var loop := func(k): var l: Array = L.call(k); return l[int(floor(t * fps.get(k, 6.0) + e.seed_ * 3)) % l.size()]
	var u: float = e.st_t / maxf(0.001, e.st_t + maxf(0.0, e.t if is_finite(e.t) else 0.0))
	var f
	var SA: Dictionary = w.nn(R.get("state_anims"), {})
	if e.dead:
		var D := "death" if A.has("death") else ("staggered" if A.has("staggered") else "idle")
		f = once.call(D, e.dead_t * fps.get(D, 6.0) / A[D].size())
	elif e.ph != null:
		var AF: Dictionary = w.nn(R.get("attack_frames"), {})
		var key: String = e.ai["attacks"][e.atk_id].get("sprite", e.atk_id if AF.has(e.atk_id) else "punch")
		var F = AF[key].get(e.ph) if AF.has(key) else null
		if F and A.has(key):
			f = A[key][int(F[int(floor(e.st_t * fps.get(key, 10.0))) % F.size() if e.ph == "active" and F.size() > 1 else mini(F.size() - 1, int(floor(u * F.size())))])]
		else:
			f = loop.call("idle")
	elif e.act != null and (w.cinema.cine != null or w.run != null) and A.has(e.act["anim"]):
		f = A[e.act["anim"]][int(e.act["frame"])] if e.act["frame"] != null else loop.call(e.act["anim"])
	elif R.get("flinch") and not e.yielded and A.has("hurt") and t - e.last_hurt < R["flinch"]:
		f = once.call("hurt", (t - e.last_hurt) / R["flinch"])
	elif SA.get(e.st) is Dictionary:
		var an: Dictionary = SA[e.st]
		var l: Array = L.call(an["anim"])
		var Q: Array = w.nn(an.get("frames"), range(l.size()))
		f = l[int(Q[mini(Q.size() - 1, int(floor(u * Q.size()))) if an.get("once") else int(floor(e.st_t * w.nn(an.get("fps"), fps.get(an["anim"], 6.0)))) % Q.size()])]
	elif SA.get(e.st):
		f = once.call(SA[e.st], u) if SA[e.st] in ["activate", "hurt"] else loop.call(SA[e.st])
	else:
		var dx: float = e.x - (e.lx if e.lx != null else e.x)
		var dz: float = e.z - (e.lz if e.lz != null else e.z)
		var mv := sqrt(dx * dx + dz * dz)
		if R.get("stride") and mv < 20:
			e.walked += -mv if dx * e.face < -0.05 else mv
		e.moving_t = 0.15 if mv > 0.15 else maxf(0.0, e.moving_t - w.fdt)
		if e.moving_t > 0 and R.get("stride"):
			var l: Array = L.call("walk")
			f = l[posmod(int(floor(e.walked / R["stride"] * l.size())), l.size())]
		else:
			f = loop.call("walk" if e.moving_t > 0 else "idle")
	e.lx = e.x
	e.lz = e.z
	return make("castset", R["cast"], f, e.face, C)


func prop_sprite(P):
	if P.anims and P.anim_name and P.anims.has(P.anim_name):
		var A: Dictionary = P.anims[P.anim_name]
		var L: Array = w.nn(A.get("frames"), [])
		if not L.is_empty():
			var n := L.size()
			var fps: float = w.nn(A.get("fps"), 6.0)
			var fr: float = (w.t - P.anim_t) * fps
			if A.get("mode") == "once":
				return L[clampi(int(floor(fr)), 0, n - 1)]
			if A.get("mode") == "pingpong":
				var k := posmod(int(floor(fr)), maxi(1, 2 * n - 2))
				return L[k if k < n else 2 * n - 2 - k]
			return L[mini(n - 1, int(floor(fposmod(fr, n + w.nn(A.get("hold_s"), 0.0) * fps))))]
	for s in (P.states if P.states else []):
		if s.get("light"):
			for q in w.room.light.get("sources", []) if w.room.light else []:
				if q.get("id") == s["light"] and w.cond(q.get("on_if")):
					return s["sprite"]
		elif w.cond(s.get("if")):
			return s["sprite"]
	return P.env
