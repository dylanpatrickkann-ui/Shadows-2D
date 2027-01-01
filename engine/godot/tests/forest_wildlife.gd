extends SceneTree
## Focused runtime regression for authored wildlife, without art/bundle:
## godot --headless --path engine/godot -s tests/forest_wildlife.gd -- <repo root>
## Uses the real Combat, Content, AI movement and Allegiance classes, with a tiny world/effects spy.

const C := preload("res://runtime/content.gd")
const E := preload("res://runtime/entities.gd")
const Combat := preload("res://runtime/combat.gd")
const More := preload("res://runtime/ai_more.gd")
const Allegiance := preload("res://runtime/allegiance.gd")

class Sorter:
	func _sorted(items, key):
		var result: Array = items.duplicate()
		result.sort_custom(func(a,b): return key.call(a) < key.call(b))
		return result

class Host:
	var c = C.new()
	var p = E.Hero.new()
	var room = E.Room.new()
	var hero = "alex"
	var combat = Combat.new()
	var allegiance = Allegiance.new(self)
	var arts = Sorter.new()
	var effects := []
	var gaps := []
	func _init():
		combat.w = self
		combat.more = More.new(combat)
		room.w = 1000.0
		room.zr = [30.0, 190.0]
		p.z = 80.0
	func nn(value, fallback):
		return fallback if value == null else value
	func rnd() -> float:
		return 0.5
	func sgn(x) -> int:
		return int(sign(x))
	func solids() -> Array:
		return []
	func cond(q) -> bool:
		return q.get("hero") == hero
	func run_effects(list) -> void:
		effects.append_array(list)
	func gap(kind, id) -> void:
		gaps.append([kind, id])

var w = Host.new()
var errors: Array = []
var checks := 0

func check(what: String, result: bool) -> void:
	checks += 1
	if not result:
		errors.append(what)

func read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))

func spawn(s: Dictionary, x: float):
	w.room.enemies.clear()
	w.effects.clear()
	var e := E.Enemy.new()
	e.k = s["enemy_type"]
	e.id = s["id"]
	e.sx = x
	e.sz = 80.0
	e.x1 = w.room.w - 30
	w.combat.init_enemy(e, s)
	w.room.enemies.append(e)
	return e

func effect_count(key: String) -> int:
	return w.effects.filter(func(v): return v.has(key)).size()

func until_gone(e) -> void:
	for i in 600:
		if e.gone:
			break
		w.combat._update_ai(e, 1.0 / 60.0)

func _initialize() -> void:
	var root := OS.get_cmdline_user_args()[0].trim_suffix("/")
	var level := read(root + "/content/levels/act2_alainne_arrival/act2_alainne_arrival.level.json")
	var mobs := {}
	for r in level["rooms"]:
		for en in r.get("encounters", []):
			for wave in en["waves"]:
				for s in wave["spawns"]:
					mobs[s["id"]] = s
	var modules := {}
	for id in ["wildlife_prey", "canid_affinity", "pack_hunter", "melee_brawler"]:
		modules[id] = read(root + "/content/ai/" + id + ".ai.json")
	var enemies := {}
	for s in mobs.values():
		var id = s["enemy_type"]
		enemies[id] = read(root + "/content/enemies/" + id + ".enemy.json")
	w.c.data = {"ENEMIES": enemies, "AIMOD": modules, "RULES": {}}
	w.p.x = 100.0
	var deer = spawn(mobs["av_forest_deer"], 400)
	check("deer starts neutral and unafraid", deer.disp == "neutral" and deer.st == "graze")
	w.p.x = 320
	w.p.vx = 200
	w.combat._update_ai(deer, 1.0 / 60.0)
	check("running startles deer", deer.st == "flee" and deer.disp == "afraid")
	w.p.vx = 0
	w.p.x = 100
	until_gone(deer)
	check("deer keeps fleeing after the hero stops and leaves the right edge", deer.gone and deer.fled and deer.x > w.room.w)
	check("escaping deer sets its gone flag, never awards food", effect_count("set_flag") == 1 and effect_count("give_item") == 0)
	w.p.x = 480
	var rabbit = spawn(mobs["av_forest_rabbit_a"], 360)
	w.combat._update_ai(rabbit, 1.0 / 60.0)
	w.p.x = 900
	until_gone(rabbit)
	check("rabbit leaves the left edge even after moving away", rabbit.gone and rabbit.fled and rabbit.x < 0)
	check("escaping rabbit never awards food", effect_count("give_item") == 0 and effect_count("set_flag") == 1)

	w.p.x = 100
	deer = spawn(mobs["av_forest_deer"], 400)
	deer.dead = true
	w.combat.on_death(deer)
	w.combat.on_death(deer)
	check("death reaction awards exactly one portion, never duplicates", effect_count("give_item") == 1 and effect_count("set_flag") == 1)
	check("reward uses actual raw game meat and stable reward id", w.effects[0]["give_item"]["id"] == "raw_game_meat" and w.effects[0]["give_item"]["reward"] == "alainne_forest_deer_gone")

	var wolf = spawn(mobs["av_forest_wolf"], 400)
	check("Alex's wolf is friendly, never aggroed", wolf.disp == "friendly" and not w.allegiance.wants_hero(wolf))
	for i in 60:
		w.combat._update_ai(wolf, 1.0 / 60.0)
	check("meeting wolf follows Alex", wolf.st == "follow_alex" and not wolf.aggro)
	wolf.provoked_by = "alex"
	w.combat._update_ai(wolf, 1.0 / 60.0)
	check("provoked wolf flees instead of attacking", wolf.disp == "afraid" and wolf.st == "flee" and not wolf.aggro)
	w.combat._stagger(wolf, 0.18)
	until_gone(wolf)
	check("even after a stagger a provoked wolf escapes without retaliation", wolf.gone and wolf.fled and not wolf.aggro and effect_count("give_item") == 0)

	var lion = spawn(mobs["av_forest_lion"], 700)
	check("mountain lion remains hostile to Alex", lion.disp == "hostile" and w.allegiance.wants_hero(lion))
	check("no unresolved runtime vocabulary", w.gaps.is_empty())
	print(JSON.stringify({"checks": checks, "errors": errors}))
	# Break the small test host's circular references before quitting.
	w.combat.more.w = null
	w.combat.more.c = null
	w.combat.more = null
	w.combat.w = null
	w.allegiance.w = null
	quit(1 if not errors.is_empty() else 0)
