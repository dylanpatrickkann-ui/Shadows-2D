extends RefCounted
## The game: one step(dt) per frame, no nodes, no drawing. engine/godot/view draws it, tests replay it without a window.
## A port of step() and the systems it calls in engine/prototype/index.code.html, in the same order, because the order is
## observable (random numbers, triggers, hand-overs). Numbers come from the content bundle; none are written here that the
## page does not also hold as code (tools/registry.py works those out).

const E := preload("res://runtime/entities.gd")
const RB := preload("res://runtime/room_builder.gd")
const Combat := preload("res://runtime/combat.gd")
const Cinema := preload("res://runtime/cinema.gd")
const Wardrobe := preload("res://runtime/wardrobe.gd")
const Rigs := preload("res://runtime/rigs.gd")
const Tackle := preload("res://runtime/tackle.gd")
const Effects := preload("res://runtime/effects.gd")
const AlexMoves := preload("res://runtime/alex_moves.gd")
const Audio := preload("res://runtime/audio.gd")
const Events := preload("res://runtime/events.gd")
const Stealth := preload("res://runtime/stealth.gd")
const Utilities := preload("res://runtime/utilities.gd")
const Arts := preload("res://runtime/arts.gd")
const Perception := preload("res://runtime/perception.gd")
const Menu := preload("res://runtime/menu.gd")
const Quests := preload("res://runtime/quests.gd")
const Encounters := preload("res://runtime/encounters.gd")
const Ailments := preload("res://runtime/ailments.gd")
const Allegiance := preload("res://runtime/allegiance.gd")
const Objectives := preload("res://runtime/objectives.gd")
const Terrain := preload("res://runtime/terrain.gd")
const Popups := preload("res://runtime/popups.gd")
const Senses := preload("res://runtime/senses.gd")
const Foresight := preload("res://runtime/foresight.gd")
const Watchers := preload("res://runtime/watchers.gd")
const Company := preload("res://runtime/company.gd")
const AiMore := preload("res://runtime/ai_more.gd")
const Host := preload("res://runtime/story_host.gd")

## room systems of Act II that still need porting (design/godot/ROADMAP.md, phase 5 groups 2 and 3)
const FT := RB.FT
const D := RB.D
const K := RB.K
const FY0 := RB.FY0
const W := 960.0
const H := 544.0
const FW := 10.0
const FD := 6.0
const CAM_FOLLOW_BODY := 33.0
const SAVE_PATH := "user://s2d_save_%s.json"

signal level_changed(id)
signal level_finished(end)

var c                       ## Content
var builder
var combat
var cinema
var wardrobe                ## costumes, actions, held things, shared actions
var rigs                    ## modular figures (rigs.gd)
var tackle                  ## ships, ropes, people on ropes (tackle.gd)
var audio                   ## what should be heard now (view/speaker.gd plays it)
var effects                 ## drawn effects with a life of their own
var alex                    ## Alex's combat drawings over the phases of the fight
var fog := 1.0              ## a cinematic's say over the room's fog
var pres_ambient = null     ## and over its ambient light
var events
var stealth
var utilities
var arts
var perception
var menu
var quests                  ## Quests: rules only, state in flags
var encounters              ## Encounters: which are over, state in flags
var ailments
var allegiance
var objectives
var terrain                 ## wards, Mist, traps, breakables, plates
var popups                  ## what stops the world: minds, puzzles, scrying, memories
var senses                  ## mind sweep, trails, bearings
var foresight               ## Precognition, evades, drills
var watchers                ## people who watch a room, restraint
var company                 ## followers, ally actions, routes
var host                    ## what quests and encounters see of the game

# --- world
var level := ""
var LV := {}                ## engine table row of the level
var rooms := {}
var room: E.Room
var rk := ""
var p: E.Hero
var hero := "evan"
var enc = null
var running := false
var bars_hidden := false

# --- story state (saved)
var flags := {}
var seen := {}
var inv := []
var marks := 0.0
var earned := 0.0
var party := []
var chars := {}
var roster := "main"
var rosters := {}
var cp := {}
var goal = null

# --- scene state
var t := 0.0
var fdt := 0.0
var dis := {}
var room_dis := false
var visited := {}
var dlg := []
var toast := {"t": 0.0, "s": ""}
var banner := 0.0
var fade := 0.0
var pc_fade = null          ## {from, to, dur, t, v, col}
var hitstop := 0.0
var run = null              ## running script
var bq := []
var bcur = null
var at_door = null
var at_inspect = null
var talk_npc = null
var lb_t := 0.0
var finish_after := false
var next_level = null
var combat_t := 0.0
var in_combat := false
var regen_t := 0.0
var quest_t := 0.0
var phone = null
var closeup = null
var entering = null
var drunk := false
var st_t := 4.0
var bails := 0
var wipes := 0
var sk := {}
var board_fx = null         ## {n, t0}: Alex puts the board down or picks it up (pictures only)
var turn_fx = null          ## {t0, to}: a scripted standing turn
var fx := []
var pops := []
var stat := {}
var light_switch := {}       ## a cinematic's temporary light switches
var scene_speed = null      ## effect background_speed, read by the stage
var quake := {"a": 0.0, "t": 0.0, "d": 1.0}
var vfx := []               ## sprite effects spawned by enemies (guardian kit)
var shots := []             ## enemy projectiles
var zones := []             ## telegraphed ground zones
var focus_t = null          ## first magick (maintenance room): when the held focus began

# --- camera
var cam_x := 0.0
var cam_y := 0.0
var cam_room = null
var cam_shot = null         ## {room, x, y, zoom}
var V := {"zoom": 1.0, "ox": 0.0, "oy": 0.0, "legacy": true}

# --- input
var keys := {}
var pressed := {}
var last_tap := {"k": "", "t": -9.0}

# --- random numbers: the page's own generator is unseeded; tests seed both engines with the same LCG
var rng := 12345.0
var seeded := false
var gaps := {}              ## content that asked for something this runtime does not do yet: {"effect:x": count}


func _init(content):
	c = content
	builder = RB.new()
	builder.c = c
	combat = Combat.new()
	combat.w = self
	cinema = Cinema.new()
	cinema.w = self
	events = Events.new()
	events.w = self
	stealth = Stealth.new()
	stealth.w = self
	utilities = Utilities.new()
	utilities.w = self
	arts = Arts.new(self)
	menu = Menu.new()
	menu.w = self
	perception = Perception.new()
	perception.w = self
	perception.reset()
	host = Host.new(self)
	quests = Quests.new(host)
	encounters = Encounters.new(host)
	ailments = Ailments.new(self)
	allegiance = Allegiance.new(self)
	objectives = Objectives.new(self)
	terrain = Terrain.new(self)
	watchers = Watchers.new(self)
	popups = Popups.new(self)
	senses = Senses.new(self)
	foresight = Foresight.new(self)
	company = Company.new(self)
	combat.more = AiMore.new(combat)
	effects = Effects.new()
	effects.w = self
	audio = Audio.new(self)
	wardrobe = Wardrobe.new(self)
	rigs = Rigs.new(c)
	tackle = Tackle.new(self)
	alex = AlexMoves.new(self)


func dispose() -> void:     # RefCounted cycles are not collected
	host.w = null
	ailments.w = null
	allegiance.w = null
	objectives.w = null
	terrain.w = null
	watchers.w = null
	popups.w = null
	senses.w = null
	foresight.w = null
	foresight.seen = {}
	company.w = null
	effects.w = null
	effects.live = []
	audio.w = null
	wardrobe.w = null
	tackle.w = null
	tackle.room = null
	alex.w = null
	alex.st = {}
	combat.more.w = null
	combat.more.c = null
	combat.more = null
	for k in rooms:
		for e in rooms[k].enemies:       # two enemies can be each other's target
			e.tgt = null
			e.illusion_of = null
	combat.w = null
	cinema.w = null
	events.w = null
	stealth.w = null
	utilities.w = null
	arts.w = null
	perception.w = null
	menu.w = null


func rnd() -> float:
	if not seeded:
		return randf()
	rng = fmod(rng * 1103515245.0 + 12345.0, 2147483648.0)
	return rng / 2147483648.0


func gap(kind: String, what) -> void:
	var k := "%s:%s" % [kind, what]
	gaps[k] = gaps.get(k, 0) + 1


static func jx(x) -> float:
	return float(x) * K


static func jz(y) -> float:
	return (float(y) - FY0) * K


static func sy(z: float, y: float) -> float:   ## the oblique projection: depth goes down-screen, height goes up
	return FT + z - y


static func sgn(v: float) -> int:
	return 1 if v > 0 else (-1 if v < 0 else 0)


static func nn(v, d):
	return d if v == null else v


static func truthy_meta(v) -> bool:
	return RB.yes(v)


func say_toast(s: String, sec: float) -> void:
	toast = {"t": sec, "s": s}


