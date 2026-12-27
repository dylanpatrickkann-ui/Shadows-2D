extends RefCounted
## Level master (shadows2d.level/1) -> runtime rooms. Nothing about a level is written by hand for Godot.
## Mirrors buildLevel / addProp of engine/prototype/index.code.html; tests/geometry.gd compares every Act I room.

const E := preload("res://runtime/entities.gd")
const FT := 300.0
const D := 220.0
const H := 544.0
const K := D / 150.0
const FY0 := 190.0

var c  # Content


static func jx(x) -> float:
	return float(x) * K


static func jz(y) -> float:
	return (float(y) - FY0) * K


static func jsround(x: float) -> float:   ## Math.round: halves go up
	return floorf(x + 0.5)


static func nn(v, d):   ## a ?? b
	return d if v == null else v


static func yes(v) -> bool:   ## JavaScript truthiness: null, false, 0 and "" are false, everything else is true
	match typeof(v):
		TYPE_NIL: return false
		TYPE_STRING: return v != ""
		TYPE_BOOL, TYPE_INT, TYPE_FLOAT: return bool(v)
	return true


func build(level: Dictionary) -> Dictionary:
	var rooms := {}
	var styles: Dictionary = c.level_table(level["id"]).get("styles", {})
	for r in level["rooms"]:
		rooms[r["id"]] = _room(r, styles.get(r["id"], {}))
	return rooms


func _room(r: Dictionary, st: Dictionary) -> E.Room:
	var R := E.Room.new()
	R.data = r
	R.id = r["id"]
	R.name = r["name"]
	R.d = st.get("d", "res")
	R.grid = st.get("grid", [0, 0])
	R.jw = r["size"]["w"]
	R.w = jsround(jx(R.jw))
	R.disabled = r.get("disabled")
	R.intro_dialogue = r.get("intro_dialogue")
	R.exits = nn(r.get("exits"), [])
	for t in nn(r.get("triggers"), []):
		R.triggers.append({"d": t, "fired": false, "inside": false, "cd_t": -1.0})
	for e in nn(r.get("encounters"), []):
		R.encounters.append({"d": e, "id": e["id"], "active": false})
	for o in nn(r.get("interactions"), []):
		R.things.append(_interaction(o))
	_camera(R, r)
	var pt = r.get("painted")
	if pt:
		R.painting = {"image": _path(pt["image"]), "top": FT + jz(pt["top"]), "height": jx(pt["height"]), "smooth": yes(pt.get("smooth", false)),
			"lighting": yes(pt.get("lighting", false)), "layers": nn(pt.get("layers"), [])}
	var fl: Dictionary = nn(r.get("floor"), {})
	var bottom = fl.get("bottom")
	R.floor_y = [FT + jz(nn(fl.get("top"), FY0)), FT + jz(nn(bottom, FY0 + 150))]
	R.zr = [10.0, D - 6]
	var pad = fl.get("walk_padding")
	if fl.get("top") != null and bottom != null and (pad != null or fl["top"] != FY0 or bottom != FY0 + 150):
		R.zr = [jz(fl["top"]) + (jx(pad) if pad != null else 10.0), jz(bottom) - (jx(pad) if pad != null else 6.0)]
	elif fl.get("walk_top") != null:
		R.zr = [0.0, jz(nn(bottom, FY0 + 150)) - 6]
	if fl.get("walk_top") != null:
		R.zr = [jz(fl["walk_top"]), R.zr[1]]
	for k in r["spawns"]:
		R.spawns[k] = {"x": jx(r["spawns"][k]["x"]), "z": jz(r["spawns"][k]["y"])}
	for pr in nn(r.get("props"), []):
		_prop(R, pr)
	for q in nn(r.get("colliders"), []):
		var b := E.Block.new()
		b.kind = "collider"
		b.x = jx(q["x"])
		b.z = jz(q["y"])
		b.w = jx(q["w"])
		b.d = jx(q["d"])
		b.h = jx(q["h"])
		b.art = q.get("art")
		b.cond = q.get("if")
		R.blocks.append(b)
	for n in nn(r.get("npcs"), []):
		_npc(R, n)
	var i := 0
	for P in R.props:
		if P.top != null:
			i += 1
			for B in R.props:
				if B.id == P.top["of"]:
					P.zf = B.zf + 0.001 * i
					break
	R.hero_scale = nn(r.get("hero_scale"), 1.0)
	R.enemy_scale = nn(r.get("enemy_scale"), 1.0)
	R.hide_hero = yes(r.get("hide_hero", false))
	R.hero_sprite = r.get("hero_sprite")
	R.hero_scene = r.get("hero_scene")
	R.hero_outfit = r.get("hero_outfit")
	R.hero_outfit_until = r.get("hero_outfit_until")
	R.hero_idle = r.get("hero_idle")
	R.background = nn(r.get("background"), [])
	if r.get("lighting") is Dictionary:
		R.light = r["lighting"]
	return R


