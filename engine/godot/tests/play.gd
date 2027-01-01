extends SceneTree
## xvfb-run godot --path engine/godot --fixed-fps 30 -s tests/play.gd -- <repo root> <out.json> --trace <id> [--files build/godot/export/files.json]
## The real main scene, clock and input map: the recorded keys arrive as InputEventKey, and the level must end where the page's does.

const Replay := preload("res://tests/replay.gd")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var T := Replay.load_gz(a[0] + "/tests/godot/golden/%s.trace.json.gz" % a[3])
	var main = load("res://main.tscn").instantiate()
	main.longest_step = 1.0
	root.add_child.call_deferred(main)
	await main.ready
	main.set_process(false)         # stepped by hand below, so a comparison always follows its own frame
	main.menu = false
	var w = main.world
	if a.has("--files"):
		var list: String = a[a.find("--files") + 1]
		main.assets.only = JSON.parse_string(FileAccess.get_file_as_string(list))
		w.c.load_bundle(list.get_base_dir().path_join("content.json"))     # the masters the build carries, not the project's
		if a[3] == "act1":
			Replay.legacy_guardian(w.c)    # archived page tape; actual export fight checked separately
	w.seeded = true
	w.hero = T["start"]["hero"]
	w.rng = float(T["seed"])
	w.start_level(T["level"])
	w.rng = float(T["seed"])
	RenderingServer.render_loop_enabled = false     # with --fixed-fps: 1/30 s of game per frame, nothing drawn until the end
	var code := {"left": KEY_LEFT, "right": KEY_RIGHT, "up": KEY_UP, "down": KEY_DOWN, "use": KEY_E, "attack": KEY_J, "dash": KEY_SHIFT, "inv": KEY_ESCAPE, "utility": KEY_U, "jump": KEY_SPACE, "board": KEY_B, "switch": KEY_C, "continue_card": KEY_E}
	var ki := 0
	var first = null
	var i := 0
	while i < T["states"].size():
		while ki < T["keys"].size() and int(T["keys"][ki][0]) == i:
			var ev := InputEventKey.new()
			ev.keycode = code[T["keys"][ki][1]]
			ev.pressed = T["keys"][ki][2] == 1.0
			Input.parse_input_event(ev)
			Input.flush_buffered_events()
			ki += 1
		main._process(T["dt"])
		if i % 30 == 0:
			await process_frame     # lets threaded picture loads finish
		if not T["whole"] and (w.level != T["level"] or not w.running):
			break
		if not w.running:
			i += 1
			continue
		var why = Replay.diff(w, T, T["states"][i])
		if why != null:
			first = {"step": i, "why": why, "room": w.rk}
			break
		i += 1
	RenderingServer.render_loop_enabled = true
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"level": a[3], "steps": T["states"].size(), "matched": i, "ended": w.level, "expected": T["ended"], "first": first, "missing": main.assets.missing.keys()}))
	f.close()
	quit()