# ------------------------------------------------------------------ level start
func start_level(id: String, carry = null, from = null) -> bool:
	LV = c.level_table(id)
	if LV.is_empty() or not c.data["levels"].has(id):
		push_error("unknown level " + id)
		return false
	level = id
	cinema.reset()
	rooms = builder.build(c.data["levels"][id])
	dlg = []
	flags = {}
	seen = {}
	inv = []
	marks = 0.0
	earned = 0.0
	enc = null
	lb_t = 0.0
	next_level = null
	finish_after = false
	run = null
	bq = []
	bcur = null
	goal = null
	phone = null
	closeup = null
	visited = {}
	drunk = LV.get("drunk", false)
	st_t = 4.0
	dis = {}
	for q in nn(LV.get("dis"), []):
		dis[q] = true
	if carry == null and LV.get("hero"):
		hero = LV["hero"]
	var lp: Array = nn(LV.get("party"), [])
	if LV.get("roster") and not lp.is_empty() and not lp.has(hero):
		hero = lp[0]
	var ef = LV.get("entryFrom", {}).get(from) if carry == null and from != null and LV.get("entryFrom") else null
	var sr = ef["room"] if ef and ef.get("room") else nn(LV.get("start"), "0,0")
	var R: E.Room = rooms[sr]
	var s
	if ef:
		s = R.spawns[nn(ef.get("spawn"), "start")]
	else:
		s = R.spawns.get(LV.get("spawn"), R.spawns.values()[0])
	if carry != null and LV.get("fromSpawn") and LV["fromSpawn"].has(carry.get("from_key")):
		s = R.spawns.get(LV["fromSpawn"][carry["from_key"]], s)
	cp = {"room": sr, "x": s["x"], "z": s["z"]}
	party = lp.duplicate() if not lp.is_empty() else [hero]
	if not party.has(hero):
		party.push_front(hero)
	chars = carry["chars"].duplicate(true) if carry != null and carry.get("chars") else {}
	for q in party:
		if not chars.has(q):
			chars[q] = combat.new_char(q)
	menu.is_open = false
	combat_t = 0.0
	in_combat = false
	regen_t = 0.0
	stat = combat.char_stat(hero)
	fx = []
	pops = []
	hitstop = 0.0
	p = E.Hero.new()
	p.x = s["x"]
	p.z = s["z"]
	p.hp = stat["max_hp"]
	roster = nn(LV.get("roster"), "main")
	rosters = {}
	if carry != null:
		inv = carry["inv"].duplicate(true)
		marks = carry["marks"]
		earned = carry.get("earned", 0.0)
		flags = carry["flags"].duplicate()
		seen = carry["seen"].duplicate()
		p.hp = minf(carry["hp"], stat["max_hp"])
		rosters = carry.get("rosters", {}).duplicate(true)
		if carry.get("roster") and carry["roster"] != roster:
			rosters[carry["roster"]] = {"inv": inv, "marks": marks, "earned": earned, "hero": carry.get("hero")}
			var r = rosters.get(roster)
			rosters.erase(roster)
			inv = r["inv"] if r else []
			marks = r["marks"] if r else 0.0
			earned = r["earned"] if r else 0.0
			var ch = chars[hero]
			p.hp = minf(ch["hp"], stat["max_hp"]) if ch["hp"] != null else stat["max_hp"]
	if LV.get("marks") != null and (carry == null or LV.get("topUpMarks")):
		marks = maxf(marks, LV["marks"]) if carry != null else LV["marks"]
	if id == "test_utilities":      # the practice yard opens every utility, as on the page
		for q in ["awakening_evan", "awakening_alex", "power_telepathy_evan", "power_telepathy_send_alex"]:
			flags[q] = 1
	combat.sync_story_grants()
	wardrobe.reset(carry)
	audio.reset(carry if carry != null and carry.get("restore") else null)
	alex.reset()
	ailments.reset(carry)
	allegiance.reset(carry)
	terrain.reset()
	popups.reset()
	foresight.reset()
	utilities.mash = {}
	company.reset(carry, s, sr)
	company.quiet = true
	quest_t = 0.0
	if carry == null or not carry.get("restore"):
		encounters.level_start(encounter_data())
	pc_fade = null
	events.reset()
	stealth.reset()
	focus_t = null
	room = null
	banner = 0.0
	fade = 0.0
	toast = {"t": 0.0, "s": ""}
	quake["t"] = 0.0
	perception.reset()
	_enter(sr)
	company.quiet = false
	company.sync()
	if ef and ef.get("cinematic"):
		cinema.queued = ef["cinematic"]
	events.hook("level_start")
	snap_cam()
	t = 0.0
	last_tap = {"k": "", "t": -9.0}
	board_fx = null
	turn_fx = null
	var gt = LV.get("goalText")
	if gt:
		var ti = LV.get("title")
		say_toast((ti + "  ·  " if ti else "") + "Goal: " + gt, 4.6 if ti else 3.6)
	running = true
	keys = {}
	pressed = {}
	level_changed.emit(id)
	return true


func _enter(k: String) -> void:
	arts.clear_room()
	alex.room_enter()
	audio.drop("room")
	if cinema.cine != null:
		cinema.end_cine("abort")
	wardrobe.interrupt_all()
	fog = 1.0
	pres_ambient = null
	events.room_change()
	phone = null
	events.hook("room_enter", {"room": k})
	if run != null and run["cur"] != null and run["cur"].has("camera_reveal"):
		run = null
		p.kin = false
	cam_shot = null
	var from := rk if room != null else ""
	rk = k
	room = rooms[k]
	company.room_change(from, k)
	terrain.room_enter()
	watchers.room_enter()
	popups.open = null
	senses.sweep = null
	foresight.room_enter()
	talk_npc = null
	at_door = null
	at_inspect = null
	visited[k] = true
	vfx = []
	scene_speed = null
	light_switch = {}
	perception.room_enter()
	stealth.room_enter()
	shots = []
	zones = []
	utilities.room_enter()
	if room.disabled or room_dis:
		room_dis = RB.yes(room.disabled)
		dis = {}
		for q in (room.disabled if room.disabled else nn(LV.get("dis"), [])):
			dis[q] = true
		if dis.has("board"):
			p.board = false
	banner = 2.5
	fx = []
	pops = []
	for tr in room.triggers:
		tr["inside"] = false
	if bcur != null:
		bcur["t"] = minf(bcur["t"], 0.5)
	p.y = maxf(p.y, top_under(p.x, p.z))
	p.spawn = {"x": p.x, "z": p.z, "y": p.y}
	_place_followers()
	if not seen.get(k) and room.intro_dialogue:
		seen[k] = 1
		talk_tree(room.intro_dialogue)


func enter_at(k: String, sp: Dictionary, h := 0.0) -> void:
	p.x = sp["x"]
	p.z = sp["z"]
	p.y = h
	p.vx = 0.0
	p.vz = 0.0
	p.vy = 0.0
	p.on = true
	p.atk = null
	p.dash = null
	_enter(k)


# ------------------------------------------------------------------ collision (axis-aligned boxes on the floor plane, with height)
func solids() -> Array:
	var out := []
	for b in room.blocks:
		if b.cond == null or cond(b.cond):
			out.append(b)
	return out


static func ov(x: float, z: float, b: E.Block) -> bool:
	return x - FW < b.x + b.w and x + FW > b.x and z - FD < b.z + b.d and z + FD > b.z


func top_under(x: float, z: float) -> float:
	var g := 0.0
	for b in solids():
		if ov(x, z, b):
			g = maxf(g, b.h)
	return g


func ground_at(x: float, z: float, ref: float) -> float:
	var g := 0.0
	for b in solids():
		if not b.pass_player and ov(x, z, b) and ref >= b.h - 5:
			g = maxf(g, b.h)
	return g


func blocker(x: float, z: float, y: float) -> E.Block:
	for b in solids():
		if not b.pass_player and ov(x, z, b) and y < b.h - 5:
			return b
	return null


func in_area(a: Dictionary, pad := 0.0) -> bool:
	var X := p.x / K
	var Y := FY0 + p.z / K
	return X >= a["x"] - pad and X <= a["x"] + a["w"] + pad and Y >= a["y"] - pad and Y <= a["y"] + a["h"] + pad


# ------------------------------------------------------------------ camera (design/rules/camera-and-interior-scale.md)
static func cam_axis(lo: float, hi: float, span: float, want: float) -> float:
	return (lo + hi) / 2 - span / 2 if hi - lo <= span else maxf(lo, minf(hi - span, want))


func cam_target() -> float:
	if cam_shot != null and cam_shot["room"] == rk:
		return cam_shot["x"]
	var C = room.cam
	if C == null:
		return maxf(0.0, minf(room.w - W, p.x - W / 2))
	var span: float = W / C["zoom"]
	var want: float = ((C["center"]["x"] if C["center"] else (C["x0"] + C["x1"]) / 2) if C["mode"] == "fixed" else p.x) - span / 2
	return cam_axis(C["x0"], C["x1"], span, want)


