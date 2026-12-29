extends RefCounted
## Alex's approved combat drawings laid over the phases of the fight (engine/shared/alex_combat.js): which frame he shows and which
## effects appear, all from content/presentation/alex_combat_art.json. Presentation only: the frame lists are spread over the wind-up,
## strike and recovery that the rules already run. One exception, as on the page: the beat he takes to fall before he is up again
## (states.knockdown.beat_s, 0 turns it off). Another hero with drawings of the same kind needs a file like that one and its sheet.

const FALLS := ["fx_shadow_impact0", "fx_shadow_impact1", "fx_shadow_impact2", "fx_shadow_impact3", "fx_shadow_impact4", "fx_shadow_impact5"]

var w                       ## World
var J := {}                 ## the presentation file
var frames := {}            ## Alex's frames: name -> {x, y, w, h, ox, oy, res, hand}
var fxf := {}               ## effect frames: name -> {w, length, ...}
var frame = null            ## what he shows now; null: his ordinary drawings
var ko = null               ## {t, T}: falling
var st := {}


func _init(world) -> void:
	w = world
	J = w.c.data.get("ACP", {})
	frames = w.c.data.get("ACX", {}).get("frames", {})
	fxf = w.c.data.get("ACFX", {}).get("frames", {})
	reset()


func reset() -> void:
	ko = null
	st = {"fin_n": 0, "ev_n": 0, "in_combat": false, "next_amb": 0.0, "impacts": [], "trail_t": 0.0, "tp_t": 0.0, "tp_from": null, "fin": "hook", "cast_seen": null, "lunge": null, "shown": null}
	room_enter()


func room_enter() -> void:
	w.effects.clear()
	frame = null
	st["shots"] = []
	for k in ["tail", "entry", "evade", "devour", "grasp", "tp", "rec", "atk", "cast", "cast_end", "hurt"]:
		st[k] = null


func mine() -> bool:
	return w.hero == "alex" and not frames.is_empty()


## his combat drawings fit what he wears (they replace the plain arc of a blow, too)
func active() -> bool:
	return mine() and J["outfits"].has(w.wardrobe.look_sheet())


static func pick(L: Array, u: float):
	return L[clampi(int(floor(u * L.size())), 0, L.size() - 1)]


## the drawing an Art asks for; a change Alex has learned may ask for its own (shadow_claw -> claw_slash)
func key_of(aid) -> Variant:
	var B: Dictionary = w.c.data["ABILITIES"]
	var of := func(a) -> Variant:
		var h = w.nn(a.get("art"), {}).get("hero_anim")
		return h.get(w.hero) if h is Dictionary else h
	var k = of.call(B[aid])
	for m in w.nn(w.arts.ch().get("mods"), []):
		if B.has(m) and B[m].get("modifies") == aid and w.nn(B[m].get("art"), {}).get("hero_anim"):
			k = of.call(B[m])
	return k


static func phase(c: Dictionary) -> float:
	match c["ph"]:
		"wind": return c["t"] / c["wind"] if c["wind"] > 0 else 1.0
		"act": return (c["t"] - c["wind"]) / c["act"] if c["act"] > 0 else 1.0
	return (c["t"] - c["wind"] - c["act"]) / c["rec"] if c["rec"] > 0 else 1.0


# ------------------------------------------------------------------ what the fight reports
func hurt(mult: float, d: float) -> void:
	var H: Dictionary = J["states"]["hit_heavy"]
	st["hurt"] = {"T": maxf(0.05, w.p.hurt_t), "heavy": d >= w.stat["max_hp"] * H["heavy_fraction_of_max_hp"] or mult >= H["heavy_multiplier"]}
	st["tail"] = null
	st["entry"] = null


func evaded() -> void:
	var A: Array = J["states"]["evade"]["anims"]
	st["evade"] = {"anim": A[int(st["ev_n"]) % A.size()], "t0": w.t}
	st["ev_n"] += 1
	st["tail"] = null


