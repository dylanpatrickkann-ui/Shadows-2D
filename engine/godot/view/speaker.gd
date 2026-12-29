extends Node
## Plays what runtime/audio.gd asks for: buses, players, crossfades, where a sound comes from. Files are read by repo path as they are,
## like the artwork; nothing is imported.

const FT := preload("res://runtime/room_builder.gd").FT
const BUS := {"music": "Music", "ambience": "Ambience", "effects": "Effects", "dialogue": "Dialogue", "ui": "Interface"}
const VOICES := 24

var w                       ## World
var assets                  ## for the folder repo paths are relative to
var volumes := {}           ## the player's own: channel -> 0..1
var streams := {}           ## path -> AudioStream or null
var tracks := []            ## music: {id, player, v, to, fade}; the last one is wanted
var beds := {}              ## key -> {id, player, v, to, fade}
var shots := []             ## {player, id, at, volume, range, tag}
var last := {}              ## sound id -> seconds since it last began
var chosen := {}            ## sound id -> the file played last, so that none repeats at once
var filter := AudioEffectLowPassFilter.new()


func setup(world, a) -> void:
	w = world
	assets = a
	if AudioServer.get_bus_index("World") < 0:
		for n in ["World", "Dialogue", "Interface", "Music", "Ambience", "Effects"]:       # World is what Sanity can muffle
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, n)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, "World" if n in ["Music", "Ambience", "Effects"] else "Master")
		AudioServer.add_bus_effect(AudioServer.get_bus_index("World"), filter)
	else:
		filter = AudioServer.get_bus_effect(AudioServer.get_bus_index("World"), 0)
	for c in w.audio.CHANNELS:
		volumes[c] = float(w.audio.J["volumes"].get(c, 1.0))
	for i in VOICES:
		var p := AudioStreamPlayer2D.new()
		p.attenuation = 0.0001      # loudness by distance is worked out here; the player only pans
		p.max_distance = 1e6
		p.panning_strength = w.audio.J["mix"].get("pan", 0.7)
		add_child(p)
		shots.append({"player": p, "id": "", "at": null, "volume": 1.0, "range": 0.0, "tag": ""})


func stream(path: String, loop := false, from := 0.0) -> AudioStream:
	if not streams.has(path):
		var b := FileAccess.get_file_as_bytes(assets.root.path_join(path))
		var s: AudioStreamOggVorbis = AudioStreamOggVorbis.load_from_buffer(b) if b.size() > 64 else null
		if s == null:
			assets.missing[path] = true
		else:
			s.loop = loop
			s.loop_offset = from
		streams[path] = s
	return streams[path]


func _file(S: Dictionary, id: String) -> AudioStream:
	var L: Array = S["files"]
	var i := randi() % L.size()
	if L.size() > 1 and i == chosen.get(id, -1):
		i = (i + 1) % L.size()
	chosen[id] = i
	return stream(L[i], S.get("loop", false), S.get("loop_from_s", 0.0))


# ------------------------------------------------------------------ once per picture
func update(dt: float, playing: bool) -> void:
	var A = w.audio
	A.tick(dt)
	for k in last:
		last[k] += dt
	_music(dt, A.music() if playing else {"id": A.J.get("title_music"), "volume": 1.0, "fade": 1.5})
	_beds(dt, A.loops() if playing else {})
	for q in A.take():
		_start(q)
	for s in shots:
		if s["player"].playing and s["at"] != null:
			_place(s["player"], s["at"], s["volume"], s["range"])
		elif not s["player"].playing and s["tag"] == "voice":
			s["tag"] = ""
			A.voice = false
	var X: Dictionary = A.mix() if playing else {}
	for c in volumes:
		var bus := AudioServer.get_bus_index("Master" if c == "master" else BUS[c])
		var v: float = volumes[c] * X.get(c, 1.0)
		AudioServer.set_bus_volume_linear(bus, move_toward(AudioServer.get_bus_volume_linear(bus), v, dt * 4))
	AudioServer.set_bus_volume_linear(AudioServer.get_bus_index("Interface"), volumes["effects"])
	var hz: Array = A.J["mix"].get("muffle_hz", [16000, 700])
	var m: float = A.muffle() if playing else 0.0
	filter.cutoff_hz = hz[0] * pow(float(hz[1]) / hz[0], m)
	AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("World"), 0, m > 0.01)


func _new(id: String, bus: String, spatial := false):
	var S: Dictionary = w.audio.lib[id]
	var s := _file(S, id)
	if s == null:
		return null
	var p = AudioStreamPlayer2D.new() if spatial else AudioStreamPlayer.new()
	if spatial:
		p.attenuation = 0.0001
		p.max_distance = 1e6
		p.panning_strength = w.audio.J["mix"].get("pan", 0.7)
	p.stream = s
	p.bus = bus
	p.volume_linear = 0.0
	add_child(p)
	p.play()
	return p


## equal loudness all the way through a crossfade
static func _curve(v: float) -> float:
	return sin(clampf(v, 0.0, 1.0) * PI / 2)