func cam_target_y() -> float:
	if cam_shot != null and cam_shot["room"] == rk:
		return cam_shot["y"]
	var C = room.cam
	if C == null:
		return 0.0
	var span: float = H / C["zoom"]
	var want: float
	if C["mode"] == "fixed":
		want = (C["center"]["y"] if C["center"] else (C["y0"] + C["y1"]) / 2) - span / 2
	else:
		want = sy(p.z, p.y if C["follow_height"] else 0.0) - CAM_FOLLOW_BODY - span / 2
	return cam_axis(C["y0"], C["y1"], span, want)


func snap_cam() -> void:
	cam_x = cam_target()
	cam_y = cam_target_y()
	cam_room = rk


func cam_ease(dt: float) -> void:
	var k := minf(1.0, dt * 6)
	cam_x += (cam_target() - cam_x) * k
	cam_y += (cam_target_y() - cam_y) * k


## Once per drawn frame, before drawing: the one world -> screen mapping (screen = o + zoom * world).
func cam_frame() -> void:
	if cam_room != rk:
		snap_cam()
	var C = room.cam
	var shot = cam_shot.get("zoom") if cam_shot != null and cam_shot["room"] == rk else null
	var zoom: float = shot if shot else (C["zoom"] if C else 1.0)
	if C and C["mode"] == "fixed":
		cam_x = cam_target()
		cam_y = cam_target_y()
	V = {"zoom": zoom, "ox": -RB.jsround(cam_x * zoom), "oy": -RB.jsround(cam_y * zoom), "legacy": C == null and zoom == 1.0}


## What the page's draw() changes in the state: ambient props and the camera. Call after every step.
func after_step() -> void:
	for P in room.props:
		var m = P.ambient
		if m == null:
			continue
		var phase: float = t * 2 * PI / maxf(1.0, m.get("period_s", 12.0)) + m.get("phase", 0.0)
		P.cx = m["x0"] + sin(phase) * jx(m.get("range_x", 0.0))
		P.elev = m["e0"] + sin(phase * 2) * m.get("bob", 0.0) * K + ((0.5 - 0.5 * cos(phase)) * jx(m["range_y"]) if m.get("range_y") else 0.0)
		if m.get("sway"):
			P.rot = sin(phase * m.get("sway_rate", 1.0)) * m["sway"]
		if m.get("pulse"):
			P.alpha = 1 - m["pulse"] * (0.5 + 0.5 * sin(phase * m.get("pulse_rate", 1.0)))
	tackle.step()
	cam_frame()
	alex.choose()
	cinema.after_draw()


# ------------------------------------------------------------------ input
func press(k: String, down: bool) -> void:
	if down and not keys.get(k, false):
		pressed[k] = true
		if k in ["left", "right", "up", "down"] and running and dlg.is_empty():
			if popups.open == null and last_tap["k"] == k and t - last_tap["t"] < 0.22:
				var d: Array = {"left": [-1, 0], "right": [1, 0], "up": [0, -1], "down": [0, 1]}[k]
				combat.start_dash(d[0], d[1])
				last_tap["k"] = ""
			else:
				last_tap = {"k": k, "t": t}
	keys[k] = down


func key(k: String) -> int:
	return 1 if keys.get(k, false) else 0


# ------------------------------------------------------------------ the step
func step(dt: float) -> void:
	fdt = dt
	perception.update_light(dt)
	cinema.transition_tick(dt)
	quest_t += dt
	if quest_t >= 0.2:         # automatic starts and latched objectives, also during dialogue
		quest_t = 0.0
		quests.tick()
	if popups.open != null:    # the world waits
		popups.step(dt)
		pressed = {}
		return
	if cinema.cine != null:
		cinema.step(dt)
		pressed = {}
		return
	if _first_magick():
		pressed = {}
	if pressed.get("utility") and run == null:
		utilities.use()
		pressed["utility"] = false
		if popups.open != null:
			pressed = {}
			return
	if hitstop > 0 and dlg.is_empty():
		hitstop -= dt
		pressed = {}
		return
	_clock(dt)
	if p.land > 0:
		p.land -= dt
	if menu.is_open:
		menu.step(dt)
		return
	update_presentation(dt)
	if not dlg.is_empty():
		if p.pose != null and p.pose["live"]:
			p.pose["t"] += dt
		dlg_input()
		pressed = {}
		return
	if stealth.update_lockpick(dt):
		pressed["use"] = false
	if pressed.get("inv") and run == null:
		menu.open()
		pressed = {}
		return
	if not in_combat and not finish_after and arts.choice_prompt():
		pressed = {}
		return
	if run == null and cinema.queued != null and cinema.cine == null and dlg.is_empty():
		var q = cinema.queued
		cinema.queued = null
		cinema.start(q)
	events.tick()
	if run != null:
		if arts.freeze != null:
			arts.thaw()
		pressed = {}
		cinema.script_step(dt)
		if p.kin:
			_barks(dt)
			cam_ease(dt)
			if p.pose != null:
				p.pose["t"] += dt
			return
		if not dlg.is_empty():
			return
	if wardrobe.locked():      # an action that takes the controls keeps them until it is done
		pressed = {}
		p.vx = 0.0
		p.vz = 0.0
		_barks(dt)
		cam_ease(dt)
		return
	_barks(dt)
	var L := key("left")
	var R := key("right")
	var U := key("up")
	var Dn := key("down")
	if pressed.get("use"):
		_use()
	if p.inv > 0:
		p.inv -= dt
	if p.dash_cd > 0:
		p.dash_cd -= dt
	if p.hurt_t > 0:
		p.hurt_t -= dt
	if not (arts.freeze != null and c.data["RULES"]["time_freeze"]["pauses_caster_cooldowns"]):
		var cd: Dictionary = chars[hero]["cds"]
		for k in cd:
			if cd[k] > 0:
				cd[k] = maxf(0.0, cd[k] - dt)
	_disabled_input()
	if pressed.get("attack") and p.hurt_t <= 0 and p.dash == null and p.cast == null:
		if p.atk == null:
			combat.start_attack(0)
		else:
			p.atk["queued"] = true
	if pressed.get("dash"):
		combat.start_dash(R - L, Dn - U)
	if pressed.get("toggle") and not arts.toggles(hero).is_empty():
		arts.toggle(arts.toggles(hero)[0])
	for i in 6:
		if pressed.get("art%d" % (i + 1)):
			arts.use(i)
	if pressed.get("switch"):
		combat.switch_char()
	if pressed.get("ally"):
		var a = company.prompt()
		if a != null:
			company.act(a["id"])
	if company.switch_to != null:
		pressed = {}
		company.switch_route()
		return
	combat.update_attack(dt)
	arts.update_cast(dt)
	arts.update_hero(dt)
	arts.update_freeze(dt)
	if pressed.get("board") and hero == "alex" and room.data.get("skate") and not p.board and (not p.on or p.hurt_t > 0):
		pressed["board"] = false
	if pressed.get("board") and hero == "alex":
		p.board = not p.board
		board_fx = {"n": "board_set" if p.board else "board_off", "t0": t}
		if room.data.get("skate") and p.board:
			sk = {}
		say_toast("Board down. Hold a direction to push." if p.board else "Board up.", 1.4)
	_move(dt, L, R, U, Dn)
	if stealth.update_observer(dt):
		return
	_exits(R - L)          # taking an exit goes on with the new room's triggers in the same step
	if p.hp > 0 and arts.freeze == null:       # story triggers wait for time to resume
		_triggers()
		combat.update_encounter()
	if finish_after and dlg.is_empty():
		pressed = {}
		finish()
		return
	_vertical(dt)
	combat.update(dt)
	for n in npcs_here():
		if n.smoke and rnd() < dt * 1.6:
			fx.append({"x": n.x + (10 if n.face > 0 else -10), "z": n.z, "y": 44.0, "vx": (rnd() - 0.5) * 10, "vz": 0.0, "vy": 22.0, "t": 1.6, "smoke": true, "col": ""})
	for f in fx:
		f["t"] -= dt
		f["x"] += f["vx"] * dt
		f["z"] += f["vz"] * dt
		f["vy"] -= (0.0 if f.get("smoke") else 700.0) * dt
		f["y"] = maxf(0.0, f["y"] + f["vy"] * dt)
	fx = fx.filter(func(f): return f["t"] > 0)
	for q in pops:
		q["t"] -= dt
		q["y"] += 40 * dt
	pops = pops.filter(func(q): return q["t"] > 0)
	cam_ease(dt)
	pressed = {}


