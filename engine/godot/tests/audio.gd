extends SceneTree
## The sound system: which sound a moment makes, how long cues last, saves, and the real mixer (what comes out of it is recorded and
## measured). godot --headless --audio-driver Dummy --path engine/godot -s tests/audio.gd -- <repo> <out.json>

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Speaker := preload("res://view/speaker.gd")

var checks := 0
var bad := []
var out := ""


func ok(name: String, yes: bool, got = null) -> void:
	checks += 1
	if not yes:
		bad.append("%s: %s" % [name, str(got).left(300)])


func ids(w) -> Array:
	return w.audio.take().map(func(q): return q["id"])


func _initialize() -> void:
	out = OS.get_cmdline_user_args()[1]
	var c := Content.new()
	c.load_bundle("res://data/content.json")
	rules(c)
	mixer(c)          # goes on over several frames


func done() -> void:
	var f := FileAccess.open(out, FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad}))
	f.close()
	quit(0)


func rules(c) -> void:
	var w := World.new(c)
	w.hero = "evan"
	w.start_level("fangs_point")
	var A = w.audio
	A.take()
	A.J["events"]["zz"] = "step"
	A.J["events"]["zz.loud"] = ["smash"]
	A.emit("zz", null, ["", "other"])
	A.emit("zz", w.p, ["loud"])
	A.emit("zz", null, ["loud"], {"zz": "trap"})
	A.emit("nothing_like_it")
	var q: Array = A.take()
	ok("the most exact name wins, an own sound before it", q.map(func(o): return o["id"]) == ["step", "smash", "trap"], q)
	ok("a moment has a place", q[1]["at"] == [w.p.x, w.p.z, w.p.y], q[1])
	A.frame(w.p, "evan", "walk1")
	A.frame(w.p, "evan", "walk1")
	A.frame(w.p, "evan", "walk2")
	A.frame(w.p, "evan", "walk5")
	ok("a foot is heard once per step", ids(w) == ["step", "step"])
	# music: room, fight, cues
	var S: Dictionary = A.scene()
	ok("the room's music", A.music()["id"] == S["music"], A.music())
	w.in_combat = true
	A.tick(0.1)
	ok("the fight's music", A.music()["id"] == S["combat_music"], A.music())
	w.in_combat = false
	A.tick(1.0)
	ok("it holds a while", A.music()["id"] == S["combat_music"])
	A.tick(9.0)
	ok("and gives way", A.music()["id"] == S["music"])
	w.run_effects([{"music": {"id": "mus_quiet", "volume": 0.5, "fade": 3}}, {"ambience": null}, {"volume": {"channel": "effects", "value": 0.2, "fade": 1}}, {"sfx": {"id": "smash", "at": "hero"}}])
	ok("effects are cues", str(A.music()) == str({"id": "mus_quiet", "volume": 0.5, "fade": 3}) and A.loops().is_empty() and ids(w) == ["smash"], [A.music(), A.loops()])
	A.tick(0.5)
	ok("a channel moves over its fade", absf(A.gain("effects") - 0.6) < 1e-6, A.gain("effects"))
	var there: String = w.rooms.keys()[1]
	w.enter_at(there, w.rooms[there].spawns.values()[0])
	A.tick(1.0)
	ok("another room ends them", A.music()["id"] == A.scene()["music"] and A.gain("effects") == 1.0, A.music())
	A.command("music", {"id": "mus_quiet", "persist": true}, "room")
	w.enter_at(w.rooms.keys()[0], w.rooms[w.rooms.keys()[0]].spawns.values()[0])
	ok("persist outlasts the room", A.music()["id"] == "mus_quiet")
	var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
	var r := World.new(c)
	r.load_game(doc)
	ok("and a save", r.audio.music()["id"] == "mus_quiet" and doc["audio"] == {"music": {"id": "mus_quiet", "volume": 1.0}}, doc.get("audio"))
	r.start_level("skyway_bar")
	ok("not the next level", r.audio.music()["id"] != "mus_quiet" or r.audio.cue.is_empty(), r.audio.cue)
	# lines
	A.take()
	w.dlg = [{"who": "", "s": "a", "sfx": "phone_buzz"}, {"who": "", "s": "b"}]
	A.tick(0.1)
	A.tick(0.1)
	ok("a line brings its sound, once", ids(w) == ["phone_buzz"])
	ok("music makes room for talk", A.mix()["music"] < 1.0)
	w.dlg.pop_front()
	A.tick(0.1)
	ok("the next line clicks", ids(w) == ["line_next"])
	# cinematics: the Director's cues, heard; skipped, silent
	w.dlg = []
	var b := World.new(c)
	b.hero = "evan"
	b.start_level("skyway_bar")
	b.audio.take()
	b.cinema.start("cine_skyway_bar")
	var heard := {}
	var low := 1.0
	for i in 9000:
		if b.cinema.cine == null:
			break
		if i % 20 == 0:
			b.press("use", true)
			b.press("use", false)
		b.step(1.0 / 30)
		b.after_step()
		b.audio.tick(1.0 / 30)
		low = minf(low, b.audio.gain("ambience"))
		for id in ids(b):
			heard[id] = true
	ok("the bar scene plays its cues", heard.has("table_thump") and low < 0.2, [heard, low])
	ok("nothing lasts after it", b.cinema.cine == null and not b.audio.cue.has("ambience") or b.audio.cue.get("ambience", {}).get("until") == "level", b.audio.cue)
	# a real fight makes noise
	var F := World.new(c)
	F.hero = "evan"
	F.start_level("test_enemy_ai")
	var got := {}
	for i in 1500:
		if i % 12 == 0:
			F.press("attack", true)
			F.press("attack", false)
		F.press("right", i % 200 < 100)
		F.press("left", i % 200 >= 100)
		F.step(1.0 / 30)
		F.after_step()
		for id in ids(F):
			got[id] = true
	ok("swings are heard", got.has("swing"), got.keys())
	ok("no cue without a sound", w.audio.gaps.is_empty() and b.audio.gaps.is_empty() and F.audio.gaps.is_empty(), [w.audio.gaps, b.audio.gaps, F.audio.gaps])
	for q2 in [w, r, b, F]:
		q2.dispose()


