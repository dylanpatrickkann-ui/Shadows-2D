extends SceneTree
## Focused Fang's Point regression. --unit-only runs without the generated game bundle.
const E := preload("res://runtime/entities.gd")
const Company := preload("res://runtime/company.gd")
const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const DT := 1.0 / 60.0

class DamageSpy:
	func damage(a, m, _armor, _pierce) -> float:
		return a * m
	func attack_of(_id) -> float:
		return 10.0
	func enemy_stats(_e) -> Dictionary:
		return {"armor": 12.0}
	func sparks(_x, _z, _h, _n, _col) -> void:
		pass
	func pop(_x, _z, _h, _msg, _col) -> void:
		pass
	func kill(e, _hero) -> void:
		e.dead = true

class AilmentSpy:
	func foe_takes(_e, d, _dtype, _ally) -> float:
		return d

class WardrobeSpy:
	func act(_npc, _name, _v, _owner) -> bool:
		return true
	func stop(_npc, _owner) -> void:
		pass

class Host:
	var FW := 10.0
	var p := E.Hero.new()
	var room := E.Room.new()
	var rk := "fp_checkpoint"
	var enc = null
	var arts := {"freeze": null}
	var cinema := {"cine": null}
	var combat := DamageSpy.new()
	var ailments := AilmentSpy.new()
	var wardrobe := WardrobeSpy.new()
	func nn(v, fallback):
		return fallback if v == null else v
	func jx(v) -> float:
		return float(v)
	func jz(v) -> float:
		return float(v)
	func sy(z, h) -> float:
		return z - h
	func blocker(_x, _z, _h):
		return null
	func npc(id):
		for n in room.npcs:
			if n.id == id:
				return n
		return null
	func npcs_here() -> Array:
		return room.npcs
	func num(n) -> String:
		return str(n)

var bad := []
var checks := 0

func ok(what: String, good: bool) -> void:
	checks += 1
	if not good:
		bad.append(what)

func read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))

func check_support(root: String) -> void:
	var level := read(root + "/content/levels/fangs_point/fangs_point.level.json")
	var checkpoint: Dictionary = level["rooms"].filter(func(r): return r["id"] == "fp_checkpoint")[0]
	var en: Dictionary = checkpoint["encounters"][0]
	var spec: Dictionary = en["support"]
	ok("encounter-local vitality boost", is_equal_approx(spec["hp_mult"], 1.35))
	ok("only these three help", spec["actors"].map(func(a): return a["character"]) == ["alex", "rose", "sophetia"])
	var host := Host.new()
	host.room.w = 570
	host.room.zr = [190, 239]
	host.p.x = 200
	host.p.z = 217
	for a in spec["actors"]:
		var n := E.Npc.new()
		n.id = a["npc"]
		n.x = 50.0
		n.z = 217.0
		n.data = {"pos": {"x": 50.0, "y": 217.0}, "facing": "right"}
		host.room.npcs.append(n)
	var boss := E.Enemy.new()
	boss.id = "guardian"
	boss.boss = {"name": "The Guardian"}
	boss.x = 375
	boss.z = 217
	boss.aggro = true
	boss.hp = 2970
	boss.max_hp = 2970
	host.enc = {"room": host.rk, "d": en, "mobs": [boss], "support_state": {}}
	var company := Company.new(host)
	ok("support is scoped to the active encounter", company.support_spec("fp_alex_gate") != null and company.support_spec("fp_rose_walk") == null)
	boss.invuln = 1
	for i in 60:
		company._support_tick(DT)
	ok("no attack through Guardian activation invulnerability", boss.hp == boss.max_hp)
	boss.invuln = 0
	for i in 600:
		company._support_tick(DT)
	var colors: Array = company.tracers.map(func(t): return t["color"])
	ok("Alex uses shadow damage", colors.has("#a06cbf"))
	ok("Rose fires", colors.has("#ffe9b0"))
	ok("Sophetia casts light", colors.has("#fff0ae"))
	ok("all three actually moved and deal damage", host.room.npcs.all(func(n): return n.x > 100) and boss.hp < boss.max_hp)
	var n = host.npc("fp_sophetia_gate")
	host.p.x = n.x
	host.p.z = n.z
	ok("Sophetia can soften a nearby hit", company.support_guard(boss, 20) == 12)
	ok("guard has a cooldown", company.support_guard(boss, 20) == 20)
	company.end_support(host.enc, true)
	ok("retry restores authored positions and clears cues", company.tracers.is_empty() and host.room.npcs.all(func(n): return n.x == 50.0) and host.enc["support_state"].is_empty())
	host.enc = null
	var hp := boss.hp
	company._support_tick(DT)
	ok("after clear there is no battle support or support pose", boss.hp == hp and company.support_pose("fp_sophetia_gate") == null and company.support_guard(boss, 20) == 20)
	company.w = null

