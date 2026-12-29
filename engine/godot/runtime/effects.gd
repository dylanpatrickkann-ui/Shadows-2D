extends RefCounted
## Drawn effects that live on their own: a frame sequence or a single piece with a clock, fades, drift and an anchor (the page's CVFX,
## engine/shared/combat_vfx.js; design/rules/combat-vfx.md). Frames are kit frames by name, so any hero's or enemy's effect sheet works
## the same way. Reads the world, never writes to it; its random numbers are its own, so a fight is the same with and without it.
## view/effects_view.gd draws the list.

const MOST := 64

var w                       ## World
var live := []              ## see spawn(); oldest first
var bits := 0x2f6e2b1


func rnd() -> float:        ## the page's 32-bit xorshift
	bits ^= (bits << 13) & 0xFFFFFFFF
	bits ^= bits >> 17
	bits ^= (bits << 5) & 0xFFFFFFFF
	return (bits % 100000) / 100000.0


## o: frames [names], fps, loop, life; x, z, y or attach {kind: hero | enemy | ground, ent, dx, dy, follow_face}; layer back | front;
## scale, rot, face, alpha, fade_in, fade_out, vx, vz, vy, spin, grow; at: Callable(effect) -> frame index;
## shape: a drawing of its own (view/effects_view.gd) with data; keep: never culled; tag
func spawn(o: Dictionary) -> Dictionary:
	if live.size() >= MOST:          # the oldest that may go makes room
		var i := 0
		while i < MOST and live[i]["keep"]:
			i += 1
		if i == MOST:
			return {}
		live.remove_at(i)
	var e := {"frames": [], "fps": 12.0, "loop": false, "life": null, "t": 0.0, "x": 0.0, "z": 0.0, "y": 0.0, "attach": null, "layer": "front", "scale": 1.0, "rot": 0.0, "face": 1, "alpha": 1.0,
		"fade_in": 0.0, "fade_out": 0.0, "vx": 0.0, "vz": 0.0, "vy": 0.0, "spin": 0.0, "grow": 0.0, "at": Callable(), "shape": "", "tag": "", "keep": false, "i": 0, "data": null}
	e.merge(o, true)
	if e["life"] == null:
		e["life"] = 1.0 if e["loop"] else e["frames"].size() / float(e["fps"])
	live.append(e)
	return e


func _anchor(e: Dictionary) -> void:
	var A = e["attach"]
	if A == null:
		return
	var o = w.p if A["kind"] == "hero" else (A["ent"] if A.get("ent") else w.p)
	if A["kind"] == "enemy" and ((o.dead and not A.get("keep_dead")) or not w.room.enemies.has(o)):
		e["life"] = minf(e["life"], e["t"] + e["fade_out"])
		e["attach"] = null
		return
	var hero: bool = A["kind"] == "hero"
	e["x"] = o.x + A.get("dx", 0.0) * (o.face if hero else 1)
	e["z"] = o.z
	e["y"] = 0.0 if A["kind"] == "ground" else (0.0 if A.get("ground") else o.y) + A.get("dy", 0.0)
	if hero and A.get("follow_face") != false:
		e["face"] = o.face


func update(dt: float) -> void:
	for i in range(live.size() - 1, -1, -1):
		var e: Dictionary = live[i]
		e["t"] += dt
		_anchor(e)
		if e["attach"] == null:
			e["x"] += e["vx"] * dt
			e["z"] += e["vz"] * dt
			e["y"] += e["vy"] * dt
		e["rot"] += e["spin"] * dt
		e["scale"] *= 1 + e["grow"] * dt
		var n: int = maxi(1, e["frames"].size())
		var k: int = e["at"].call(e) if e["at"].is_valid() else int(floor(e["t"] * e["fps"]))
		e["i"] = k % n if e["loop"] and not e["at"].is_valid() else clampi(k, 0, n - 1)
		var off: bool = e["x"] < w.cam_x - 260 or e["x"] > w.cam_x + w.W + 260
		if e["t"] >= e["life"] or (off and not e["keep"]):
			live.remove_at(i)


static func opacity(e: Dictionary) -> float:
	var a: float = e["alpha"]
	if e["fade_in"] > 0:
		a *= minf(1.0, e["t"] / e["fade_in"])
	if e["fade_out"] > 0:
		a *= clampf((e["life"] - e["t"]) / e["fade_out"], 0.0, 1.0)
	return a


func count(tag := "") -> int:
	return live.size() if tag == "" else live.reduce(func(n, e): return n + (1 if e["tag"] == tag else 0), 0)


func clear() -> void:
	live = []