func hit(e, h: Dictionary) -> void:
	var I: Dictionary = J.get("impact", {})
	if not mine() or not w.nn(I.get("damage_types"), []).has(h.get("damage_type")):
		return
	st["impacts"] = st["impacts"].filter(func(x): return w.t - x < 1)
	if st["impacts"].size() >= I["max_per_s"]:
		return
	st["impacts"].append(w.t)
	var p = w.p
	var s: int = w.sgn(e.x - p.x)
	w.effects.spawn({"frames": range(6).map(func(i): return I["anim"] + str(i)), "fps": I["fps"], "x": e.x, "z": e.z, "y": e.y + 26, "scale": I["scale"], "face": s if s else p.face, "tag": "impact"})
	var M: Dictionary = J["abilities"]
	var S = w.nn(M.get(key_of(p.cast["aid"])), {}).get("slash") if p.cast != null else null
	if S:
		w.effects.spawn({"frames": [S["piece"]], "x": e.x, "z": e.z, "y": e.y + 30, "scale": S["scale"], "face": p.face, "life": S["life_s"], "fade_out": S["life_s"] * 0.6, "tag": "slash"})
	var L = p.lunge
	if L != null and w.nn(L.get("pulses"), 1) > 1:
		var F: Dictionary = M["frenzy"]
		var k: int = clampi(int(floor((L["t"] - w.nn(L.get("tc"), 0.0)) / (L["T"] / L["pulses"]) + 1e-9)), 0, 2) if L.get("held") else 0
		w.effects.spawn({"frames": [F["slashes"][k]], "x": e.x, "z": e.z, "y": e.y + 30, "scale": F["slash_scale"][k], "alpha": F["slash_alpha"], "face": p.face, "life": 0.26, "fade_out": 0.18, "tag": "slash"})


func killed(e) -> void:
	if not mine():
		return
	var B: Dictionary = w.c.data["ABILITIES"]
	if not w.arts.ch()["toggles"].keys().any(func(k): return B.has(k) and B[k].get("on_kill") and key_of(k) == "devour"):
		return
	var D: Dictionary = J["abilities"]["devour"]
	var p = w.p
	if p.atk == null and p.cast == null and p.lunge == null and p.tp == null and p.hurt_t <= 0:
		st["devour"] = {"t0": w.t}
	var s: int = w.sgn(p.x - e.x)
	w.effects.spawn({"frames": [D["accent"]], "x": e.x, "z": e.z, "y": e.y + 30, "scale": 0.5, "face": s if s else 1, "life": 0.45, "fade_in": 0.06, "fade_out": 0.25, "tag": "devour"})
	for i in 3:
		var T := 0.45 + i * 0.08
		w.effects.spawn({"frames": [D["essence"]], "x": e.x, "z": e.z, "y": e.y + 24 + i * 6, "vx": (p.x - e.x) / T, "vz": (p.z - e.z) / T, "vy": (30 - e.y) / T, "scale": 0.35, "alpha": 0.8,
			"face": s if s else 1, "life": T, "fade_in": 0.08, "fade_out": 0.15, "tag": "devour"})


## the moment he falls, before what follows a defeat. False: there is none, go on at once
func fall() -> bool:
	var K: Dictionary = J.get("states", {}).get("knockdown", {})
	if not mine() or not K.get("beat_s", 0.0) > 0 or ko != null:
		return false
	ko = {"t": 0.0, "T": K["beat_s"]}
	var p = w.p
	p.inv = K["beat_s"] + 0.25
	p.hurt_t = K["beat_s"]
	p.atk = null
	p.cast = null
	p.channel = null
	p.lunge = null
	p.tp = null
	p.board = false
	return true


# ------------------------------------------------------------------ once per step, after the Arts
func update(dt: float) -> void:
	var X = w.effects
	var p = w.p
	if not mine():
		X.update(dt)
		return
	if ko != null:
		ko["t"] += dt
		p.vx = 0.0
		p.vz = 0.0
		if ko["t"] >= ko["T"]:
			ko = null
			w.combat.knocked_out()
			st["rec"] = {"t0": w.t}
	if w.in_combat != st["in_combat"]:
		st["in_combat"] = w.in_combat
		if p.vx * p.vx + p.vz * p.vz <= 400 and p.on and p.atk == null and p.cast == null:
			st["entry"] = {"in": w.in_combat, "t0": w.t}
	if p.atk == null and p.cast == null and p.lunge == null and p.tp == null and (st["atk"] != null or st["cast"] != null) and st["cast_end"] != null:       # over: the frames that play only while the player waits
		if st["cast_end"][1]:
			st["tail"] = {"anim": st["cast_end"][0], "frames": st["cast_end"][1], "t0": w.t}
		var B = J["sanity"]["bands"].get("lucid", {}).get("on_cast")
		if st["cast"] != null and B:
			var hd: Array = hand([20, -48])
			X.spawn({"frames": [B["piece"]], "x": p.x + p.face * hd[0], "z": p.z, "y": p.y - hd[1], "scale": B["scale"], "alpha": B["alpha"], "face": p.face, "life": B["life_s"], "fade_out": B["life_s"] * 0.7, "vy": 10.0, "tag": "cast"})
		st["atk"] = null
		st["cast"] = null
		st["cast_end"] = null
	if p.cast != null and not is_same(st["cast_seen"], p.cast):
		st["cast_seen"] = p.cast
		_cast_start(p.cast)
	_shots()
	_lunge(dt)
	_step()
	_grasp()
	_ambient()
	X.update(dt)