## The Maintenance Room's first magick: hold utility to focus, let go to reach. The page keys it on the level's own flags.
func _first_magick() -> bool:
	var q = room.data.get("first_magick")
	if not q:
		return false
	if run != null or not dlg.is_empty():
		focus_t = null
		return false
	if not RB.yes(flags.get("mr_coached")) or RB.yes(flags.get("mr_awakened")):
		return false
	if keys.get("utility"):
		if focus_t == null:
			focus_t = t
		pressed["utility"] = false
		p.pose = make_pose(q["focus_pose"])
	elif focus_t != null:
		focus_t = null
		p.pose = null
		pressed["utility"] = false
		run_effects([{"cinematic": q["release"]}])
	return false


func _clock(dt: float) -> void:
	t += dt
	if toast["t"] > 0:
		toast["t"] -= dt
	if banner > 0:
		banner -= dt
	if fade > 0:
		fade -= dt


## the strongest quake wins; a weaker one never cuts it short
func shake(a: float, sec: float) -> void:
	if a >= quake["a"] * (quake["t"] / quake["d"]):
		var d := maxf(0.05, sec)
		quake = {"a": a, "t": d, "d": d}


func update_presentation(dt: float) -> void:
	if pc_fade != null:
		var F = pc_fade
		F["t"] += dt
		var u: float = minf(1.0, F["t"] / F["dur"]) if F["dur"] > 0 else 1.0
		F["v"] = F["from"] + (F["to"] - F["from"]) * u * u * (3 - 2 * u)
		if u >= 1 and F["to"] <= 0:
			pc_fade = null
	perception.update(dt)
	_prop_moves(dt)
	wardrobe.tick(dt)


func set_fade(v) -> void:
	var o: Dictionary = v if v is Dictionary else {"to": v}
	var cur: float = pc_fade["v"] if pc_fade != null else 0.0
	var to := clampf(nn(o.get("to"), 1.0), 0.0, 1.0)
	var dur := maxf(0.0, nn(o.get("duration"), 0.0))
	pc_fade = {"from": cur, "to": to, "dur": dur, "t": 0.0, "v": cur if dur > 0 else to, "col": o["color"] if o.get("color") else "#000000"}


func _disabled_input() -> void:
	var hints: Array = nn(LV.get("controlHints"), [])
	for i in hints.size():
		var hint: Dictionary = hints[i]
		var blocked: Array = hint["actions"].filter(func(a): return pressed.get(a) and dis.has(a))
		if blocked.is_empty():
			continue
		var k := "control_hint_%d" % i
		if not hint.get("once") or not seen.get(k):
			seen[k] = 1
			say_toast(hint["text"], hint["duration"])
		for a in blocked:
			pressed[a] = false
		if blocked.has("board"):
			p.board = false
	if dis.has("offense"):
		for k in ["attack", "toggle", "art1", "art2", "art3", "art4", "art5", "art6"]:
			if pressed.get(k):
				pressed[k] = false
				if not seen.get("offTip"):
					seen["offTip"] = 1
					say_toast("Not this time. No fighting.", 1.8)
	if not dis.is_empty():
		for k in ["attack", "dash", "board"]:
			if pressed.get(k) and dis.has(k):
				pressed[k] = false
				if not seen.get("disTip"):
					seen["disTip"] = 1
					say_toast("No need for that in here.", 1.8)


func _move(dt: float, L: int, R: int, U: int, Dn: int) -> void:
	var ax: float = run["ax"] if run != null else float(R - L)
	var az: float = run["az"] if run != null else float(Dn - U)
	var m := sqrt(ax * ax + az * az)
	if m == 0.0:
		m = 1.0
	ax /= m
	az /= m
	var SK = room.data.get("skate") if p.board else null
	var acc := minf(1.0, dt * (14.0 if p.on else 6.0))
	var sp: float = (320.0 if p.board else 210.0) * arts.move_speed() * (0.15 if (p.atk != null or p.cast != null) and p.on else 1.0) * (0.88 if drunk else 1.0)
	if drunk:
		var th := 0.34 * sin(t * 1.3) + 0.18 * sin(t * 3.7)
		if ax or az:
			var co := cos(th)
			var s_ := sin(th)
			var ax2 := ax * co - az * s_
			az = ax * s_ + az * co
			ax = ax2
		acc *= 0.5
		st_t -= dt
		if st_t <= 0 and p.on:
			st_t = 5 + rnd() * 5
			p.lurch = {"t": 0.32, "vx": (-1 if rnd() < 0.5 else 1) * 170.0, "vz": (rnd() - 0.5) * 110}
			var barks = LV.get("drunkBarks")
			if barks and rnd() < 0.6:
				say_toast(barks[int(floor(rnd() * barks.size()))], 1.2)
	if p.dash != null:
		p.vx = p.dash["vx"]
		p.vz = p.dash["vz"]
		p.dash["t"] -= dt
		p.dash["inv"] -= dt
		if p.dash["t"] <= 0:
			p.dash = null
			p.vx *= 0.4
			p.vz *= 0.4
	elif p.lunge != null:
		p.vx = 0.0 if p.lunge["held"] else p.lunge["vx"]
		p.vz = 0.0
	elif p.channel != null or p.tp != null or watchers.hold != null:
		p.vx = 0.0
		p.vz = 0.0
	elif p.hurt_t > 0:
		p.vx = p.kbx
		p.vz = p.kbz
		p.kbx *= pow(0.02, dt)
		p.kbz *= pow(0.02, dt)
	elif SK:
		_skate(SK, dt, sgn(run["ax"]) if run != null else R - L, sgn(run["az"]) if run != null else Dn - U)
	else:
		p.vx += (ax * sp - p.vx) * acc
		p.vz += (az * sp * 0.7 - p.vz) * acc
		if ax and p.atk == null and p.cast == null:
			p.face = 1 if ax > 0 else -1
		if p.lurch != null:
			p.vx += (p.lurch["vx"] - p.vx) * 0.25
			p.vz += (p.lurch["vz"] - p.vz) * 0.25
			p.lurch["t"] -= dt
			if p.lurch["t"] <= 0:
				p.lurch = null
	# x, then z. Skate rooms take sub-steps of at most 3 px so a fast board never tunnels.
	var n := maxi(1, ceili(maxf(absf(p.vx), absf(p.vz)) * dt / 3)) if SK else 1
	var sd := dt / n
	for i in n:
		var d := p.vx * sd
		if d:
			var b := blocker(p.x + d, p.z, p.y)
			if b == null:
				p.x += d
			elif b.prop != null and b.prop.data.get("strength") and p.y < 1:
				utilities.push(b, true, d, sd)
			elif SK:
				_skate_hit(SK)
			else:
				p.vx = 0.0
		d = p.vz * sd
		if d:
			var b := blocker(p.x, p.z + d, p.y)
			if b == null:
				p.z += d
			elif b.prop != null and b.prop.data.get("strength") and p.y < 1:
				utilities.push(b, false, d, sd)
			else:
				p.vz = 0.0
	p.z = maxf(room.zr[0], minf(room.zr[1], p.z))
	p.x = maxf(14.0, p.x)
	p.x = minf(room.w - 14, p.x)


func _vertical(dt: float) -> void:
	var SK = room.data.get("skate") if p.board else null
	if pressed.get("jump") and p.on and p.atk == null and p.cast == null and p.hurt_t <= 0:
		p.vy = SK["ollie_v"] * K if SK and SK.get("ollie_v") else 540.0
		p.on = false
		audio.emit("jump", p)
	var prev := p.y
	if SK:
		var g := 1900.0 + (2600.0 if not key("jump") and p.vy > 200 else 0.0)
		p.y += p.vy * dt - 0.5 * g * dt * dt
		p.vy = maxf(p.vy - g * dt, -900.0)
	else:
		if not key("jump") and p.vy > 200:
			p.vy -= 2600 * dt
		p.vy = maxf(p.vy - 1900 * dt, -900.0)
		p.y += p.vy * dt
	var g := ground_at(p.x, p.z, prev)
	if p.y <= g:
		if not p.on and p.vy < -250:
			p.land = 0.12
			audio.emit("land", p)
		p.y = g
		p.vy = 0.0
		p.on = true
	elif p.y > g + 0.5:
		p.on = false
	var spd := sqrt(p.vx * p.vx + p.vz * p.vz)
	if p.on and spd > 20:
		p.anim += dt * spd * 0.05
	if p.pose != null:
		p.pose["t"] += dt
		if not (p.pose["hold"] and run != null) and (spd > 20 or not p.on or p.atk != null or p.cast != null or (dlg.is_empty() and p.pose["t"] > 4)):
			p.pose = null


