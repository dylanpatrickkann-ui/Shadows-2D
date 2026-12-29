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


func same(what: String, got: Array, want: Array) -> void:
	n += 1
	if str(got) != str(want):
		bad.append("%s: %s, expected %s" % [what, got, want])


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
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
