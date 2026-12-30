extends RefCounted
## What ends an encounter other than a clean sweep: encounter.resolution {type: survive|protect|escort|escape|investigate|spar|defeat, ...}
## (design/rules/act2-systems.md "Objectives"), and investigations (clues). Failing is a retry, never a death on screen.

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")

var w                       ## World


func _init(world) -> void:
	w = world


static func of(en) -> Dictionary:
	var R = en["d"].get("resolution") if en != null else null
	return R if R else {}


func _foe(en: Dictionary, R: Dictionary):
	for e in en["mobs"]:
		if (e.id == R["foe"]) if R.get("foe") else e.boss != null:
			return e
	return en["mobs"][0] if not en["mobs"].is_empty() else null


## one step of the running encounter; true when the objective decides how it ends
func tick(en: Dictionary) -> bool:
	var R := of(en)
	var ty = R.get("type")
	if not ty:
		return false
	var foe = _foe(en, R) if R.get("hp_below") != null or ty == "spar" else null
	var low: bool = foe != null and (foe.dead or foe.hp <= foe.max_hp * w.nn(R.get("hp_below"), 0.3))
	en["rt"] += w.fdt
	var clear: bool = en["mobs"].all(func(e): return e.dead) and not w.combat._enc_pending(en)
	if R.get("npcs"):
		en["threat"] = maxf(0.0, en["threat"] - w.nn(R.get("threat_recover_per_s"), w.c.data["ACT2R"]["threat"]["recover_per_s"]) * w.fdt)
		if en["overrun"]:
			en["overrun"] = false
			fail(en, R["fail_text"] if R.get("fail_text") else "Too close. Again.")
			return true
	if R.get("fail_after") and en["rt"] >= R["fail_after"]:
		fail(en, R["fail_text"] if R.get("fail_text") else "Too slow. Again.")
		return true
	var done := ""
	match ty:
		"survive":
			if en["rt"] >= R["seconds"]:
				done = "time"
			elif low:
				done = "hp"
			elif clear and not (R.get("or_defeat") is bool and R["or_defeat"] == false):
				done = "defeat"
		"spar":
			done = "touch" if low else ""
		"protect":
			done = "time" if R.get("seconds") and en["rt"] >= R["seconds"] else ("defeat" if clear else "")
		"escort":
			var m = w.nn(w.room.data.get("markers"), {}).get(R.get("marker"))
			if m:
				var mx: float = w.jx(m["x"])
				var mz: float = w.jz(m["y"])
				var there: Array = w.npcs_here().filter(func(n): return R["npcs"].has(n.id) and sqrt((n.x - mx) ** 2 + (n.z - mz) ** 2) <= w.jx(w.nn(R.get("radius"), 46.0)))
				done = "arrived" if there.size() >= w.nn(R.get("need"), R["npcs"].size()) else ""
		"escape":
			done = "escaped" if w.in_area(R["area"]) else ""
		"investigate":
			done = "solved" if w.flags.get("clue:%s:solved" % R["investigation"]) else ""
		_:
			return false
	if done:
		resolve(en, done)
	return true


func resolve(en: Dictionary, how: String) -> void:
	if not is_same(w.enc, en):
		return
	var R := of(en)
	var ends: String = R["ends"] if R.get("ends") else "leave"
	for e in en["mobs"]:
		if e.dead:
			continue
		e.ph = null
		e.atk_id = null
		if ends == "stay":
			e.disp_force = "neutral"
			e.disp = "neutral"
			e.aggro = false
			e.hp = maxf(1.0, e.hp)
			if e.ai != null:
				w.combat._goto(e, "stand_easy" if e.ai["states"].has("stand_easy") else e.ai.get("start"))
		elif ends == "yield" and w.nn(w.c.enemy(e.k), {}).get("defeat"):
			w.combat.give_up(e)
		else:
			w.combat._act(e, "leave", true)
	w.shots = []
	w.zones = []
	w.enc = null
	en["active"] = false
	en["how"] = how
	w.encounters.clear(en["d"], en["room"])
	w.combat._enc_fire(en, "clear")
	w.run_effects(en["d"].get("on_clear"))
	w.run_effects(R.get("on_resolve"))
	w.events.hook("encounter_clear", {"room": en["room"], "encounter": en["id"]})


