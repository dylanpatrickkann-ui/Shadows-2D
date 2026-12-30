extends SceneTree
## godot --headless --path engine/godot -s tests/spares.gd -- <repo root> <out.json>
## Evan kills nobody (author, 2026-12-30): every person he beats is left alive, whatever takes the last of their health; creatures, the dead
## and machines still fall as before, and so do people in front of Alex and Sophetia. A won fight ends the same way for all three.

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
			if who == "evan" and person:
				ok("evan leaves %s alive" % k, e.spared or e.yielded or (e.hp > 0 and not e.dead), w.toast["s"])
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
	begin("alex")
	e = foe("swordsman")
	e.hp = 0.0
	w.combat.kill(e)
	ok("Alex: as before", w.toast["s"].ends_with("goes down."), w.toast["s"])
	begin("evan")
	c.data["ENEMIES"]["swordsman"]["spare"] = false
	e = foe("swordsman")
	w.combat.kill(e)
	ok("a death the story needs", e.dead and not e.spared)
	c.data["ENEMIES"]["swordsman"].erase("spare")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	c = Content.new()
	c.load_bundle()
	everybody()
	what_it_changes()
	w.dispose()
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad.slice(0, 20)}))
	f.close()
	quit()