func hand(none: Array) -> Array:
	return w.nn(w.nn(frames.get(st.get("shown")), {}).get("hand"), none)


func _cast_start(c: Dictionary) -> void:
	var k = key_of(c["aid"])
	var p = w.p
	if k == "maw":
		var M: Dictionary = J["abilities"]["maw"]["maw"]
		var at := func(e) -> int:
			if is_same(p.cast, c):
				if c["ph"] == "wind":
					return M["pre_frames"][mini(3, int(floor(phase(c) * 4)))]
				if c["ph"] == "act":
					return M["slam_frame"]
			elif e["life"] > 8:
				e["life"] = e["t"] + M["after_s"]
			return 5
		w.effects.spawn({"frames": range(6).map(func(i): return M["anim"] + str(i)), "scale": w.nn(c["hit"].get("reach"), 2 * w.arts.TILE) * M["reach_fraction"] / fxf[M["anim"] + "3"]["w"], "face": p.face, "keep": true,
			"tag": "maw", "attach": {"kind": "hero", "dx": M["offset_tiles"] * w.arts.TILE, "dy": 30.0}, "life": 9.0, "at": at})
	elif k == "shadow_step":
		st["tp_from"] = [p.x, p.z]
		st["tp_streak"] = false
		w.effects.spawn({"frames": [J["abilities"][k]["wisps"]], "x": p.x, "z": p.z, "y": p.y + 30, "layer": "back", "scale": 0.55, "face": p.face, "life": 0.5, "fade_out": 0.35, "vy": 14.0, "tag": "step"})


func _shots() -> void:
	var now: Array = w.arts.shots.filter(func(s): return s["id"] == "shadow_bolt")
	var P: Dictionary = J["abilities"]["bolt_cast"]["projectile"]
	var next := []
	for s in now:
		var was: Array = st["shots"].filter(func(q): return is_same(q[0], s))
		next.append(was[0] if not was.is_empty() else [s, w.t])
	for q in st["shots"]:
		var s: Dictionary = q[0]
		if now.any(func(o): return is_same(o, s)) or not w.nn(s.get("hits"), {}).is_empty():       # one that hit left its mark already
			continue
		var f: int = -1 if s["vx"] < 0 else 1
		w.effects.spawn({"frames": FALLS.slice(3), "fps": 14.0, "x": s["x"], "z": s["z"], "y": s["y"], "scale": P["impact_scale"] * 0.8, "face": f, "tag": "impact"})
		w.effects.spawn({"frames": [P["trail"]], "x": s["x"], "z": s["z"], "y": s["y"], "scale": 0.45, "face": f, "life": 0.45, "fade_out": 0.35, "vy": 12.0, "tag": "impact"})
	st["shots"] = next


func bolt_since(s) -> float:
	for q in st["shots"]:
		if is_same(q[0], s):
			return q[1]
	return w.t


func _lunge(dt: float) -> void:
	var L = w.p.lunge
	if L == null:
		st["lunge"] = null
		return
	if not is_same(st["lunge"], L):
		st["lunge"] = L
		st["trail_t"] = 0.0
	if L.get("held"):
		return
	st["trail_t"] -= dt
	if st["trail_t"] <= 0:
		var M: Dictionary = J["abilities"]["lunge"]["trail"]
		st["trail_t"] = M["every_s"]
		w.effects.spawn({"frames": [M["piece"]], "x": w.p.x - w.p.face * 10, "z": w.p.z, "y": w.p.y + 34, "layer": "back", "scale": M["scale"], "face": w.p.face, "life": M["life_s"], "fade_out": M["life_s"] * 0.8, "alpha": 0.85, "tag": "trail"})