func fail(en: Dictionary, text: String) -> void:       ## the fight re-arms like a knockout
	var R := of(en)
	w.arts.clear_room()
	w.arts.clear_hero()
	w.p.hp = w.stat["max_hp"]
	w.fade = 1.0
	var room: E.Room = w.rooms[en["room"]]
	room.enemies = room.enemies.filter(func(e): return not en["mobs"].has(e))
	w.shots = []
	w.zones = []
	w.terrain.drop_owned()
	en["active"] = false
	en["threat"] = 0.0
	if en.get("trig"):
		en["trig"]["fired"] = false
		en["trig"]["inside"] = false
		en["trig"]["cd_t"] = 0.0          # an early defeat must not leave the place that starts the fight asleep
	w.enc = null
	if R.get("trainer"):
		w.foresight.start("stop")
	w.run_effects(en["d"].get("reset_effects"))
	w.run_effects(R.get("on_fail"))
	w.ailments.by_hero[w.hero] = {}
	w.respawn(text)
	w.events.hook("encounter_fail", {"room": en["room"], "encounter": en["id"]})


## the hero went down in an encounter with an objective; false when it has none
func hero_down() -> bool:
	var en = w.enc
	var R := of(en)
	if en == null or en["room"] != w.rk or not R.get("type"):
		return false
	fail(en, R["lose_text"] if R.get("lose_text") else ("Again." if R["type"] == "spar" else (w.LV["koText"] if w.LV.get("koText") else "Down. Again.")))
	return true


## a blow that would finish e: a touch in a spar or a lesson. True when that is all it is.
func touch(e: E.Enemy) -> bool:
	var en = w.enc
	var R := of(en)
	if R.get("trainer") and e.id == R["trainer"] and en["mobs"].has(e):
		e.hp = e.max_hp
		w.combat.pop(e.x, e.z, e.y + 84, "Touch", "#e8e8f0")
		return true
	if R.get("type") == "spar" and _foe(en, R) == e:
		e.hp = 1.0
		resolve(en, "touch")
		return true
	return false


## the line under the top of the screen: [text, share of threat or null], or [] when there is nothing to say
func line() -> Array:
	var en = w.enc
	var R := of(en)
	if en == null or en["room"] != w.rk or not R.get("type") or R["type"] == "defeat":
		return []
	var s: String = R["text"] if R.get("text") else {"survive": "Hold out", "protect": "Keep them safe", "escort": "Get them across", "escape": "Get out",
		"investigate": "Look for clues", "spar": "Sparring"}.get(R["type"], "")
	var end = R.get("seconds") if R["type"] in ["survive", "protect"] and R.get("seconds") else R.get("fail_after")
	if end:
		var left := maxf(0.0, end - en["rt"])
		s += "  %d:%02d" % [int(left / 60), ceili(fmod(left, 60)) % 60]
	if R["type"] == "investigate":
		var I = investigation(R["investigation"])
		s += "  %d / %s" % [found(R["investigation"]).size(), w.num(w.nn(I.get("need"), I["clues"].size())) if I else "?"]
	return [s, en["threat"] if R.get("npcs") else null]


# ------------------------------------------------------------------ investigations: level.investigations {id: {title, clues, need, effects}}
func investigation(id: String):
	return w.nn(w.c.data["levels"][w.level].get("investigations"), {}).get(id)


func found(id: String) -> Array:
	var I = investigation(id)
	return I["clues"].filter(func(c): return w.flags.get("clue:%s:%s" % [id, c])) if I else []


func clue(v: Dictionary) -> void:
	var id: String = v["investigation"]
	var I = investigation(id)
	var f := "clue:%s:%s" % [id, v["id"]]
	if I == null or not I["clues"].has(v["id"]) or w.flags.get(f):
		return
	w.flags[f] = 1
	var n := found(id).size()
	var need: int = int(w.nn(I.get("need"), I["clues"].size()))
	w.say_toast("%s: %d of %d" % [I["title"] if I.get("title") else "Investigation", mini(n, need), need], 2.4)
	w.events.hook("clue", {"investigation": id, "clue": v["id"]})
	if n == need:
		w.flags["clue:%s:solved" % id] = 1
		w.run_effects(I.get("effects"))