# skateboard model (design/rules/skateboard-movement.md)
func _skate(q: Dictionary, dt: float, ix: int, iz: int) -> void:
	if sk.is_empty():
		sk = {"ph": 0.0, "push": false, "brake": false}
	var v := maxf(0.0, p.vx * p.face)
	var top := jx(q["max_speed"])
	sk["push"] = false
	sk["brake"] = false
	if p.on:
		if ix and ix == p.face:
			sk["push"] = true
			if sk["ph"] == 0 or fmod(sk["ph"], 1.0) + dt / q["push_period"] >= 1:
				audio.emit("board", p)
			sk["ph"] += dt / q["push_period"]
			if fmod(sk["ph"], 1.0) < q["push_kick"]:
				v += jx(q["push_accel"]) * dt
		elif ix and ix == -p.face:
			if v > jx(q["turn_speed"]):
				sk["brake"] = true
				v = maxf(0.0, v - jx(q["brake"]) * dt)
			else:
				p.face = ix
				v = 0.0
				sk["ph"] = 0.0
		if not sk["push"]:
			sk["ph"] = 0.0
		if not sk["brake"]:
			v = maxf(0.0, v - (jx(q["coast_drag"]) + q["drag_k"] * v) * dt)
		if sk["push"] and v > top:
			v = maxf(top, v - jx(q["brake"]) * dt)
	else:
		v *= exp(-nn(q.get("air_drag"), 0.0) * dt)
	p.vx = v * p.face
	var lim := minf(jx(q["steer_max"]), jx(q["steer_min"]) + q["steer_ratio"] * v)
	var resp: float = q["steer_resp"] if p.on else q["steer_resp"] * q["air_steer"]
	p.vz += (iz * lim - p.vz) * (1 - exp(-resp * dt))


func _skate_hit(q: Dictionary) -> void:
	var v := absf(p.vx)
	var sg := sgn(p.vx) if p.vx else p.face
	p.vx = 0.0
	if p.hurt_t > 0 or v < q["bump_speed"] * K:
		return
	bails += 1
	var bl: Array = nn(q.get("bail_barks"), [])
	if v < q["wipe_speed"] * K:
		p.hurt_t = q["stumble_s"]
		p.kbx = -sg * v * 0.25
		p.kbz = 0.0
		if not sk.is_empty():
			sk["ph"] = 0.0
		if not bl.is_empty() and bails % 2:
			queue_bark(hero, bl[(bails >> 1) % bl.size()])
	else:
		p.hurt_t = q["wipe_s"]
		p.kbx = -sg * minf(160.0, v * 0.45)
		p.kbz = 0.0
		p.board = false
		wipes += 1
		queue_bark(hero, bl[wipes % bl.size()] if not bl.is_empty() else "Ow.")
		say_toast("{key:board}: board back down", 2.2)


# ------------------------------------------------------------------ exits, triggers, interaction
func exit_locked(ex: Dictionary) -> bool:
	return (enc != null and enc["room"] == rk and enc["d"].get("lock_room", true) != false) or (ex.get("locked_if") != null and cond(ex["locked_if"]))


func _locked_bark(ex: Dictionary) -> void:
	if lb_t > 0:
		return
	lb_t = 2.2
	audio.emit("door_locked")
	var missing: Array = nn(ex.get("locked_bark_missing"), []).filter(func(q): return not flags.get(q["flag"])).map(func(q): return q["label"])
	var s: String
	if not missing.is_empty():
		s = "Still to complete: " + ", ".join(missing) + "."
	elif ex.get("locked_bark"):
		s = ex["locked_bark"]
	else:
		s = "Not while that thing is loose." if enc != null else "Not yet."
	if bcur != null and bcur["s"] == s:
		bcur["t"] = maxf(bcur["t"], 1.4)
	elif bcur == null:
		bcur = {"who": hero, "s": s, "t": 1.8 if missing.is_empty() else 4.0}


func _take_exit(ex: Dictionary) -> void:
	var R: E.Room = rooms.get(ex.get("to_room"))
	if R == null or not R.spawns.has(ex.get("to_spawn")):
		return
	var keep = {"vx": p.vx, "vz": p.vz, "z": p.z, "board": p.board, "sk": sk} if ex.get("keep_motion") else null
	fade = 0.25 if keep else 0.5
	if not keep:
		audio.emit("door")
	enter_at(ex["to_room"], R.spawns[ex["to_spawn"]])
	if keep:
		p.vx = keep["vx"]
		p.vz = keep["vz"]
		p.z = maxf(room.zr[0], minf(room.zr[1], keep["z"]))
		p.board = keep["board"] and not dis.has("board")
		sk = keep["sk"]
	snap_cam()


func _exits(dir: int) -> void:
	at_door = null
	if lb_t > 0:
		lb_t -= fdt
	for ex in room.exits:
		var a: Dictionary = ex["area"]
		var edge := -1 if a["x"] <= 0 else (1 if a["x"] + a["w"] >= room.jw else 0)
		if ex.get("kind") == "door":
			if in_area(a, 6.0):
				at_door = ex
				if edge and dir == edge and not ex.get("lockpick"):
					if exit_locked(ex):
						_locked_bark(ex)
					else:
						_take_exit(ex)
						return
			continue
		if not in_area(a):
			continue
		if exit_locked(ex):
			_locked_bark(ex)
			if edge > 0:
				p.x = minf(p.x, jx(a["x"] - 3))
			elif edge < 0:
				p.x = maxf(p.x, jx(a["x"] + a["w"] + 3))
			continue
		_take_exit(ex)
		return


func _triggers() -> void:
	at_inspect = null
	if run != null:
		return
	for tr in room.triggers:
		var q: Dictionary = tr["d"]
		if tr["fired"] and q.get("once") != false:
			continue
		var ins := in_area(q["area"])
		if q.get("until_ready"):
			var ok := cond(q.get("if"))
			if not ok:
				tr["inside"] = false
			if not ok or not dlg.is_empty() or cinema.cine != null or enc != null or finish_after:
				continue
			if q.get("on") != "interact" and room.enemies.any(func(e): return e.dead and e.dead_t < 0.9):      # a scene waits for the last man to finish falling
				continue
		if q.get("on") == "interact":
			if ins and cond(q.get("if")):
				at_inspect = tr
			tr["inside"] = ins
			continue
		if q.get("grounded") and not p.on:
			continue
		if ins and not tr["inside"] and cond(q.get("if")) and not (q.get("once") == false and tr["cd_t"] > t):
			tr["fired"] = true
			if q.get("once") == false:
				tr["cd_t"] = t + 4
			run_effects(q.get("effects"), tr)
		tr["inside"] = ins


func near(x: float, z: float) -> bool:
	return absf(p.x - x) < 42 and absf(p.z - z) < (44 if z < 20 else 30) and p.y < 40


func near_npc(n: E.Npc) -> bool:
	return absf(p.x - n.x) < 46 and absf(p.z - n.z) < (40 if n.sit else 26) and p.y < 40 and n.follow == null


func npcs_here() -> Array:
	return room.npcs.filter(func(n): return (n.cond == null or cond(n.cond)) and not n.cine_hid)


func _use_door(door: Dictionary) -> void:
	if not in_area(door["area"], 6.0):
		return
	if not exit_locked(door):
		_take_exit(door)
		return
	if not door.get("lockpick") or not utilities.apply("lockpick", door):
		_locked_bark(door)


func _fire(tr: Dictionary) -> void:
	tr["fired"] = true
	run_effects(tr["d"].get("effects"), tr)


func _use() -> void:
	if stealth.lock != null:
		return
	talk_npc = null
	if at_inspect != null and at_inspect["d"].get("label") and in_area(at_inspect["d"]["area"]) and cond(at_inspect["d"].get("if")):
		_fire(at_inspect)
		return
	if at_door != null and at_door.get("label") and in_area(at_door["area"], 6.0):
		_use_door(at_door)
		return
	for n in npcs_here():
		if not near_npc(n) or n.id == stealth.guard_id():
			continue
		if not n.sit:
			n.face = 1 if p.x > n.x else -1
		if utilities.refuses(n):
			dlg.append({"who": n.name, "s": "Stay out of my head. We have nothing to discuss."})
			return
		talk_npc = n
		if events.npc(n.id):
			return
		if n.cinematic and c.data["CINE"].has(n.cinematic) and cinema.start(n.cinematic):
			return
		if n.tree:
			talk_tree(n.tree)
		elif n.barks:
			n.bub = {"s": n.barks[n.talks % n.barks.size()], "t": 2.8}
			n.talks += 1
		else:
			dlg.append({"who": n.name, "s": n.lines[n.talks % n.lines.size()]})
			n.talks += 1
		return
	if utilities.examine():
		return
	if at_inspect != null:
		_fire(at_inspect)
		return
	if at_door != null:
		_use_door(at_door)
		return
	for o in room.things:
		if not near(o["x"], o["z"]):
			continue
		if o["k"] in ["note", "sign"]:
			for s in nn(o.get("text"), []):
				dlg.append({"who": "", "s": s})
		if o.get("destinations"):
			dlg.append({"who": "", "s": o["prompt"], "sel": 0, "ch": o["destinations"].map(func(d): return {"text": d["label"], "next": null, "action": true, "go": d})})
		elif o["k"] in ["stairs", "door", "hatch", "ladder"]:
			_go(o)
		return


