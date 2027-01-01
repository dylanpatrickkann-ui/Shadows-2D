extends RefCounted
## Character numbers, the basic combo, damage, encounters and the data-driven enemy AI (design/rules/stats.md, combat.md,
## enemy-ai.md). Custom logic on purpose: hits are tests on the floor plane plus height, timed by phases in the content, not
## physics contacts. Arts are in arts.gd; statuses in ailments.gd; who fights whom in allegiance.gd; objectives in objectives.gd; the rest of the
## enemy vocabulary in ai_more.gd. What is not ported yet (wards, Mist) is reported by gap().

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const ATTR := {"strength": "str", "agility": "agi", "vigor": "vig", "dexterity": "dex", "resilience": "res"}
const AI_PH := ["tell", "active", "recover"]

var w                       ## World
var more                    ## ai_more.gd
var hit_status = null       ## statuses the hit being dealt to the hero carries
var player_was := {"atk": false, "dash": false, "cast": false, "air": false}


# ------------------------------------------------------------------ numbers
func is_warlock(id: String) -> bool:
	return w.c.data["CHARS"].get(id, {}).get("class") == "warlock"


func new_char(id: String) -> Dictionary:
	var q: Dictionary = w.c.data["CHARS"][id]
	var slots := []
	slots.resize(int(w.c.data["RULES"]["loadout"]["active_slots"]))
	return {"id": id, "level": 1, "xp": 0.0, "pending": 0, "choices": [], "inv": {}, "hp": null, "sanity": q.get("max_sanity", w.c.data["RULES"]["sanity"]["max"]) if is_warlock(id) else 0.0,
		"mana": w.nn(q.get("max_mana"), 0.0), "learned": [], "story": [], "mods": [], "loadout": slots, "equip": {}, "toggles": {}, "cds": {}, "bd": 0.0, "bdLock": 0.0, "ko": false}


func attributes(id: String, inv: Dictionary) -> Dictionary:      ## base, growth by grade, and what was invested or worn
	var q: Dictionary = w.c.data["CHARS"][id]
	var g: Dictionary = w.c.data["RULES"]["progression"]["growth_grades"]
	var a := {}
	for k in ATTR:
		var s: Dictionary = q["stats"][k]
		a[ATTR[k]] = s["base"] + g[s["grade"]] * (w.chars[id]["level"] - 1) + inv.get(k, 0.0)
	return a


func char_stat(id: String) -> Dictionary:
	var q: Dictionary = w.c.data["CHARS"][id]
	var ch: Dictionary = w.chars[id]
	var lv: float = ch["level"]
	var inv: Dictionary = ch["inv"].duplicate()
	var atk: float = q["base"]["attack"]
	var arm: float = q["base"]["armor"]
	for iid in ch["equip"].values():       # gear that left the pockets stops counting
		var it = w.c.data["ITEMS"].get(iid) if iid and w.inv.any(func(i): return i["id"] == iid) else null
		var S: Dictionary = w.nn(it["equip"].get("stats"), {}) if it and it.get("equip") else {}
		for k in S:
			if ATTR.has(k):
				inv[k] = inv.get(k, 0.0) + S[k]
			elif k == "attack":
				atk += S[k]
			elif k == "armor":
				arm += S[k]
	var a := attributes(id, inv)
	return a.merged({"max_hp": q["base"]["hp"] + a["vig"] * 8 + lv * 4, "atk": (atk + a["str"] * 2) * q.get("melee_multiplier", 1.0), "pierce": a["str"] / (a["str"] + 150),
		"armor": arm + a["vig"] * 0.25, "aspd": minf(1.5, 1 + a["agi"] * 0.005), "mspd": minf(1.08, 1 + a["agi"] * 0.001), "dodge": minf(40.0, 40 * a["dex"] / (a["dex"] + 80)) / 100,
		"dash_dist": 2.5 * 32 * q.get("dash_multiplier", 1.0) * minf(1.08, 1 + a["agi"] * 0.001), "dash_inv": minf(0.25, 0.15 + a["dex"] * 0.001),
		"dash_cd": maxf(0.5, 0.8 * (1 - a["agi"] * 0.003)), "lv": lv})


static func damage(atk: float, mult: float, armor: float, pierce: float) -> float:
	var ea := armor * (1 - pierce)
	return maxf(1.0, RB.jsround(atk * mult * (1 - ea / (ea + 100))))


func enemy_stats(e) -> Dictionary:
	var d = w.c.enemy(e.k)
	if d == null:
		d = w.c.enemy("construct_drone")
		return {"hp": d["stats"]["hp"], "atk": d["stats"]["attack"], "armor": d["stats"]["armor"], "pierce": d["stats"].get("pierce", 0.0), "xp": 0.0, "immune": ["charge"], "eldritch": false, "name": "drone"}
	var s: Dictionary = d["stats"]
	var xp = d.get("rewards", {}).get("xp")
	return {"hp": s["hp"], "atk": s["attack"] * e.v.get("damage_mult", 1.0), "armor": s["armor"] * e.v.get("armor_mult", 1.0), "pierce": w.nn(s.get("pierce"), 0.0),
		"xp": xp if xp != null else w.c.data["RULES"]["progression"]["default_enemy_xp"], "immune": w.nn(d.get("behaviour", {}).get("stagger", {}).get("immune_states") if d.get("behaviour", {}).get("stagger") else null, []),
		"eldritch": RB.yes(d.get("eldritch", false)), "name": d["name"]}


func sync_story_grants() -> void:
	for id in w.party:
		for g in w.nn(w.c.data["CHARS"][id].get("story_grants"), []):
			if (g.get("on") == "join") if g.get("flag") == null else RB.yes(w.flags.get(g["flag"])):
				for a in w.nn(g.get("abilities"), []):
					w.arts.learn(id, a, true)


func grant_xp(n: float) -> void:
	if n <= 0:
		return
	var X: Dictionary = w.c.data["RULES"]["progression"]["xp_curve"]
	var cap: int = int(w.c.data["CAMPAIGN"]["level_cap"])
	for id in w.party:
		var ch: Dictionary = w.chars[id]
		if ch["level"] >= cap:
			continue
		ch["xp"] += n
		while ch["level"] < cap and ch["xp"] >= X["base"] + X["per_level"] * (ch["level"] - 1):
			ch["xp"] -= X["base"] + X["per_level"] * (ch["level"] - 1)
			ch["level"] += 1
			ch["pending"] += 1
			if id == w.hero:
				refresh_stat()
				w.audio.emit("level_up")
				w.say_toast("%s reached level %d" % [w.hero_name(), ch["level"]], 2.4)


func refresh_stat() -> void:
	var old: float = w.stat["max_hp"]
	w.stat = char_stat(w.hero)
	w.p.hp = minf(w.p.hp + maxf(0.0, w.stat["max_hp"] - old), w.stat["max_hp"])


func set_lead(id: String) -> bool:
	if not w.c.data["CHARS"].has(id) or id == w.hero:
		return false
	w.chars[w.hero]["hp"] = w.p.hp
	var nr: String = w.nn(w.nn(w.LV.get("leadRosters"), {}).get(id), w.nn(w.LV.get("roster"), "main"))
	if nr != w.roster:
		w.rosters[w.roster] = {"inv": w.inv, "marks": w.marks, "earned": w.earned, "hero": w.hero}
		var r = w.rosters.get(nr)
		w.rosters.erase(nr)
		w.inv = r["inv"] if r else []
		w.marks = r["marks"] if r else 0.0
		w.earned = r["earned"] if r else 0.0
		w.roster = nr
	w.hero = id
	w.party = [id]
	if not w.chars.has(id):
		w.chars[id] = new_char(id)
	_take_over()
	w.p.dash = null
	w.p.pose = null
	sync_story_grants()
	return true


func _take_over() -> void:
	var ch: Dictionary = w.chars[w.hero]
	w.stat = char_stat(w.hero)
	w.p.hp = w.stat["max_hp"] if ch["hp"] == null else minf(ch["hp"], w.stat["max_hp"])
	w.p.board = false
	w.p.atk = null
	w.p.cast = null


func switch_char() -> bool:
	if not w.dlg.is_empty():
		return false
	if w.in_combat and w.c.data["RULES"]["party"]["switch_outside_combat_only"]:
		w.say_toast("Not in the middle of a fight.", 1.6)
		return false
	var i: int = w.party.find(w.hero)
	for k in range(1, w.party.size()):
		var id: String = w.party[(i + k) % w.party.size()]
		if not w.chars[id]["ko"]:
			w.chars[w.hero]["hp"] = w.p.hp
			w.hero = id
			_take_over()
			w.say_toast("Now playing " + w.hero_name(), 1.6)
			return true
	return false


## the attack of anyone in the cast; someone who never played stands at the hero's level, with what they were born with
func attack_of(id: String) -> float:
	if w.chars.has(id):
		return char_stat(id)["atk"]
	w.chars[id] = new_char(id)
	w.chars[id]["level"] = w.chars[w.hero]["level"]
	var a: float = char_stat(id)["atk"]
	w.chars.erase(id)
	return a


# ------------------------------------------------------------------ hero: combo, dash, being hit
func start_attack(n: int) -> void:
	if w.dis.has("offense") or w.ailments.hero_mods()["no_act"]:
		return
	var B = w.arts.basic()
	if B != null:
		if w.p.atk != null:
			return
		w.p.atk = {"n": 0, "t": 0.0, "hit": false, "queued": false, "ph": "", "basic": B}
	else:
		var b = w.arts.buff_for("basic_melee", null) if n == 0 else null
		w.arts._spend(b)
		w.p.atk = {"n": n, "t": 0.0, "hit": false, "queued": false, "ph": "", "a2": false, "miss": false, "bonus": w.nn(b.get("damage_mult"), 1.0) if b else 1.0}
	w.p.board = false
	if w.p.on:
		w.p.vx *= 0.3
		w.p.vz *= 0.3


