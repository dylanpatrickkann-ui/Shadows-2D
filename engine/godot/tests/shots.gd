extends SceneTree
## xvfb-run godot --path engine/godot -s tests/shots.gd -- <repo root> <job.json> <out dir>
## job: [{name, level, room, x, z, t, hide_ui, replay (step of the level's trace), effects, menu (a tab), row}]. Draws the state with the real stage and saves 1920 x 1088 PNGs.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Overlay := preload("res://view/overlay.gd")
const MenuView := preload("res://view/menu.gd")
const Replay := preload("res://tests/replay.gd")


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	c.load_bundle()
	var assets := Assets.new(c)
	var jobs: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1]))
	var out := []
	DirAccess.make_dir_recursive_absolute(a[2])
	var tape := {}          # the recording being played: jobs of one level in rising order play it once
	for j in jobs:
		var w
		if j.has("replay"):
			if tape.get("level") != j["level"] or tape["at"] > int(j["replay"]):
				if tape:
					tape["w"].dispose()
				var T0 := Replay.load_gz(a[0] + "/tests/godot/golden/%s.trace.json.gz" % j["level"])
				tape = {"level": j["level"], "T": T0, "w": Replay.begin(c, T0), "at": 0, "scenery": Stage.new()}
				tape["scenery"].w = tape["w"]
			w = tape["w"]
			var T: Dictionary = tape["T"]
			for i in range(tape["at"], int(j["replay"]) + 1):
				Replay.feed(w, T, tape, i)
				w.step(T["dt"])
				w.after_step()
				tape["scenery"].travel()
			tape["at"] = int(j["replay"]) + 1
		else:
			w = World.new(c)
			w.seeded = true
			w.hero = w.nn(c.level_table(j["level"]).get("party"), ["evan"])[0]
			w.start_level(j["level"])
			w.enter_at(j["room"], w.rooms[j["room"]].spawns.values()[0])
			w.run = null
			w.dlg = []
			w.cinema.reset()
			w.cam_shot = null
			w.pc_fade = null
			w.p.x = j["x"]
			w.p.z = j["z"]
			w.t = w.nn(j.get("t"), 0.0)
			w.snap_cam()
			w.after_step()
			w.run_effects(j.get("effects"))
		var root2 := Node2D.new()
		root2.scale = Vector2(2, 2)
		root.add_child(root2)
		var st = Stage.new()
		root2.add_child(st)
		st.setup(w, assets)
		if j.has("replay"):
			for q in ["motion", "motion_room", "motion_t"]:
				st.set(q, tape["scenery"].get(q))
		var ov = Overlay.new()
		root2.add_child(ov)
		ov.setup(w, assets)
		var hd = Hud.new()
		root2.add_child(hd)
		hd.setup(w, assets)
		hd.hidden_ui = w.nn(j.get("hide_ui"), false)
		st.still = hd.hidden_ui
		st.render()
		ov.render()
		hd.queue_redraw()
		if j.has("menu"):
			w.menu.open()
			w.menu.tab = j["menu"]
			w.menu.sel[j["menu"]] = int(w.nn(j.get("row"), 0))
			var mv = MenuView.new()
			root2.add_child(mv)
			mv.setup(w, hd, assets)
			mv.render()
		await process_frame
		await process_frame
		root.get_texture().get_image().save_png(a[2] + "/" + j["name"] + ".png")
		out.append({"name": j["name"], "gaps": w.gaps, "missing": assets.missing.keys(), "texture_mb": assets.bytes / 1048576})
		root2.queue_free()
		await process_frame
		if not j.has("replay"):
			w.dispose()
	var f := FileAccess.open(a[2] + "/report.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out))
	f.close()
	quit()