# ------------------------------------------------------------------ the mixer
func rms(s: AudioStreamWAV) -> Array:           # [left, right]
	var d := s.data
	var n := d.size() / 4
	var L := 0.0
	var R := 0.0
	for i in range(0, n, 7):
		L += pow(d.decode_s16(i * 4) / 32768.0, 2)
		R += pow(d.decode_s16(i * 4 + 2) / 32768.0, 2)
	return [sqrt(L * 7 / maxi(1, n)), sqrt(R * 7 / maxi(1, n))]


func listen(sp, rec: AudioEffectRecord, seconds: float) -> Array:
	rec.set_recording_active(true)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < seconds * 1000:
		await process_frame
		sp.update(1.0 / 60 if Engine.get_process_frames() < 2 else minf(0.1, root.get_process_delta_time()), true)
	rec.set_recording_active(false)
	var s := rec.get_recording()
	return rms(s) if s else [0.0, 0.0]


func mixer(c) -> void:
	await process_frame
	root.size = Vector2i(1920, 1088)
	var w := World.new(c)
	w.hero = "evan"
	w.start_level("level1_errand")
	w.dlg = []
	w.cam_frame()
	var a := Assets.new(c)
	var sp := Speaker.new()
	root.add_child(sp)
	sp.setup(w, a)
	var rec := AudioEffectRecord.new()
	rec.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(0, rec)
	for i in 120:
		sp.update(0.05, true)
	var v: Array = await listen(sp, rec, 1.0)
	ok("music and ambience come out", v[0] > 0.002, v)
	ok("one piece of music, the room's ambience", sp.tracks.size() == 1 and sp.beds.size() == w.audio.loops().size(), [sp.tracks.size(), sp.beds.keys()])
	w.audio.command("music", {"id": "mus_fight", "fade": 1.0}, "room")
	sp.update(0.5, true)
	var g: Array = sp.tracks.map(func(q): return sp._curve(q["v"]))
	ok("a crossfade keeps its loudness", g.size() == 2 and absf(g[0] * g[0] + g[1] * g[1] - 1) < 0.02, g)
	sp.update(0.6, true)
	ok("and ends with one", sp.tracks.size() == 1 and sp.tracks[0]["id"] == "mus_fight", sp.tracks.size())
	for ch in ["music", "ambience"]:
		sp.volumes[ch] = 0.0
	for i in 40:
		sp.update(0.05, true)
	var s: Array = await listen(sp, rec, 0.4)
	ok("a channel at zero is silent", s[0] < 0.0005, s)
	w.audio.take()
	w.audio.play("smash", 1.0, [(w.W - 40 - w.V["ox"]) / w.V["zoom"], w.p.z, 0.0])
	s = await listen(sp, rec, 0.5)
	ok("a sound on the right comes from the right", s[1] > 0.002 and s[1] > s[0] * 1.25, s)
	sp.silence()
	sp.last.clear()
	await listen(sp, rec, 0.2)
	w.audio.play("smash", 1.0, [(w.W - w.V["ox"]) / w.V["zoom"] + 3000, w.p.z, 0.0])
	s = await listen(sp, rec, 0.4)
	ok("far outside the view it is not heard", s[1] < 0.0005, s)
	w.audio.play("jump")
	w.audio.play("jump")
	sp.update(0.01, true)
	ok("the same sound twice at once is one", sp.shots.filter(func(q): return q["player"].playing and q["id"] == "jump").size() == 1)
	w.perception.cur["muffle"] = 1.0
	sp.update(0.01, true)
	ok("Sanity muffles the world", AudioServer.is_bus_effect_enabled(AudioServer.get_bus_index("World"), 0) and sp.filter.cutoff_hz < 800, sp.filter.cutoff_hz)
	for id in w.audio.lib:
		for f in w.audio.lib[id]["files"]:
			ok("file " + f, sp.stream(f) != null)
	ok("no file is missing", a.missing.is_empty(), a.missing)
	sp.free()
	w.dispose()
	done()
