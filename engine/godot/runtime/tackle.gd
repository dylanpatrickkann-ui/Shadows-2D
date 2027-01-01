extends RefCounted
## Ships: what floats, what is tied to what, and who hangs on a rope. Presentation only; nothing here is saved.
## A room lists "vessels" (props and people that move as one hull: rocking, a list to one side, a distance) and "rigging" (ropes, foam).
## A cinematic moves them with its steps "rig", "rope" and "traverse". What must outlive a scene is said with "if" on the entry.
## Lengths in content are JSON px like everywhere; in here everything is a point on the stage (x, screen y).

const RB := preload("res://runtime/room_builder.gd")
const N := 18                ## pieces of a rope
const PULL := 900.0          ## gravity, logical px / s2
const STILL := 0.06          ## a rope whose pieces and ends move less than this in a step, for half a second, hangs still

var w
var room = null
var hulls := []              ## the room's vessels {d, props, all, q}
var ropes := {}              ## id -> {d, pts, old, cut, from, to, slack, hid, mv, load, on}
var last_t := 0.0


func _init(world) -> void:
	w = world


func enter() -> void:
	room = w.room
	hulls = []
	ropes = {}
	last_t = w.t
	for v in w.nn(room.data.get("vessels"), []):
		var props := {}
		for m in w.nn(v.get("props"), []):
			for P in room.props:
				if str(P.id) == m or (m.ends_with("*") and str(P.id).begins_with(m.trim_suffix("*"))):
					props[P.id] = true
		var pv: Dictionary = w.nn(v.get("pivot"), {"x": 0.0, "y": RB.FY0})
		hulls.append({"d": v, "props": props, "q": {"pv": [w.jx(pv["x"]), RB.FT + w.jz(pv["y"]) - w.nn(pv.get("h"), 0.0) * RB.K],
			"cur": [w.nn(v.get("x"), 0.0), w.nn(v.get("h"), 0.0), w.nn(v.get("rot"), 0.0), w.nn(v.get("scale"), 1.0)], "s": [0.0, 0.0, 0.0]}})
	for r in w.nn(room.data.get("rigging"), []):
		if r.get("kind", "rope") == "rope":
			_new(r)


func _new(r: Dictionary) -> Dictionary:
	ropes[r["id"]] = {"d": r, "pts": PackedVector2Array(), "old": PackedVector2Array(), "cut": -1, "from": r.get("from"), "to": r.get("to"), "slack": w.nn(r.get("slack"), 0.06),
		"hid": RB.yes(r.get("hidden")), "mv": null, "load": {}, "on": false, "rest": 0.0, "ends": [], "rev": 0, "box": Rect2()}
	return ropes[r["id"]]


## a cinematic is over: ropes are again what the room says they are
func release() -> void:
	if room != null and room == w.room and not ropes.is_empty():
		enter()


# ------------------------------------------------------------------ vessels
func vessel_of(kind: String, id) -> Variant:
	for h in hulls:
		if h["d"].get("if") != null and not w.cond(h["d"]["if"]):
			continue
		var A = h["d"].get("actors", [])
		if h["props"].has(id) if kind == "props" else (A is String or A.has(id)):
			return w.cinema.rig_transform(h["q"])
	return null


func _rock() -> void:
	for h in hulls:
		var s = h["d"].get("sway")
		if s:
			var a: float = w.t * TAU / w.nn(s.get("period"), 5.0) + w.nn(s.get("phase"), 0.0)
			h["q"]["s"] = [w.nn(s.get("x"), 0.0) * sin(a * 0.8), w.nn(s.get("h"), 0.0) * sin(a), w.nn(s.get("rot"), 0.0) * sin(a * 0.9 + 0.7)]


