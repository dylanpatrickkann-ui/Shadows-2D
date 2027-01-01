extends SceneTree
## xvfb-run godot --path engine/godot -s tests/seats.gd -- <repo root> <jobs.json> <out dir>
## The Director's eye on everybody who sits, lies, kneels or leans: plays scenes, recordings and rooms, and takes a close picture of each
## such drawing the first time it has stood still for a moment. jobs: as for tests/review.gd ({out, level, room?, cinematic?, flags?, done?}),
## or {out, replay: a recording of tests/godot/golden}. Writes one picture per person and drawing, and list.json with where each stood.

const Content := preload("res://runtime/content.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Review := preload("res://tests/review.gd")
const Replay := preload("res://tests/replay.gd")
const DOWN := "(sit|seat|lie\\b|lying|sleep|asleep|slump|recline|vitals|floor|kneel|knee\\b|crouch|down|perch|propped|push_up|bench|cross(leg)?_|crossleg|draw_|board_rest|wake|lounge|study_|eat_|vm_|phone_|go_|train|floor|collapsed|dead|faint|camp_|chair|lean|pair_|rest\\b|edge|sketch|play_instr)"

var found := []
var re := RegEx.create_from_string(DOWN)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	c.load_bundle()
	DirAccess.make_dir_recursive_absolute(a[2])
	root.size = Vector2i(1920, 1088)
	for j in JSON.parse_string(FileAccess.get_file_as_string(a[1])):
		var T = Replay.load_gz(a[0] + "/tests/godot/golden/%s.trace.json.gz" % j["replay"]) if j.has("replay") else null
		var w = Replay.begin(c, T) if T else Review.prepare(c, j)
		var holder := Node2D.new()
		holder.scale = Vector2(2, 2)
		root.add_child(holder)
		var st = Stage.new()
		holder.add_child(st)
		var assets := Assets.new(c)
		st.setup(w, assets)
		st.render()
		var tape := {"at": 0}
		var seen := {}
		var held := {}
		var shown := 0.0
		var t := 0.0
		for i in (T["states"].size() if T else int(j.get("seconds", 150) * 30)):
			if T:
				Replay.feed(w, T, tape, i)
				w.step(T["dt"])
				if not w.running:
					break
			else:
				if j.get("cinematic") and w.cinema.cine == null:
					break
				w.step(1.0 / 30)
				if not w.dlg.is_empty() and w.cinema.cine != null and not w.cinema.cine["block"]:
					shown += 1.0 / 30
					if shown > 1.0:
						w.press("use", true)
						w.step(1.0 / 30)
						w.press("use", false)
						shown = 0.0
				if not j.get("cinematic") and i > 90:
					break
			w.after_step()
			t += 1.0 / 30
			for q in people(w, st):
				var key := "%s|%s|%s|%d" % [q["who"], q["frame"], w.rk, int(q["x"] / 12)]
				held[q["who"]] = [key, held[q["who"]][1] + 1] if held.has(q["who"]) and held[q["who"]][0] == key else [key, 0]
				if held[q["who"]][1] == int(j.get("steady", 9)) and not seen.has(key) and (w.pc_fade == null or w.pc_fade["v"] < 0.3):
					seen[key] = true
					st.render()
					await process_frame
					await process_frame
					var im := root.get_texture().get_image()
					var size := Vector2i(j.get("crop", 520), j.get("crop", 520) * 10 / 13)
					var at := Vector2(w.V["ox"] + w.V["zoom"] * q["x"], w.V["oy"] + w.V["zoom"] * (q["y"] - 24)) * 2
					var box := Rect2i(Vector2i(at) - Vector2i(size.x / 2, size.y * 23 / 40), size).intersection(Rect2i(0, 0, 1920, 1088))
					if box.size.x < 100 or box.size.y < 100:
						continue
					var n := "%s_%02d_%s" % [j["out"], seen.size(), str(q["frame"]).validate_filename()]
					im.get_region(box).save_webp("%s/%s.webp" % [a[2], n], true, 0.9)
					found.append({"file": n, "job": j["out"], "level": w.level, "room": w.rk, "cinematic": w.cinema.cine["id"] if w.cinema.cine != null and w.cinema.cine.has("id") else null, "t": snappedf(t, 0.1), "step": i,
						"who": q["who"], "frame": q["frame"], "sheet": q["sheet"], "x": q["jx"], "z": q["jz"], "h": q["h"], "pose": q["pose"], "zoom": w.V["zoom"]})
		holder.queue_free()
		await process_frame
		w.dispose()
		print(j["out"], " ", seen.size())
	var f := FileAccess.open(a[2] + "/list.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(found, "\t"))
	f.close()
	quit()


func people(w, st) -> Array:
	var out := []
	for n in w.npcs_here() + [w.p]:
		var hero: bool = n == w.p
		if hero and (w.p.hidden or w.room.hide_hero):
			continue
		var q: Dictionary = st.pose.hero() if hero else st.pose.npc(n)
		if not q.has("frame") or re.search(str(q["frame"])) == null:
			continue
		var A = w.cinema.actor_for("hero" if hero else n.id)
		out.append({"who": "hero:" + w.hero if hero else n.id, "frame": q["frame"], "sheet": q["sheet"], "x": n.x, "y": 300.0 + n.z - n.y, "jx": snappedf(n.x / w.K, 0.1), "jz": snappedf(n.z / w.K + 190.0, 0.1), "h": snappedf(n.y / w.K, 0.1),
			"pose": A["pose"] if A != null else null})
	return out
