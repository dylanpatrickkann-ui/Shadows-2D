extends RefCounted
## Level 6: guards that watch (room "observer") and timed lockpicking (exit "lockpick").

const RB := preload("res://runtime/room_builder.gd")

var w
var lock = null             ## {door, elapsed}
var suspicion := 0.0
var watch_time := 0.0
var watching := false
var safe = null             ## last checkpoint, restored when spotted


func reset() -> void:
	lock = null
	safe = null
	room_enter()


func room_enter() -> void:
	lock = null
	suspicion = 0.0
	watch_time = 0.0


func guard_id():
	var q = w.room.data.get("observer")
	return q["npc"] if q else null


func checkpoint() -> void:
	if w.LV.get("key") == "infil":
		safe = JSON.parse_string(JSON.stringify(w.serialize()))


func _can_pick(ex: Dictionary) -> bool:
	var q = ex.get("lockpick")
	return q and w.c.data["UTILITIES"].has("lockpick") and w.c.data["UTILITIES"]["lockpick"]["owners"].has(w.hero) and w.nn(w.c.data["CHARS"][w.hero].get("utilities"), []).has("lockpick") \
		and ex.get("locked_if") and ex["locked_if"].get("not_flag") == q["flag"] and not w.flags.get(q["flag"]) and w.enc == null and w.p.on and w.in_area(ex["area"], 6.0)


func start_lockpick(ex: Dictionary) -> bool:
	if not ex.get("lockpick") or lock != null or w.run != null or not _can_pick(ex):
		return false
	lock = {"door": ex, "elapsed": 0.0}
	w.p.vx = 0.0
	w.p.vz = 0.0
	w.p.pose = w.make_pose({"name": "lockpick_ready", "once": true})
	return true


func update_lockpick(dt: float) -> bool:
	if lock == null:
		return false
	var moving: bool = w.key("left") or w.key("right") or w.key("up") or w.key("down")
	if moving or w.pressed.get("use") or w.pressed.get("jump") or w.pressed.get("dash") or w.pressed.get("inv") or not _can_pick(lock["door"]):
		lock = null
		w.p.pose = null
		return true
	lock["elapsed"] += dt
	var q: Dictionary = lock["door"]["lockpick"]
	if lock["elapsed"] >= q["seconds"]:
		w.flags[q["flag"]] = 1
		lock = null
		w.p.pose = w.make_pose({"name": "lockpick_recover", "once": true})
		if q.get("checkpoint"):
			w.run_effects([{"checkpoint": true}])
		w.say_toast("Unlocked", 1.8)
	elif lock["elapsed"] >= 0.3 and (w.p.pose == null or w.p.pose["n"] != "lockpick_loop"):
		w.p.pose = w.make_pose("lockpick_loop")
	return true


static func _crosses(x: float, z: float, dx: float, dz: float, b) -> bool:
	var lo := 0.0
	var hi := 1.0
	for q in [[x, dx, b.x, b.x + b.w], [z, dz, b.z, b.z + b.d]]:
		if absf(q[1]) < 0.001:
			if q[0] < q[2] or q[0] > q[3]:
				return false
			continue
		var a: float = (q[2] - q[0]) / q[1]
		var c: float = (q[3] - q[0]) / q[1]
		lo = maxf(lo, minf(a, c))
		hi = minf(hi, maxf(a, c))
		if lo > hi:
			return false
	return true


func _sees(g, reach: float) -> bool:
	var dx: float = w.p.x - g.x
	var dz: float = w.p.z - g.z
	return dx * g.face > 0 and absf(dz) < absf(dx) * 1.15 and sqrt(dx * dx + dz * dz) < w.jx(reach) \
		and not w.solids().any(func(b): return b.h >= 40 and _crosses(g.x, g.z, dx, dz, b))


## true when the hero was spotted and the last safe checkpoint was restored
func update_observer(dt: float) -> bool:
	var q = w.room.data.get("observer")
	var g = w.npc(q["npc"]) if q else null
	if g == null:
		return false
	watch_time += dt
	watching = true
	if q.get("patrol"):
		var P: Dictionary = q["patrol"]
		var half: float = P["travel_s"] + P["pause_s"]
		var phase := fmod(watch_time, half * 2)
		var east := phase < half
		var u := minf(1.0, fmod(phase, half) / P["travel_s"])
		g.x = w.jx(P["west"] + (P["east"] - P["west"]) * (u if east else 1 - u))
		g.face = 1 if east else -1
		g.walking = u < 1
	else:
		var s: Dictionary = q["workstation"]
		watching = fmod(watch_time, s["watch_s"] + s["work_s"]) >= s["work_s"]
		g.face = -1 if watching else 1
	var seen: bool = watching and _sees(g, q["range"])
	suspicion = maxf(0.0, suspicion + (dt / q["suspicion_s"] if seen else -dt / q["recovery_s"]))
	if suspicion < 1:
		return false
	w.load_game(safe if safe != null else w.read_save())
	w.audio.emit("spotted")
	w.say_toast("Spotted! Returned to the last safe checkpoint.", 2.4)
	return true
