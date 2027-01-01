extends RefCounted
## Keyboard and gamepad to the game's logical actions (design/rules/gamepad.md). The player may put every action on another key or button
## (menu, tab "Controls"). A button's action is fixed when it goes down and kept until it is released, so a change of context while it is
## held never fires a second action.
##
## A pad button is written as a short name ("a", "lb", "rt", "up"); "mod+a" means: while the Arts button is held.

## [action, what the player reads, keys, pad button]. "arts" is the button that turns the others into Arts while it is held: pad only.
const ACTIONS := [
	["left", "Move left", [KEY_LEFT, KEY_A], ""], ["right", "Move right", [KEY_RIGHT, KEY_D], ""], ["up", "Move away", [KEY_UP, KEY_W], ""], ["down", "Move closer", [KEY_DOWN, KEY_S], ""],
	["jump", "Jump", [KEY_SPACE, KEY_Z, KEY_K], "a"], ["use", "Use, talk", [KEY_E, KEY_X, KEY_ENTER], "y"], ["attack", "Attack", [KEY_J, KEY_F], "x"], ["dash", "Dash", [KEY_SHIFT, KEY_L], "b"],
	["arts", "Arts (hold)", [], "rb"], ["art1", "Art 1", [KEY_1], "mod+a"], ["art2", "Art 2", [KEY_2], "mod+b"], ["art3", "Art 3", [KEY_3], "mod+x"], ["art4", "Art 4", [KEY_4], "mod+y"],
	["art5", "Art 5", [KEY_5], "mod+lt"], ["art6", "Art 6", [KEY_6], "mod+rt"], ["toggle", "Toggled Art", [KEY_Q], "back"], ["utility", "Utility", [KEY_U], "rt"],
	["switch", "Switch character", [KEY_C], "lb"], ["ally", "Call an ally", [KEY_R], "rs"], ["sense", "Sense (hold)", [KEY_V], "ls"], ["board", "Skateboard", [KEY_B], "lt"],
	["inv", "Menu", [KEY_I, KEY_TAB], "start"]]
const BUTTON := {JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_LEFT_SHOULDER: "lb", JOY_BUTTON_RIGHT_SHOULDER: "rb", JOY_BUTTON_BACK: "back", JOY_BUTTON_START: "start",
	JOY_BUTTON_LEFT_STICK: "ls", JOY_BUTTON_RIGHT_STICK: "rs", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down",
	JOY_BUTTON_MISC1: "misc", JOY_BUTTON_PADDLE1: "p1", JOY_BUTTON_PADDLE2: "p2", JOY_BUTTON_PADDLE3: "p3", JOY_BUTTON_PADDLE4: "p4", JOY_BUTTON_TOUCHPAD: "touch"}
## In menus, puzzles and talk these work whatever the player has chosen, so nobody can lock themselves out of this very screen.
const UI_PAD := {"a": "use", "b": "inv", "x": "attack", "y": "jump", "lb": "switch", "start": "inv"}
const UI_KEYS := {KEY_LEFT: "left", KEY_RIGHT: "right", KEY_UP: "up", KEY_DOWN: "down", KEY_ENTER: "use"}
const DPAD := ["left", "right", "up", "down"]
const RESERVED_KEYS := [KEY_ESCAPE, KEY_F10, KEY_F11]
## what is printed on the buttons: [Xbox, PlayStation, Nintendo]
const NAMES := {"a": ["A", "Cross", "B"], "b": ["B", "Circle", "A"], "x": ["X", "Square", "Y"], "y": ["Y", "Triangle", "X"], "lb": ["LB", "L1", "L"], "rb": ["RB", "R1", "R"], "lt": ["LT", "L2", "ZL"], "rt": ["RT", "R2", "ZR"],
	"back": ["View", "Create", "−"], "start": ["Menu", "Options", "+"], "ls": ["L stick", "L3", "L stick"], "rs": ["R stick", "R3", "R stick"], "left": ["D-pad ←", "D-pad ←", "D-pad ←"], "right": ["D-pad →", "D-pad →", "D-pad →"],
	"up": ["D-pad ↑", "D-pad ↑", "D-pad ↑"], "down": ["D-pad ↓", "D-pad ↓", "D-pad ↓"], "misc": ["Share", "Mute", "Capture"], "p1": ["Paddle 1", "Paddle 1", "Paddle 1"], "p2": ["Paddle 2", "Paddle 2", "Paddle 2"],
	"p3": ["Paddle 3", "Paddle 3", "Paddle 3"], "p4": ["Paddle 4", "Paddle 4", "Paddle 4"], "touch": ["Touchpad", "Touchpad", "Touchpad"]}
