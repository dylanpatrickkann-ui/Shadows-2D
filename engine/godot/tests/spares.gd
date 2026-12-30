extends SceneTree
## godot --headless --path engine/godot -s tests/spares.gd -- <repo root> <out.json>
## Evan kills nobody, and Alex tries not to (author, 2026-12-30): every person they beat is left alive; creatures, the dead and machines still
## fall as before, and so do people in front of Sophetia. Alex kills with Devour on, and in a fight that is to the death.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const E := preload("res://runtime/entities.gd")
const DT := 1.0 / 30

var c
var w
var checks := 0
var bad := []


func ok(name: String, yes: bool, got = null) -> void:
	checks += 1
	if not yes:
		bad.append("%s: %s" % [name, str(got).left(300)])


func begin(who: String) -> void:
	if w != null:
		w.dispose()
	w = World.new(c)
	w.hero = who
	w.start_level("test_utilities")
	w.party = [who]
	w.chars[who] = w.combat.new_char(who)
	w.stat = w.combat.char_stat(who)
	w.dlg = []
	w.run = null
	w.cinema.reset()


func foe(k: String):
	var e := E.Enemy.new()
	e.k = k
	e.sx = 400.0
	e.sz = 120.0
	w.combat.init_enemy(e)
	w.room.enemies.clear()
	w.room.enemies.append(e)
	return e


func everybody() -> void:
	var D: Dictionary = c.data["ENEMIES"]
	for who in ["evan", "alex", "sophetia"]:
		begin(who)
		for k in D:
			if not D[k].has("ai"):
				continue
			var e = foe(k)
			e.hp = 0.0
			w.combat.kill(e)
			var person: bool = D[k].get("family") == "human"
			if who != "sophetia" and person:
				ok("%s leaves %s alive" % [who, k], e.spared or e.yielded or (e.hp > 0 and not e.dead), w.toast["s"])
			elif not e.yielded and e.dead:
				ok("%s and %s: not spared" % [who, k], not e.spared)


func what_it_changes() -> void:
	begin("evan")
	var e = foe("swordsman")
	e.hp = 0.0
	w.combat.kill(e)
	ok("the message says so", w.toast["s"].ends_with("is out cold."), w.toast["s"])
	for i in 120:
		w.step(DT)
	ok("he counts as beaten and stays down", e.dead and e.spared and e.dead_t > 2.2, e.dead_t)
	begin("sophetia")
	e = foe("swordsman")
	e.hp = 0.0
	w.combat.kill(e)
	ok("Sophetia: as before", w.toast["s"].ends_with("goes down."), w.toast["s"])
	begin("evan")
	c.data["ENEMIES"]["swordsman"]["spare"] = false
	e = foe("swordsman")
	w.combat.kill(e)
	ok("a death the story needs", e.dead and not e.spared)
	c.data["ENEMIES"]["swordsman"].erase("spare")


func alex_when_pushed() -> void:
	begin("alex")
	w.arts.ch()["toggles"]["devour"] = 1
	var e = foe("swordsman")
	w.p.hp = 10.0
	w.combat.kill(e)
	ok("Devour on: he kills, and it feeds him", e.dead and not e.spared and w.p.hp > 10.0, w.p.hp)
	w.arts.ch()["toggles"].erase("devour")
	e = foe("swordsman")
	w.p.hp = 10.0
	w.combat.kill(e)
	ok("Devour off again: alive, and nothing eaten", e.spared and w.p.hp == 10.0, w.p.hp)
	e = foe("brigand")
	e.id = "leader"
	w.arts.devour("leader")
	ok("the scripted first Devour", e.dead and not e.spared)
	for q in [["act2_a1_alainne", "a1_road", "a1_q1_bandits", true], ["act2_a2_calais", "a2_cottage", "a2_q1_hunter", true], ["act2_a1_alainne", "a1_orepath", "a1_orepath_patrol", false]]:
		begin("alex")
		w.start_level(q[0])
		w.enter_at(q[1], {"x": 100, "z": 120})
		var L: Array = w.room.encounters.filter(func(x): return x["id"] == q[2])
		ok("%s is there" % q[2], L.size() == 1)
		if L.is_empty():
			continue
		w.room.enemies.clear()
		w.combat._spawn_wave({"id": q[2], "d": L[0]["d"], "spawned": {}, "wave_mobs": {}, "mobs": [], "idx": 0, "active": true, "room": q[1]}, 0)
		for m in w.room.enemies:
			m.hp = 0.0
			w.combat.kill(m)
			ok("%s: %s" % [q[2], "to the death" if q[3] else "left alive"], m.dead and m.spared != q[3], m.k)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	c = Content.new()
	c.load_bundle()
	everybody()
	what_it_changes()
	alex_when_pushed()
	w.dispose()
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad.slice(0, 20)}))
	f.close()
	quit()
