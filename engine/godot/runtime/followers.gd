extends RefCounted
## Follower rules: a port of engine/shared/followfx.js (design/rules/followers.md). A follower is a story person who walks after the
## hero: never controllable, no combat numbers, never in the party. A record is plain data and is saved as it is:
##   {id, state: follow|wait|goto|separated|dismissed, room, x, z, face, dist, speed, transitions, avail, dest, stuck, side}
## leader: {x, z, face, room}. env: {blocked: Callable(x, z) -> bool, dt, cond: Callable}.

const DIST := 48.0
const SPEED := 210.0         ## the hero's walking speed
const CATCHUP := 520.0
const STUCK_S := 1.2
const ARRIVE := 10.0


static func _or(v, d):
	return v if v else d


static func make(id: String, at: Dictionary, o := {}) -> Dictionary:
	return {"id": id, "state": "follow", "room": at["room"], "x": at["x"], "z": at["z"], "face": _or(at.get("face"), 1), "dist": _or(o.get("distance"), DIST), "speed": _or(o.get("speed"), SPEED),
		"transitions": o["transitions"] if o.get("transitions") != null else false, "avail": o.get("if"), "dest": null, "stuck": 0.0, "side": 0}


static func can_transit(f: Dictionary, room: String) -> bool:
	return f["transitions"].has(room) if f["transitions"] is Array else f["transitions"] == true


## places behind the leader, then beside, then ahead; the first free one
static func free_slot(f: Dictionary, L: Dictionary, env: Dictionary) -> Dictionary:
	for s in _slots(f, L):
		if not env["blocked"].call(s["x"], s["z"]):
			return s
	return {"x": L["x"], "z": L["z"]}


static func _slots(f: Dictionary, L: Dictionary) -> Array:
	var d: float = f["dist"]
	var b: float = -_or(L["face"], 1)
	return [[b * d, 0.0], [b * d, d * 0.5], [b * d, -d * 0.5], [0.0, d * 0.6], [0.0, -d * 0.6], [-b * d, 0.0], [b * d * 2, 0.0]].map(func(q): return {"x": L["x"] + q[0], "z": L["z"] + q[1]})


static func _steer(f: Dictionary, tx: float, tz: float, sp: float, dt: float, blocked: Callable) -> Dictionary:
	var dx: float = tx - f["x"]
	var dz: float = tz - f["z"]
	var d := sqrt(dx * dx + dz * dz)
	if d < 1e-6:
		return {"moved": false, "d": d, "progress": INF}
	var k := minf(1.0, sp * dt / d)
	var nx: float = f["x"] + dx * k
	var nz: float = f["z"] + dz * k
	if not blocked.call(nx, nz):
		f["x"] = nx
		f["z"] = nz
	elif absf(dx) > 0.5 and not blocked.call(nx, f["z"]):
		f["x"] = nx
	else:                    # step sideways, in depth, to get round the end of the obstacle
		var st := sp * dt
		var side: int = (1 if dz > 0 else -1) if absf(dz) > st else int(_or(f.get("side"), 1))
		if not blocked.call(f["x"], f["z"] + side * st):
			f["z"] += side * st
			f["side"] = side
		elif not blocked.call(f["x"], f["z"] - side * st):
			f["z"] -= side * st
			f["side"] = -side
		else:
			return {"moved": false, "d": d, "progress": 0.0}
	if absf(dx) > 2:
		f["face"] = 1 if dx > 0 else -1
	return {"moved": true, "d": d, "progress": d - sqrt((tx - f["x"]) ** 2 + (tz - f["z"]) ** 2)}