func update_attack(dt: float) -> void:
	var a = w.p.atk
	if a == null:
		return
	var p: E.Hero = w.p
	var B: Dictionary = w.c.data["RULES"]["basic_combo"]
	a["t"] += dt * w.arts.attack_speed()
	if a.has("basic"):
		var Q: Dictionary = a["basic"]
		var cs: float = Q["cast_s"] if Q.get("cast_s") else 0.1
		a["ph"] = "wind" if a["t"] < cs else ("act" if a["t"] < cs + 0.05 else ("rec" if a["t"] < Q["interval_s"] else "done"))
		if a["ph"] != "wind" and not a["hit"]:
			a["hit"] = true
			w.arts.shoot(Q, Q["hit"].duplicate(), 1.0, "#fff2b0")
		if a["ph"] == "done":
			p.atk = null
		return
	var wind: float = B["wind_s"]
	var act: float = wind + B["active_s"]
	var ph := "wind" if a["t"] < wind else ("act" if a["t"] < act else ("rec" if a["t"] < act + B["recovery_s"] else "done"))
	a["ph"] = ph
	var last: int = B["hits"].size() - 1
	if ph == "act" and not a["a2"]:
		a["a2"] = true
		w.audio.emit("swing", p)
		w.terrain.swing(B["hits"][a["n"]]["reach"])
		var acc: float = w.ailments.hero_mods()["accuracy"]
		if w.foresight.deflect():
			a["hit"] = true
			a["miss"] = true
		else:
			a["miss"] = acc < 1 and w.rnd() >= acc
	if ph == "act" and not a["hit"] and not a["miss"]:
		var hd: Dictionary = B["hits"][a["n"]]
		var reach: float = B["finisher_reach_by_character"].get(w.hero, hd["reach"]) if a["n"] == last else hd["reach"]
		for e in w.room.enemies:
			if e.dead or e.invuln > 0:
				continue
			var fxd: float = (e.x - p.x) * p.face
			if fxd > -8 and fxd < reach and absf(e.z - p.z) < 22 and absf(e.y - (p.y + 38)) < 34:
				a["hit"] = true
				var es := enemy_stats(e)
				var d: float = w.ailments.foe_takes(e, _guarded(e, damage(w.stat["atk"] * w.arts.vs_mult(e), hd["multiplier"] * a["bonus"], es["armor"], w.stat["pierce"]), p.x, "physical"), "physical")
				if e.illusion:
					continue
				w.foresight.landed()
				e.hp -= d
				e.flash = 0.12
				var fin: bool = a["n"] == 2
				pop(e.x, e.z, e.y + 26, w.num(d), "#ffd060" if fin else "#ffffff")
				sparks(e.x - p.face * 6, e.z, e.y, 12 if fin else 6)
				w.audio.emit("hit", e, ["finisher" if fin else ""])
				w.hitstop = 0.09 if fin else 0.05
				w.arts.react(e, {"kb": p.face * hd["knockback"], "stagger": w.nn(hd.get("stagger_s"), 0.0), "hurt": d})
				if e.hp <= 0:
					kill(e)
	if a["queued"] and ph == "rec" and a["n"] < last:
		start_attack(a["n"] + 1)
		return
	if ph == "done":
		p.atk = null


func start_dash(dx: float, dz: float) -> void:
	var p: E.Hero = w.p
	var M: Dictionary = w.ailments.hero_mods()
	if M["no_move"] or M["no_act"] or w.watchers.hold != null or w.dis.has("dash") or p.dash_cd > 0 or p.hurt_t > 0 or w.arts.busy():
		return
	if p.atk != null:
		if p.atk["ph"] != "rec":
			return
		p.atk = null
	if not dx and not dz:
		dx = p.face
	var m := sqrt(dx * dx + dz * dz)
	var v: float = w.stat["dash_dist"] / 0.16
	p.dash = {"t": 0.16, "vx": dx / m * v, "vz": dz / m * v * 0.7, "inv": w.stat["dash_inv"]}
	p.dash_cd = w.stat["dash_cd"]
	w.audio.emit("dash", p)
	p.board = false
	if dx:
		p.face = w.sgn(dx)


func pop(x: float, z: float, y: float, txt: String, col: String) -> void:
	w.pops.append({"x": x, "z": z, "y": y, "txt": txt, "col": col, "t": 0.9})


func sparks(x: float, z: float, y: float, n: int, col = null) -> void:
	for i in n:
		var a: float = (w.rnd() - 0.5) * 260
		var b: float = (w.rnd() - 0.5) * 80
		var u: float = w.rnd() * 220 + 40
		var l: float = 0.35 + w.rnd() * 0.4
		w.fx.append({"x": x, "z": z, "y": y, "vx": a, "vz": b, "vy": u, "t": l, "col": col if col else ("#ffe08a" if w.rnd() < 0.5 else "#ffffff")})


func hurt_player(e: E.Enemy, mult: float, kind := "melee", src = null) -> void:
	var p: E.Hero = w.p
	if w.allegiance.proxy != null:      # this attack is meant for someone else
		w.allegiance.strike(e, mult)
		return
	if p.inv > 0 or (p.dash != null and p.dash["inv"] > 0) or (p.tp != null and p.tp["inv"] > 0):
		if p.dash != null or p.tp != null:
			w.foresight.evaded(e, "dash" if p.dash != null else "step")
		return
	if w.arts.incoming(e, mult, kind, src):
		return
	var M: Dictionary = w.ailments.hero_mods()
	if w.rnd() < w.stat["dodge"] * M["dodge"]:
		pop(p.x, p.z, p.y + 70, "Dodge", "#9fd0ff")
		p.inv = 0.3
		w.alex.evaded()
		w.audio.emit("evade", p)
		return
	var es := enemy_stats(e)
	var F: Dictionary = w.ailments.foe_mods(e)
	var ab: Array = w.arts.absorb(w.arts.mitigate(maxf(1.0, RB.jsround(damage(es["atk"], mult, w.stat["armor"], es["pierce"]) * M["damage_in"] * (M["eldritch_in"] * F["eldritch_out"] if es["eldritch"] else 1.0) * F["damage_out"]
		* (1.0 if es["eldritch"] else F["physical_out"])))))
	var d: float = w.company.support_guard(e, ab[0])
	p.hp -= d
	w.foresight.struck(e)
	if hit_status:
		w.ailments.apply_all(hit_status, "hero")
	if d > 0:
		pop(p.x, p.z, p.y + 70, "-" + w.num(d), "#ff7060")
	w.regen_t = 0.0
	if not ab[1]:          # Layered Ward: the first hit's stagger is absorbed
		p.inv = 0.8
		sparks(p.x, p.z, p.y + 40, 8)
		if p.hp <= 0 and not w.alex.fall():
			knocked_out()
		return
	var sr: float = w.arts.ally_mods()[1]
	p.hurt_t = 0.32 * (1 - sr)
	p.inv = 0.8
	p.atk = null
	p.cast = null
	p.channel = null
	p.lunge = null
	p.board = false
	var s: int = w.sgn(p.x - e.x)
	p.kbx = (s if s else -p.face) * 260.0 * (1 - sr)
	p.kbz = w.sgn(p.z - e.z) * 60.0 * (1 - sr)
	w.hitstop = 0.06
	sparks(p.x, p.z, p.y + 40, 8)
	w.alex.hurt(mult, d)
	w.audio.emit("hurt", p)
	if p.hp <= 0 and not w.alex.fall():
		knocked_out()


func knocked_out() -> void:
	var p: E.Hero = w.p
	w.audio.emit("knocked_out")
	w.ailments.by_hero[w.hero] = {}
	if w.objectives.hero_down():
		return
	w.arts.clear_room()
	w.arts.clear_hero()
	p.hp = w.stat["max_hp"]
	w.fade = 1.0
	w.shots = []
	w.zones = []
	var errand: bool = w.LV["key"] == "errand"
	var en = w.enc
	if en != null and (errand or en["mobs"].any(func(e): return e.ai != null)):
		var R: E.Room = w.rooms[en["room"]]
		R.enemies = R.enemies.filter(func(e): return not en["mobs"].has(e))
		en["active"] = false
		if en.get("trig"):
			en["trig"]["fired"] = false
			en["trig"]["inside"] = false
			en["trig"]["cd_t"] = 0.0          # an early defeat must not leave the place that starts the fight asleep
		w.company.end_support(en, true)
		w.enc = null
		if not errand and en["d"].get("reset_effects"):
			w.run_effects(en["d"]["reset_effects"])
	if errand:
		w.bq = []
		w.bcur = null
		if w.cp["room"] != w.rk:
			p.x = w.cp["x"]
			p.z = w.cp["z"]
			p.y = 0.0
			w._enter(w.cp["room"])
			w.snap_cam()
		p.spawn = {"x": w.cp["x"], "z": w.cp["z"], "y": 0.0}
		w.respawn("Evan goes down... and comes to, head ringing.")
		return
	for e in w.room.enemies:
		init_enemy(e, e.spawn_cfg)
	w.respawn(w.LV["koText"] if w.LV.get("koText") else "%s goes down... and comes to by the steps, head ringing." % w.hero_name())