static func _path(p: String) -> String:
	return p.trim_prefix("@asset:")


func _camera(R: E.Room, r: Dictionary) -> void:
	var q = r.get("camera")
	if not (q is Dictionary):
		return
	var b: Dictionary = nn(q.get("bounds"), {"x": 0.0, "y": 0.0, "w": r["size"]["w"], "h": r["size"].get("h", 360.0)})
	var z := float(nn(q.get("zoom"), 1.0))
	var ce = q.get("center")
	R.cam = {"zoom": z if z > 0 else 1.0, "mode": "follow" if q.get("mode") == "follow" else "fixed", "follow_height": q.get("follow_height") == true,
		"fill": q.get("outside_fill", "#0b0910"), "center": {"x": jx(ce["x"]), "y": FT + jz(ce["y"])} if ce else null,
		"x0": jx(b["x"]), "x1": jx(b["x"] + b["w"]), "y0": FT + jz(b["y"]), "y1": FT + jz(b["y"] + b["h"])}


func _interaction(o: Dictionary) -> Dictionary:
	var dest := func(d): return {"label": d.get("label"), "to": d.get("to_room"), "spawn": d.get("to_spawn"), "say": d.get("arrival_text")}
	var t := {"k": o["kind"], "x": jx(o["pos"]["x"]), "z": jz(o["pos"]["y"]), "label": o.get("label"), "text": o.get("text"), "prompt": o.get("prompt")}
	if o.get("to_room"):
		t.merge(dest.call(o), true)
	if o.get("destinations"):
		t["destinations"] = o["destinations"].map(dest)
	return t


func _prop(R: E.Room, pr: Dictionary) -> void:
	var P := E.Prop.new()
	var m: Dictionary = c.data["PROPMAP"].get(pr.get("label"), {"parts": [], "block": "crate"})
	P.m = m
	P.data = pr
	P.id = pr.get("id")
	P.label = str(nn(pr.get("label"), ""))
	P.cx = jx(pr["pos"]["x"])
	P.zf = jz(pr["pos"]["y"]) + (4.0 if pr.get("depth_offset") == null else jx(pr["depth_offset"]))
	P.wy = FT + jz(pr["pos"]["y"])
	P.jxp = pr["pos"]["x"]
	P.jyp = pr["pos"]["y"]
	var sw := 0.0
	var sh := 0.0
	for part in m["parts"]:
		var q = c.tables["propr"].get("%d_%d" % [part[0], part[1]])
		if q:
			sw = maxf(sw, q[2] * m["s"])
			sh = maxf(sh, q[3] * m["s"])
	var ef = c.kit_frame(pr.get("sprite"))
	var old_h: float
	if pr.get("height") != null:
		old_h = pr["height"] * K
	else:
		old_h = nn(m.get("h"), 0.0)
		if old_h == 0.0:
			old_h = jsround((sh + m.get("pole", 0.0)) * 0.85)
		if old_h == 0.0:
			old_h = 40.0
	if ef:
		sw = ef["w"]
		sh = ef["h"]
		P.env = pr["sprite"]
		P.wall = ef.get("role") in ["entrance", "door"]
	P.sw = sw
	P.sh = sh
	P.elev = nn(pr.get("elev"), 0.0) * K
	P.sort_off = jx(nn(pr.get("sort_offset"), 0.0))
	P.scale = nn(pr.get("scale"), 1.0)
	P.flip_x = yes(nn(pr.get("flip_x"), false))
	P.unlit = yes(nn(pr.get("unlit"), false))
	P.layer = pr.get("layer")
	P.states = pr.get("states")
	P.cond = pr.get("if")
	P.hid = yes(nn(pr.get("hidden"), false))
	P.blend = pr.get("blend")
	P.haze = pr.get("haze")
	P.composite = pr.get("composite")
	P.anim_name = pr.get("anim")
	P.anims = pr.get("anims")
	if P.anims == null and P.anim_name and c.tables["anims"].has(P.anim_name):
		P.anims = {P.anim_name: c.tables["anims"][P.anim_name]}
	P.anim_t = -_anim_phase(pr)
	var tp = pr.get("on_top")
	if tp:
		P.top = {"of": tp["of"], "dx": jx(nn(tp.get("x"), 0.0)), "inset": nn(tp.get("inset"), 0.0) * K}
	var am = pr.get("ambient_motion")
	if am:
		P.pivot_top = am.get("pivot") == "top"
		if not pr.get("solid"):
			P.ambient = am.duplicate()
			P.ambient["x0"] = P.cx
			P.ambient["e0"] = P.elev
	R.props.append(P)
	if not pr.get("solid"):
		return
	var b := E.Block.new()
	b.prop = P
	b.h = old_h
	var fp = pr.get("footprint")
	if fp:
		b.kind = "prop" if ef or not m["parts"].is_empty() else str(nn(m.get("block"), "prop"))
		b.x = jx(fp["x"])
		b.z = jz(fp["y"])
		b.w = jx(fp["w"])
		b.d = fp["h"] * K
		b.blocks_drone = yes(nn(pr.get("blocks_drone"), false))
	else:
		b.kind = "prop" if ef else str(nn(m.get("block"), "prop"))
		var w: float = nn(m.get("w"), 0.0)
		if w == 0.0:
			# A placeholder block without an authored "w" gets a NaN width on the page: it never touches anyone (15 props of
			# Level 1). Kept on purpose, so both engines collide alike; see design/godot/COMPATIBILITY.md "Defects found".
			w = (jx(pr["w"]) if pr.get("w") != null else NAN) if m.get("block") else maxf(16.0, sw * 0.9)
		var dep := 40.0 if m.get("block") else 28.0
		var z := jz(pr["pos"]["y"])
		b.x = P.cx - w / 2
		b.z = maxf(0.0, z + 4 - dep)
		b.w = w
		b.d = minf(dep, z + 4)
	R.blocks.append(b)