# ------------------------------------------------------------------ where a rope is made fast
## {prop, x, h}: on a prop, in its own drawing · {actor, x, h | hand}: in somebody's hand · {x, y, h, vessel}: a place in the room
func spot(a) -> Variant:
	if not (a is Dictionary):
		return null
	if a.get("prop"):
		var P = w.prop(a["prop"])
		if P == null:
			return null
		var at: Vector2 = Vector2(P.cx, RB.FT + P.zf - P.elev) + (Vector2(w.nn(a.get("x"), 0.0), -w.nn(a.get("h"), 0.0)) * RB.K * P.scale).rotated(P.rot)
		var r: Variant = w.cinema.rig_of("props", P.id)
		return r * at if r != null else at
	if a.get("actor"):
		var o = w.cinema.actor_obj(a["actor"]) if w.cinema.cine != null and w.cinema.cine["actors"].has(a["actor"]) else (w.p if a["actor"] == "hero" else w.npc(a["actor"]))
		if o == null:
			return null
		var face: int = 1 if o.face > 0 else -1
		var d: Vector2 = Vector2(w.nn(a.get("x"), 0.0) * face, -w.nn(a.get("h"), 0.0)) * RB.K
		if a.get("hand") and o != w.p and w.rigs.has(o.sheet):
			var q: Array = hand(o, str(a["hand"]))
			d = Vector2(q[1].x * face, q[1].y) * o.scale
		var at: Vector2 = Vector2(o.x, RB.FT + o.z - o.y) + d
		var r: Variant = w.cinema.rig_of("actors", "hero" if o == w.p else o.id)
		return r * at if r != null else at
	var at: Vector2 = Vector2(w.jx(a["x"]), RB.FT + w.jz(a["y"]) - w.nn(a.get("h"), 0.0) * RB.K)
	for h in hulls:
		if h["d"]["id"] == a.get("vessel"):
			return w.cinema.rig_transform(h["q"]) * at
	return at


## which motion a modular figure is in, and since when: [name, seconds]
func motion_of(n) -> Array:
	var a = w.cinema.actor_for(n.id)
	if a != null and a["pose"] != null:
		var P = w.nn(w.cinema.cine["J"].get("poses"), {}).get(a["pose"])
		if P and P.get("motion"):
			return [P["motion"], a["pt"]]
	var own: float = w.t + absf(float(hash(n.id) % 97)) * 0.07
	var pace = gait.get(n.id)
	if n.walking or (pace != null and pace["v"] > 12.0):
		return ["run" if n.running or (pace != null and pace["v"] > 105.0) else "walk", own]
	if not w.dlg.is_empty() and w.dlg[0]["who"] == n.name and n.anim == "idle":
		return ["talk", own]
	return [n.anim, own]


func hand(n, side := "near") -> Array:
	var m := motion_of(n)
	return w.rigs.place(n.sheet, w.rigs.at(n.sheet, m[0], m[1]))["joints"]["hand_" + side]


var gait := {}               ## how fast each modular figure is moved about by a scene


func _gait(dt: float) -> void:
	for n in room.npcs:
		if n.sheet and w.rigs.has(n.sheet):
			var g = gait.get(n.id)
			if g == null or g["room"] != room:
				gait[n.id] = {"x": n.x, "z": n.z, "v": 0.0, "room": room}
			elif dt > 0:
				var v := Vector2(n.x - g["x"], n.z - g["z"]).length() / dt
				g["v"] = lerpf(g["v"], v if v < 900 else 0.0, minf(1.0, dt * 14))
				g["x"] = n.x
				g["z"] = n.z


# ------------------------------------------------------------------ ropes
func command(v: Dictionary, instant := false) -> void:
	var q: Dictionary = ropes[v["id"]] if ropes.has(v["id"]) else _new({"id": v["id"]})
	q["d"] = q["d"].merged({"scene": true})
	for k in ["width", "depth", "color"]:
		if v.has(k):
			q["d"] = q["d"].merged({k: v[k]}, true)
	if v.has("visible"):
		q["hid"] = not v["visible"]
	if v.has("slack"):
		q["slack"] = v["slack"]
	for k in ["from", "to"]:
		if v.has(k):
			var was: Variant = spot(q[k]) if q[k] else spot(v["from"] if v.has("from") else q["from"])
			q[k] = v[k]
			if k == "to" and not instant and w.nn(v.get("t"), 0.0) > 0 and was != null:
				q["mv"] = {"from": was, "t": 0.0, "d": v["t"], "arc": w.nn(v.get("arc"), 0.0) * RB.K}
			q["cut"] = -1
	if v.get("cut") != null and q["cut"] < 0:
		_cut(q, v["cut"])
	if instant:
		q["mv"] = null


