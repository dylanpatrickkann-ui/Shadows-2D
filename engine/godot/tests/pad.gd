extends SceneTree
## godot --headless --path engine/godot -s tests/pad.gd -- <repo root> <out.json>
## The real main scene with a controller and nothing else: every Art of every lead, toggles, utility, talk, the menu with its tabs, and
## moving an Art to another button in the tab "Controls".

var main
var w
var bad := []
var n := 0


func ok(what: String, good: bool, got = null) -> void:
	n += 1
	if not good:
		bad.append("%s: %s" % [what, got])


func press(b, down := true) -> void:
	var e: InputEvent
	if b is String:
		e = InputEventJoypadMotion.new()
		e.axis = JOY_AXIS_TRIGGER_LEFT if b == "lt" else JOY_AXIS_TRIGGER_RIGHT
		e.axis_value = 1.0 if down else 0.0
	else:
		e = InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = down
	main._input(e)


func tap(b, steps := 1) -> void:
	press(b)
	for i in steps:
		w.step(1.0 / 30)
	press(b, false)
	w.step(1.0 / 30)


func quiet() -> void:          # nothing of a cast is left
	for i in 200:
		w.step(1.0 / 30)
		w.p.hp = w.stat["max_hp"]
		if not w.arts.busy() and w.p.atk == null and w.p.dash == null:
			break
	var q: Dictionary = w.chars[w.hero]
	q["cds"] = {}
	q["mana"] = 1000.0
	q["sanity"] = 100.0


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child.call_deferred(main)
	await main.ready
	main.set_process(false)
	main.settings_file = "user://settings_of_a_test.cfg"
	main.controls.reset()
	w = main.world
	w.autosave = false
	const FACE := [JOY_BUTTON_A, JOY_BUTTON_B, JOY_BUTTON_X, JOY_BUTTON_Y, "lt", "rt"]
	var AB: Dictionary = w.c.data["ABILITIES"]
	ok("the title takes the controller", main.menu and main.title.rows.size() > 0)
	main.menu = false
	for who in ["evan", "alex", "sophetia"]:
		w.arts.freeze = null
		w.hero = who
		w.start_level("test_enemy_ai")
		w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "act1_complete": 1}, true)
		w.run = null
		w.dlg = []
		w.cinema.reset()
		ok("%s is in control" % who, w.hero == who, w.hero)
		var q: Dictionary = w.chars[who]
		q["pending"] = 0
		var mine: Array = AB.keys().filter(func(a): return w.arts.owns(AB[a], who) and AB[a]["kind"] == "active")
		q["learned"] = mine + AB.keys().filter(func(a): return w.arts.owns(AB[a], who) and AB[a]["kind"] == "toggle")
		for at in range(0, mine.size(), 6):
			q["loadout"] = range(6).map(func(i): return mine[at + i] if at + i < mine.size() else null)
			for i in 6:
				if q["loadout"][i] == null:
					continue
				quiet()
				press(JOY_BUTTON_RIGHT_SHOULDER)
				press(FACE[i])
				ok("%s, RB + button %d" % [who, i + 1], w.pressed.get("art%d" % (i + 1), false), w.pressed)
				w.step(1.0 / 30)
				var began: bool = w.p.cast != null and w.p.cast["aid"] == q["loadout"][i] or q["cds"].get(q["loadout"][i], 0.0) > 0
				var why: String = w.toast["s"] if w.toast["t"] > 0 else ""
				ok("%s casts %s" % [who, q["loadout"][i]], began or why in ["No target in range.", "Can't hold the moment.", "Nothing to bind."], why)
				press(FACE[i], false)
				press(JOY_BUTTON_RIGHT_SHOULDER, false)
		quiet()
		if not w.arts.toggles(who).is_empty():
			tap(JOY_BUTTON_BACK)
			ok("%s toggles" % who, not q["toggles"].is_empty(), q["toggles"])
	quiet()
	# the menu: open, all tabs, the Controls tab, a new button, close
	w.in_combat = false
	tap(JOY_BUTTON_START)
	ok("Start opens the menu", w.menu.is_open)
	var seen := []
	for i in 12:
		if not w.menu.is_open or seen.has(w.menu.tab):
			break
		seen.append(w.menu.tab)
		tap(JOY_BUTTON_DPAD_RIGHT)
	ok("every tab is reached", seen.size() == w.menu.tabs().size(), seen)
	while w.menu.tab != "controls":
		tap(JOY_BUTTON_DPAD_RIGHT)
	for i in 40:
		if w.menu.rows()[w.menu.index(w.menu.rows())]["label"] == "Art 1":
			break
		tap(JOY_BUTTON_DPAD_DOWN)
	tap(JOY_BUTTON_A)
	ok("A asks for a new button", main.controls.listening == "art1", main.controls.listening)
	tap(JOY_BUTTON_RIGHT_STICK)
	ok("the right stick is Art 1 now", main.controls.button_of("art1") == "rs" and main.controls.button_of("ally") == "mod+a", main.controls.buttons)
	ok("the menu is still open", w.menu.is_open)
	tap(JOY_BUTTON_X)
	ok("X puts it back", main.controls.button_of("art1") == "mod+a" and main.controls.button_of("ally") == "rs", main.controls.buttons)
	tap(JOY_BUTTON_B)
	ok("B closes the menu", not w.menu.is_open)
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
