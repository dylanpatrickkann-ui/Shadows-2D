extends RefCounted
## What should be heard now (design/rules/audio.md). The rules of the game report moments (emit), content plays cues (music, ambience, sfx,
## volume), rooms name their music and ambience; this decides. It never makes a sound, reads no clock of its own and takes no random number
## of the game's: a fight is the same with and without it. view/speaker.gd plays it. Only this engine has sound.

const CHANNELS := ["master", "music", "ambience", "effects", "dialogue"]
const OF_KIND := {"music": "music", "ambience": "ambience", "sfx": "effects", "voice": "dialogue"}

var w                       ## World
var J := {}                 ## content/rules/audio.audio.json
var lib := {}               ## sound id -> its description
var queue := []             ## sounds to start: {id, volume, at: null | [x, z, y], tag}; the speaker takes them
var cue := {}               ## "music" | "ambience" -> {id, volume, fade, until: "cine" | "room" | "level"}
var level := {}             ## channel -> {v, from, to, t, dur}: volume cues
var fight := 0.0            ## seconds the fight's music still holds
var quiet := false          ## a skipped scene makes no sounds
var line = null             ## the dialogue line that was heard last
var voice := false          ## a line is being spoken; the speaker says when it is over
var shown := {}             ## who -> the frame last heard (animation events)
var gaps := {}              ## names without a sound, for the tests


func _init(world) -> void:
	w = world
	var D: Dictionary = w.c.data.get("AUDIO", {})
	J = D.get("rules", {"events": {}, "animation": {}, "mix": {}, "volumes": {}})
	lib = D.get("sounds", {})


func reset(carry = null) -> void:      ## another level, or a save
	cue = {}
	level = {}
	fight = 0.0
	shown = {}
	line = null
	voice = false
	var K = carry.get("audio") if carry else null
	for k in (K if K else {}):
		if K[k]["id"] == null or lib.has(K[k]["id"]):
			cue[k] = K[k].merged({"until": "level"}, true)


## what a save keeps: cues an author asked to last through the level
func saved() -> Dictionary:
	var out := {}
	for k in cue:
		if cue[k]["until"] == "level":
			out[k] = {"id": cue[k]["id"], "volume": cue[k]["volume"]}
	return {"audio": out} if not out.is_empty() else {}


func drop(until: String) -> void:      ## a room or a cinematic is over: its cues end with it
	for k in cue.keys():
		if cue[k]["until"] == until or (until == "room" and cue[k]["until"] == "cine"):
			cue.erase(k)
	for c in level:
		_level({"channel": c, "value": 1.0, "fade": 0.5})
	if until == "room":
		shown = {}


# ------------------------------------------------------------------ moments of the game
## "hit" with details ["eldritch"]: the first of hit.eldritch, hit that names a sound. own: the "sounds" of the enemy or Art concerned.
func emit(event: String, at = null, details := [], own = null) -> void:
	if quiet:
		return
	var id = own.get(event) if own else null
	for d in details:
		if id == null and d:
			id = J["events"].get("%s.%s" % [event, d])
	if id == null:
		id = J["events"].get(event)
	if id is Array:
		id = id[randi() % id.size()] if not id.is_empty() else null
	if id:
		play(id, 1.0, at)


func play(id: String, volume := 1.0, at = null, tag := "") -> void:
	if quiet:
		return
	if not lib.has(id):
		gaps[id] = true
		return
	if queue.size() < 64:       # nobody listens: headless
		queue.append({"id": id, "volume": volume, "at": [at.x, at.z, at.y] if at is Object else at, "tag": tag})


func take() -> Array:
	var q := queue
	queue = []
	return q


## a new frame of someone's sheet: steps and other sounds of an animation (rules "animation": {"*" or sheet: {frame: event}})
func frame(who, sheet: String, name: String) -> void:
	if shown.get(who) == name:
		return
	shown[who] = name
	var A: Dictionary = J["animation"]
	var ev = A.get(sheet, {}).get(name, A.get("*", {}).get(name))
	if ev and not w.menu.is_open:
		emit(ev, who, [sheet])


# ------------------------------------------------------------------ cues of content: cinematic steps, script steps, effects
func command(k: String, v, scope: String) -> void:
	match k:
		"sfx":
			var id: String = v if v is String else v["id"]
			var at = null if v is String else v.get("at")
			if at is String:
				var a = w.wardrobe.actor(w.cinema._ref(at) if w.cinema.cine != null else at)
				at = a["o"] if a else null
			elif at is Dictionary:
				at = [w.jx(at["x"]), w.jz(at["y"]), 0.0]
			play(id, 1.0 if v is String else w.nn(v.get("volume"), 1.0), at)
		"volume":
			_level(v)
		"music", "ambience":
			var q: Dictionary = v if v is Dictionary else {"id": v}
			if q.get("id") != null and not lib.has(q["id"]):
				gaps[q["id"]] = true
				return
			cue[k] = {"id": q.get("id"), "volume": w.nn(q.get("volume"), 1.0), "fade": q.get("fade"), "until": "level" if q.get("persist") else scope}