## "random": a stable per-instance offset, the same 32-bit hash as the page
static func _anim_phase(pr: Dictionary) -> float:
	var a = pr.get("anim_phase")
	if a == null:
		return 0.0
	if not (a is String):
		return float(a)
	var h := 2166136261
	var num := func(v): return str(int(v)) if v == floor(v) else str(v)
	for ch in (str(nn(pr.get("id"), "")) + "|" + num.call(pr["pos"]["x"]) + "|" + num.call(pr["pos"]["y"])).to_utf32_buffer().to_int32_array():
		h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
	return (h % 10007) / 1000.0


func _npc(R: E.Room, q: Dictionary) -> void:
	var n := E.Npc.new()
	var T: Dictionary = c.tables
	var who = q.get("character")
	n.id = q["id"]
	n.data = q
	n.code = str(q["sprite"]) if q.get("sprite") else ("sheet" if T["nsh"].has(who) else T["charmap"].get(who, "x7"))
	n.x = jx(q["pos"]["x"])
	n.z = jz(q["pos"]["y"])
	var dj = c.data["dialogue"].get(q.get("dialogue")) if q.get("dialogue") else null
	if q.get("name"):
		n.name = q["name"]
	elif dj:
		var sp: Dictionary = dj["speakers"]
		n.name = str((sp[who] if sp.get(who) else sp.values()[0]).get("name", ""))
	else:
		n.name = str(nn(T["charname"].get(who), nn(who, "")))
	n.face = 1 if q.get("facing") == "right" else -1
	n.barks = q.get("barks")
	n.lines = nn(q.get("idle_lines"), nn(n.barks, ["..."]))
	n.tree = q["dialogue"] if dj else null
	n.sit = yes(q.get("booth_prop")) or n.code == "chuck" or yes(q.get("seated_pose"))
	n.y = jx(nn(q.get("elevation"), 0.0))
	n.seated_pose = q.get("seated_pose")
	n.smoke = yes(q.get("ambient_smoke"))
	n.idle_anim = q.get("idle_anim")
	n.sort_off = jx(nn(q.get("sort_offset"), 0.0))
	if q.get("wander"):
		n.home = n.x
		n.wr = jx(q["pos"]["x"] + q["wander"]) - jx(q["pos"]["x"])
		n.dir = n.face
		n.w_t = 1.0
	n.actor = who
	n.booth_prop = q.get("booth_prop")
	n.cinematic = q.get("cinematic")
	n.scale = nn(q.get("scale"), 1.0)
	n.clip_below = null if q.get("clip_below") == null else FT + jz(q["clip_below"])
	n.cond = q.get("if")
	n.resting = yes(q.get("resting", false))
	if n.code == "sheet":
		n.sheet = who
		n.anim = nn(q.get("anim"), "idle")
		n.anim_states = q.get("anim_states")
		n.walk_anim = q.get("walk_anim")
		n.idle_sheet = q.get("idle_sheet")
	if q.get("follow"):
		n.follow = q["follow"]
	R.npcs.append(n)
