extends Node2D
## Boot, clock and input. Everything a level contains comes from data/content.json; this scene is the only one in the project.
##
##   godot --path engine/godot                          New Game or Continue
##   godot --path engine/godot -- --level haven_morning  start one level (any id of the bundle)
##   godot --path engine/godot -- --level haven_morning --cinematic cine_hm_intervene   preview one cinematic in its room
##   ... --watch                                         start again whenever data/content.json is rebuilt (Studio preview:
##                                                      save in the Studio, python tools/godot/watch.py exports, this reloads)

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const KEYS := {KEY_LEFT: "left", KEY_A: "left", KEY_RIGHT: "right", KEY_D: "right", KEY_UP: "up", KEY_W: "up", KEY_DOWN: "down", KEY_S: "down",
	KEY_SPACE: "jump", KEY_Z: "jump", KEY_K: "jump", KEY_E: "use", KEY_X: "use", KEY_ENTER: "use", KEY_B: "board", KEY_I: "inv", KEY_TAB: "inv", KEY_ESCAPE: "inv",
	KEY_J: "attack", KEY_F: "attack", KEY_SHIFT: "dash", KEY_L: "dash", KEY_Q: "toggle", KEY_U: "utility", KEY_C: "switch"}
const PAD := {JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_A: "jump",
	JOY_BUTTON_X: "attack", JOY_BUTTON_B: "dash", JOY_BUTTON_Y: "use", JOY_BUTTON_START: "inv", JOY_BUTTON_LEFT_SHOULDER: "utility", JOY_BUTTON_RIGHT_SHOULDER: "switch"}

var world
var assets
var stage
var hud
var card = null
var menu := false
var stick := {}
var watch := -1.0            ## seconds until the bundle is looked at again; < 0 = off
var stamp := 0
var longest_step := 0.033    ## the page's own limit on one step


func _ready() -> void:
	if OS.has_feature("template"):      # a build: masters, fonts and artwork travel in one file beside the program
		var here := OS.get_executable_path().get_base_dir()
		for d in [here, here.path_join("../Resources")]:
			if FileAccess.file_exists(d.path_join("content.pck")):
				ProjectSettings.load_resource_pack(d.path_join("content.pck"), false)
	var c := Content.new()
	if not c.load_bundle():
		get_tree().quit(2)
		return
	world = World.new(c)
	world.autosave = true
	assets = Assets.new(c)
	var logical := Node2D.new()     # 960 x 544 logical pixels on a 1920 x 1088 canvas (design/rules/render-scale.md)
	logical.scale = Vector2(2, 2)
	add_child(logical)
	stage = Stage.new()
	logical.add_child(stage)
	stage.setup(world, assets)
	hud = Hud.new()
	logical.add_child(hud)
	hud.setup(world, assets)
	world.level_finished.connect(func(end): card = end if end else {"title": "End", "text": ""})
	if OS.get_cmdline_user_args().has("--watch"):
		watch = 1.0
		stamp = FileAccess.get_modified_time("res://data/content.json")
	menu = not _from_arguments()


func _from_arguments() -> bool:
	var a := OS.get_cmdline_user_args()
	if a.has("--smoke"):           # build check: draw one level, save the window, leave with 1 if anything was missing
		_smoke(a[a.find("--smoke") + 1])
	var i := a.find("--level")
	if i < 0:
		return false
	world.autosave = false         # previews never touch the player's save
	world.hero = world.c.level_table(a[i + 1]).get("party", ["evan"])[0]
	world.start_level(a[i + 1])
	var j := a.find("--cinematic")
	if j >= 0:
		var id: String = a[j + 1]
		var J: Dictionary = world.c.data["CINE"][id]
		world.dlg = []
		world.run = null
		world.pc_fade = null
		world.enter_at(J["room"], world.rooms[J["room"]].spawns.values()[0])
		world.cinema.queued = null
		world.cinema.start(id)
	return true


func _reload() -> void:
	var now := FileAccess.get_modified_time("res://data/content.json")
	if now == stamp:
		return
	stamp = now
	if world.c.load_bundle():
		world.c.frame_index = {}
		world.c.ai_cache = {}
		card = null
		print("content reloaded")
		_from_arguments()


func _smoke(file: String) -> void:
	await get_tree().create_timer(3.0).timeout
	get_viewport().get_texture().get_image().save_png(file)
	get_tree().quit(1 if world.room == null or not assets.missing.is_empty() else 0)


func _process(delta: float) -> void:
	if world == null or world.room == null:
		queue_redraw()
		return
	if watch >= 0:
		watch -= delta
		if watch < 0:
			watch = 1.0
			_reload()
	if world.running:
		world.step(minf(longest_step, delta))
		if world.running:
			world.after_step()
		_dissolve()
	stage.render()
	hud.queue_redraw()
	queue_redraw()


func _dissolve() -> void:   # the outgoing shot is on screen when the transition asks for its picture
	var X = world.cinema.cx
	if X != null and X["snap"] and not X.has("shot"):
		X["shot"] = true
		hud.snapshot = ImageTexture.create_from_image(get_viewport().get_texture().get_image())


func _input(ev: InputEvent) -> void:
	var k = null
	var down := false
	if ev is InputEventKey and not ev.echo:
		k = KEYS.get(ev.keycode)
		down = ev.pressed
	elif ev is InputEventJoypadButton:
		k = PAD.get(ev.button_index)
		down = ev.pressed
	elif ev is InputEventJoypadMotion and ev.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var q: Array = ["left", "right"] if ev.axis == JOY_AXIS_LEFT_X else ["up", "down"]
		for i in 2:
			var on: bool = ev.axis_value * (1 if i else -1) > 0.35
			if stick.get(q[i], false) != on:
				stick[q[i]] = on
				world.press(q[i], on)
		return
	if k == null:
		return
	if menu:
		if down and k == "use":
			menu = false
			world.start_level(world.c.data["CAMPAIGN"]["levels"][0])
		elif down and k == "switch" and world.load_game(world.read_save()):
			menu = false
		return
	if card != null:
		if down and k == "use" and card.get("next"):
			card = null
			world.continue_card()
		return
	world.press(k, down)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and world != null:
		world.keys = {}
		world.pressed = {}


func _exit_tree() -> void:
	if world != null:
		world.dispose()


func _draw() -> void:   # title and end card: placeholders, the page's are HTML
	if hud == null or not (menu or card != null):
		return
	z_index = 10
	draw_rect(Rect2(0, 0, 1920, 1088), Color(0.05, 0.035, 0.07, 1.0 if menu else 0.9))
	var L := ["SHADOWS 2D", "Godot experiment", "", "E   New Game", "C   Continue" if world.read_save() else ""] if menu else [str(card.get("title", "")), str(card.get("text", "")), "", "E   Continue" if card.get("next") else ""]
	for i in L.size():
		var f: Font = hud.fonts["o7" if i == 0 else "b4"]
		var s := 72 if i == 0 else 34
		draw_multiline_string(f, Vector2(260, 400 + i * 70), L[i], HORIZONTAL_ALIGNMENT_CENTER, 1400, s, -1, Color("#efe6dc"))
