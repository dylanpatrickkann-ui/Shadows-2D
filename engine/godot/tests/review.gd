extends SceneTree
## godot --path engine/godot -s tests/review.gd -- <repo root> <jobs.json> <out dir>       (needs a window: xvfb-run without one)
## Pictures of rooms and of moments in cinematics, drawn by the real stage: for reviews of staging, not for comparison.
## jobs: [{out, level, room?, flags?: {name: value}, done?: {quest: [objective ...]}, effects?: [...], then_room?, cinematic?, at: [seconds ...], hero?: [x, y], hud?: false, live?: true (triggers work)}]. A cinematic's lines are read
## on by themselves; seconds count the time the scene runs, so a list of times is a filmstrip.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Stage := preload("res://view/stage.gd")
const Hud := preload("res://view/hud.gd")
const Overlay := preload("res://view/overlay.gd")
const DT := 1.0 / 60


## a world in the state a job asks for: level, flags and objectives, room, place, running cinematic
static func prepare(c, j: Dictionary):
	var w := World.new(c)
	w.seeded = true
	w.rng = 7.0
	w.hero = w.nn(c.level_table(j["level"]).get("party"), ["evan"])[0]
	w.start_level(j["level"])
	w.flags.merge({"awakening_evan": 1, "awakening_alex": 1, "act1_complete": 1}, true)
	w.flags.merge(j.get("flags", {}), true)
	for q in j.get("done", {}):          # objectives already behind us
		w.flags["quest:%s:active" % q] = 1
		for o in j["done"][q]:
			w.flags["quest:%s:obj:%s" % [q, o]] = 1
	w.run = null
	w.cinema.reset()
	w.dlg = []
	if j.get("room"):
		w.enter_at(j["room"], w.rooms[j["room"]].spawns.values()[0])
	if j.get("hero"):
		w.p.x = w.jx(j["hero"][0])
		w.p.z = w.jz(j["hero"][1])
		w.cam_shot = null
		w.snap_cam()
	w.pc_fade = null
	w.run_effects(j.get("effects"))
	if j.get("then_room"):               # with whoever has joined
		w.enter_at(j["then_room"], w.rooms[j["then_room"]].spawns.values()[0])
	if j.get("cinematic"):
		w.cinema.start(j["cinematic"])
	elif not j.get("live"):
		for tr in w.room.triggers:
			tr["fired"] = true
	return w


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	c.load_bundle()
	DirAccess.make_dir_recursive_absolute(a[2])
	var log_ := []
	for j in JSON.parse_string(FileAccess.get_file_as_string(a[1])):
		var assets := Assets.new(c)
		var w = prepare(c, j)
		var holder := Node2D.new()
		holder.scale = Vector2(2, 2)
		root.size = Vector2i(1920, 1088)
		root.add_child(holder)
		var L := []
		for V in [Stage, Overlay, Hud]:
			var v = V.new()
			holder.add_child(v)
			v.setup(w, assets)
			L.append(v)
		L[2].visible = j.get("hud", false)
		var t := 0.0
		var shown := 0.0
		var n := 0
		for at in j["at"]:
			while t < at and (w.cinema.cine != null or not j.get("cinematic")):
				if j.get("cinematic"):
					w.step(DT)
					shown = shown + DT if not w.dlg.is_empty() and w.cinema.cine != null and not w.cinema.cine["block"] else 0.0
					if shown > j.get("read", 1.2):
						w.press("use", true)
						w.step(DT)
						w.press("use", false)
						shown = 0.0
				elif j.get("live"):
					w.step(DT)
				else:
					w._clock(DT)
					w.update_presentation(DT)
				w.after_step()
				t += DT
			L[0].render()
			L[1].render()
			L[2].queue_redraw()
			await process_frame
			await process_frame
			root.get_texture().get_image().save_webp("%s/%s_%02d.webp" % [a[2], j["out"], n], true, 0.86)
			n += 1
		log_.append([j["out"], snappedf(t, 0.1), w.cinema.cine == null, assets.bytes / 1048576, assets.missing.keys(), w.gaps.keys() if "gaps" in w else []])
		holder.queue_free()
		await process_frame
		w.dispose()
	print(JSON.stringify(log_))
	quit()
