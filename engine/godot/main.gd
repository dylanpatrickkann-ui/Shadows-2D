extends Node2D
## Boot, clock, window, title and settings. Everything a level contains comes from data/content.json; this is the only scene.
##
##   godot --path engine/godot                          title screen
##   godot --path engine/godot -- --level haven_morning  start one level (any id of the bundle)
##   godot --path engine/godot -- --level haven_morning --cinematic cine_hm_intervene   preview one cinematic in its room
##   ... --room <id>                                     in that room
##   ... --watch                                         carry on with the new content whenever the bundle is written again
##   ... --bundle <file>                                 another bundle than data/content.json (the Studio's: tools/godot/preview.py)

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Overlay := preload("res://view/overlay.gd")
const Hud := preload("res://view/hud.gd")
const MenuView := preload("res://view/menu.gd")
const Title := preload("res://view/title.gd")
const Speaker := preload("res://view/speaker.gd")
const Controls := preload("res://controls.gd")
const SETTINGS := "user://settings.cfg"

var world
var assets
var stage
var overlay
var speaker
var hud
var menu_view
var title
var logical: Node2D
var controls := Controls.new()
var card = null
var menu := false            ## the title screen shows
var watch := -1.0            ## seconds until the bundle is looked at again; < 0 = off
var stamp := 0
var bundle := "res://data/content.json"
var longest_step := 0.033    ## the page's own limit on one step
var hurt := 0.0
var meter: Label = null     ## F10: frame times, for the hardware check
var times := PackedFloat32Array()


func _ready() -> void:
	if OS.has_feature("template"):      # a build: masters, fonts and artwork travel in one file beside the program
		var here := OS.get_executable_path().get_base_dir()
		for d in [here, here.path_join("../Resources")]:
			if FileAccess.file_exists(d.path_join("content.pck")):
				ProjectSettings.load_resource_pack(d.path_join("content.pck"), false)
	var c := Content.new()
	var a := OS.get_cmdline_user_args()
	if a.has("--bundle"):
		bundle = a[a.find("--bundle") + 1]
	if not c.load_bundle(bundle):
		OS.alert("content.pck is missing or damaged. Verify the game's files and start it again.", "Shadows 2D")
		get_tree().quit(2)
		return
	world = World.new(c)
	world.autosave = true
	assets = Assets.new(c)
	logical = Node2D.new()     # 960 x 544 logical pixels on a 1920 x 1088 canvas (design/rules/render-scale.md)
	logical.scale = Vector2(2, 2)
	add_child(logical)
	for q in ["stage", "overlay", "hud"]:
		set(q, {"stage": Stage, "overlay": Overlay, "hud": Hud}[q].new())
		logical.add_child(get(q))
		get(q).setup(world, assets)
	menu_view = MenuView.new()
	logical.add_child(menu_view)
	menu_view.setup(world, hud, assets)
	title = Title.new()
	logical.add_child(title)
	title.setup(hud)
	for q in [stage, overlay, hud]:
		q.visible = false
	speaker = Speaker.new()
	add_child(speaker)
	speaker.setup(world, assets)
	world.level_finished.connect(_finished)
	_settings()
	var on := func(b): return "on" if b else "off"
	world.menu.system = [
		{"header": true, "label": "Game"},
		{"label": "Resume", "pick": func(): world.menu.is_open = false},
		{"label": "Return to title", "pick": _to_title, "detail": {"kind": "text", "text": "Your last checkpoint is kept. Continue starts from there."}},
		{"label": "Quit to desktop", "pick": func(): get_tree().quit(), "detail": {"kind": "text", "text": "Your last checkpoint is kept."}},
		{"header": true, "label": "Settings"},
		{"label": "Full screen", "right": func(): return on.call(_full()), "hint": "{use} change   F11", "pick": _toggle_full},
		{"label": "Screen distortion", "right": func(): return on.call(world.perception.distortion > 0), "hint": "{use} change", "pick": func():
			world.perception.distortion = 0.0 if world.perception.distortion > 0 else 1.0
			_store(), "detail": {"kind": "text", "text": "The picture sways when Sanity runs low. Turn this off if it is uncomfortable."}},
		_loud("Volume", "master"), _loud("Music", "music"), _loud("Ambience", "ambience"), _loud("Effects", "effects"), _loud("Voices", "dialogue"),
		{"label": "Controller vibration", "right": func(): return on.call(controls.rumble), "hint": "{use} change", "pick": func():
			controls.rumble = not controls.rumble
			_store()}]
	if OS.get_cmdline_user_args().has("--watch"):
		watch = 1.0
		stamp = FileAccess.get_modified_time(bundle)
	menu = not _from_arguments()
	if menu:
		_title_rows()