# ------------------------------------------------------------------ encounters
func start_encounter(id: String, trig) -> void:
	for en in w.room.encounters:
		if en["id"] != id:
			continue
		if en["active"]:
			return
		if not w.encounters.can_start(en["d"], w.rk):
			return
		en.merge({"active": true, "trig": trig, "room": w.rk, "mobs": [], "wave_mobs": {}, "spawned": {}, "idx": 0, "t": 0.0, "rfired": {}, "rt": 0.0, "threat": 0.0, "overrun": false, "how": "", "support_state": {}}, true)
		var waves: Array = en["d"]["waves"]
		for i in waves.size():
			if not waves[i].get("when") and not waves[i].get("manual"):
				_spawn_wave(en, i)
		if not en["d"].get("ambient"):
			w.enc = en
		_enc_fire(en, "start")
		return


func _spawn_wave(en: Dictionary, wi: int) -> void:
	if en["spawned"].get(wi):
		return
	en["spawned"][wi] = true
	var q: Dictionary = en["d"]["waves"][wi]
	en["wave_mobs"][wi] = []
	var i: int = 0 if q.get("when") else en["idx"]
	for s in q["spawns"]:
		var e := E.Enemy.new()
		e.id = s.get("id")
		e.k = s["enemy_type"]
		e.x = w.jx(s["pos"]["x"])
		e.z = w.jz(s["pos"]["y"])
		e.sx = e.x
		e.sz = e.z
		e.x1 = w.room.w - 30
		init_enemy(e, s)
		var support = en["d"].get("support")
		if support and e.boss != null:
			e.max_hp = RB.jsround(e.max_hp * support.get("hp_mult", 1.0))
			e.hp = e.max_hp
		e.mortal = en["d"].get("to_the_death") == true
		if e.ai != null:
			if not en["d"].get("ambient"):
				_aggro(e, w.nn(s.get("delay"), 0.6 if q.get("when") else 1.3) + i * w.nn(q.get("stagger"), 1.2))
		else:
			e.state = "hover"
			e.t = 1.3 + i * 1.2
			var f: int = w.sgn(w.p.x - e.x)
			e.face = f if f else -1
		if look(e).get("spawn_sparks") != false:
			sparks(e.x, e.z, e.y, 10)
		w.room.enemies.append(e)
		en["mobs"].append(e)
		en["wave_mobs"][wi].append(e)
		i += 1
	if not q.get("when"):
		en["idx"] = i
	_enc_fire(en, "wave", wi)


func _enc_cond(en: Dictionary, q) -> bool:
	if q == null:
		return true
	if q is Array:
		return q.all(func(x): return _enc_cond(en, x))
	var k: String = q.keys()[0]
	var v = q[k]
	match k:
		"alive_lte": return en["mobs"].filter(func(e): return not e.dead).size() <= v
		"elapsed_gte": return en["t"] >= v
		"wave_cleared": return en["spawned"].get(int(v), false) and en["wave_mobs"].get(int(v), []).all(func(e): return e.dead)
		"boss_hp_below":
			for e in en["mobs"]:
				if e.boss != null:
					return e.dead or e.hp < e.max_hp * v
			return false
		"all": return v.all(func(x): return _enc_cond(en, x))
		"any": return v.any(func(x): return _enc_cond(en, x))
		"not": return not _enc_cond(en, v)
	return w.cond(q)


func _enc_fire(en: Dictionary, ev: String, arg = null) -> void:
	var L: Array = w.nn(en["d"].get("reactions"), [])
	for i in L.size():
		var r: Dictionary = L[i]
		if r["on"] != ev or (r.get("wave") != null and r["wave"] != arg) or (r.get("once") != false and en["rfired"].get(i)) or not _enc_cond(en, r.get("if")):
			continue
		en["rfired"][i] = true
		for a in w.nn(r.get("do"), []):
			if a.has("spawn_wave"):
				_spawn_wave(en, int(a["spawn_wave"]))
			else:
				w.run_effects([a], en.get("trig"))


func _enc_pending(en: Dictionary) -> bool:
	var L: Array = en["d"]["waves"]
	for i in L.size():
		if not en["spawned"].get(i) and not L[i].get("manual"):
			return true
	return false


func update_encounter() -> void:
	var en = w.enc
	if en == null or en["room"] != w.rk:
		return
	if w.objectives.tick(en):
		return
	if en["mobs"].all(func(e): return e.dead and e.dead_t > w.nn(look(e).get("clear_after"), 1.0)) and not _enc_pending(en):
		w.company.end_support(en)
		w.enc = null
		en["active"] = false
		if en["d"].get("persistence"):
			w.encounters.clear(en["d"], w.rk)
		_enc_fire(en, "clear")
		w.run_effects(en["d"].get("on_clear"))
		w.events.hook("encounter_clear", {"room": en["room"], "encounter": en["id"]})


## everything after the hero has moved: enemies, room projectiles, encounter waves, combat state, regeneration
func update(dt: float) -> void:
	if w.arts.freeze == null:
		_player_events()
	for e in w.room.enemies.duplicate():
		w.arts.update_enemy(e, dt, _update_ai if e.ai != null else _update_drone)
	if w.arts.freeze == null:
		_update_scene(dt)
	w.arts.update_world(dt)
	w.alex.update(dt)
	_update_systems(dt)
	w.utilities.update(dt)
	_update_state_of_play(dt)


func _update_systems(dt: float) -> void:     # in the page's order; a trap can end the visit it was in
	var here: int = w.terrain.visit
	w.company.tick(dt)
	w.watchers.tick_hold(dt)
	w.senses.tick(dt)
	if w.arts.freeze == null:
		w.terrain.tick_fields(dt)
		if w.terrain.visit != here:
			return
		w.terrain.tick_hazards(dt)
		if w.terrain.visit != here:
			return
		w.watchers.tick(dt)
		w.foresight.tick(dt)
	w.terrain.tick_plates()
	w.ailments.tick(dt)
	w.company.update(dt)
	w.popups.next_memory()


## a fight is on, or something here is hostile and awake
func busy() -> bool:
	return w.in_combat or (w.enc != null and w.enc["room"] == w.rk) or w.room.enemies.any(func(e): return not e.dead and (e.aggro if e.ai != null else e.state != "idle"))


func _update_scene(dt: float) -> void:       # what waits while time is stopped
	if w.quake["t"] > 0:
		w.quake["t"] = maxf(0.0, w.quake["t"] - dt)
	for f in w.vfx:
		f["t"] += dt
	w.vfx = w.vfx.filter(func(f): return f["t"] < f["life"])
	_update_shots(dt)
	_update_zones(dt)
	var en = w.enc
	if en != null and en["room"] == w.rk:
		en["t"] += dt
		var L: Array = en["d"]["waves"]
		for i in L.size():
			if not en["spawned"].get(i) and L[i].get("when") and _enc_cond(en, L[i]["when"]):
				_spawn_wave(en, i)
		_enc_fire(en, "tick")
		for e in en["mobs"]:
			if e.dead and not e.enc_death:
				e.enc_death = true
				_enc_fire(en, "enemy_died", e.k)


func _update_state_of_play(dt: float) -> void:
	var R: Dictionary = w.c.data["RULES"]
	if (w.enc != null and w.enc["room"] == w.rk) or w.room.enemies.any(func(e): return not e.dead and (e.aggro if e.ai != null else e.state != "idle")):
		w.combat_t = R["combat_state"]["linger_s"]
	elif w.combat_t > 0:
		w.combat_t = maxf(0.0, w.combat_t - dt)
	w.in_combat = w.combat_t > 0
	var ok: bool = R["hp_regen"]["in_combat"] if w.in_combat else R["hp_regen"]["out_of_combat"]
	var p: E.Hero = w.p
	if not ok or p.hp <= 0 or p.hp >= w.stat["max_hp"]:
		w.regen_t = 0.0
	else:
		w.regen_t += dt
		if w.regen_t >= R["hp_regen"]["delay_s"]:
			p.hp = minf(w.stat["max_hp"], p.hp + w.stat["max_hp"] * R["hp_regen"]["fraction_of_max_per_s"] * dt)
	w.arts.update_resources(dt)


# ------------------------------------------------------------------ enemies
func look(e: E.Enemy) -> Dictionary:
	if e.look != null:
		return e.look
	var d = w.c.enemy(e.k)
	return d.get("render", {}) if d else {}


