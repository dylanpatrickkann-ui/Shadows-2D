extends SceneTree
## xvfb-run godot --path engine/godot --disable-vsync -s tests/profile.gd -- <repo root> <jobs.json> <out.json>
## Where the time of a scene goes, frame by frame, with the real stage, overlay and HUD. Jobs as for tests/review.gd:
## [{out, level, room?, flags?, done?, cinematic?, seconds, keys?: [held actions], hero?: [x, y], size?: 0.1, hide?: [layers of the stage]}].
## sim: one game step. stage: preparing the picture. draw: everything the renderer does on the processor (canvas items painted again,
## meshes uploaded, commands sent). On a machine without a graphics card `draw` includes the pixels and only comparisons count.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Overlay := preload("res://view/overlay.gd")
const Review := preload("res://tests/review.gd")
const DT := 1.0 / 60


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	Engine.max_fps = 0
	var c := Content.new()
	c.load_bundle()
	var out := {}
	for j in JSON.parse_string(FileAccess.get_file_as_string(a[1])):
		var assets := Assets.new(c)
		var w = Review.prepare(c, j)
		var holder := Node2D.new()
		var size: float = j.get("size", 2.0)      # 0.1: hardly any pixels, so that `draw` is the work of the processor alone
		holder.scale = Vector2(size, size)
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
		root.size = Vector2i(Vector2(960, 544) * size)
		root.add_child(holder)
		var L := []
		for V in [Stage, Overlay, Hud]:
			var v = V.new()
			holder.add_child(v)
			v.setup(w, assets)
			L.append(v)
		for k in j.get("keys", []):
			w.press(k, true)
		var T := {"sim": [], "stage": [], "draw": [], "frame": []}
		var top := {"calls": 0, "items": 0, "prims": 0, "tex_mb": 0.0}
		var t := 0.0
		var shown := 0.0
		var n := 0
		while t < j["seconds"] and (w.cinema.cine != null or not j.get("cinematic")):
			var t0 := Time.get_ticks_usec()
			w.step(DT)
			if j.get("cinematic"):
				shown = shown + DT if not w.dlg.is_empty() and w.cinema.cine != null and not w.cinema.cine["block"] else 0.0
				if shown > j.get("read", 1.2):
					w.press("use", true)
					w.step(DT)
					w.press("use", false)
					shown = 0.0
			w.after_step()
			t += DT
			n += 1
			if n % int(j.get("every", 4)):
				continue
			var t1 := Time.get_ticks_usec()
			L[0].render()
			L[1].render()
			for k in j.get("hide", []):        # which layer of the stage costs what
				L[0].get(k).visible = false
			L[2].queue_redraw()
			var t2 := Time.get_ticks_usec()
			await process_frame
			var t3 := Time.get_ticks_usec()
			if n < 120:        # the first two seconds still load pictures
				continue
			T["sim"].append((t1 - t0) / 1000.0)
			T["stage"].append((t2 - t1) / 1000.0)
			T["draw"].append((t3 - t2) / 1000.0)
			T["frame"].append((t3 - t0) / 1000.0)
			top["calls"] = maxi(top["calls"], int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
			top["items"] = maxi(top["items"], int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)))
			top["prims"] = maxi(top["prims"], int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
			top["tex_mb"] = maxf(top["tex_mb"], snappedf(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, 0.1))
		var q := top.duplicate()
		for k in T:
			T[k].sort()
			var s := 0.0
			for v in T[k]:
				s += v
			q[k] = {"mean": snappedf(s / maxi(1, T[k].size()), 0.01), "p95": snappedf(T[k][int(T[k].size() * 0.95)], 0.01) if T[k] else 0.0, "max": snappedf(T[k][-1], 0.01) if T[k] else 0.0}
		q["frames"] = T["frame"].size()
		q["room"] = w.rk
		out[j["out"]] = q
		print(j["out"], " ", JSON.stringify(q))
		holder.queue_free()
		await process_frame
		w.dispose()
	var f := FileAccess.open(a[2], FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "\t"))
	f.close()
	quit()