func _step() -> void:
	var T = w.p.tp
	var M: Dictionary = J["abilities"]["shadow_step"]
	var p = w.p
	if T != null and not is_same(st["tp"], T):
		st["tp"] = T
		st["tp_t"] = T["t"]
	if T != null and not st.get("tp_streak") and st["tp_from"] != null and 1 - T["t"] / (st["tp_t"] if st["tp_t"] else 0.2) >= M["transit_from"]:
		st["tp_streak"] = true
		var dx: float = T["x"] - st["tp_from"][0]
		var dz: float = T["z"] - st["tp_from"][1]
		var d := sqrt(dx * dx + dz * dz)
		if d > 4:
			w.effects.spawn({"frames": [M["streak"]], "x": (T["x"] + st["tp_from"][0]) / 2, "z": (T["z"] + st["tp_from"][1]) / 2, "y": p.y + 30, "layer": "back", "scale": clampf(d / fxf[M["streak"]]["w"], 0.4, 1.4),
				"face": w.sgn(dx) if dx else p.face, "rot": atan2(dz * 0.6, absf(dx)), "life": 0.32, "fade_out": 0.25, "tag": "step"})
	if T == null and st["tp"] != null:
		st["tp"] = null
		w.effects.spawn({"frames": [M["wisps"]], "x": p.x, "z": p.z, "y": p.y + 26, "scale": 0.5, "face": -p.face, "life": 0.45, "fade_out": 0.35, "vy": 10.0, "tag": "step"})


static func pulled(e) -> bool:
	return e != null and not e.dead and (e.pull != null or (e.deferred != null and e.deferred.get("pull")))


## Shadow Grasp: a tendril from his hand to each enemy he pulls, or to the end of the Art's reach when it catches nobody
func _grasp() -> void:
	var c = w.p.cast
	if c == null or c["a"].get("delivery") != "pull" or c["ph"] == "wind" or is_same(st["grasp"], c):
		return
	st["grasp"] = c
	var G: Dictionary = J["abilities"]["tendril_grasp"]["tendril"]
	var tg: Array = w.room.enemies.filter(pulled)
	var R: float = w.nn(w.nn(c["a"].get("pull"), {}).get("range_tiles"), G["miss_range_tiles"]) * w.arts.TILE
	for e in (tg if not tg.is_empty() else [null]):
		w.effects.spawn({"shape": "tendril", "keep": true, "tag": "grasp", "life": 6.0, "data": {"e": e, "t0": w.t, "x": w.p.x + w.p.face * R, "z": w.p.z, "done": null}})


## how far a tendril reaches now, from the hand he shows: data.line [from, to, how much of it, does it hold]; it withdraws once it holds nobody
func _reach(e: Dictionary) -> void:
	var o: Dictionary = e["data"]
	o["line"] = null
	if not mine():
		e["life"] = 0.0
		return
	var G: Dictionary = J["abilities"]["tendril_grasp"]["tendril"]
	var p = w.p
	var hd := hand([30, -50])
	var a := Vector2(p.x + p.face * hd[0], w.sy(p.z, p.y) + hd[1])
	var at := Vector2(o["e"].x, w.sy(o["e"].z, o["e"].y + 28)) if o["e"] != null else Vector2(o["x"], w.sy(o["z"], p.y + 40))
	var holds := pulled(o["e"])
	var el: float = w.t - o["t0"]
	var ext: float = minf(1.0, el / G["extend_s"])
	if not holds and (o["e"] != null or el > G["extend_s"]):
		if o["done"] == null:
			o["done"] = w.t
		ext = maxf(0.0, 1 - (w.t - o["done"]) / G["retract_s"])
		if ext <= 0:
			e["life"] = 0.0
			return
	o["line"] = [a, a + (at - a) * ext, holds or ext >= 1]