func init_enemy(e: E.Enemy, s = null) -> void:
	var es := enemy_stats(e)
	e.hp = es["hp"]
	e.max_hp = es["hp"]
	e.y = 44.0
	e.state = "idle"
	e.t = 0.0
	e.face = -1
	e.flash = 0.0
	e.kb = 0.0
	e.dead = false
	e.dead_t = 0.0
	e.x = e.sx
	e.z = e.sz
	e.tw = 0.0
	e.yielded = false
	e.spared = false
	e.gone = false
	e.kill_credited = false
	e.death_fired = false
	e.enc_death = false
	e.status = {}
	e.ctl_imm = 0.0
	e.absorb = null
	e.rally = null
	e.expose = 0.0
	e.tgt = null
	e.root = null
	e.pull = null
	e.deferred = null
	e.vuln = null
	var d = w.c.enemy(e.k)
	if d == null or not d.has("ai"):
		return
	s = s if s != null else {}
	var def = w.c.ai_def(e.k, s.get("ai"))
	e.spawn_cfg = s
	e.look = w.c.merge(d.get("render", {}), s["render"]) if s.get("render") else null
	e.act = null
	e.ai = def
	e.v = {"speed_mult": 1.0, "damage_mult": 1.0, "armor_mult": 1.0}
	e.v.merge(def.get("vars", {}), true)
	e.cds = {}
	e.rcd = {}
	e.once = {}
	e.phase = -1
	e.aggro = false
	e.aggro_t = 0.0
	e.st = null
	e.st_t = 0.0
	e.ph = null
	e.atk_id = null
	e.invuln = 0.0
	e.stagger_imm = 0.0
	e.hits = 0
	e.last_hurt = -9.0
	e.say = null
	e.fly = RB.yes(d.get("flies", false))
	e.ty = w.nn(def.get("hover_y"), 44.0) if e.fly else w.nn(def.get("center_y"), 36.0)
	e.y = e.ty
	e.home = {"x": e.x, "z": e.z}
	e.seed_ = w.rnd() * 6
	e.boss = ({"name": d["name"]} if s["boss"] is bool else s["boss"]) if s.get("boss") else null
	var st: Dictionary = s.get("stats", {})
	if st.get("hp_mult"):
		e.max_hp = RB.jsround(e.max_hp * st["hp_mult"])
		e.hp = e.max_hp
	if st.get("attack_mult"):
		e.v["damage_mult"] *= st["attack_mult"]
	e.disp = null
	e.disp_force = null
	e.provoked_by = ""
	e.guard_hits = 0
	e.guard_on = false
	e.hidden = false
	e.emerge = null
	e.fled = false
	if def.get("disposition"):
		e.disp = w.allegiance.disposition(e)
	var st0 = s.get("start_state")
	if not st0 and e.disp and e.disp != "hostile":
		st0 = w.allegiance.state_for(e, e.disp)
	_goto(e, st0 if st0 else def.get("start", "idle"))
	_fire(e, "spawn")


func _aggro(e: E.Enemy, delay := 0.0) -> void:
	if e.aggro or (e.disp and e.disp != "hostile"):
		return
	e.aggro = true
	e.aggro_t = 0.0
	if e.ai.get("engage") and e.ph == null:
		_goto(e, e.ai["engage"])
	if delay:
		e.t += delay
	_fire(e, "aggro")


func rng_range(v) -> float:
	if v is Array:
		return v[0] + w.rnd() * (v[1] - v[0])
	return float(v) if v != null else 0.0


func dist(e: E.Enemy) -> float:
	var dx: float = w.p.x - e.x
	var dz: float = w.p.z - e.z
	return sqrt(dx * dx + dz * dz)


func _leave(e: E.Enemy) -> void:
	if e.ph == null and e.st != null and e.ai["states"].has(e.st):
		var q = e.ai["states"][e.st].get("on_exit")
		if q:
			var st = e.st
			e.st = null
			_do(e, q)
			e.st = st


func _goto(e: E.Enemy, id) -> void:
	if id == null:
		return
	if id == "@attack":
		_choose(e)
		return
	if id.begins_with("attack:"):
		_start_attack(e, id.substr(7))
		return
	var S = e.ai["states"].get(id)
	if S == null:
		w.gap("ai_state", id)
		return
	_leave(e)
	e.ph = null
	e.atk_id = null
	e.st = id
	e.st_t = 0.0
	e.hits = 0
	e.t = rng_range(S["duration"]) if S.get("duration") != null else INF
	e.mv = null
	e.state = id
	_do(e, S.get("on_enter"))


func _attack_ok(e: E.Enemy, id: String, a) -> bool:
	if a == null or e.cds.get(id, 0.0) > 0 or e.hidden:
		return false
	var P: Dictionary = e.ai["phases"][e.phase] if e.phase >= 0 else {}
	if P.get("attacks") and not P["attacks"].has(id):
		return false
	if a.get("range"):
		var d := dist(e)
		if d < a["range"][0] or d > a["range"][1]:
			return false
	var h = a["active"].get("hit") if a.get("active") else null
	if h and not h.get("shape") and absf(w.p.z - e.z) > w.nn(a.get("depth_max"), w.nn(h.get("depth"), 18.0)):
		return false
	return _cond(e, a.get("if"))


func _choose(e: E.Enemy, pool = null) -> void:
	var P: Dictionary = e.ai["phases"][e.phase] if e.phase >= 0 else {}
	var W_: Dictionary = w.nn(P.get("weights"), {})
	var ids := []
	for id in (pool if pool else e.ai["attacks"].keys()):
		if _attack_ok(e, id, e.ai["attacks"].get(id)):
			ids.append(id)
	var tot := 0.0
	var ws := []
	for id in ids:
		var q: float = w.nn(W_.get(id), w.nn(e.ai["attacks"][id].get("weight"), 1.0))
		tot += q
		ws.append(q)
	if ids.is_empty() or tot <= 0:
		var fb = e.ai["fallback"] if e.ai.get("fallback") else (e.st if e.st else e.ai.get("start"))
		if fb and e.ai["states"].has(fb):
			_goto(e, fb)
			e.t = minf(e.t, 0.25)
		return
	var r: float = w.rnd() * tot
	for i in ids.size():
		r -= ws[i]
		if r <= 0:
			_start_attack(e, ids[i])
			return
	_start_attack(e, ids[-1])


func _start_attack(e: E.Enemy, id: String) -> void:
	var a = e.ai["attacks"].get(id)
	if a == null:
		w.gap("ai_attack", id)
		return
	_leave(e)
	e.atk_id = id
	e.cds[id] = rng_range(a.get("cooldown"))
	_fire(e, "attack_start", {"attack": id})
	if e.atk_id != id:
		return
	_phase(e, 0)


func _phase(e: E.Enemy, from: int) -> void:
	var a: Dictionary = e.ai["attacks"][e.atk_id]
	for i in range(from, AI_PH.size()):
		var P = a.get(AI_PH[i])
		if not P:
			continue
		var dur := rng_range(P.get("duration"))
		if AI_PH[i] != "active" and not dur > 0:
			continue
		e.ph = AI_PH[i]
		e.st_t = 0.0
		e.t = dur
		e.mv = null
		e.fired = {}
		e.state = e.atk_id + ":" + e.ph
		if e.ph == "active" and not JSON.stringify(P).contains("projectile"):
			w.audio.emit("enemy_attack", e, _voice(e), w.c.enemy(e.k).get("sounds"))
		_do(e, P.get("on_start"))
		return
	var then = null
	for q in [a["recover"].get("then") if a.get("recover") else null, a.get("then"), e.ai.get("after_attack"), e.ai.get("engage"), e.ai.get("start")]:
		if q:
			then = q
			break
	e.ph = null
	if a.get("chain") and _cond(e, a["chain"].get("if")) and w.rnd() < w.nn(a["chain"].get("chance"), 1.0):
		e.atk_id = null
		_start_attack(e, a["chain"]["to"])
		return
	_goto(e, then)


func _next_phase(e: E.Enemy) -> void:
	var P = e.ai["attacks"][e.atk_id].get(e.ph)
	_do(e, P.get("on_end") if P else null)
	if e.ph == null or e.atk_id == null:
		return
	_phase(e, AI_PH.find(e.ph) + 1)


func _fire(e: E.Enemy, ev: String, info = null) -> void:
	if e.ai == null or (e.dead and ev != "death") or (e.yielded and ev != "yield"):
		return
	var R: Array = e.ai["reactions"]
	for i in R.size():
		var r: Dictionary = R[i]
		if r["on"] != ev:
			continue
		if r.get("phase") and (e.phase < 0 or e.ai["phases"][e.phase].get("id") != r["phase"]):
			continue
		if (r.get("once") and e.once.get(i)) or e.rcd.get(i, 0.0) > 0:
			continue
		if r.get("attack") and info and info.get("attack") != r["attack"]:
			continue
		if not _cond(e, r.get("if")):
			continue
		if r.get("chance") != null and w.rnd() >= r["chance"]:
			continue
		if r.get("once"):
			e.once[i] = true
		if r.get("cooldown"):
			e.rcd[i] = r["cooldown"]
		_do(e, r.get("do"))
		if e.dead:
			return


func _phases(e: E.Enemy) -> void:
	var L: Array = e.ai["phases"]
	for i in range(L.size() - 1, e.phase, -1):
		if _cond(e, L[i].get("when")):
			var P: Dictionary = L[i]
			e.phase = i
			if P.get("set"):
				e.v.merge(P["set"], true)
			if P.get("invulnerable"):
				e.invuln = maxf(e.invuln, P["invulnerable"])
			_fire(e, "phase", {"phase": P.get("id"), "attack": null})
			_do(e, P.get("on_enter"))
			if P.get("goto"):
				_goto(e, P["goto"])
			break


func _cond(e: E.Enemy, q) -> bool:
	if q == null:
		return true
	if q is Array:
		return q.all(func(x): return _cond(e, x))
	for k in q:
		if not _cond1(e, k, q[k]):
			return false
	return true