func _fade(q: Dictionary, dt: float) -> bool:      ## true when it has faded out
	q["v"] = move_toward(q["v"], q["to"], dt / maxf(0.02, q["fade"]))
	return q["to"] <= 0 and q["v"] <= 0


func _music(dt: float, want: Dictionary) -> void:
	var now = tracks[-1] if not tracks.is_empty() and tracks[-1]["to"] > 0 else null
	if (now["id"] if now else null) != want["id"]:
		if now:
			now["to"] = 0.0
			now["fade"] = want["fade"]
		var back: Array = tracks.filter(func(q): return q["id"] == want["id"])       # it was still fading out: bring it back
		if not back.is_empty():
			tracks.erase(back[0])
			tracks.append(back[0])
			back[0]["to"] = 1.0
			back[0]["fade"] = want["fade"]
		elif want["id"] != null and w.audio.lib.has(want["id"]):
			var p = _new(want["id"], "Music")
			if p != null:
				tracks.append({"id": want["id"], "player": p, "v": 0.0, "to": 1.0, "fade": want["fade"], "volume": 1.0})
	for q in tracks.duplicate():
		if q["id"] == want["id"]:
			q["volume"] = move_toward(q["volume"], want["volume"], dt)
		if _fade(q, dt):
			q["player"].queue_free()
			tracks.erase(q)
		else:
			q["player"].volume_linear = _curve(q["v"]) * q["volume"] * w.audio.lib[q["id"]].get("volume", 1.0)


func _beds(dt: float, want: Dictionary) -> void:
	for k in want:
		if not beds.has(k) and w.audio.lib.has(want[k]["id"]):
			var p = _new(want[k]["id"], "Ambience", want[k]["at"] != null)
			if p != null:
				beds[k] = {"id": want[k]["id"], "player": p, "v": 0.0, "volume": want[k]["volume"]}
	for k in beds.keys():
		var q: Dictionary = beds[k]
		q["to"] = 1.0 if want.has(k) else 0.0
		q["fade"] = want[k]["fade"] if want.has(k) else w.audio.J["mix"].get("ambience_fade_s", 1.5)
		if _fade(q, dt):
			q["player"].queue_free()
			beds.erase(k)
			continue
		if want.has(k):
			q["volume"] = move_toward(q["volume"], want[k]["volume"], dt * 2)
		var S: Dictionary = w.audio.lib[q["id"]]
		var v: float = _curve(q["v"]) * q["volume"] * S.get("volume", 1.0)
		if want.has(k) and want[k]["at"] != null:
			_place(q["player"], want[k]["at"], v, w.nn(want[k].get("range"), w.nn(S.get("range_tiles"), 6.0)) * w.arts.TILE, true)
		else:
			q["player"].volume_linear = v


## at: [x, z, y] on the floor. Inside the view a sound is at full strength; beyond its edge it fades over range. near: a source in the
## room fades from where it stands instead.
func _place(p: AudioStreamPlayer2D, at: Array, volume: float, reach: float, near := false) -> void:
	var z: float = w.V["zoom"]
	var x: float = w.V["ox"] + z * at[0]
	var y: float = w.V["oy"] + z * (FT + at[1] - at[2])
	p.position = Vector2(x, y) * 2          # 960 x 544 logical on a 1920 x 1088 canvas
	var off: float = Vector2(at[0] - w.p.x, (at[1] - w.p.z) / w.arts.DS).length() if near else maxf(0.0, maxf(-x, x - w.W)) / z
	p.volume_linear = volume * clampf(1 - off / maxf(1.0, reach), 0.0, 1.0)


func _start(q: Dictionary) -> void:
	var S: Dictionary = w.audio.lib[q["id"]]
	if last.get(q["id"], 1e9) < S.get("cooldown_s", 0.03):
		return
	var mine: Array = shots.filter(func(s): return s["player"].playing and s["id"] == q["id"])
	var free: Array = shots.filter(func(s): return not s["player"].playing)
	var s = mine[0] if mine.size() >= S.get("voices", 2) else (free[0] if not free.is_empty() else null)
	var st := _file(S, q["id"])
	if s == null or st == null:
		return
	last[q["id"]] = 0.0
	if q["tag"] == "voice":
		for o in shots:
			if o["tag"] == "voice":
				o["player"].stop()
				o["tag"] = ""
	var pitch: Array = S.get("pitch", [1.0, 1.0])
	var p: AudioStreamPlayer2D = s["player"]
	s.merge({"id": q["id"], "at": q["at"] if S.get("positional", true) else null, "volume": q["volume"] * S.get("volume", 1.0), "tag": q["tag"],
		"range": w.nn(S.get("range_tiles"), w.audio.J["mix"].get("hear_beyond_view_tiles", 6.0)) * w.arts.TILE}, true)
	p.stream = st
	p.pitch_scale = randf_range(pitch[0], pitch[1])
	p.bus = "Interface" if q["id"].begins_with("ui_") else BUS[w.audio.OF_KIND[S["kind"]]]
	if s["at"] != null:
		_place(p, s["at"], s["volume"], s["range"])
	else:
		p.position = get_viewport().get_visible_rect().size / 2
		p.volume_linear = s["volume"]
	p.play()


func silence() -> void:
	for s in shots:
		s["player"].stop()