## one step; returns {walking, arrived: marker or true}
static func step(f: Dictionary, L: Dictionary, env: Dictionary) -> Dictionary:
	var dt: float = env["dt"]
	var ev := {"walking": false}
	if f["state"] in ["dismissed", "wait", "separated"]:
		f["stuck"] = 0.0
		return ev
	if f.get("avail") and not env["cond"].call(f["avail"]):
		return ev
	if f["state"] == "goto":
		var D = f.get("dest")
		if not D or D["room"] != f["room"]:
			return ev
		var r := _steer(f, D["x"], D["z"], f["speed"], dt, env["blocked"])
		ev["walking"] = r["moved"]
		if r["d"] > ARRIVE:
			f["stuck"] = f["stuck"] + dt if r["progress"] < f["speed"] * dt * 0.25 else 0.0
			if f["stuck"] <= STUCK_S * 2:
				return ev
			f["x"] = D["x"]
			f["z"] = D["z"]
		f["state"] = "wait"
		f["stuck"] = 0.0
		ev["arrived"] = D["marker"] if D.get("marker") else true
		return ev
	if f["room"] != L["room"]:
		return ev
	var d := sqrt((L["x"] - f["x"]) ** 2 + (L["z"] - f["z"]) ** 2)
	if d > CATCHUP:
		_rejoin(f, L, env)
		return ev
	if d <= f["dist"] * 1.15:
		f["stuck"] = 0.0
		if absf(L["x"] - f["x"]) > 4:
			f["face"] = 1 if L["x"] > f["x"] else -1
		return ev
	var sp: float = f["speed"] * (1.6 if d > f["dist"] * 3 else 1.0)
	var g: Dictionary = _slots(f, L)[0]
	var r := _steer(f, g["x"], g["z"], sp, dt, env["blocked"])
	ev["walking"] = r["moved"]
	f["stuck"] = f["stuck"] + dt if r["progress"] < sp * dt * 0.25 else 0.0
	if f["stuck"] > STUCK_S:
		_rejoin(f, L, env)
	return ev


static func _rejoin(f: Dictionary, L: Dictionary, env: Dictionary) -> void:
	var s := free_slot(f, L, env)
	f["x"] = s["x"]
	f["z"] = s["z"]
	f["stuck"] = 0.0


## the leader changed room: those allowed to travel come along, the others stay as "separated". Returns [[id, moved]].
static func transition(list: Array, from: String, to: String, L: Dictionary, env: Dictionary) -> Array:
	var out := []
	for f in list:
		if f["room"] != from or f["state"] != "follow":
			continue
		if can_transit(f, to) and (not f.get("avail") or env["cond"].call(f["avail"])):
			f["room"] = to
			_rejoin(f, L, env)
			out.append([f["id"], true])
		else:
			f["state"] = "separated"
			out.append([f["id"], false])
	return out


static func command(f: Dictionary, cmd: String, arg = null) -> void:
	match cmd:
		"dismiss": f["state"] = "dismissed"
		"wait": f["state"] = "wait"
		"follow":
			f["state"] = "follow"
			f["stuck"] = 0.0
		"goto":
			f["state"] = "goto"
			f["dest"] = arg
			f["stuck"] = 0.0
		"place":
			f["room"] = arg["room"]
			f["x"] = arg["x"]
			f["z"] = arg["z"]
			if f["state"] in ["separated", "goto"]:
				f["state"] = "wait"


static func reunite(f: Dictionary, L: Dictionary) -> bool:
	if f["state"] != "separated" or f["room"] != L["room"] or sqrt((L["x"] - f["x"]) ** 2 + (L["z"] - f["z"]) ** 2) > 70:
		return false
	f["state"] = "follow"
	return true


## condition {"follower": {id, state: s | [s], room, with_leader}}
static func cond(v: Dictionary, list: Array, L: Dictionary) -> bool:
	var st = v.get("state")
	var want: Array = st if st is Array else ([st] if st != null else [])
	for f in list:
		if f["id"] == v["id"]:
			return (st == null or want.has(f["state"])) and (v.get("room") == null or f["room"] == v["room"]) \
				and (v.get("with_leader") == null or (f["room"] == L["room"] and f["state"] != "dismissed") == bool(v["with_leader"]))
	return want.has("none")