func _cond1(e: E.Enemy, k: String, v) -> bool:
	var p: E.Hero = w.p
	match k:
		"player_within": return dist(e) <= v
		"player_beyond": return dist(e) > v
		"player_x_within": return absf(p.x - e.x) <= v
		"player_depth_within": return absf(p.z - e.z) <= v
		"hp_below": return e.hp < e.max_hp * v
		"hp_above": return e.hp > e.max_hp * v
		"player_hp_below": return p.hp < w.stat["max_hp"] * v
		"player_attacking": return (p.atk != null and p.atk["ph"] != "rec") == RB.yes(v)
		"player_dashing": return (p.dash != null) == RB.yes(v)
		"player_casting": return (p.cast != null) == RB.yes(v)
		"player_airborne": return (not p.on) == RB.yes(v)
		"player_elevated": return (p.y >= (v if v is float else 8.0)) == (not (v is bool and v == false))
		"player_behind_cover": return _cover_between(e) == RB.yes(v)
		"near_cover": return _nearest_cover(e, v) != null
		"player_facing": return (w.sgn(e.x - p.x) == p.face) == RB.yes(v)
		"player_in_area": return w.in_area(v)
		"phase": return e.phase >= 0 and e.ai["phases"][e.phase].get("id") == v
		"state": return e.st == v and e.ph == null
		"attacking": return (e.ph != null) == RB.yes(v)
		"attack_phase": return e.ph == v
		"var_gte": return v.keys().all(func(x): return e.v.get(x, 0.0) >= v[x])
		"var_lte": return v.keys().all(func(x): return e.v.get(x, 0.0) <= v[x])
		"allies_gte": return _allies(e).size() >= v
		"allies_lte": return _allies(e).size() <= v
		"time_in_state_gte": return e.st_t >= v
		"fight_time_gte": return e.aggro and e.aggro_t >= v
		"hits_taken_gte": return e.hits >= v
		"hurt_within": return w.t - e.last_hurt <= v
		"cooldown_ready": return e.cds.get(v, 0.0) <= 0
		"chance": return w.rnd() < v
		"aggro": return e.aggro == RB.yes(v)
		"player_speed_gte": return sqrt(p.vx * p.vx + p.vz * p.vz) >= v
		"all": return v.all(func(x): return _cond(e, x))
		"any": return v.any(func(x): return _cond(e, x))
		"not": return not _cond(e, v)
	var q: int = more.cond(e, k, v)
	return q == 1 if q != more.UNKNOWN else w.cond({k: v})


func _allies(e: E.Enemy) -> Array:
	return w.room.enemies.filter(func(o): return o != e and not o.dead and not o.yielded)


func _covers() -> Array:
	return w.solids().filter(func(b): return b.blocks_drone)


func _nearest_cover(e: E.Enemy, maxd = null) -> Variant:
	var best = null
	var bd: float = maxd if maxd else 1e9
	for b in _covers():
		var dx: float = b.x + b.w / 2 - e.x
		var dz: float = b.z + b.d / 2 - e.z
		var d := sqrt(dx * dx + dz * dz)
		if d < bd:
			bd = d
			best = b
	return best


func _cover_between(e: E.Enemy) -> bool:
	var n := ceili(dist(e) / 10)
	for i in range(1, n):
		var x: float = e.x + (w.p.x - e.x) * i / n
		var z: float = e.z + (w.p.z - e.z) * i / n
		for b in _covers():
			if b.h >= maxf(20.0, w.p.y + 20) and x > b.x and x < b.x + b.w and z > b.z and z < b.z + b.d:
				return true
	return false


func _anchor(e: E.Enemy, ref) -> Variant:
	if not ref:
		return null
	var p: E.Hero = w.p
	match ref:
		"player": return {"x": p.x, "z": p.z}
		"self": return {"x": e.x, "z": e.z}
		"home": return e.home.duplicate()
		"behind_player": return {"x": p.x - p.face * 70, "z": p.z}
		"front_of_player": return {"x": p.x + p.face * 70, "z": p.z}
		"cover":
			var b = _nearest_cover(e)
			if b == null:
				return null
			var side: int = w.sgn(b.x + b.w / 2 - p.x)
			return {"x": b.x + b.w + 16 if side >= 0 else b.x - 16, "z": b.z + b.d / 2}
	if ref.begins_with("anchor:"):
		var id: String = ref.substr(7)
		var a = w.enc["d"].get("anchors", {}).get(id) if w.enc != null and w.enc["room"] == w.rk else null
		if not a:
			a = w.nn(w.room.data.get("anchors"), {}).get(id)
		if a:
			return {"x": w.jx(a["x"]), "z": w.jz(a["y"])}
		if w.room.spawns.has(id):
			return w.room.spawns[id].duplicate()
	w.gap("ai_anchor", ref)
	return null


# --- movement types
func _spd(e: E.Enemy, m: Dictionary, dflt: float) -> float:
	return w.nn(m.get("speed"), dflt) * e.v["speed_mult"] * w.c.enemy(e.k)["stats"].get("move_speed", 1.0)


func _move_by(e: E.Enemy, mx: float, mz: float) -> void:
	if e.fly or (e.mv != null and e.mv.has("u")):
		e.x += mx
		e.z += mz
		return
	var L: Array = w.solids()
	var bl := func(x, z): return L.any(func(b): return b.h > 12 and w.ov(x, z, b))
	if not bl.call(e.x + mx, e.z):
		e.x += mx
	if not bl.call(e.x, e.z + mz):
		e.z += mz


func _step_to(e: E.Enemy, tx: float, tz: float, sp: float, dt: float) -> bool:
	var dx := tx - e.x
	var dz := tz - e.z
	var d := sqrt(dx * dx + dz * dz)
	if d < 1:
		return true
	var s := minf(d, sp * dt)
	_move_by(e, dx / d * s, dz / d * s * 0.7)
	return d < 4


func _move(e: E.Enemy, m: Dictionary, dt: float) -> void:
	var p: E.Hero = w.p
	match m["type"]:
		"hold":
			pass
		"wander":
			if e.mv == null or e.mv["t"] <= 0 or _step_to(e, e.mv["x"], e.mv["z"], _spd(e, m, 30.0), dt):
				var r: float = w.nn(m.get("range"), 40.0)
				var x: float = e.home["x"] + (w.rnd() - 0.5) * 2 * r
				var z: float = e.home["z"] + (w.rnd() - 0.5) * r * 0.5
				e.mv = {"x": x, "z": z, "t": 2 + w.rnd() * 2}
			e.mv["t"] -= dt
		"approach":
			var side: int = w.sgn(e.x - p.x)
			var r: float = w.nn(m.get("range"), 40.0)
			var far := absf(p.x - e.x) > r
			if far or absf(p.z - e.z) > w.nn(m.get("align"), 6.0):
				_step_to(e, p.x + (side if side else 1) * r * 0.8 if far else e.x, p.z, _spd(e, m, 90.0), dt)
		"keep_distance":
			var s: int = w.sgn(e.x - p.x)
			var side: int = -p.face if m.get("side") == "behind" else (p.face if m.get("side") == "front" else (s if s else 1))
			_step_to(e, p.x + side * w.nn(m.get("range"), 120.0), p.z + w.nn(m.get("depth_offset"), 0.0), _spd(e, m, 80.0), dt)
			if m.get("jitter") and w.rnd() < dt * 1.2:
				e.x += (w.rnd() - 0.5) * m["jitter"]
				e.z += (w.rnd() - 0.5) * m["jitter"] * 0.5
		"retreat":
			var d := dist(e)
			if d < w.nn(m.get("range"), 200.0):
				var q := d if d else 1.0
				_move_by(e, (e.x - p.x) / q * _spd(e, m, 90.0) * dt, (e.z - p.z) / q * _spd(e, m, 90.0) * dt * 0.7)
		"strafe":
			var s: int = w.sgn(e.x - p.x)
			_step_to(e, p.x + (s if s else 1) * w.nn(m.get("range"), 110.0), p.z + sin(e.st_t * w.nn(m.get("rate"), 1.2) + e.seed_) * w.nn(m.get("depth"), 40.0), _spd(e, m, 80.0), dt)
		"to_anchor":
			if e.mv == null:
				e.mv = _anchor(e, m.get("anchor", "home"))
			if e.mv != null and _step_to(e, e.mv["x"], e.mv["z"], _spd(e, m, 100.0), dt) and m.get("arrive"):
				e.mv = null
				_goto(e, m["arrive"])
		"dash":
			_dash_move(e, m, dt)
		"leap":
			if e.mv == null:
				var tg: Variant = _anchor(e, m.get("to", "player"))
				e.mv = {"x0": e.x, "z0": e.z, "x1": tg["x"], "z1": tg["z"], "T": maxf(0.05, e.t), "u": 0.0}
			var L: Dictionary = e.mv
			L["u"] = minf(1.0, L["u"] + dt / L["T"])
			e.x = L["x0"] + (L["x1"] - L["x0"]) * L["u"]
			e.z = L["z0"] + (L["z1"] - L["z0"]) * L["u"]
			e.y = e.ty + 4 * w.nn(m.get("height"), 90.0) * L["u"] * (1 - L["u"])
			var f: int = w.sgn(L["x1"] - L["x0"])
			e.face = f if f else e.face
		_:
			if not more.move(e, m, dt):
				w.gap("ai_move", m["type"])


func _dash_move(e: E.Enemy, m: Dictionary, dt: float) -> void:
	var p: E.Hero = w.p
	if e.mv != null and e.mv.get("blocked"):
		return
	if e.mv == null:
		var tx: float = e.x + e.face * 100 if m.get("aim") == "forward" else (p.x + p.vx * 0.3 if m.get("aim") == "predict" else p.x)
		var tz: float = e.z if m.get("aim") == "forward" else (p.z + p.vz * 0.3 if m.get("aim") == "predict" else p.z)
		var dx := tx - e.x
		var dz := tz - e.z
		var d := sqrt(dx * dx + dz * dz)
		if d == 0:
			d = 1.0
		var s := _spd(e, m, 300.0)
		e.mv = {"vx": dx / d * s, "vz": dz / d * s * 0.7}
		if dx:
			e.face = w.sgn(dx)
	var vx: float = e.mv["vx"] * dt
	var vz: float = e.mv["vz"] * dt
	var n := maxi(1, ceili(sqrt(vx * vx + vz * vz) / 8))
	for i in n:
		var x := e.x + vx / n
		var z := e.z + vz / n
		var hit := false
		for b in _covers():
			if e.y < b.h + 5 and w.ov(x, z, b):
				hit = true
				break
		var wall: bool = RB.yes(w.nn(m.get("walls"), false)) and (x < e.x0 + 2 or x > e.x1 - 2)
		if hit or wall:
			sparks(e.x, e.z, e.y + 10, 10)
			e.mv["blocked"] = true
			_fire(e, "blocked")
			if m.get("on_blocked") and e.ph != null:
				_goto(e, m["on_blocked"])
			return
		e.x = x
		e.z = z


