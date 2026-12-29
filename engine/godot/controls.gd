extends RefCounted
## Keyboard and gamepad to the game's logical actions (design/rules/gamepad.md). A button's action is fixed when it goes down and
## kept until it is released, so a change of context while it is held never fires a second action.

const KEYS := {KEY_LEFT: "left", KEY_A: "left", KEY_RIGHT: "right", KEY_D: "right", KEY_UP: "up", KEY_W: "up", KEY_DOWN: "down", KEY_S: "down",
	KEY_SPACE: "jump", KEY_Z: "jump", KEY_K: "jump", KEY_E: "use", KEY_X: "use", KEY_ENTER: "use", KEY_B: "board", KEY_I: "inv", KEY_TAB: "inv", KEY_ESCAPE: "inv",
	KEY_J: "attack", KEY_F: "attack", KEY_SHIFT: "dash", KEY_L: "dash", KEY_Q: "toggle", KEY_U: "utility", KEY_C: "switch", KEY_R: "ally", KEY_V: "sense",
	KEY_1: "art1", KEY_2: "art2", KEY_3: "art3", KEY_4: "art4", KEY_5: "art5", KEY_6: "art6"}
const WORLD := {JOY_BUTTON_A: "jump", JOY_BUTTON_B: "dash", JOY_BUTTON_X: "attack", JOY_BUTTON_Y: "use", JOY_BUTTON_LEFT_SHOULDER: "switch", JOY_BUTTON_BACK: "toggle", JOY_BUTTON_START: "inv", JOY_BUTTON_RIGHT_STICK: "ally", JOY_BUTTON_LEFT_STICK: "sense", "lt": "board", "rt": "utility"}
const ARTS := {JOY_BUTTON_A: "art1", JOY_BUTTON_B: "art2", JOY_BUTTON_X: "art3", JOY_BUTTON_Y: "art4", "lt": "art5", "rt": "art6"}      # with RB held
const UI := {JOY_BUTTON_A: "use", JOY_BUTTON_B: "inv", JOY_BUTTON_X: "attack", JOY_BUTTON_Y: "jump"}
const DPAD := {JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down"}
const DEAD := 0.35

var pad := false             ## the pad was used last: hints name its buttons
var rb := false
var bound := {}
var trig := {}
var axis := Vector2.ZERO
var stick := {}
var rumble := true


## [[action, down], ...] for one event. ui: a menu is open or the title shows; near: something can be used here (A uses it)
func read(ev: InputEvent, ui: bool, near: Callable) -> Array:
	if ev is InputEventKey:
		if ev.echo or not KEYS.has(ev.keycode):
			return []
		pad = false
		return [[KEYS[ev.keycode], ev.pressed]]
	if ev is InputEventJoypadButton:
		pad = true
		if ev.button_index == JOY_BUTTON_RIGHT_SHOULDER:
			rb = ev.pressed
			return []
		if DPAD.has(ev.button_index):
			return [[DPAD[ev.button_index], ev.pressed]]
		return _button(ev.button_index, ev.pressed, ui, near)
	if ev is InputEventJoypadMotion:
		if ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
			var k := "lt" if ev.axis == JOY_AXIS_TRIGGER_LEFT else "rt"
			var on: bool = ev.axis_value > 0.5
			if trig.get(k, false) == on:
				return []
			trig[k] = on
			pad = pad or on
			return _button(k, on, ui, near)
		if ev.axis == JOY_AXIS_LEFT_X:
			axis.x = ev.axis_value
		elif ev.axis == JOY_AXIS_LEFT_Y:
			axis.y = ev.axis_value
		else:
			return []
		return _stick()
	return []


func _button(b, down: bool, ui: bool, near: Callable) -> Array:
	if not down:
		var was = bound.get(b)
		bound.erase(b)
		return [[was, false]] if was else []
	var a = null
	if ui and UI.has(b):
		a = UI[b]
	elif rb and not ui and ARTS.has(b):
		a = ARTS[b]
	elif is_same(b, JOY_BUTTON_A) and not ui and near.call():
		a = "use"
	else:
		a = WORLD.get(b)
	if a == null:
		return []
	bound[b] = a
	return [[a, true]]


func _stick() -> Array:           # eight directions, with hysteresis
	var m := axis.length()
	var now := {}
	if m > (DEAD * 0.75 if stick.values().has(true) else DEAD):
		pad = true
		now = {"right": axis.x > 0.38 * m, "left": axis.x < -0.38 * m, "down": axis.y > 0.38 * m, "up": axis.y < -0.38 * m}
	var out := []
	for k in ["left", "right", "up", "down"]:
		if now.get(k, false) != stick.get(k, false):
			out.append([k, now.get(k, false), "stick"])
	stick = now
	return out


func release() -> void:
	bound = {}
	stick = {}
	axis = Vector2.ZERO
	trig = {}
	rb = false


func shake(strength: float, seconds: float) -> void:
	if rumble and pad:
		for id in Input.get_connected_joypads():
			Input.start_joy_vibration(id, strength * 0.6, strength, seconds)
