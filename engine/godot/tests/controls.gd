extends SceneTree
## godot --headless --path engine/godot -s tests/controls.gd -- <repo root> <out.json>      the gamepad map of design/rules/gamepad.md

const Controls := preload("res://controls.gd")

var c := Controls.new()
var bad := []
var n := 0


func button(b: int, down := true, ui := false, near := false) -> Array:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = down
	return c.read(e, ui, func(): return near)


func axis(a: int, v: float) -> Array:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	return c.read(e, false, func(): return false)


func same(what: String, got, want) -> void:
	n += 1
	if str(got) != str(want):
		bad.append("%s: %s, expected %s" % [what, got, want])


func key(k: int, down := true, where := 0) -> Array:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = down
	return c.read(e, where, func(): return false)


func take(ev_button: int, down := true) -> Variant:
	var e := InputEventJoypadButton.new()
	e.button_index = ev_button
	e.pressed = down
	return c.capture(e)


func take_key(k: int) -> Variant:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = true
	return c.capture(e)


func talk_and_menus() -> void:
	c.release()
	var e := InputEventJoypadButton.new()
	e.button_index = JOY_BUTTON_A
	e.pressed = true
	same("A goes on in a talk", c.read(e, c.TALK, func(): return false), [["use", true]])
	e.pressed = false
	c.read(e, c.TALK, func(): return false)
	same("LB shows the next member in the menu", button(JOY_BUTTON_LEFT_SHOULDER, true, true), [["switch", true]])
	button(JOY_BUTTON_LEFT_SHOULDER, false, true)
	same("the pad's names", [c.name_of("art3"), c.name_of("use"), c.name_of("inv", true), c.words("{key:utility} · Repair")], ["RB + X", "A", "B", "RT · Repair"])
	same("a key", key(KEY_E), [["use", true]])
	same("the keys' names", [c.name_of("art3"), c.name_of("use"), c.name_of("dash"), c.words("Hold {key:utility}.")], ["3", "E", "Shift", "Hold U."])
	key(KEY_E, false)


## every action can be moved, nothing is ever left without a key or a button, and it all comes back from the settings file
func remapping() -> void:
	c.listen("attack")
	same("asking takes a key", [take_key(KEY_G), c.listening], ["Attack: G", ""])
	same("the new key attacks", key(KEY_G), [["attack", true]])
	same("changed while held, it still lets go", key(KEY_G, false), [["attack", false]])
	same("the old one does nothing", key(KEY_J), [])
	c.listen("dash")
	take_key(KEY_G)
	same("a key in use changes places", [key(KEY_G), key(KEY_SHIFT)], [[["dash", true]], [["attack", true]]])
	key(KEY_G, false)
	key(KEY_SHIFT, false)
	c.listen("jump")
	same("Esc leaves it", [take_key(KEY_ESCAPE), c.key_of("jump")], ["Left as it was.", [KEY_SPACE, KEY_Z, KEY_K]])
	c.listen("use")
	take_key(KEY_T)
	same("arrows, Enter and Esc always work in menus", [key(KEY_ENTER, true, 1), key(KEY_UP, true, 1), key(KEY_ESCAPE, true, 1)], [[["use", true]], [["up", true]], [["inv", true]]])
	for k in [KEY_ENTER, KEY_UP, KEY_ESCAPE]:
		key(k, false, 1)
	button(JOY_BUTTON_X)
	button(JOY_BUTTON_X, false)
	c.listen("art1")
	same("the button that opened it, let go, is not an answer", take(JOY_BUTTON_A, false), null)
	take(JOY_BUTTON_RIGHT_SHOULDER)
	same("an Art on the Arts button and the D-pad", take(JOY_BUTTON_DPAD_UP), "Art 1: RB + D-pad ↑")
	button(JOY_BUTTON_RIGHT_SHOULDER)
	same("it casts", button(JOY_BUTTON_DPAD_UP), [["art1", true]])
	button(JOY_BUTTON_DPAD_UP, false)
	button(JOY_BUTTON_RIGHT_SHOULDER, false)
	same("alone, the D-pad still moves", button(JOY_BUTTON_DPAD_UP), [["up", true]])
	button(JOY_BUTTON_DPAD_UP, false)
	c.listen("art2")
	take(JOY_BUTTON_LEFT_STICK)
	same("an Art on a button of its own", [button(JOY_BUTTON_LEFT_STICK), c.button_of("sense")], [[["art2", true]], "mod+b"])
	button(JOY_BUTTON_LEFT_STICK, false)
	c.listen("arts")
	take(JOY_BUTTON_LEFT_SHOULDER)
	button(JOY_BUTTON_LEFT_SHOULDER)
	same("another Arts button", [button(JOY_BUTTON_X), c.button_of("switch"), c.name_of("art3")], [[["art3", true]], "rb", "LB + X"])
	button(JOY_BUTTON_X, false)
	button(JOY_BUTTON_LEFT_SHOULDER, false)
	c.listen("arts")
	same("Start leaves it", [take(JOY_BUTTON_START), c.button_of("arts")], ["Left as it was.", "lb"])
	var f := ConfigFile.new()
	c.save(f)
	var d := Controls.new()
	d.restore(f)
	same("the settings file brings it back", [d.keys.hash() == c.keys.hash() or d.key_of("use") == [KEY_T], d.key_of("dash"), d.button_of("art1"), d.button_of("arts"), d.button_of("switch")], [true, [KEY_G], "mod+up", "lb", "rb"])
	for q in c.ACTIONS:
		n += 1
		if q[2] and c.key_of(q[0]).is_empty() or q[3] and c.button_of(q[0]) == "":
			bad.append("%s was left without a key or a button" % q[0])
	f.set_value("buttons", "jump", "nonsense")
	d.restore(f)
	same("a damaged file falls back to the usual", d.button_of("jump"), "a")
	c.reset()
	same("all back to usual", [c.key_of("attack"), c.button_of("art1")], [[KEY_J, KEY_F], "mod+a"])