# --- actions
func _do(e: E.Enemy, list) -> void:
	if not list:
		return
	for a in (list if list is Array else [list]):
		if e.dead and not e.dying:
			return
		if a.get("if") and not _cond(e, a["if"]):
			continue
		for k in a:
			if k != "if":
				_act(e, k, a[k])


func _act(e: E.Enemy, k: String, v) -> void:
	match k:
		"goto": _goto(e, v)
		"attack":
			if v is Array:
				_choose(e, v)
			else:
				_start_attack(e, v)
		"set": e.v.merge(v, true)
		"add":
			for q in v:
				e.v[q] = e.v.get(q, 0.0) + v[q]
		"say": _say(e, v)
		"heal": e.hp = minf(e.max_hp, e.hp + e.max_hp * v)
		"invulnerable": e.invuln = maxf(e.invuln, v)
		"cooldown": e.cds.merge(v, true)
		"face_player": e.face = _toward(e)
		"aggro": _aggro(e)
		"push_player":
			var s: int = w.sgn(w.p.x - e.x)
			w.p.kbx = (s if s else 1) * (v["x"] if v is Dictionary else v)
			w.p.kbz = w.sgn(w.p.z - e.z) * (v.get("z", 0.0) if v is Dictionary else 0.0)
		"hit": _hit(e, v)
		"die":
			e.hp = 0.0
			kill(e)
		"leave":
			e.dead = true
			e.dead_t = 99.0
			e.gone = true
		"hitstop": w.hitstop = maxf(w.hitstop, v)
		"bark" when v is String: _say(e, v)
		"sparks":
			sparks(e.x, e.z, e.y + 20, int(v["n"] if v is Dictionary else v), v.get("color") if v is Dictionary else null)
		"shake":
			w.shake(v["amp"] if v is Dictionary else v, w.nn(v.get("t"), 0.3) if v is Dictionary else 0.3)
		"vfx": _vfx(e, v)
		"projectile": _shoot(e, v)
		"zone": _zone(e, v)
		"spawn": _spawn(e, v)
		"teleport":
			var a: Variant = _anchor(e, v["to"] if v is Dictionary and v.get("to") else v)
			if a != null:
				sparks(e.x, e.z, e.y + 20, 10, "#b48cff")
				e.x = a["x"]
				e.z = a["z"]
				_clamp(e)
				sparks(e.x, e.z, e.y + 20, 10, "#b48cff")
				e.face = _toward(e)
		_:
			if not more.act(e, k, v):
				w.run_effects([{k: v}])


func _shoot(e: E.Enemy, v: Dictionary) -> void:
	var p: E.Hero = w.p
	var n := int(w.nn(v.get("count"), 1))
	var spread: float = w.nn(v.get("spread"), 0.0) * PI / 180
	var tx: float = e.x + e.face * 100 if v.get("aim") == "forward" else (p.x + p.vx * 0.35 if v.get("aim") == "predict" else p.x)
	var tz: float = e.z if v.get("aim") == "forward" else (p.z + p.vz * 0.35 if v.get("aim") == "predict" else p.z)
	var base := atan2((tz - e.z) / 0.7, tx - e.x)
	var sp: float = w.nn(v.get("speed"), 260.0)
	if tx != e.x:
		e.face = w.sgn(tx - e.x)
	w.audio.emit("enemy_shot", e, _voice(e), w.c.enemy(e.k).get("sounds"))
	for i in n:
		var a := base + ((float(i) / (n - 1) - 0.5) * spread if n > 1 else 0.0)
		var arc: float = w.nn(v.get("arc"), 0.0)
		w.shots.append({"x": e.x + e.face * 14, "z": e.z, "y": e.y, "vx": cos(a) * sp, "vz": sin(a) * sp * 0.7, "r": w.nn(v.get("radius"), 7.0), "mult": w.nn(v.get("multiplier"), 1.0),
			"life": w.nn(v.get("life"), 2.5), "owner": e, "col": v["color"] if v.get("color") else "#ffb040", "arc": arc, "vy": arc, "cover": v.get("ignores_cover") != true, "status": v.get("status"), "deflect": v.get("deflect"), "px": w.allegiance.proxy})


func _update_shots(dt: float) -> void:
	var p: E.Hero = w.p
	for s in w.shots:
		s["life"] -= dt
		s["x"] += s["vx"] * dt
		s["z"] += s["vz"] * dt
		if s["arc"]:
			s["vy"] -= 900 * dt
			s["y"] = maxf(0.0, s["y"] + s["vy"] * dt)
			if s["y"] <= 0:
				s["life"] = 0.0
		var cov: Array = _covers().filter(func(b): return s["y"] < b.h + 4 and s["x"] > b.x and s["x"] < b.x + b.w and s["z"] > b.z and s["z"] < b.z + b.d) if s["cover"] else []
		if not cov.is_empty():
			s["life"] = 0.0
			sparks(s["x"], s["z"], s["y"], 6, s["col"])
			if cov[0].art is Dictionary:
				w.arts.barrier_hit(cov[0], s["mult"])
			if not s["owner"].dead:
				_fire(s["owner"], "shot_blocked")
			continue
		var dc: Array = w.arts.decoys.filter(func(d): return absf(d["x"] - s["x"]) < s["r"] + w.FW and absf(d["z"] - s["z"]) < s["r"] * 0.7 + w.FD + 4 and s["y"] < 70)
		if not dc.is_empty():
			w.arts.strike_decoy(dc[0])
			s["life"] = 0.0
			continue
		if s["px"] != null and w.allegiance.shot_hits(s):
			continue
		if (s["px"] == null or w.allegiance.wants_hero(s["owner"])) and absf(p.x - s["x"]) < s["r"] + w.FW and absf(p.z - s["z"]) < s["r"] * 0.7 + w.FD + 4 and absf(p.y + 32 - s["y"]) < s["r"] + 30:
			var hp0 := p.hp
			hit_status = s["status"]
			hurt_player(s["owner"], s["mult"], "projectile", s)
			hit_status = null
			s["life"] = 0.0
			sparks(s["x"], s["z"], s["y"], 6, s["col"])
			if p.hp < hp0 and not s["owner"].dead:
				_fire(s["owner"], "hit_player", {"attack": "projectile"})
		if s["x"] < 0 or s["x"] > w.room.w:
			s["life"] = 0.0
	w.shots = w.shots.filter(func(s): return s["life"] > 0)


func _zone(e: E.Enemy, v: Dictionary) -> void:
	var a: Variant = _anchor(e, v["at"] if v.get("at") else "player")
	if a == null:
		a = {"x": w.p.x, "z": w.p.z}
	var n := int(w.nn(v.get("count"), 1))
	for i in n:
		w.zones.append({"x": a["x"] + ((i - (n - 1) / 2.0) * w.nn(v.get("gap"), 70.0) if n > 1 else 0.0), "z": a["z"], "r": w.nn(v.get("radius"), 48.0), "delay": w.nn(v.get("delay"), 0.8),
			"dur": w.nn(v.get("duration"), 0.15), "mult": w.nn(v.get("multiplier"), 1.0), "owner": e, "t": 0.0, "done": false, "fx": false, "jumpable": v.get("jumpable") != false,
			"col": v["color"] if v.get("color") else "#ff6040", "grow": RB.yes(v.get("ring")), "tick": w.nn(v.get("tick"), 0.0), "tick_t": 0.0, "status": v.get("status"), "px": w.allegiance.proxy, "px_done": false})


func _update_zones(dt: float) -> void:
	var p: E.Hero = w.p
	for z in w.zones:
		z["t"] += dt
		if z["t"] < z["delay"]:
			continue
		var dx: float = p.x - z["x"]
		var dz: float = (p.z - z["z"]) / 0.6
		var in_r: bool = sqrt(dx * dx + dz * dz) <= z["r"] and (not z["jumpable"] or p.y - w.ground_at(p.x, p.z, p.y + 1) < 10)
		if z["px"] != null and not z["px_done"]:
			var o = z["px"]["o"]
			if not (z["px"]["type"] == "enemy" and o.dead) and sqrt((o.x - z["x"]) ** 2 + ((o.z - z["z"]) / 0.6) ** 2) <= z["r"]:
				z["px_done"] = true
				w.allegiance.strike(z["owner"], z["mult"], z["px"])
		if not z["done"] and in_r and (z["px"] == null or w.allegiance.wants_hero(z["owner"])):
			hit_status = z["status"]
			hurt_player(z["owner"], z["mult"], "zone")
			hit_status = null
			if not z["tick"]:
				z["done"] = true
		if not z["fx"]:
			z["fx"] = true
			sparks(z["x"], z["z"], 4.0, 14, z["col"])
		if z["tick"]:
			z["tick_t"] += dt
			if z["tick_t"] >= z["tick"]:
				z["tick_t"] = 0.0
				z["done"] = false
		elif not in_r:
			z["done"] = true
	w.zones = w.zones.filter(func(z): return z["t"] < z["delay"] + z["dur"])


