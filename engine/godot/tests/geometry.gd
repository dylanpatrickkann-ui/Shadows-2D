extends SceneTree
## godot --headless --path engine/godot -s tests/geometry.gd -- <repo root> <out.json>
## Every Act I room built from its master: sizes, walk area, colliders, props, NPCs, spawns, and 120 sampled points per room of
## collision, standing height and camera, compared with the page's own functions.

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Replay := preload("res://tests/replay.gd")

var bad := []
var checks := 0


func same(what: String, a, b) -> void:
	checks += 1
	var ok: bool
	if a is Array:
		ok = b is Array and a.size() == b.size()
		if ok:
			a = a.map(func(v): return -1e9 if v is float and is_nan(v) else v)
			for i in a.size():
				var x = a[i]
				var y = b[i]
				var nx := x is float or x is int
				ok = ok and ((nx and (y is float or y is int) and absf(x - y) <= 0.0011) or (not nx and str(x) == str(y)))
	else:
		ok = absf(a - b) <= 0.0011
	if not ok:
		bad.append("%s: %s, expected %s" % [what, a, b])


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var c := Content.new()
	c.load_bundle()
	var G := Replay.load_gz(a[0] + "/tests/godot/golden/geometry.json.gz")
	var rooms := 0
	for lv in G:
		var w := World.new(c)
		w.hero = "evan"
		w.start_level(lv)
		for r in G[lv]:
			rooms += 1
			var R = w.rooms[r]
			var g: Dictionary = G[lv][r]
			var at: String = lv + "/" + r
			w.run = null
			w.cinema.reset()
			w.dlg = []
			w.room = R
			w.rk = r
			w.cam_shot = null
			same(at + " size", [R.w] + R.zr + R.floor_y, [g["w"]] + g["zr"] + g["floor"])
			same(at + " counts", [R.blocks.size(), R.props.size(), R.npcs.size(), R.things.size()], [g["blocks"].size(), g["props"].size(), g["npcs"].size(), g["things"].size()])
			for i in mini(R.blocks.size(), g["blocks"].size()):
				var b = R.blocks[i]
				same("%s block %d" % [at, i], [b.x, b.z, b.w, b.d, b.h, b.kind], g["blocks"][i])
			for i in mini(R.props.size(), g["props"].size()):
				var P = R.props[i]
				same("%s prop %s" % [at, P.id], [str(P.id), P.cx, P.zf, P.elev, P.wy, P.sort_off, P.layer if P.layer else ""], [str(g["props"][i][0])] + g["props"][i].slice(1))
			for i in mini(R.npcs.size(), g["npcs"].size()):
				var n = R.npcs[i]
				if n.follow != null:
					continue          # stands beside the hero, wherever each engine entered the room
				same("%s npc %s" % [at, n.id], [n.id, n.name, n.code, n.x, n.z, n.face], g["npcs"][i])
			for k in g["spawns"]:
				same("%s spawn %s" % [at, k], [R.spawns[k]["x"], R.spawns[k]["z"]], g["spawns"][k])
			for q in g["pts"]:
				w.p.x = q[0]
				w.p.z = q[1]
				w.p.y = q[2]
				var b = w.blocker(q[0], q[1], q[2])
				same("%s at %s" % [at, q.slice(0, 3)], [R.blocks.find(b) if b else -1, w.ground_at(q[0], q[1], q[2]), w.top_under(q[0], q[1]), w.cam_target(), w.cam_target_y()], q.slice(3))
		w.dispose()
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"rooms": rooms, "checks": checks, "failed": bad.size(), "first": bad.slice(0, 40)}))
	f.close()
	quit()