func _go(o: Dictionary) -> void:
	var at: Dictionary = rooms[o["to"]].spawns[o["spawn"]]
	fade = 0.5
	audio.emit("door")
	p.x = at["x"]
	p.z = at["z"]
	p.y = 0.0
	p.vx = 0.0
	p.vz = 0.0
	p.board = false
	_enter(o["to"])
	p.vy = 0.0
	p.on = true
	p.lurch = null
	snap_cam()
	if o.get("say"):
		say_toast(o["say"], 1.6)


# ------------------------------------------------------------------ barks, wandering NPCs, followers


## {key:<action>} in authored text with the usual keys; the HUD says what the player has chosen
func key_text(s) -> String:
	var out := str(s)
	for k in c.data["KEYNAME"]:
		out = out.replace("{key:%s}" % k, c.data["KEYNAME"][k][0])
	return out


func queue_bark(who, s) -> void:
	bq.append({"who": who, "s": str(s)})
	if bq.size() > 3:
		bq.pop_front()


func _barks(dt: float) -> void:
	_followers(dt)
	if bcur != null:
		bcur["t"] -= dt
		if bcur["t"] <= 0:
			bcur = null
	if bcur == null and not bq.is_empty():
		bcur = bq.pop_front()
		bcur["t"] = 1.3 + utf16_len(key_text(bcur["s"])) * 0.042
	for n in npcs_here():
		if n.bub != null:
			n.bub["t"] -= dt
			if n.bub["t"] <= 0:
				n.bub = null
		if n.wr:
			n.walking = false
			if not (near_npc(n) or (not dlg.is_empty() and dlg[0]["who"] == n.name)):
				n.w_t -= dt
				if n.w_t <= 0:
					var dx: float = n.home + n.dir * n.wr - n.x
					if absf(dx) < 2:
						n.dir = -n.dir
						n.w_t = 1.5 + rnd() * 2
					else:
						n.x += sgn(dx) * minf(absf(dx), 36 * dt)
						n.face = sgn(dx)
						n.walking = true
		if n.barks and not n.barked and absf(p.x - n.x) < 110 and absf(p.z - n.z) < 90:
			n.barked = true
			n.bub = {"s": n.barks[0], "t": 2.8}
			n.talks = 1


static func utf16_len(s: String) -> int:
	var n := s.length()
	for i in s.length():
		if s.unicode_at(i) > 0xFFFF:
			n += 1
	return n


func _place_followers() -> void:
	var lx := FW + 4
	var hx := room.w - FW - 4
	for n in room.npcs:
		if n.follow == null:
			continue
		var s := -1 if p.x < room.w / 2 else 1
		n.x = maxf(lx, minf(hx, p.x + s * jx(nn(n.follow.get("gap"), 24.0))))
		n.z = maxf(room.zr[0], minf(room.zr[1], p.z + nn(n.follow.get("dy"), 0.0) * K))
		n.face = -s
		n.follow_on = false
		n.walking = false
		n.running = false


func _followers(dt: float) -> void:
	for n in npcs_here():
		var F = n.follow
		if F == null or company.support_spec(n.id) != null:
			continue
		var gp := jx(nn(F.get("gap"), 24.0))
		var post = F.get("hold") if enc != null else null
		var dx: float = p.x - n.x
		var side := -1 if dx >= 0 else 1
		var tx: float = jx(post["x"]) if post else (p.x + side * gp if absf(dx) > gp else n.x)
		var tz: float = maxf(room.zr[0], minf(room.zr[1], jz(post["y"]) if post else p.z + nn(F.get("dy"), 0.0) * K))
		var ex: float = tx - n.x
		var ez: float = tz - n.z
		var d := sqrt(ex * ex + ez * ez)
		if d > (2 if n.follow_on else 14):
			n.follow_on = true
		else:
			n.follow_on = false
			n.walking = false
			n.running = false
			if not post and absf(dx) > 4:
				n.face = 1 if dx > 0 else -1
			elif post and post.get("face"):
				n.face = -1 if post["face"] == "left" else 1
			continue
		var v := minf(jx(nn(F.get("speed"), 190.0)), maxf(60.0, d * 5))
		var st := minf(d, v * dt)
		var nx: float = n.x + ex / d * st
		var nz: float = n.z + ez / d * st
		var left := d > jx(nn(F.get("leash"), 130.0))
		if left or blocker(nx, n.z, 0.0) == null:
			n.x = nx
		if left or blocker(n.x, nz, 0.0) == null:
			n.z = nz
		if absf(ex) > 1.5:
			n.face = 1 if ex > 0 else -1
		n.walking = true
		n.running = v > 150


# ------------------------------------------------------------------ prop motion (script / cinematic step prop_move)
func prop(id) -> E.Prop:
	for P in room.props:
		if P.id == id and id != null:
			return P
	return null


func npc_data(n: E.Npc) -> Dictionary:
	return n.data


func npc(id) -> E.Npc:
	for n in room.npcs:
		if n.id == id:
			return n
	return null


func prop_move(P: E.Prop, v: Dictionary) -> void:
	P.hid = false
	var s = v.get("from")
	if s:
		var z0 := P.zf
		if s.get("x") != null:
			P.cx = jx(s["x"])
		if s.get("y") != null:
			P.zf = jz(s["y"]) + 4
		if s.get("h") != null:
			P.elev = s["h"] * K
		if P.scale != 1.0 and P.layer != "wall":
			P.wy += P.zf - z0
	P.mv = {"t": 0.0, "d": v["t"] if v.get("t") else 1.0, "from": [P.cx, P.zf, P.elev],
		"to": [jx(v["x"]) if v.get("x") != null else P.cx, jz(v["y"]) + 4 if v.get("y") != null else P.zf, v["h"] * K if v.get("h") != null else P.elev],
		"ease": v.get("ease"), "arc": nn(v.get("arc"), 0.0) * K, "spin": nn(v.get("spin"), 0.0), "fade": v.get("fade_from"), "hide": RB.yes(nn(v.get("hide"), false))}


func _prop_moves(dt: float) -> void:
	for P in room.props:
		var m = P.mv
		if m == null:
			continue
		m["t"] += dt
		var u: float = minf(1.0, m["t"] / m["d"])
		var e: float = u * u if m["ease"] == "fall" else (1 - (1 - u) * (1 - u) if m["ease"] == "out" else u)
		var z0 := P.zf
		P.cx = m["from"][0] + (m["to"][0] - m["from"][0]) * u
		P.zf = m["from"][1] + (m["to"][1] - m["from"][1]) * u
		if P.scale != 1.0 and P.layer != "wall":
			P.wy += P.zf - z0
		P.elev = m["from"][2] + (m["to"][2] - m["from"][2]) * e + sin(u * PI) * m["arc"]
		P.rot = m["spin"] * u * PI * 2
		P.alpha = maxf(0.0, 1 - (u - m["fade"]) / (1 - m["fade"])) if m["fade"] != null and u > m["fade"] else 1.0
		if u >= 1:
			P.mv = null
			if m["hide"]:
				P.hid = true


# ------------------------------------------------------------------ conditions and effects (design/rules/content-format.md)
func cond(q) -> bool:
	if q == null or not (q is Dictionary) or q.is_empty():
		return true
	var k: String = q.keys()[0]
	var v = q[k]
	match k:
		"flag": return RB.yes(flags.get(v))
		"not_flag": return not RB.yes(flags.get(v))
		"marks_gte": return marks >= v
		"marks_lt": return marks < v
		"inventory_empty": return inv.is_empty() == RB.yes(v)
		"has_item": return inv.any(func(i): return i["id"] == v)
		"not_item": return not inv.any(func(i): return i["id"] == v)
		"in_party": return party.has(v)
		"hero": return v.has(hero) if v is Array else hero == v
		"all": return v.all(cond)
		"any": return v.any(cond)
		"not": return not cond(v)
		"quest", "objective": return quests.cond(k, v)
		"encounter": return encounters.cond(v, encounter_data())
		"status": return ailments.has(v)
		"relation": return allegiance.relation(v)
		"follower": return Company.Rules.cond(v, company.list, company.leader())
		"route": return Company.Routes.cond(company.routes, v)
		"suppressed": return terrain.suppressed() == RB.yes(v)
		"in_mist": return (terrain.mist_at(p.x, p.z) != null) == RB.yes(v)
		"clues_gte": return objectives.found(v["investigation"]).size() >= v["n"]
		"sanity_lte": return combat.is_warlock(hero) and chars[hero]["sanity"] <= v
	gap("condition", k)
	return false


func encounter_data() -> Dictionary:
	return c.encounters(level)


func run_effects(list, src = null) -> void:
	if list == null:
		return
	for ef in list:
		var k: String = ef.keys()[0]
		_effect(k, ef[k], src)