const SETS := ["Xbox", "PlayStation", "Nintendo"]
const KEY_SHORT := {KEY_SHIFT: "Shift", KEY_CTRL: "Ctrl", KEY_LEFT: "←", KEY_RIGHT: "→", KEY_UP: "↑", KEY_DOWN: "↓"}
enum {WORLD, MENU, TALK}

var pad := false             ## the pad was used last: hints name its buttons
var keys := {}               ## keycode -> action
var buttons := {}            ## pad button -> action
var dead := 0.35             ## how far the stick moves before anything happens
var names := -1              ## which buttons the hints show: an index of SETS, -1: what the pad says it is
var found := 0               ## the set of the pad that was used last
var listening := ""          ## the action that waits for its new key or button
var listen_pad := false
var wait := 0.0
var half := ""               ## while listening: the Arts button is down, a second button may follow
var mod := false             ## the Arts button is held
var bound := {}
var trig := {}
var axis := Vector2.ZERO
var stick := {}
var rumble := true


func _init() -> void:
	reset()


# ------------------------------------------------------------------ what is on which button
static func _row(action: String) -> Array:
	for q in ACTIONS:
		if q[0] == action:
			return q
	return []


func reset(only_pad = null) -> void:
	if only_pad != true:
		keys = {}
		for q in ACTIONS:
			for k in q[2]:
				keys[k] = q[0]
	if only_pad != false:
		buttons = {}
		for q in ACTIONS:
			if q[3]:
				buttons[q[3]] = q[0]


func key_of(action: String) -> Array:          ## its keys, the usual ones first
	var L := keys.keys().filter(func(k): return keys[k] == action)
	var usual: Array = _row(action)[2]
	L.sort_custom(func(a, b): return (usual.find(a) if usual.has(a) else 99) < (usual.find(b) if usual.has(b) else 99))
	return L


func button_of(action: String) -> String:
	for b in buttons:
		if buttons[b] == action:
			return b
	return ""


static func key_name(k: int) -> String:
	return KEY_SHORT[k] if KEY_SHORT.has(k) else OS.get_keycode_string(k)


func button_name(b: String) -> String:
	if b.begins_with("mod+"):
		return button_name(button_of("arts")) + " + " + button_name(b.trim_prefix("mod+"))
	return NAMES[b][names if names >= 0 else found] if NAMES.has(b) else "—"


## the name of the key or button that does it now. in_menu: where the fixed buttons of menus and talk apply
func name_of(action: String, in_menu := false) -> String:
	if not pad:
		if action == "move":
			return " ".join(["up", "left", "down", "right"].map(func(a): return key_name(key_of(a)[0]) if key_of(a) else "—")) if _moved() else "WASD or the arrow keys"
		var L := key_of(action)
		return key_name(L[0]) if L else ("Esc" if action == "inv" else "—")
	if action == "move":
		return "the left stick"
	if in_menu and UI_PAD.values().has(action):
		return button_name(UI_PAD.find_key(action))
	if action == "use" and not button_of("jump").begins_with("mod+"):      # the jump button uses what is near
		return button_name(button_of("jump"))
	return button_name(button_of(action))


func _moved() -> bool:
	return ["left", "right", "up", "down"].any(func(a): return not _row(a)[2].all(func(k): return keys.get(k) == a))