## what clings to him as his Sanity falls: more often and for longer, never with any effect on the fight
func _ambient() -> void:
	var p = w.p
	if not w.combat.is_warlock(w.hero) or not w.arts.is_open(w.hero) or not w.dlg.is_empty() or w.cinema.cine != null or p.hidden or w.room.hide_hero:
		return
	var b = w.arts.san_state(w.arts.ch()["sanity"])
	var B = J["sanity"]["bands"].get(b["id"]) if b else null
	if not B or not B.get("max"):
		return
	var X = w.effects
	if B.get("persistent") and X.count("persist") == 0:
		X.spawn({"frames": [B["persistent"]], "layer": "back", "attach": {"kind": "ground"}, "scale": 0.6, "alpha": 0.55, "face": p.face, "life": 2.6, "fade_in": 0.4, "fade_out": 0.6, "spin": 0.4, "tag": "persist"})
	if w.t < st["next_amb"]:
		return
	st["next_amb"] = w.t + B["interval_s"][0] + (B["interval_s"][1] - B["interval_s"][0]) * X.rnd()
	if X.count("ambient") >= B["max"]:
		return
	var piece: String = B["pieces"][int(floor(X.rnd() * B["pieces"].size()))]
	var sc: float = B["scale"][0] + (B["scale"][1] - B["scale"][0]) * X.rnd()
	var face: int = -1 if X.rnd() < 0.5 else 1
	if B.get("stalk"):
		var e = w.arts.nearest(260.0, false)
		if e != null and e.x != p.x:
			face = w.sgn(e.x - p.x)
	var low := piece.ends_with("ground_eruption") or piece.ends_with("tendril_cluster")
	var dx: float = (X.rnd() - 0.5) * 36
	var dy: float = 6 + X.rnd() * 10 if low else 18 + X.rnd() * 44
	X.spawn({"frames": [piece], "attach": {"kind": "hero", "dx": dx, "dy": dy, "follow_face": false}, "face": face, "layer": "back" if X.rnd() < 0.55 else "front",
		"scale": sc, "alpha": B["alpha"], "life": B["life_s"], "fade_in": 0.25, "fade_out": B["life_s"] * 0.5, "grow": 0.08, "tag": "ambient"})


# ------------------------------------------------------------------ the frame he shows. Called once per step, like the page's draw()
func choose() -> void:
	_choose()
	if frame != null:
		st["shown"] = frame
	for e in w.effects.live:
		if e["shape"] == "tendril":
			_reach(e)


func _choose() -> void:
	var p = w.p
	var ca = w.cinema.actor_for("hero")
	var staged: bool = ca != null and ca["pose"] != null
	frame = null
	if not mine() or p.hidden or w.room.hide_hero or not active() or p.act != null or w.wardrobe.pair != null or staged:
		return
	if p.board or (w.board_fx != null and w.t - w.board_fx["t0"] < 0.4) or (p.pose != null and p.pose["hold"]) or w.room.data.get("skate") or w.wardrobe.scene_pose() != null:
		return
	frame = _pose(p.vx * p.vx + p.vz * p.vz > 400, w.key("left") or w.key("right") or w.key("up") or w.key("down"))
	if not frames.has(frame):
		frame = null


func _pose(mv: bool, inp: bool) -> Variant:
	var S: Dictionary = J["states"]
	var p = w.p
	var t: float = w.t
	if ko != null:
		return S["knockdown"]["anim"] + _n(pick(S["knockdown"]["frames"], minf(0.999, ko["t"] / ko["T"])))
	if st["rec"] != null:
		var R: Dictionary = S["ground_recovery"]
		var el: float = t - st["rec"]["t0"]
		if el < R["duration_s"] and not (inp and el > R["hold_first_s"]) and p.atk == null and p.cast == null:
			return R["anim"] + _n(pick(R["frames"], 0.0 if el < R["hold_first_s"] else (el - R["hold_first_s"]) / (R["duration_s"] - R["hold_first_s"])))
		st["rec"] = null
	if p.hurt_t > 0 and st["hurt"] != null:
		var H: Dictionary = S["hit_heavy" if st["hurt"]["heavy"] else "hit_light"]
		return H["anim"] + _n(pick(H["frames"], 1 - p.hurt_t / st["hurt"]["T"]))
	if p.atk != null and not p.atk.get("basic"):
		return _combo(p.atk)
	if p.cast != null or p.lunge != null or p.tp != null:
		return _cast()
	if p.dash != null or not p.on or mv:
		st["tail"] = null
		st["devour"] = null
		return null
	if st["evade"] != null:
		var el: float = t - st["evade"]["t0"]
		if el < S["evade"]["duration_s"]:
			return st["evade"]["anim"] + _n(pick(S["evade"]["frames"], el / S["evade"]["duration_s"]))
		st["evade"] = null
	if inp:
		st["tail"] = null
		st["devour"] = null
	if st["tail"] != null:
		var i := int(floor((t - st["tail"]["t0"]) * w.nn(S.get("tail_fps"), 12.0)))
		if i < st["tail"]["frames"].size():
			return st["tail"]["anim"] + _n(st["tail"]["frames"][i])
		st["tail"] = null
	if st["devour"] != null:
		var D: Dictionary = J["abilities"]["devour"]
		var el: float = t - st["devour"]["t0"]
		if el < D["duration_s"]:
			return D["anim"] + _n(pick(D["frames"], el / D["duration_s"]))
		st["devour"] = null
	if not w.dlg.is_empty() or p.pose != null:
		return null
	if st["entry"] != null:
		var E: Dictionary = S["combat_entry" if st["entry"]["in"] else "combat_exit"]
		var el: float = t - st["entry"]["t0"]
		if el < E["duration_s"]:
			return E["anim"] + _n(pick(E["frames"], el / E["duration_s"]))
		st["entry"] = null
	if w.in_combat:
		var k := int(floor(t * S["combat_idle"]["fps"])) % 10
		return S["combat_idle"]["anim"] + str(k if k < 6 else 10 - k)
	var L = S.get("low_sanity_idle")
	if L and w.combat.is_warlock(w.hero) and w.arts.is_open(w.hero):
		var b = w.arts.san_state(w.arts.ch()["sanity"])
		if b and L["bands"].has(b["id"]):
			return L["anim"] + str(int(floor(t * L["fps"])) % 6)
	return null