# ------------------------------------------------------------------ window and settings
func _loud(label: String, channel: String) -> Dictionary:
	var turn := func(d: int):
		speaker.volumes[channel] = posmod(roundi(speaker.volumes[channel] * 10) + d, 11) / 10.0
		_store()
	return {"label": label, "right": func(): return "%d%%" % roundi(speaker.volumes[channel] * 100), "hint": "{use} louder   {alt} quieter", "pick": turn.bind(1), "alt": turn.bind(-1)}


func _full() -> bool:
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]


func _toggle_full() -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if _full() else DisplayServer.WINDOW_MODE_FULLSCREEN)
	_store()


func _settings() -> void:
	var f := ConfigFile.new()
	f.load(SETTINGS)
	controls.rumble = f.get_value("input", "rumble", true)
	world.perception.distortion = f.get_value("picture", "distortion", 1.0)
	for c in speaker.volumes:
		speaker.volumes[c] = clampf(f.get_value("sound", c, speaker.volumes[c]), 0.0, 1.0)
	if not f.get_value("picture", "fullscreen", OS.has_feature("template")):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)


func _store() -> void:
	var f := ConfigFile.new()
	f.set_value("input", "rumble", controls.rumble)
	f.set_value("picture", "distortion", world.perception.distortion)
	f.set_value("picture", "fullscreen", _full())
	for c in speaker.volumes:
		f.set_value("sound", c, speaker.volumes[c])
	f.save(SETTINGS)


# ------------------------------------------------------------------ title and end card
func _title_rows() -> void:
	var rows := [["New Game", func():
		menu = false
		world.start_level(world.c.data["CAMPAIGN"]["levels"][0])]]
	if world.read_save():
		rows.push_front(["Continue", func(): menu = not world.load_game(world.read_save())])
	rows.append(["Quit", func(): get_tree().quit()])
	title.show_rows("CITY OF SHADOWS", "", rows)


func _to_title() -> void:
	world.menu.is_open = false
	world.running = false
	card = null
	menu = true
	_title_rows()


func _finished(end) -> void:
	card = end if end else {"title": "End", "text": ""}
	var rows := []
	if card.get("next"):
		rows.append(["Continue", func():
			card = null
			world.continue_card()])
	rows.append(["Return to title", _to_title])
	title.show_rows(str(card.get("title", "")), str(card.get("text", "")), rows)


# ------------------------------------------------------------------ command line
func _from_arguments() -> bool:
	var a := OS.get_cmdline_user_args()
	if a.has("--smoke"):           # build check: draw one level, save the window, leave with 1 if anything was missing
		_smoke(a[a.find("--smoke") + 1])
	var q = world.c.data.get("preview")          # the Studio says what to show inside its bundle
	if q == null:
		var arg := func(n): return a[a.find(n) + 1] if a.has(n) else null
		q = {"level": arg.call("--level"), "room": arg.call("--room"), "cinematic": arg.call("--cinematic")}
	if q["level"] == null:
		return false
	_preview(q)
	return true


## one room or cinematic, from its start; here: carry on at this place instead (the content changed under the player's feet)
func _preview(q: Dictionary, here = null) -> void:
	world.autosave = false         # previews never touch the player's save
	world.hero = world.c.level_table(q["level"]).get("party", ["evan"])[0]
	world.start_level(q["level"])
	if q.get("room") or q.get("cinematic") or here:
		world.dlg = []
		world.run = null
		world.pc_fade = null
		world.cinema.reset()
	if q.get("cinematic"):
		var id: String = q["cinematic"]
		world.enter_at(world.c.data["CINE"][id]["room"], world.rooms[world.c.data["CINE"][id]["room"]].spawns.values()[0])
		world.cinema.queued = null
		world.cinema.start(id)
	elif here and world.rooms.has(here["room"]):
		world.enter_at(here["room"], here)
		world.snap_cam()
		world.p.face = here["face"]
	elif q.get("room"):
		world.enter_at(q["room"], world.rooms[q["room"]].spawns.values()[0])
		world.snap_cam()