## "{key:attack}" in a text becomes the key or button of the moment
func words(s) -> String:
	var out := str(s)
	while out.contains("{key:"):
		var a := out.find("{key:")
		var b := out.find("}", a)
		if b < 0:
			break
		out = out.substr(0, a) + name_of(out.substr(a + 5, b - a - 5)) + out.substr(b + 1)
	return out


# ------------------------------------------------------------------ choosing another
func listen(action: String) -> void:
	listening = action
	listen_pad = pad
	half = ""
	wait = 6.0


func tick(dt: float) -> void:
	if listening:
		wait -= dt
		if wait <= 0:
			listening = ""


## An event while a new key is asked for. null: not for us (a release); "": taken, still waiting; otherwise what to tell the player.
func capture(ev: InputEvent) -> Variant:
	if ev is InputEventKey:
		if not ev.pressed or ev.echo:
			return null
		if ev.keycode == KEY_ESCAPE or listen_pad:
			listening = ""
			return "Left as it was."
		if RESERVED_KEYS.has(ev.keycode) or ev.keycode == KEY_NONE:
			return "%s is taken by the game." % key_name(ev.keycode)
		return _take_key(listening, ev.keycode)
	var b := ""
	var down := true
	if ev is InputEventJoypadButton:
		b = BUTTON.get(ev.button_index, "")
		down = ev.pressed
	elif ev is InputEventJoypadMotion and ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		b = "lt" if ev.axis == JOY_AXIS_TRIGGER_LEFT else "rt"
		down = ev.axis_value > 0.5
		if trig.get(b, false) == down:
			return ""
		trig[b] = down
	if b == "":
		return null
	if not listen_pad:
		return ""
	if not down:
		if b != half:                # the button that opened this, let go
			return null
		half = ""
		return _take_button(listening, b)
	if b == "start":
		listening = ""
		return "Left as it was."
	if b == button_of("arts") and listening != "arts":
		half = b                     # alone, or together with the next one
		return ""
	if half:
		half = ""
		return _take_button(listening, "mod+" + b)
	if DPAD.has(b):
		return "The D-pad moves. Hold %s to put something on it." % button_name(button_of("arts"))
	return _take_button(listening, b)


func _take_key(action: String, k: int) -> String:
	listening = ""
	var had := key_of(action)
	var other = keys.get(k)
	for q in had:
		keys.erase(q)
	keys[k] = action
	if other != null and other != action and key_of(other).is_empty() and had:      # nobody is left without a key
		keys[had[0]] = other
		return "%s: %s.   %s: %s." % [_row(action)[1], key_name(k), _row(other)[1], key_name(had[0])]
	return "%s: %s" % [_row(action)[1], key_name(k)]


func usual_keys(action: String) -> String:         ## its first usual key, swapping as ever; the others too where they are free
	var usual: Array = _row(action)[2]
	var said := _take_key(action, usual[0])
	for k in usual:
		if not keys.has(k):
			keys[k] = action
	return said


func _take_button(action: String, b: String) -> String:
	listening = ""
	var had := button_of(action)
	var other = buttons.get(b)
	if other == "arts" and action != "arts" and had.begins_with("mod+"):
		return "%s is the Arts button. Give Arts another one first." % button_name(b)
	buttons.erase(had)
	buttons[b] = action
	if other != null and other != action:
		buttons[had] = other
		return "%s: %s.   %s: %s." % [_row(action)[1], button_name(b), _row(other)[1], button_name(had)]
	return "%s: %s" % [_row(action)[1], button_name(b)]


# ------------------------------------------------------------------ settings file: only what differs from the usual
func save(f: ConfigFile) -> void:
	f.set_value("input", "rumble", rumble)
	f.set_value("input", "dead", dead)
	f.set_value("input", "names", names)
	for q in ACTIONS:
		var L := key_of(q[0])
		if L != q[2]:
			f.set_value("keys", q[0], L)
		if button_of(q[0]) != q[3]:
			f.set_value("buttons", q[0], button_of(q[0]))