func _init() -> void:
	same("A jumps", button(JOY_BUTTON_A), [["jump", true]])
	same("A released", button(JOY_BUTTON_A, false), [["jump", false]])
	same("A uses what is near", button(JOY_BUTTON_A, true, false, true), [["use", true]])
	same("the release keeps the first meaning", button(JOY_BUTTON_A, false), [["use", false]])
	same("the right stick calls an ally", button(JOY_BUTTON_RIGHT_STICK), [["ally", true]])
	button(JOY_BUTTON_RIGHT_STICK, false)
	same("the left stick sweeps for minds", button(JOY_BUTTON_LEFT_STICK), [["sense", true]])
	button(JOY_BUTTON_LEFT_STICK, false)
	same("a popup reads A as use", button(JOY_BUTTON_A, true, true), [["use", true]])
	button(JOY_BUTTON_A, false, true)
	same("X attacks", button(JOY_BUTTON_X), [["attack", true]])
	button(JOY_BUTTON_X, false)
	button(JOY_BUTTON_RIGHT_SHOULDER)
	same("RB + X is Art 3", button(JOY_BUTTON_X), [["art3", true]])
	button(JOY_BUTTON_X, false)
	same("RB + RT is Art 6", axis(JOY_AXIS_TRIGGER_RIGHT, 0.9), [["art6", true]])
	axis(JOY_AXIS_TRIGGER_RIGHT, 0.0)
	button(JOY_BUTTON_RIGHT_SHOULDER, false)
	same("B closes a menu", button(JOY_BUTTON_B, true, true), [["inv", true]])
	same("stick inside the dead zone", axis(JOY_AXIS_LEFT_X, 0.2), [])
	same("stick right", axis(JOY_AXIS_LEFT_X, 0.8), [["right", true, "stick"]])
	same("stick right and down", axis(JOY_AXIS_LEFT_Y, 0.8), [["down", true, "stick"]])
	same("trigger half way does nothing", axis(JOY_AXIS_TRIGGER_LEFT, 0.4), [])
	axis(JOY_AXIS_LEFT_X, 0.0)
	axis(JOY_AXIS_LEFT_Y, 0.0)
	talk_and_menus()
	remapping()
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