func _spawn(e: E.Enemy, v: Dictionary) -> void:
	var en = w.enc if w.enc != null and w.enc["room"] == w.rk else null
	for i in int(w.nn(v.get("count"), 1)):
		if w.room.enemies.filter(func(o): return not o.dead and o.k == v["enemy_type"]).size() >= w.nn(v.get("max_alive"), 99):
			break
		var a: Variant = _anchor(e, v["at"] if v.get("at") else "self")
		if a == null:
			a = {"x": e.x, "z": e.z}
		var m := E.Enemy.new()
		m.k = v["enemy_type"]
		m.sx = a["x"] + (w.rnd() - 0.5) * w.nn(v.get("spread"), 60.0)
		m.sz = a["z"] + (w.rnd() - 0.5) * w.nn(v.get("spread"), 60.0) * 0.4
		m.x1 = w.room.w - 30
		init_enemy(m, {"ai": v.get("ai"), "stats": w.nn(v.get("stats"), {}), "start_state": v.get("start_state")})
		_clamp(m)
		sparks(m.x, m.z, m.y + 10, 12, "#b48cff")
		if m.ai != null:
			_aggro(m, w.nn(v.get("delay"), 0.6) + i * w.nn(v.get("stagger"), 0.4))
		w.room.enemies.append(m)
		if en != null:
			en["mobs"].append(m)


func _vfx(e: E.Enemy, v: Dictionary) -> void:
	var fr := []
	if v.get("anim"):
		fr = w.c.data["GFX"]["frames"].keys().filter(func(n): return n.begins_with("guardian_" + v["anim"]))
		fr.sort()
	else:
		fr = [v["pick"][int(floor(w.rnd() * v["pick"].size()))] if v.get("pick") else v.get("frame")]
	if fr.is_empty() or not fr[0]:
		return
	var fps: float = w.nn(v.get("fps"), 10.0)
	var j: float = w.nn(v.get("jitter"), 0.0)
	var gr: bool = RB.yes(v.get("ground"))
	var x: float = e.x + e.face * w.nn(v.get("dx"), 0.0) + (w.rnd() - 0.5) * j
	var y: float = w.nn(v.get("dy"), 40.0) + (w.rnd() - 0.5) * j
	w.vfx.append({"fr": fr, "fps": fps, "t": 0.0, "life": fr.size() / fps if v.get("anim") else w.nn(v.get("life"), 0.6), "x": x, "z": e.z + (0 if gr else 1), "y": y,
		"sc": w.nn(v.get("scale"), 1.0), "ys": w.nn(v.get("yscale"), 1.0), "ground": gr, "flip": w.rnd() < 0.5 and not v.get("anim"), "rise": 0.0 if gr else w.nn(v.get("rise"), 14.0)})


func _toward(e: E.Enemy) -> int:
	var s: int = w.sgn(w.p.x - e.x)
	return s if s else e.face


func _say(e: E.Enemy, v) -> void:
	if v is Array:
		v = v[int(floor(w.rnd() * v.size()))]
	e.say = {"s": v, "t": 1.4 + w.utf16_len(v) * 0.045}


func _hit(e: E.Enemy, h: Dictionary) -> bool:
	if e.hidden:
		return false
	var p: E.Hero = w.p
	var reach: float = w.nn(h.get("reach"), 38.0)
	var depth: float = w.nn(h.get("depth"), 18.0)
	var hgt: float = w.nn(h.get("height"), 50.0)
	var ok: bool
	match h.get("shape"):
		"around": ok = dist(e) <= reach and absf(p.y - e.y) < hgt
		"contact": ok = absf(p.x - e.x) < reach and absf(p.z - e.z) < depth and absf(p.y + 30 - e.y) < hgt
		_: ok = (p.x - e.x) * e.face > -10 and (p.x - e.x) * e.face < reach and absf(p.z - e.z) < depth and p.y + 38 - e.y < hgt
	if not ok:
		return false
	var bb = w.arts.barrier_between(e) if not w.arts.barriers.is_empty() else null
	if bb != null:
		w.arts.barrier_hit(bb, w.nn(h.get("multiplier"), 1.0))
		_fire(e, "player_evaded", {"attack": e.atk_id})
		return true
	var hp0 := p.hp
	var safe: bool = p.inv > 0 or (p.dash != null and p.dash["inv"] > 0)
	hit_status = h.get("status")
	hurt_player(e, w.nn(h.get("multiplier"), 1.0))
	hit_status = null
	if not safe and p.hp < hp0:
		if h.get("knockback") != null:
			var s: int = w.sgn(p.x - e.x)
			p.kbx = (s if s else 1) * h["knockback"]
		_fire(e, "hit_player", {"attack": e.atk_id})
	elif safe:
		_fire(e, "player_evaded", {"attack": e.atk_id})
	return true


func _guarded(e: E.Enemy, d: float, from_x: float, dtype) -> float:
	return more.guarded(e, d, from_x, dtype)


func _hurt(e: E.Enemy, d: float) -> void:
	if e.ai == null:
		return
	w.senses.sweep = null
	e.last_hurt = w.t
	e.hits += 1
	if e.ai.get("disposition"):
		e.provoked_by = w.hero
		w.allegiance.update(e)
		if e.dead:
			return
	if not e.aggro:
		_aggro(e)
	_fire(e, "hurt", {"damage": d, "attack": null})
	for o in _allies(e):
		if o.ai != null and sqrt((o.x - e.x) ** 2 + (o.z - e.z) ** 2) < 300:
			_fire(o, "ally_hurt")


func _stagger(e: E.Enemy, s: float) -> void:
	if e.ai == null:
		if not enemy_stats(e)["immune"].has(e.state):
			e.state = "stall"
			e.t = s
		return
	var st: Dictionary = e.ai["stagger"]
	var a = e.ai["attacks"].get(e.atk_id) if e.ph != null else null
	var P = a.get(e.ph) if a else null
	if e.stagger_imm > 0 or (e.ph == null and w.nn(st.get("immune_states"), []).has(e.st)) or (P and (P.get("super_armor") or P.get("stagger_immune"))) \
			or w.nn(st.get("immune_phases"), []).has(e.ph) or (e.phase >= 0 and e.ai["phases"][e.phase].get("stagger_immune")):
		return
	var dur: float = s * (1 - st["resist"])
	if dur <= 0:
		return
	if a and a.get("interruptible") and e.ph == "tell":
		_fire(e, "interrupted")
	_goto(e, st["state"])
	e.t = dur
	e.stagger_imm = dur + st["cooldown_s"]
	_fire(e, "staggered")


func enemy_by_id(id):
	for e in w.room.enemies:
		if e.id != null and e.id == id:
			return e
	return null


## a non-lethal defeat: it plays its own defeat state, and never counts as a kill
func give_up(e: E.Enemy) -> void:
	var d: Dictionary = w.c.enemy(e.k)
	e.yielded = true
	e.hp = 0.0
	e.invuln = 1e9
	e.kb = 0.0
	e.root = null
	e.pull = null
	e.flash = 0.0
	e.x0 = -90.0
	e.x1 = w.room.w + 90
	_fire(e, "yield")
	e.ph = null
	e.atk_id = null
	_goto(e, d["defeat"]["state"])
	for o in _allies(e):
		if o.ai != null:
			_fire(o, "ally_yielded")
	w.say_toast(d["defeat"]["text"] if d["defeat"].get("text") else d["name"] + " gives up.", 2.0)


## who the character at the controls does not kill: kinds of enemy in his own file ("spares": ["human"]: Evan, Alex). They are left lying,
## alive; everything else about winning stays the same. "spares_unless": Arts that kill while they are on (Alex: Devour).
## A death the story needs: "to_the_death" on the encounter, or "spare": false in the enemy file.
var spares_on := true             ## the recordings of the page, which has no such rule, turn it off (tests/replay.gd)


func spares(e: E.Enemy) -> bool:
	var d = w.c.enemy(e.k)
	if not spares_on or d == null or e.mortal or (d.get("spare") is bool and not d["spare"]):
		return false
	var who: Dictionary = w.c.data["CHARS"].get(w.hero, {})
	if not w.nn(who.get("spares"), []).has(d.get("family")):
		return false
	return not w.nn(who.get("spares_unless"), []).any(func(k): return w.arts.ch()["toggles"].has(k))


func kill(e: E.Enemy, by_hero := true) -> void:        ## by_hero false: what the hero gains from a kill of their own stays out
	if w.objectives.touch(e):
		return
	var d = w.c.enemy(e.k)
	if e.ai != null and d.get("defeat"):
		if not e.yielded:
			give_up(e)
		return
	if e.kill_credited:
		return
	e.kill_credited = true
	e.dead = true
	e.spared = spares(e)
	e.dead_t = 0.0
	e.root = null
	e.pull = null
	sparks(e.x, e.z, e.y, 24, "#ffb040")
	w.audio.emit("enemy_down", e, _voice(e), d.get("sounds") if d else null)
	var es := enemy_stats(e)
	w.say_toast("The drone sputters, and drops." if e.k == "" or e.k == "construct_drone" else es["name"] + (" is out cold." if e.spared else " goes down."), 2.0)
	if e.ai != null:
		if e.ai.get("quiet_death"):
			w.toast["t"] = 0.0
	if w.arts.freeze != null and w.arts.resist(e, "time") < 1:
		w.arts.freeze["deaths"].append(e)
	else:
		on_death(e)
	grant_xp(es["xp"])
	if by_hero and not w.terrain.suppressed():
		w.arts.on_kill(e)
	w.alex.killed(e)


## how an enemy is looked up in the sound table: its own name, then what kind of figure it is
func _voice(e: E.Enemy) -> Array:
	var d = w.c.enemy(e.k)
	return [e.k, w.nn(d.get("render"), {}).get("kind")] if d else ["drone"]