func _effect(k: String, v, src) -> void:
	match k:
		"set_flag":
			flags[v] = 1
			combat.sync_story_grants()
			events.hook("flag", {"flag": v})
		"clear_flag":
			flags.erase(v)
			events.hook("flag", {"flag": v, "clear": true})
		"quest":
			quests.effect(v)
		"encounter":
			encounters.effect(v, encounter_data())
		"status":
			ailments.effect(v)
		"allegiance":
			allegiance.effect(v)
		"clue":
			objectives.clue(v)
		"sanity":
			arts.sanity_change(hero, v)
		"transfer_marks":
			marks += v
		"add_marks":
			marks += v
			earned += v
			say_toast("+%s marks" % num(v), 2.2)
		"xp":
			say_toast("+%s XP" % num(v), 2.2)
			combat.grant_xp(v)
		"bark":
			if v.get("now"):
				bq = []
				bcur = null
			queue_bark(v.get("speaker"), v["text"])
		"checkpoint":
			var q = cinema.cine["p0"] if cinema.cine != null else {"x": p.x, "z": p.z}
			cp = {"room": cinema.cine["room"] if cinema.cine != null else rk, "x": q["x"], "z": q["z"]}
			if room.painting != null:
				cp["layout"] = "painted"
			stealth.checkpoint()
			save_game()
		"start_encounter":
			combat.start_encounter(v, src)
		"lead":
			combat.set_lead(v)
		"start_dialogue":
			talk_tree(v)
		"give_item":
			var id = v["id"] if v is Dictionary else v
			var o: Dictionary = v if v is Dictionary else {}
			var it: Dictionary = c.data["ITEMS"].get(id, {})
			add_item(id, nn(o.get("name"), it.get("name", id)), nn(o.get("desc"), it.get("description", "")), o.get("reward"))
		"take_item":
			var id = v["id"] if v is Dictionary else v
			inv = inv.filter(func(i): return i["id"] != id)
		"anim":
			if not v.get("target") or v["target"] == hero:
				p.pose = {"n": v["name"], "t": 0.0, "once": RB.yes(nn(v.get("once"), false)), "live": RB.yes(nn(v.get("live"), false)), "hold": p.pose != null and p.pose["hold"]}
		"end_level":
			finish_after = true
			if v is String:
				next_level = v
		"script":
			run = {"q": v.duplicate(), "cur": null, "t": 0.0, "ax": 0.0, "az": 0.0, "started": false, "dt": 0.0}
		"cinematic":
			cinema.start(v)
		"npc_anim":
			var n := npc(v["id"])
			if n:
				n.anim = v["anim"]
				n.anim_t = t
		"enemy_anim":
			for e in room.enemies:
				if e.id != null and e.id == v["id"]:
					e.act = {"anim": v["anim"], "frame": v.get("frame")} if v.get("anim") else null
					break
		"hero_place":
			p.x = jx(v["x"])
			p.z = jz(v["y"])
			p.y = 0.0
			p.vx = 0.0
			p.vz = 0.0
			p.vy = 0.0
			if v.get("face"):
				p.face = -1 if v["face"] == "left" else 1
			if v.has("pose"):
				p.pose = make_pose(v["pose"]) if v["pose"] else null
		"phone":
			phone = null
			if v:
				phone = v.duplicate()
				phone["t0"] = t
		"closeup":
			var q = {"sprite": v} if v is String else v
			closeup = null
			if q and q.get("sprite"):
				closeup = q.duplicate()
				closeup["at"] = entering
				closeup["t0"] = t
		"prop_anim":
			var P := prop(v["id"])
			if P and P.anims:
				P.anim_name = v["anim"]
				P.anim_t = t
		"objective":
			goal = v if v else null                  # "": nothing in particular any more
			if v:
				say_toast("Goal: " + str(v), 3.2)
			events.hook("objective")
		"board":
			var on: bool = v is bool and v or v is String and v == "on"
			if on != p.board:
				board_fx = {"n": "board_set" if on else "board_off", "t0": t}
			p.board = on
			if p.board:
				dis.erase("board")
		"fade":
			set_fade(v)
		"perception":
			perception.cue(v)
		"perception_clear":
			perception.clear(v)
		"intrusion":
			perception.intrusion(v)
		"lighting":
			perception.lighting(v)
		"ward":
			terrain.effect(v)
		"mist_command":
			terrain.command(v)
		"follower":
			company.effect(v)
		"ally_action":
			company.act(v)
		"route":
			company.route(v)
		"catch_up":
			company.catch_up(v)
		"memory":
			popups.remember(v)
		"devour":
			arts.devour(v)
		"drill":
			foresight.start(v)
		"blindfold":
			foresight.blind = RB.yes(v)
		"background_speed":
			var o: Dictionary = v if v is Dictionary else {"target": v}
			scene_speed = {"target": nn(o.get("target"), 0.0), "dur": nn(o.get("duration"), 0.0), "linear": o.get("ease") == "linear", "t0": t}
		"event":
			events.queue(v)
		"sparks":
			var n: int = int(v["n"]) if v.get("n") else 6
			var sp: float = v["spread"] if v.get("spread") else 0.35
			for i in n:
				var a := (rnd() - 0.5) * 260 * sp
				var b := (rnd() - 0.5) * 80 * sp
				var u := rnd() * 220 * sp + 20
				var l := 0.18 + rnd() * 0.28
				fx.append({"x": jx(v["x"]), "z": jz(v["y"]), "y": nn(v.get("h"), 0.0) * K, "vx": a, "vz": b, "vy": u, "t": l, "sm": true,
					"col": v["color"] if v.get("color") else ("#ffe08a" if rnd() < 0.5 else "#ffffff")})
		"appearance", "prefetch_appearance", "expression", "action", "stop_action", "attach", "detach", "paired_action", "end_paired_action":
			wardrobe.effect(k, v)
		"music", "ambience", "sfx", "volume":
			audio.command(k, v, "room")
		_:
			gap("effect", k)


static func make_pose(v, hold := false) -> Dictionary:
	var o: Dictionary = v if v is Dictionary else {"name": v}
	return {"n": o["name"], "t": 0.0, "hold": hold, "once": RB.yes(nn(o.get("once"), false)), "live": RB.yes(nn(o.get("live"), false))}


static func num(v) -> String:
	return str(int(v)) if float(v) == floorf(v) else str(v)


func add_item(id, name, desc, reward = null) -> void:
	for i in inv:
		if i["id"] == id:
			if reward:
				if i.get("rewards", []).has(reward):
					return
				i["qty"] = i.get("qty", 1) + 1
				i["rewards"] = i.get("rewards", []) + [reward]
			else:
				i["name"] = name
				i["desc"] = desc
			say_toast("Got: %s  ({key:inv} for menu)" % name, 2.2)
			audio.emit("item")
			events.hook("item", {"item": id})
			return
	var it := {"id": id, "name": name, "desc": desc}
	if reward:
		it["rewards"] = [reward]
	inv.append(it)
	audio.emit("item")
	say_toast("Got: %s  ({key:inv} for menu)" % name, 2.2)
	events.hook("item", {"item": id})


# ------------------------------------------------------------------ dialogue
func hero_name() -> String:
	return c.data["CHARS"].get(hero, {}).get("name", hero)


func fmt(s: String) -> String:
	if s.contains("{marks}"):
		s = s.replace("{marks}", num(marks) + " marks")
	if s.contains("{inventory}"):
		s = s.replace("{inventory}", ", ".join(inv.map(func(i): return i["name"])))
	return s


func talk_tree(id: String) -> void:
	var J = c.data["dialogue"].get(id)
	if J == null:
		gap("dialogue", id)
		return
	for e in J["entry"]:
		if cond(e.get("if")):
			enter_node(id, e["node"])
			return


func enter_node(id: String, n: String) -> void:
	var ct = cinema.cine["talk"] if cinema.cine != null else null
	if ct != null and ct["until"] == n and ct["tree"] == id:
		ct["reached"] = true
		return
	events.hook("dialogue_node", {"dialogue": id, "node": n})
	var J: Dictionary = c.data["dialogue"][id]
	var nd: Dictionary = J["nodes"][n]
	entering = [id, n]
	run_effects(nd.get("effects"))
	entering = null
	var lines := []
	var spk: Dictionary = J["speakers"]
	for line in nn(nd.get("lines"), []):
		var o: Dictionary = line if line is Dictionary else {"speaker": nd.get("speaker"), "text": line}
		var s = o.get("speaker")
		var q: Dictionary = nn(spk.get(s), {})
		var txt: String = o["text"]
		if s == "narrator":
			txt = txt.trim_prefix("*").trim_suffix("*")
		var pc = null
		if s != "narrator" and q.get("portrait") != false:
			pc = nn(q.get("character"), s)
			if pc == "narrator":
				pc = null
		var expr = o.get("expression") if line is Dictionary else null
		if not expr:
			expr = nd.get("expression") if nd.get("expression") else q.get("expression")
		var it := {"who": "" if s == "narrator" else str(nn(q.get("name"), nn(s, ""))), "s": fmt(txt), "pc": pc, "pe": expr, "tree": id, "node": n, "li": lines.size() + 1}
		if q.get("voice"):
			it["voice"] = q["voice"]
		for k in ["sfx", "voice_line"]:      # heard when the line appears
			if o.get(k):
				it[k] = o[k]
		lines.append(it)
	if lines.is_empty():
		lines.append({"who": "", "s": "...", "tree": id, "node": n, "li": 1})
	var last: Dictionary = lines[-1]
	if nd.get("choices"):
		last["ch"] = []
		for q in nd["choices"]:
			if not cond(q.get("if")):
				continue
			var tx: String = q["text"]
			var act := tx.length() > 1 and tx.begins_with("*") and tx.ends_with("*")
			last["ch"].append({"text": tx.substr(1, tx.length() - 2) if act else tx, "next": null if q.get("next") == "@end" else q.get("next"), "action": act, "effects": q.get("effects")})
		last["sel"] = 0
	elif nd.get("next") and nd["next"] != "@end":
		last["next"] = [id, nd["next"]]
	_offer_charm(last, id)
	dlg.append_array(lines)