func _level(v: Dictionary) -> void:
	var now := gain(v["channel"])
	level[v["channel"]] = {"v": now, "from": now, "to": float(v["value"]), "t": 0.0, "dur": float(w.nn(v.get("fade"), 0.0))}


func gain(channel: String) -> float:
	return level[channel]["v"] if level.has(channel) else 1.0


# ------------------------------------------------------------------ what a room sounds like
func scene() -> Dictionary:
	var D = w.c.data.get("AUDIO", {}).get("levels", {}).get(w.level + "" if w.level else "")
	if D == null:
		return {}
	var R = D.get("rooms", {}).get(w.rk)
	return D.merged(R, true) if R else D


func fighting() -> bool:
	return fight > 0


## {id, volume, fade} or id null: the music now
func music() -> Dictionary:
	var S := scene()
	var M: Dictionary = J["mix"]
	var q = cue.get("music")
	if q != null:
		return {"id": q["id"], "volume": q["volume"], "fade": w.nn(q.get("fade"), M.get("music_fade_s", 2.0))}
	if fighting() and S.get("combat_music"):
		return {"id": S["combat_music"], "volume": 1.0, "fade": M.get("combat_fade_s", 0.6)}
	return {"id": S.get("music"), "volume": 1.0, "fade": M.get("music_fade_s", 2.0)}


## every loop to hear: {key: {id, volume, fade, at}}. key keeps one going while its volume changes
func loops() -> Dictionary:
	var S := scene()
	var fade: float = J["mix"].get("ambience_fade_s", 1.5)
	var out := {}
	var q = cue.get("ambience")
	if q != null:
		if q["id"] != null:
			out[q["id"]] = {"id": q["id"], "volume": q["volume"], "fade": w.nn(q.get("fade"), fade), "at": null}
	else:
		for a in w.nn(S.get("ambience"), []):
			var o: Dictionary = a if a is Dictionary else {"sound": a}
			if w.cond(o.get("if")):
				out[o["sound"]] = {"id": o["sound"], "volume": w.nn(o.get("volume"), 1.0), "fade": fade, "at": null}
	var i := 0
	for o in w.nn(S.get("sources"), []):      # things in the room that make a sound where they stand
		i += 1
		if w.cond(o.get("if")):
			out["%s@%d" % [o["sound"], i]] = {"id": o["sound"], "volume": w.nn(o.get("volume"), 1.0), "fade": fade, "at": [w.jx(o["pos"]["x"]), w.jz(o["pos"]["y"]), w.jx(o["pos"].get("height", 0.0))], "range": o.get("range_tiles")}
	var whisper: float = w.perception.cur.get("whispers_gain", 0.0)
	var id = J["mix"].get("whispers")
	if id and lib.has(id) and whisper > 0.01:
		out["whispers"] = {"id": id, "volume": whisper, "fade": 0.4, "at": null}
	return out


## how loud each channel is now, before the player's own volumes: cues, and music making room for talk
func mix() -> Dictionary:
	var M: Dictionary = J["mix"]
	var out := {}
	for c in CHANNELS:
		out[c] = gain(c)
	if voice:
		out["music"] *= M.get("voice_music", 0.45)
		out["ambience"] *= M.get("voice_ambience", 0.6)
	elif not w.dlg.is_empty():
		out["music"] *= M.get("dialogue_music", 0.65)
	return out


## 0: clear, 1: as if under water (Sanity, perception cues)
func muffle() -> float:
	return clampf(w.perception.cur.get("muffle", 0.0), 0.0, 1.0)


func tick(dt: float) -> void:
	for c in level.keys():
		var L: Dictionary = level[c]
		L["t"] += dt
		var u: float = minf(1.0, L["t"] / L["dur"]) if L["dur"] > 0 else 1.0
		L["v"] = lerpf(L["from"], L["to"], u)
		if u >= 1 and L["to"] == 1.0:
			level.erase(c)
	fight = J["mix"].get("combat_hold_s", 4.0) if w.in_combat else maxf(0.0, fight - dt)
	var d = w.dlg[0] if not w.dlg.is_empty() else null
	if d == null or not is_same(d, line):        # a new line is on screen
		if line != null and d != null:
			emit("line")
		line = d
		voice = false
		queue = queue.filter(func(q): return q["tag"] != "voice")
		if d != null:
			if d.get("sfx"):
				play(d["sfx"])
			if d.get("voice_line"):
				play(d["voice_line"], 1.0, null, "voice")
				voice = lib.has(d["voice_line"])