func _cut(q: Dictionary, u: float) -> void:
	q["cut"] = clampi(int(u * (N - 1)), 1, N - 3)
	if q["pts"].size() == N:            # it was under load: both ends fly back
		for i in N:
			var home: Vector2 = q["pts"][0] if i <= q["cut"] else q["pts"][N - 1]
			var far: float = absf(i - (0 if i <= q["cut"] else N - 1)) / N
			q["old"][i] = q["pts"][i] - ((home - q["pts"][i]).normalized() * 3.4 + Vector2(0, -2.2)) * far * 2


func _ends(q: Dictionary) -> Array:
	var A: Variant = spot(q["from"])
	var B: Variant = spot(q["to"])
	if B != null and q["mv"] != null:
		var u: float = minf(1.0, q["mv"]["t"] / q["mv"]["d"])
		B = q["mv"]["from"].lerp(B, u) + Vector2(0, -sin(u * PI) * q["mv"]["arc"])
	return [A, B]


func step() -> void:
	if room != w.room:
		enter()
	var dt := clampf(w.t - last_t, 0.0, 0.1)
	last_t = w.t
	_rock()
	_gait(dt)
	for id in ropes:
		var q: Dictionary = ropes[id]
		if q["mv"] != null:
			q["mv"]["t"] += dt
			if q["mv"]["t"] >= q["mv"]["d"]:
				q["mv"] = null
		var E := _ends(q)
		q["on"] = not q["hid"] and E[0] != null and E[1] != null and (q["d"].get("if") == null or w.cond(q["d"]["if"]))
		if not q["on"]:
			q["pts"] = PackedVector2Array()
			continue
		if q["pts"].size() != N:
			_hang(q, E)
		if _unseen(q, E):
			if q["pts"][0].distance_to(E[0]) > STILL or q["pts"][N - 1].distance_to(E[1]) > STILL:
				_hang(q, E)
			continue
		if _rests(q, E, dt):
			continue
		var was: PackedVector2Array = q["pts"].duplicate()
		var left := dt
		while left > 0.0001:
			_swing(q, E, minf(left, 1.0 / 90))
			left -= 1.0 / 90
		if dt > 0:
			var far := 0.0
			for i in N:
				far = maxf(far, was[i].distance_squared_to(q["pts"][i]))
			q["rest"] = q["rest"] + dt if far < (STILL * dt * 60) ** 2 else 0.0
		_moved(q)


func _hang(q: Dictionary, E: Array) -> void:          ## new, or out of sight: at rest between its ends
	q["pts"].resize(N)
	var deep: float = sqrt(maxf(0.0, q["slack"]) * 0.375) * E[0].distance_to(E[1])
	for i in N:
		var u := float(i) / (N - 1)
		q["pts"][i] = E[0].lerp(E[1], u) + Vector2(0, 4 * deep * u * (1 - u))
	q["old"] = q["pts"].duplicate()
	_moved(q)


func _moved(q: Dictionary) -> void:
	q["rev"] += 1                    # the picture of it is out of date
	var B := Rect2(q["pts"][0], Vector2.ZERO)
	for v in q["pts"]:
		B = B.expand(v)
	q["box"] = B.grow(6.0)


## a whole rope far outside the picture, with nobody on it: nothing to work out
func _unseen(q: Dictionary, E: Array) -> bool:
	if q["cut"] >= 0 or not q["load"].is_empty() or q["mv"] != null or q["d"].get("scene"):
		return false
	var z: float = w.V["zoom"]
	var B := Rect2(-w.V["ox"] / z, -w.V["oy"] / z, 960 / z, 544 / z).grow(160.0)
	return not B.intersects(Rect2(E[0], Vector2.ZERO).expand(E[1]).grow(1.0))