func restore(f: ConfigFile) -> void:
	rumble = f.get_value("input", "rumble", true)
	dead = clampf(f.get_value("input", "dead", 0.35), 0.1, 0.7)
	names = clampi(f.get_value("input", "names", -1), -1, 2)
	reset()
	var K := {}
	var B := {}
	for q in ACTIONS:
		for k in f.get_value("keys", q[0], q[2]):
			if k is int and not K.has(k) and not RESERVED_KEYS.has(k):
				K[k] = q[0]
		var b = f.get_value("buttons", q[0], q[3])
		if b is String and b != "" and not B.has(b) and NAMES.has(b.trim_prefix("mod+")):
			B[b] = q[0]
	keys = K
	buttons = B
	for q in ACTIONS:                   # a damaged file never leaves an action without a way to do it
		if q[2] and key_of(q[0]).is_empty() or q[3] and button_of(q[0]) == "":
			reset()
			return


# ------------------------------------------------------------------ events
## [[action, down], ...] for one event. where: WORLD, MENU (a menu, a puzzle, the title), TALK; near: something can be used here (the jump button uses it)
func read(ev: InputEvent, where: int, near: Callable) -> Array:
	if ev is InputEventKey:
		if ev.echo:
			return []
		if not ev.pressed:
			var was = bound.get(ev.keycode + 1000)
			bound.erase(ev.keycode + 1000)
			return [[was, false]] if was else []
		var a = "inv" if ev.keycode == KEY_ESCAPE else (UI_KEYS[ev.keycode] if where != WORLD and UI_KEYS.has(ev.keycode) else keys.get(ev.keycode))
		if a == null:
			return []
		pad = false
		bound[ev.keycode + 1000] = a
		return [[a, true]]
	if ev is InputEventJoypadButton:
		if not BUTTON.has(ev.button_index):
			return []
		_seen(ev.device)
		return _button(BUTTON[ev.button_index], ev.pressed, where, near)
	if ev is InputEventJoypadMotion:
		if ev.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
			var k := "lt" if ev.axis == JOY_AXIS_TRIGGER_LEFT else "rt"
			var on: bool = ev.axis_value > 0.5
			if trig.get(k, false) == on:
				return []
			trig[k] = on
			if on:
				_seen(ev.device)
			return _button(k, on, where, near)
		if ev.axis == JOY_AXIS_LEFT_X:
			axis.x = ev.axis_value
		elif ev.axis == JOY_AXIS_LEFT_Y:
			axis.y = ev.axis_value
		else:
			return []
		return _stick(ev.device)
	return []


func _seen(device: int) -> void:
	if not pad:
		pad = true
		var n := Input.get_joy_name(device).to_lower()
		found = 1 if ["ps3", "ps4", "ps5", "dualsense", "dualshock", "playstation", "sony"].any(func(q): return n.contains(q)) else (2 if ["nintendo", "switch", "joy-con", "pro controller"].any(func(q): return n.contains(q)) else 0)


func _button(b: String, down: bool, where: int, near: Callable) -> Array:
	if buttons.get(b) == "arts" and not (where == MENU and UI_PAD.has(b)):
		mod = down
		return []
	if not down:
		var was = bound.get(b)
		bound.erase(b)
		return [[was, false]] if was else []
	var a = null
	if b == "start":
		a = "inv"
	elif where == MENU and UI_PAD.has(b):
		a = UI_PAD[b]
	elif where == TALK and b == "a":
		a = "use"
	elif mod and buttons.has("mod+" + b):
		a = buttons["mod+" + b]
	elif DPAD.has(b):
		a = b
	else:
		a = buttons.get(b)
		if a == "jump" and near.call():
			a = "use"
	if a == null:
		return []
	bound[b] = a
	return [[a, true]]


func _stick(device := 0) -> Array:           # eight directions, with hysteresis
	var m := axis.length()
	var now := {}
	if m > (dead * 0.75 if stick.values().has(true) else dead):
		_seen(device)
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
	mod = false


func shake(strength: float, seconds: float) -> void:
	if rumble and pad:
		for id in Input.get_connected_joypads():
			Input.start_joy_vibration(id, strength * 0.6, strength, seconds)