func on_death(e: E.Enemy) -> void:
	if e.ai == null or e.death_fired:
		return
	e.death_fired = true
	var dm = look(e).get("death")
	if dm == "disperse":
		sparks(e.x, e.z, e.y + 20, 22, "#2a1030")
	elif dm == "shutdown":
		sparks(e.x, e.z, e.y + 20, 8, "#8fd0ff")
	e.dying = true
	_fire(e, "death")
	e.dying = false
	for o in _allies(e):
		if o.ai != null:
			_fire(o, "ally_died")


func _clamp(e: E.Enemy) -> void:
	e.x = maxf(e.x0, minf(e.x1, e.x))
	e.z = maxf(w.room.zr[0], minf(w.room.zr[1], e.z))


func _update_ai(e: E.Enemy, dt: float) -> void:
	if e.dead:
		e.dead_t += dt
		if e.fly:
			e.y = maxf(6.0, e.y - 140 * dt)
		_say_tick(e, dt)
		return
	var def: Dictionary = e.ai
	e.t -= dt
	e.st_t += dt
	e.flash -= dt
	if e.invuln > 0:
		e.invuln -= dt
	if e.stagger_imm > 0:
		e.stagger_imm -= dt
	if e.aggro:
		e.aggro_t += dt
	for q in [e.cds, e.rcd]:
		for k in q:
			if q[k] > 0:
				q[k] -= dt
	_say_tick(e, dt)
	if e.kb:
		_move_by(e, e.kb * dt * w.nn(def.get("knockback_scale"), 1.0), 0.0)
		e.kb *= pow(0.01, dt)
		if absf(e.kb) < 6:
			e.kb = 0.0
	if e.emerge != null:
		e.emerge["t"] -= dt
		if e.emerge["t"] <= 0:
			more.emerge_now(e)
	if def.get("disposition") and not e.yielded:
		w.allegiance.update(e)
		if e.dead:
			return
	var se: Dictionary = def["senses"]
	if not e.aggro and dist(e) < se["aggro_px"] and w.p.y < se["ignore_above"]:
		_aggro(e)
	if e.aggro and se["leash_px"] and e.ph == null and sqrt((e.x - e.home["x"]) ** 2 + (e.z - e.home["z"]) ** 2) > se["leash_px"]:
		e.aggro = false
		_goto(e, def["leash_state"] if def.get("leash_state") else def.get("start"))
	if not e.yielded:
		_phases(e)
	if e.dead:
		return
	_fire(e, "tick")
	if e.dead:
		return
	if e.ph != null:
		var P: Dictionary = def["attacks"][e.atk_id][e.ph]
		if P.get("face") != false and e.ph == "tell":
			e.face = _toward(e)
		if P.get("move") and P["move"].get("type"):
			_move(e, P["move"], dt)
		if e.ph == null or e.atk_id == null:
			_end_update(e, dt)
			return
		if e.ph == "active":
			var hits: Array = P["events"] if P.get("events") else ([P["hit"]] if P.get("hit") else [])
			for i in hits.size():
				var h: Dictionary = hits[i]
				if e.fired.get(i) or e.st_t < h.get("at", 0.0):
					continue
				if h.get("shape") == "contact" and h.get("once") != false:
					if _hit(e, h):
						e.fired[i] = true
					continue
				e.fired[i] = true
				if h.get("do"):
					_do(e, h["do"])
				if h.get("multiplier") != null:
					_hit(e, h)
		if e.ph != null and e.t <= 0:
			_next_phase(e)
	else:
		_update_state(e, def, dt)
	_end_update(e, dt)


func _update_state(e: E.Enemy, def: Dictionary, dt: float) -> void:
	var St: Dictionary = w.nn(def["states"].get(e.st), {})
	var mv: Dictionary = St["move"] if St.get("move") else {"type": "hold"}
	if e.yielded and mv["type"] != "hold":
		if e.mv != null and e.mv.get("x") != null:
			var s: int = w.sgn(e.mv["x"] - e.x)
			e.face = s if s else e.face
	elif mv.get("face") != false and mv["type"] != "wander" and e.aggro:
		e.face = _toward(e)
	elif mv["type"] == "wander" and e.mv != null:
		var s: int = w.sgn(e.mv["x"] - e.x)
		e.face = s if s else e.face
	_move(e, mv, dt)
	for tr in w.nn(St.get("exit_if"), []):
		if _cond(e, tr.get("if")):
			_goto(e, tr["to"])
			return
	if e.t > 0:
		return
	var to = St.get("then")
	if to is Array:
		to = null
		for tr in St["then"]:
			if _cond(e, tr.get("if")):
				to = tr["to"]
				break
	if to == null and e.st == def["stagger"]["state"]:
		for q in [def["stagger"].get("resume"), def.get("engage"), def.get("start")]:
			if q:
				to = q
				break
	if to == null:
		to = (def["engage"] if def.get("engage") and def["engage"] != e.st else "@attack") if e.aggro else e.st
	_goto(e, to)


func _say_tick(e: E.Enemy, dt: float) -> void:
	if e.say != null:
		e.say["t"] -= dt
		if e.say["t"] <= 0:
			e.say = null


func _end_update(e: E.Enemy, dt: float) -> void:
	if not (e.mv != null and e.mv.has("u")):
		var cur = e.ai["attacks"][e.atk_id].get(e.ph) if e.ph != null else e.ai["states"].get(e.st)
		var ty: float = cur["y"] if e.fly and cur and cur.get("y") != null else e.ty
		e.y += (ty - e.y) * minf(1.0, dt * 6)
	_clamp(e)


func _player_events() -> void:
	var p: E.Hero = w.p
	var now := {"atk": p.atk != null, "dash": p.dash != null, "cast": p.cast != null, "air": not p.on}
	var evs := []
	for q in [["atk", "player_attack"], ["dash", "player_dash"], ["cast", "player_cast"], ["air", "player_jump"]]:
		if now[q[0]] and not player_was[q[0]]:
			evs.append(q[1])
	player_was = now
	if evs.is_empty():
		return
	for e in w.room.enemies:
		if e.ai != null and not e.dead and e.aggro and dist(e) <= w.nn(e.ai["senses"].get("react_px"), e.ai["senses"]["aggro_px"]):
			for ev in evs:
				_fire(e, ev)


# ------------------------------------------------------------------ construct drone (the one enemy without an "ai" block)
func _update_drone(e: E.Enemy, dt: float) -> void:
	var p: E.Hero = w.p
	if e.dead:
		e.dead_t += dt
		e.y = maxf(6.0, e.y - 140 * dt)
		if w.rnd() < dt * 14:
			sparks(e.x, e.z, e.y + 6, 1, "#888")
		return
	e.t -= dt
	e.flash -= dt
	e.tw -= dt
	var dx := p.x - e.x
	var dz := p.z - e.z
	var dd := sqrt(dx * dx + dz * dz)
	if e.kb:
		e.x += e.kb * dt
		e.kb *= pow(0.01, dt)
		if absf(e.kb) < 6:
			e.kb = 0.0
	var ty := 44.0
	match e.state:
		"idle":
			e.x += sin(w.t * 1.3) * 20 * dt
			if dd < 320 and p.y < 60:
				e.state = "hover"
				e.t = 1.4
		"hover":
			e.face = w.sgn(dx) if dx else 1
			var tx := p.x - e.face * 120
			e.x += w.sgn(tx - e.x) * minf(absf(tx - e.x), 80 * dt) + sin(w.t * 7.3) * 14 * dt
			e.z += w.sgn(p.z - e.z) * minf(absf(p.z - e.z), 55 * dt)
			if e.tw <= 0:
				e.tw = 0.8 + w.rnd() * 1.4
				e.x += (w.rnd() - 0.5) * 26
				e.z += (w.rnd() - 0.5) * 14
				sparks(e.x, e.z, e.y + 4, 4)
			if e.t <= 0 and dd < 280:
				e.state = "windup"
				e.t = 0.7
		"windup":
			e.face = w.sgn(dx) if dx else e.face
			if e.t <= 0:
				var m := dd if dd else 1.0
				e.cvx = dx / m * 370
				e.cvz = dz / m * 370 * 0.7
				e.state = "charge"
				e.t = 0.55
				e.hit_done = false
		"charge":
			ty = 36.0
			if not _drone_charge(e, dt) and not e.hit_done and absf(dx) < 26 and absf(dz) < 16 and absf(p.y + 30 - e.y) < 40:
				e.hit_done = true
				hurt_player(e, 1.0)
			if e.t <= 0:
				e.state = "stall"
				e.t = 1.0
		"stall":
			ty = 24.0
			if w.rnd() < dt * 10:
				sparks(e.x, e.z, e.y + 8, 1)
			if e.t <= 0:
				e.state = "hover"
				e.t = 1.2 + w.rnd() * 1.2
	e.y += (ty - e.y) * minf(1.0, dt * 4)
	_clamp(e)


func _drone_charge(e: E.Enemy, dt: float) -> bool:
	var vx := e.cvx * dt
	var vz := e.cvz * dt
	var n := maxi(1, ceili(sqrt(vx * vx + vz * vz) / 8))
	for i in n:
		var x := e.x + vx / n
		var z := e.z + vz / n
		for b in _covers():
			if e.y < b.h + 5 and w.ov(x, z, b):
				e.state = "stall"
				e.t = 1.0
				e.hit_done = true
				sparks(e.x, e.z, e.y, 8)
				return true
		e.x = x
		e.z = z
	return false