static func _n(v) -> String:
	return str(int(v))


func _combo(a: Dictionary) -> String:
	var C: Dictionary = J["combo"]
	var B: Dictionary = w.c.data["RULES"]["basic_combo"]
	var hits: Array = B["hits"]
	var fin: bool = int(a["n"]) == hits.size() - 1
	if not is_same(st["atk"], a):
		st["atk"] = a
		st["tail"] = null
		if fin:        # a kick reaches the one who stands too far for a fist
			var e = w.arts.nearest(200.0)
			if e != null and absf(e.x - w.p.x) > hits[0]["reach"]:
				st["fin"] = "front_kick"
			else:
				st["fin"] = "uppercut" if int(st["fin_n"]) % 2 else "hook"
				st["fin_n"] += 1
	var H: Dictionary = C["finishers"][st["fin"]] if fin else C["hits"][mini(int(a["n"]), C["hits"].size() - 1)]
	var anim: String = st["fin"] if fin else H["anim"]
	var u := phase({"ph": a["ph"], "t": a["t"], "wind": B["wind_s"], "act": B["active_s"], "rec": B["recovery_s"]})
	st["cast_end"] = [anim, H.get("tail")]
	return anim + _n(pick(H[a["ph"] if a["ph"] in ["wind", "act"] else "rec"], u))


func _cast() -> Variant:
	var c = w.p.cast
	var L = w.p.lunge
	var aid = c["aid"] if c != null else (st["cast"]["aid"] if st["cast"] != null else null)
	var k = key_of(aid) if aid else "lunge"
	var M = J["abilities"].get(k)
	if not M:
		return null
	if c != null and not is_same(st["cast"], c):
		st["cast"] = c
		st["tail"] = null
	var tail = M.get("tail")
	st["cast_end"] = [w.nn(tail.get("anim"), M.get("anim")), tail.get("frames")] if tail is Dictionary else [M.get("anim"), tail]
	if k == "frenzy":
		if L != null and L.get("held"):
			var iv: float = L["T"] / L["pulses"]
			var i: int = mini(int(L["pulses"]) - 1, int(floor((L["t"] - L["tc"]) / iv + 1e-9)))
			return M["clips"][i % 3] + _n(pick(M["strike"], ((L["t"] - L["tc"]) - i * iv) / iv))
		if L != null:
			return M["approach"]["anim"] + _n(pick(M["approach"]["frames"], L["t"] / L["T"]))
		if c["ph"] == "wind":
			return M["approach"]["anim"] + _n(M["approach"]["frames"][0])
		return M["rec"]["anim"] + _n(M["rec"]["frames"][0])
	if k == "shadow_step":
		if w.p.tp == null:
			return M["anim"] + _n(M["in"][0])
		var u: float = 1 - w.p.tp["t"] / (st["tp_t"] if st["tp_t"] else 0.2)
		return M["anim"] + _n(M["out"][2 if u >= M["transit_from"] else (0 if u < M["transit_from"] / 2 else 1)])
	if c == null:
		return M["anim"] + _n(w.nn(M.get("act"), [0])[-1])
	var u := phase(c)
	if c["ph"] == "act" and M.get("act_loop"):
		return M["anim"] + _n(M["act"][0]) if u < 0.25 else M["act_loop"]["anim"] + str(int(floor(w.t * M["act_loop"]["fps"])) % 6)
	if k == "lunge" and c["ph"] == "act":
		return M["anim"] + _n(M["act"][1 if L == null or L["sets"].values().any(func(s): return not s.is_empty()) else 0])
	return M["anim"] + _n(pick(w.nn(M.get(c["ph"] if c["ph"] in ["wind", "act"] else "rec"), M["act"]), u))
