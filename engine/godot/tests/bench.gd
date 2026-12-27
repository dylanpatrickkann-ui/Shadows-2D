extends SceneTree
## xvfb-run godot --path engine/godot --disable-vsync -s tests/bench.gd -- <repo root> <out.json> <level> [every]
## Replays a recorded playthrough through the real stage and HUD and times each part of the frame.

const Content := preload("res://runtime/content.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Replay := preload("res://tests/replay.gd")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	Engine.max_fps = 0
	var t0 := Time.get_ticks_usec()
	var c := Content.new()
	c.load_bundle()
	var load_ms := (Time.get_ticks_usec() - t0) / 1000.0
	var T := Replay.load_gz(a[0] + "/tests/godot/golden/%s.trace.json.gz" % a[2])
	var every := int(a[3]) if a.size() > 3 else 1
	var w = Replay.begin(c, T)
	var assets := Assets.new(c)
	var logical := Node2D.new()
	logical.scale = Vector2(2, 2)
	root.add_child(logical)
	var st = Stage.new()
	logical.add_child(st)
	st.setup(w, assets)
	var hd = Hud.new()
	logical.add_child(hd)
	hd.setup(w, assets)
	var rooms := {}
	var ki := 0
	var last := ""
	var ents := []
	for i in T["states"].size():
		while ki < T["keys"].size() and int(T["keys"][ki][0]) == i:
			w.press(T["keys"][ki][1], T["keys"][ki][2] == 1.0)
			ki += 1
		var a0 := Time.get_ticks_usec()
		w.step(T["dt"])
		if w.level != T["level"] or not w.running:
			break
		w.after_step()
		var a1 := Time.get_ticks_usec()
		var fresh: bool = w.rk != last
		if i % every and not fresh:
			continue
		st.render()
		hd.queue_redraw()
		var a2 := Time.get_ticks_usec()
		await process_frame
		var a3 := Time.get_ticks_usec()
		var q: Dictionary = rooms.get_or_add(w.rk, {"sim": [], "stage": [], "frame": [], "calls": 0, "enter_ms": 0.0, "tex_mb": 0.0})
		if fresh:
			last = w.rk
			q["enter_ms"] = (a3 - a1) / 1000.0
			continue
		q["sim"].append((a1 - a0) / 1000.0)
		q["stage"].append((a2 - a1) / 1000.0)
		q["frame"].append((a3 - a0) / 1000.0)
		q["calls"] = maxi(q["calls"], int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		q["tex_mb"] = maxf(q["tex_mb"], Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0)
	var out := {"level": a[2], "bundle_ms": load_ms, "gpu": RenderingServer.get_video_adapter_name(), "rooms": {}}
	var stat := func(L: Array) -> Dictionary:
		L.sort()
		var s := 0.0
		for v in L:
			s += v
		return {"mean": snappedf(s / maxi(1, L.size()), 0.001), "p95": snappedf(L[int(L.size() * 0.95)], 0.001) if L else 0.0, "n": L.size()}
	for k in rooms:
		var q: Dictionary = rooms[k]
		out["rooms"][k] = {"sim": stat.call(q["sim"]), "stage": stat.call(q["stage"]), "frame": stat.call(q["frame"]), "calls": q["calls"], "enter_ms": q["enter_ms"], "tex_mb": q["tex_mb"]}
	out["static_mb"] = Performance.get_monitor(Performance.MEMORY_STATIC_MAX) / 1048576.0
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "\t"))
	f.close()
	quit()