func _reload() -> void:
	var now := FileAccess.get_modified_time(bundle)
	if now == stamp:
		return
	var old = world.c.data.get("preview")
	if not world.c.load_bundle(bundle):
		return                       # half-written: looked at again in a second
	stamp = now
	world.c.frame_index = {}
	world.c.ai_cache = {}
	assets.fresh()
	card = null
	menu = false
	print("content reloaded")
	var q = world.c.data.get("preview")
	if q == null:
		_from_arguments()
		return
	var same: bool = old != null and old["level"] == q["level"] and old.get("room") == q.get("room") and not q.get("cinematic")
	_preview(q, {"room": world.rk, "x": world.p.x, "z": world.p.z, "face": world.p.face} if same else null)


func _smoke(file: String) -> void:
	await get_tree().create_timer(3.0).timeout
	get_viewport().get_texture().get_image().save_png(file)
	get_tree().quit(1 if world.room == null or not assets.missing.is_empty() else 0)


# ------------------------------------------------------------------ clock
func _process(delta: float) -> void:
	if world == null:
		return
	title.visible = menu or card != null
	if meter != null:
		_measure(delta)
	stage.visible = world.room != null
	hud.visible = stage.visible
	overlay.visible = overlay.visible and stage.visible
	speaker.update(delta, world.room != null and not menu)
	if world.room == null:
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
	if world.p.hurt_t > hurt:
		controls.shake(0.55, 0.16)
	hurt = world.p.hurt_t
	stage.render()
	overlay.render()
	hud.queue_redraw()
	menu_view.pad = controls.pad
	menu_view.render()


func _dissolve() -> void:   # the outgoing shot is on screen when the transition asks for its picture
	var X = world.cinema.cx
	if X != null and X["snap"] and not X.has("shot"):
		X["shot"] = true
		hud.snapshot = ImageTexture.create_from_image(get_viewport().get_texture().get_image())


func _measure(delta: float) -> void:
	times.append(delta * 1000)
	if times.size() < 300:
		return
	var L := Array(times)
	L.sort()
	times.clear()
	var s := 0.0
	for v in L:
		s += v
	meter.text = "%s\n%d fps   95%% of frames within %.1f ms   worst %.1f ms\n%d MB textures   %s / %s" % [RenderingServer.get_video_adapter_name(), roundi(300000 / s), L[285], L[299],
		roundi(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576), world.level, world.rk]
	print(meter.text.replace("\n", " | "))


func _toggle_meter() -> void:
	if meter != null:
		meter.queue_free()
		meter = null
		return
	meter = Label.new()
	meter.position = Vector2(30, 960)
	meter.add_theme_font_size_override("font_size", 26)
	meter.add_theme_constant_override("outline_size", 8)
	meter.text = "Measuring..."
	add_child(meter)


# ------------------------------------------------------------------ input
func _near() -> bool:       # A uses what is here; otherwise it jumps
	if world.p.board:
		return false
	return not world.dlg.is_empty() or world.at_door != null or world.at_inspect != null or world.npcs_here().any(world.near_npc)


func _input(ev: InputEvent) -> void:
	if world == null:
		return
	if ev is InputEventKey and ev.pressed and not ev.echo and (ev.keycode == KEY_F11 or (ev.keycode == KEY_ENTER and ev.alt_pressed)):
		_toggle_full()
		return
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_F10:
		_toggle_meter()
		return
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		var at: Vector2 = logical.get_global_transform_with_canvas().affine_inverse() * ev.position
		if menu or card != null:
			title.click(at)
		elif world.menu.is_open:
			menu_view.click(at)
		elif world.popups.open != null:
			hud.popups.click(at)
		return
	var ui: bool = menu or card != null or world.menu.is_open or world.popups.open != null
	for q in controls.read(ev, ui, _near):
		if menu or card != null:
			if q[1]:
				world.audio.emit("ui_pick" if q[0] in ["use", "jump"] else "ui_move")
				title.press(q[0])
			continue
		if q.size() > 2 and q[1] and world.last_tap["k"] == q[0]:      # the stick never double-tap dashes; the d-pad does, like the keys
			world.last_tap["k"] = ""
		world.press(q[0], q[1])


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and world != null:
		world.keys = {}
		world.pressed = {}
		controls.release()


func _exit_tree() -> void:
	if world != null:
		world.dispose()