func tick(w, seconds := DT) -> void:
	w.step(seconds)
	w.after_step()

func enter_checkpoint(w) -> void:
	w.enter_at("fp_checkpoint", w.rooms["fp_checkpoint"].spawns["from_skyport"])
	tick(w)
	w.p.x = w.jx(135)
	w.p.z = w.jz(217)
	tick(w)

func skip_scene(w) -> void:
	w.press("inv", true)
	for i in 250:
		if w.cinema.cine == null:
			break
		tick(w)
	w.press("inv", false)

func check_bundle(bundle := "res://data/content.json") -> void:
	var c := Content.new()
	if not c.load_bundle(bundle):
		ok("real Godot content bundle loads", false)
		return
	var w := World.new(c)
	w.seeded = true
	w.hero = "evan"
	if not w.start_level("fangs_point"):
		ok("Fang's Point starts", false)
		w.dispose()
		return
	w.flags.merge({"awakening_evan": 1, "awakening_alex": 1}, true)
	enter_checkpoint(w)
	ok("crossing the checkpoint starts the actual Guardian and intro", w.enc != null and w.enc["id"] == "fp_guardian" and w.cinema.cine != null and w.cinema.cine["id"] == "cine_fp_guardian_intro")
	if w.enc == null or w.cinema.cine == null:
		w.dispose()
		return
	var boss: E.Enemy = w.enc["mobs"][0]
	ok("HP boost applies only to the encounter spawn", is_equal_approx(boss.max_hp, c.enemy("guardian")["stats"]["hp"] * 1.35))
	for i in 120:
		tick(w)
		if not w.dlg.is_empty():
			break
	ok("the robot names both escaped subjects", not w.dlg.is_empty() and w.dlg[0]["s"].contains("C-49 and B-52"))
	skip_scene(w)
	ok("skipping the intro releases control but not the fight", w.cinema.cine == null and w.enc != null and w.party == ["evan"] and not w.flags.get("fp_guardian_down"))
	if w.cinema.cine != null or w.enc == null:
		w.dispose()
		return
	# Damage/positioning are tested against the real actors too, with the boss held
	# stationary to keep a deterministic target rather than racing random attack windows.
	boss.invuln = 0
	boss.ph = null
	boss.x = w.jx(375)
	boss.z = w.jz(217)
	boss.aggro = true
	var before := boss.hp
	for i in 750:
		w.company._support_tick(DT)
	var colors: Array = w.company.tracers.map(func(t): return t.get("color"))
	ok("all three real actors land autonomous attacks", colors.has("#a06cbf") and colors.has("#ffe9b0") and colors.has("#fff0ae") and boss.hp < before)
	w.combat.knocked_out()
	ok("KO clears temporary encounter support without setting victory", w.enc == null and w.company.support_spec("fp_alex_gate") == null and not w.flags.get("fp_guardian_down"))
	var alex: E.Npc = w.npc("fp_alex_gate")
	ok("KO restores companion entrance blocking", is_equal_approx(alex.x, w.jx(alex.data["pos"]["x"])))
	w.p.x = w.jx(135)
	w.p.z = w.jz(217)
	tick(w)
	ok("retry starts the fight again without repeating an already seen intro", w.enc != null and w.cinema.cine == null)
	if w.enc != null:
		boss = w.enc["mobs"][0]
		ok("retry restores full boosted health", boss.hp == boss.max_hp)
		w.combat.kill(boss, false)
		boss.dead_t = 10.0
		w.combat.update_encounter()
		ok("victory clears support and starts the unchanged Xeras split", w.enc == null and w.flags.get("fp_guardian_down") and w.cinema.cine != null and w.cinema.cine["id"] == "cine_fp_split")
	w.dispose()

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	check_support(args[0])
	if not args.has("--unit-only"):
		var k := args.find("--content")
		check_bundle(args[k + 1] if k >= 0 else "res://data/content.json")
	print(JSON.stringify({"checks": checks, "bad": bad}))
	quit(1 if not bad.is_empty() else 0)

