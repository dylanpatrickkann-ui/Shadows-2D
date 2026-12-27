extends SceneTree
## godot --headless --path engine/godot -s tests/replay.gd -- <repo root> <out.json> [level ...]
## Replays the inputs recorded from the page (tools/godot/oracle.py traces) and compares the state after every step.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const TOL := 0.002        # logical px; the reference is written with 4 decimals


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	if not c.load_bundle():
		quit(2)
		return
	var out := {}
	var files := Array(DirAccess.get_files_at(a[0] + "/tests/godot/golden")).filter(func(f): return f.ends_with(".trace.json.gz"))
	for f in files:
		var id: String = f.trim_suffix(".trace.json.gz")
		if a.size() > 2 and not a.slice(2).has(id):
			continue
		out[id] = replay(c, load_gz(a[0] + "/tests/godot/golden/" + f))
	var w := FileAccess.open(a[1], FileAccess.WRITE)
	w.store_string(JSON.stringify(out))
	w.close()
	quit()


static func load_gz(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_bytes(path).decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())


static func begin(c, T: Dictionary):
	var w := World.new(c)
	w.hero = T["start"]["hero"]
	w.seeded = true
	w.rng = float(T["seed"])
	w.start_level(T["level"])
	w.rng = float(T["seed"])
	return w


func replay(c, T: Dictionary) -> Dictionary:
	var w = begin(c, T)
	var keys: Array = T["keys"]
	var ki := 0
	var n: int = T["states"].size()
	var first = null
	var rng_first = null
	var us := 0
	var worst := 0
	var i := 0
	while i < n:
		while ki < keys.size() and int(keys[ki][0]) == i:
			if keys[ki][1] == "continue_card":
				w.continue_card()
			else:
				w.press(keys[ki][1], keys[ki][2] == 1.0)
			ki += 1
		var t0 := Time.get_ticks_usec()
		w.step(T["dt"])
		if not T["whole"] and (w.level != T["level"] or not w.running):
			i += 1
			break
		if not w.running:          # a completion card: the next input continues
			i += 1
			continue
		w.after_step()
		var d := Time.get_ticks_usec() - t0
		us += d
		worst = maxi(worst, d)
		var why = diff(w, T, T["states"][i])
		if rng_first == null and w.rng != T["states"][i][22]:
			rng_first = i
		if why != null:
			first = {"step": i, "why": why, "room": w.rk, "cine": w.cinema.cine["id"] if w.cinema.cine else null, "run": str(w.run["cur"]).left(200) if w.run else null, "rng_since": rng_first}
			break
		i += 1
	var r := {"steps": n, "matched": i, "first": first, "gaps": w.gaps, "us_per_step": us / maxi(1, i), "us_worst": worst, "rng_since": rng_first, "ended": w.level if w.level != T["level"] else null, "rooms": T["rooms"].size(), "cines": T["cines"].size(), "lines": T["lines"].size()}
	if first == null and not T["whole"] and w.level != nn(T["ended"], T["level"]):
		r["first"] = {"step": i, "why": "ends in %s, expected %s" % [w.level, T["ended"]]}
	w.dispose()
	return r


static func nn(v, d):
	return d if v == null else v


static func diff(w, T: Dictionary, s: Array):
	var p = w.p
	var near := func(a, b): return b == null or absf(a - b) <= TOL
	var rk: String = w.level + "/" + w.rk if T["whole"] else w.rk
	if T["rooms"][int(s[0])] != rk:
		return "room %s, expected %s" % [rk, T["rooms"][int(s[0])]]
	var vals := {"x": p.x, "z": p.z, "y": p.y, "vx": p.vx, "vz": p.vz, "vy": p.vy, "face": p.face, "hp": p.hp, "camx": w.cam_x, "camy": w.cam_y, "zoom": w.V["zoom"], "t": w.t}
	var i := 1
	for k in vals:
		if not near.call(float(vals[k]), s[i]):
			return "%s = %.4f, expected %.4f" % [k, vals[k], s[i]]
		i += 1
	var d = w.dlg[0] if not w.dlg.is_empty() else null
	var line: String = "%s|%s|%s" % [d["who"], d["s"], d.get("sel", "")] if d != null else ""
	var want: String = T["lines"][int(s[13])] if s[13] >= 0 else ""
	if line != want:
		return "line '%s', expected '%s'" % [line, want]
	var cine: String = w.cinema.cine["id"] if w.cinema.cine != null else ""
	if cine != (T["cines"][int(s[14])] if s[14] >= 0 else ""):
		return "cinematic '%s', expected '%s'" % [cine, T["cines"][int(s[14])] if s[14] >= 0 else ""]
	var fl: Array = w.flags.keys()
	fl.sort()
	if ",".join(fl) != T["flagsets"][int(s[15])]:
		return "flags %s, expected %s" % [",".join(fl), T["flagsets"][int(s[15])]]
	var atk: String = "%d:%s" % [p.atk["n"], p.atk["ph"]] if p.atk != null else ""
	if atk != s[16] and not s[16].ends_with("undefined"):
		return "attack '%s', expected '%s'" % [atk, s[16]]
	if (p.dash != null) != (s[17] == 1.0):
		return "dash"
	if (w.bcur["s"] if w.bcur != null else "") != (T["barks"][int(s[18])] if s[18] >= 0 else ""):
		return "bark '%s', expected '%s'" % [w.bcur["s"] if w.bcur else "", T["barks"][int(s[18])] if s[18] >= 0 else ""]
	if not near.call(w.pc_fade["v"] if w.pc_fade != null else 0.0, s[19]):
		return "fade"
	if w.room.enemies.size() != s[20].size():
		return "%d enemies, expected %d" % [w.room.enemies.size(), s[20].size()]
	for j in s[20].size():
		var e = w.room.enemies[j]
		var q: Array = s[20][j]
		var st: String = "%s:%s" % [e.atk_id, e.ph] if e.ph != null else str(e.st if e.ai != null else e.state)
		if not (near.call(e.x, q[0]) and near.call(e.z, q[1]) and near.call(e.y, q[2]) and absf(e.hp - q[3]) < 0.02 and st == q[5]):
			return "enemy %d %s (%.3f %.3f %.3f) hp %.2f, expected %s" % [j, st, e.x, e.z, e.y, e.hp, str(q)]
	var here: Array = w.npcs_here()
	if here.size() != s[21].size():
		return "npcs %s, expected %s" % [here.map(func(n): return n.id), s[21].map(func(q): return q[0])]
	for j in here.size():
		var n = here[j]
		if not (n.id == s[21][j][0] and near.call(n.x, s[21][j][1]) and near.call(n.z, s[21][j][2]) and n.face == int(s[21][j][3])):
			return "npc %s (%.3f %.3f) face %d, expected %s" % [n.id, n.x, n.z, n.face, str(s[21][j])]
	return null