## Tulio's extra answer at the end of whatever the person is saying; one try each
func _offer_charm(last: Dictionary, id: String) -> void:
	var n = talk_npc
	if n == null or hero != "tulio" or n.tree != id or not n.data.get("charm") or utilities.has("charm_attempted", n.id) or not near_npc(n):
		return
	if last.get("ch") == null:
		last["ch"] = [{"text": "Goodbye.", "next": null, "action": true}]
		last["sel"] = 0
	last["ch"].append({"text": "Charm: " + (n.data["charm"]["label"] if n.data["charm"].get("label") else "Tell me more."), "next": null, "action": true, "call": func(): utilities.apply("charm", n)})


func dlg_input() -> void:
	var d: Dictionary = dlg[0]
	if d.get("ch") != null:
		var n: int = d["ch"].size()
		if pressed.get("up"):
			d["sel"] = (d["sel"] + n - 1) % n
		if pressed.get("down"):
			d["sel"] = (d["sel"] + 1) % n
		var pick = pressed.get("pick")
		if pick != null and pick < n:
			d["sel"] = pick
		if pressed.get("use") or pressed.get("jump") or pick != null:
			var q: Dictionary = d["ch"][d["sel"]]
			dlg.pop_front()
			if q.get("go"):
				_go(q["go"])
			if q.get("effects"):
				run_effects(q["effects"])
			if q.get("call"):
				q["call"].call()
			if not q["action"]:
				dlg.append({"who": hero_name(), "s": q["text"], "pc": hero})
			if q["next"]:
				enter_node(d["tree"], q["next"])
	elif pressed.get("use") or pressed.get("jump"):
		dlg_next()
	dlg_ended()


func dlg_next() -> void:
	if dlg.is_empty():
		return
	var d: Dictionary = dlg.pop_front()
	if d.get("next"):
		enter_node(d["next"][0], d["next"][1])


func dlg_ended() -> void:
	if not dlg.is_empty():
		return
	talk_npc = null
	if finish_after and cinema.cine == null:
		finish()


# ------------------------------------------------------------------ hand-over, save and load (same save document as the page)
func respawn(msg: String) -> void:
	p.x = p.spawn["x"]
	p.z = p.spawn["z"]
	p.y = p.spawn["y"]
	p.vx = 0.0
	p.vz = 0.0
	p.vy = 0.0
	p.on = true
	p.atk = null
	p.dash = null
	p.hurt_t = 0.0
	say_toast(msg, 1.8)


func finish() -> void:
	var nx = next_level
	if nx and c.data["levels"].has(nx):
		var black: bool = pc_fade != null and pc_fade["v"] >= 0.99
		var from := level
		if LV.get("freshNext"):
			start_level(nx, null, from)
		else:
			chars[hero]["hp"] = p.hp
			var carry := {"hp": p.hp, "inv": inv, "marks": marks, "earned": earned, "flags": flags, "seen": seen, "from": from, "from_key": LV["key"],
				"chars": chars, "roster": roster, "rosters": rosters, "hero": hero, "allegiance": allegiance.story, "statuses": ailments.held(ailments.by_hero), "followers": company.save(), "routes": company.routes}
			carry.merge(wardrobe.saved())
			var LN: Dictionary = c.level_table(nx)
			var np: Array = nn(LN.get("party"), [hero])
			if not np.has(hero):
				hero = LN["hero"] if LN.get("hero") else np[0]
				var ch = chars.get(hero)
				carry["hp"] = ch["hp"] if ch and ch["hp"] != null else 1e9
			start_level(nx, carry, from)
		fade = 1.0
		pressed = {}
		save_game()
		if black:
			pc_fade = {"from": 1.0, "to": 0.0, "dur": 1.4, "t": 0.0, "v": 1.0, "col": "#000000"}
			fade = 0.0
		if cinema.queued != null and cinema.cine == null:
			var q = cinema.queued
			cinema.queued = null
			cinema.start(q)
		return
	running = false
	var end = LV.get("end")
	if end and end.get("completes"):
		flags[end["completes"]] = 1
		save_game()
	level_finished.emit(end)


## The completion card's Continue button (end.next).
func continue_card() -> bool:
	var end = LV.get("end")
	if running or not end or not end.get("next"):
		return false
	running = true
	keys = {}
	pressed = {}
	next_level = end["next"]
	finish()
	return true


func serialize() -> Dictionary:
	chars[hero]["hp"] = p.hp
	var o := {"save_version": c.data["CAMPAIGN"]["save_version"], "campaign": c.data["CAMPAIGN"]["id"], "level": level, "hero": hero, "party": party.duplicate(),
		"chars": chars.duplicate(true), "flags": flags.duplicate(), "marks": marks, "earned": earned, "inv": inv.duplicate(true), "seen": seen.duplicate(), "cp": cp.duplicate(), "goal": goal}
	if roster != nn(LV.get("roster"), "main"):
		o["roster"] = roster
	if not rosters.is_empty():
		o["rosters"] = rosters.duplicate(true)
	if not allegiance.story.is_empty():
		o["allegiance"] = allegiance.story.duplicate(true)
	var st: Dictionary = ailments.held(ailments.by_hero)
	if not st.is_empty():
		o["statuses"] = st
	if not company.list.is_empty():
		o["followers"] = company.save()
	if company.routes != null:
		o["routes"] = company.routes.duplicate(true)
	o.merge(wardrobe.saved())
	o.merge(audio.saved())
	return o


var autosave := false       ## the game turns this on; tests never touch the player's save


func save_game() -> bool:
	if not autosave or level.begins_with("test_"):
		return false
	var path: String = SAVE_PATH % c.data["CAMPAIGN"]["id"]
	var f := FileAccess.open(path + ".new", FileAccess.WRITE)      # whole first, then in place: a crash never leaves half a save
	if f == null or not f.store_string(JSON.stringify(serialize())):
		return false
	f.close()
	return DirAccess.rename_absolute(path + ".new", path) == OK


func read_save():
	var path: String = SAVE_PATH % c.data["CAMPAIGN"]["id"]
	return JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null


func load_game(sv) -> bool:
	if not (sv is Dictionary) or sv.get("save_version") != c.data["CAMPAIGN"]["save_version"] or not c.data["CHARS"].has(sv.get("hero")):
		return false
	hero = sv["hero"]
	var h = sv["chars"][hero]["hp"] if sv["chars"].has(hero) else null       # a lead whose route has not begun yet
	var ok := start_level(sv["level"], {"hp": h if h != null else 1e9, "inv": nn(sv.get("inv"), []), "marks": nn(sv.get("marks"), 0.0), "earned": nn(sv.get("earned"), 0.0),
		"flags": nn(sv.get("flags"), {}), "seen": nn(sv.get("seen"), {}), "chars": sv["chars"], "rosters": nn(sv.get("rosters"), {}), "allegiance": sv.get("allegiance"), "statuses": sv.get("statuses"), "followers": sv.get("followers"), "routes": sv.get("routes"), "appearance": sv.get("appearance"), "expressions": sv.get("expressions"), "audio": sv.get("audio"), "restore": true})
	if not ok:
		return false
	goal = sv.get("goal")
	if not nn(LV.get("party"), [hero]).has(hero):       # the story lead stays alone, as set_lead left it
		party = [hero]
	if sv.get("roster"):
		roster = sv["roster"]
	var q = sv.get("cp")
	if q and rooms.has(q["room"]):
		cp = q.duplicate()
		company.quiet = true
		if q["room"] != rk:
			_enter(q["room"])
		company.quiet = false
		company.sync()
		p.x = q["x"]
		p.z = q["z"]
		p.y = 0.0
		p.spawn = {"x": q["x"], "z": q["z"], "y": 0.0}
		_place_followers()
		snap_cam()
	stealth.checkpoint()
	return true