## Working out a rope is by far the dearest thing in a harbour or a wreck. One that hangs still and that nobody pulls at is left alone
## until an end moves, somebody takes hold of it, or it is cut.
func _rests(q: Dictionary, E: Array, dt: float) -> bool:
	var now := [E[0], E[1], q["slack"], q["cut"]]
	var same: bool = q["ends"].size() == 4 and q["ends"][0].distance_to(E[0]) < STILL and q["ends"][1].distance_to(E[1]) < STILL and q["ends"][2] == now[2] and q["ends"][3] == now[3]
	if not same or not q["load"].is_empty() or q["mv"] != null or q["d"].get("water") != null:
		q["ends"] = now
		q["rest"] = 0.0
		return false
	return q["rest"] >= 0.5 or dt == 0.0


func _swing(q: Dictionary, E: Array, dt: float) -> void:
	var P: PackedVector2Array = q["pts"]
	var O: PackedVector2Array = q["old"]
	var cut: int = q["cut"]
	var sea = q["d"].get("water")
	for i in N:
		var v: Vector2 = (P[i] - O[i]) * 0.985
		O[i] = P[i]
		P[i] += v + Vector2(sin(w.t * 1.7 + i * 0.6) * 9.0, PULL) * dt * dt
		if sea != null:                  # a loose end floats
			P[i].y = minf(P[i].y, RB.FT + w.jz(sea) + sin(w.t * 2 + i) * 0.8)
	if not q["load"].is_empty():         # somebody hangs here
		var at: float = q["load"]["u"] * (N - 1)
		for i in N:
			P[i].y += maxf(0.0, 1 - absf(i - at) / 2.5) * q["load"]["kg"] * PULL * dt * dt
	var long: float = q.get("long", 0.0)
	if cut < 0:                          # its length is what it was made fast with; once cut it stays that long
		long = E[0].distance_to(E[1]) * (1 + maxf(0.0, q["slack"]))
		q["long"] = long
	var seg := long / (N - 1)
	for k in 26:
		P[0] = E[0]
		P[N - 1] = E[1]
		for i in N - 1:
			if i == cut:
				continue
			var d := P[i + 1] - P[i]
			var l := d.length()
			if l > seg and l > 0.001:    # a rope pulls, it never pushes
				var f := d * ((l - seg) / l * 0.5)
				P[i] += f
				P[i + 1] -= f
	P[0] = E[0]
	P[N - 1] = E[1]
	q["pts"] = P
	q["old"] = O


func at(id: String, u: float) -> Variant:
	var q = ropes.get(id)
	if q == null or q["pts"].size() != N:
		return null
	var x := clampf(u, 0.0, 1.0) * (N - 1)
	var i := mini(int(x), N - 2)
	return q["pts"][i].lerp(q["pts"][i + 1], x - i)


## Someone on a rope: hands at u, ankle where the rope is as far from the hands as it is in the drawing. {at, rot, gap}
func hang(id: String, u: float, C: Dictionary, flip: bool, size: float) -> Dictionary:
	var H: Variant = at(id, u)
	if H == null:
		return {}
	var m := Vector2(-size if flip else size, size)
	var h := Vector2.ZERO
	for q in C["hands"]:
		h += Vector2(q[0], q[1]) * m / C["hands"].size()
	var rot := 0.0
	var gap := 0.0
	if C.get("ankle"):
		var a: Vector2 = Vector2(C["ankle"][0][0], C["ankle"][0][1]) * m - h
		var way := 1.0 if (at(id, 1.0).x - at(id, 0.0).x) * a.x > 0 else -1.0
		var s := u
		var A: Vector2 = H
		while s > 0.0 and s < 1.0 and A.distance_to(H) < a.length():
			s += way * 0.002
			A = at(id, s)
		if A.distance_to(H) > a.length() * 0.6:
			rot = a.angle_to(A - H)
			gap = absf(A.distance_to(H) - a.length())
	return {"at": H - h.rotated(rot), "rot": rot, "gap": gap}
