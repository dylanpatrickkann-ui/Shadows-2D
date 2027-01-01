extends SceneTree
## godot --headless --path engine/godot -s tests/seating.gd -- <repo root> <out.json>
## Every entry of a room's "seating" names somebody who is there (or can be: a follower, the hero) or a prop, and drawings that exist;
## an entry moves the drawing and never the person; the ropes of a wreck come to rest and wake again.

const Content := preload("res://runtime/content.gd")
const Review := preload("res://tests/review.gd")
const Assets := preload("res://view/assets.gd")
const Pose := preload("res://view/pose.gd")

var bad := []
var n := 0


func ok(what: String, good: bool, got = null) -> void:
	n += 1
	if not good:
		bad.append("%s: %s" % [what, got])


func _init() -> void:
	var c := Content.new()
	c.load_bundle()
	var frames := {}
	for kind in ["spr", "nsh", "ns"]:
		for sheet in (["npc"] if kind == "ns" else c.tables[kind]):
			for f in c.sheet(kind, sheet):
				frames[str(f)] = true
	var people := {}
	for id in c.data["levels"]:
		var R0 = c.data["levels"][id]["rooms"]
		for r in (R0 if R0 is Array else R0.values()):
			for q in r.get("npcs", []):
				people[id + "/" + q["id"]] = true
			for S in r.get("seating", []):
				var at := "%s/%s" % [r["id"], S.get("who", S.get("prop"))]
				if S.get("prop"):
					ok(at, r.get("props", []).any(func(p): return p.get("id") == S["prop"]), "no such prop")
				else:
					ok(at, S.get("who") in [null, "hero", "evan", "alex", "sophetia"] or r.get("npcs", []).any(func(q): return q["id"] == S["who"]), "nobody of that name")
				if S.get("frames"):
					ok(at + " " + str(S["frames"]), frames.keys().any(func(f): return f.begins_with(S["frames"])), "no such drawing")
				ok(at + " knows its words", S.keys().all(func(k): return k in ["who", "prop", "frames", "x", "y", "h", "turn", "sort", "shadow", "notes"]), S.keys())
	var w = Review.prepare(c, {"level": "level1_errand", "room": "diner"})
	var pose := Pose.new()
	pose.setup(w, Assets.new(c))
	var who = w.npc("diner_booth_customer_0")
	var x0: float = who.x
	var q := pose.npc(who)
	var S: Dictionary = pose.seat(who.id, q)
	ok("a customer is drawn on the bench", not S.is_empty() and is_equal_approx(q["dx"], S["x"] * w.K), q.get("dx"))
	ok("and stays where he was", who.x == x0, who.x)
	w.dispose()
	w = Review.prepare(c, {"level": "act2_blue_rose_wreck", "room": "bw_beach", "hero": [1000, 300]})
	for i in 300:
		w.step(1.0 / 60)
		w.after_step()
	var R: Dictionary = w.tackle.ropes["bg_stay0"]
	var rev: int = R["rev"]
	for i in 30:
		w.step(1.0 / 60)
		w.after_step()
	ok("a rope that hangs still is left alone", R["on"] and R["rev"] == rev, R["rev"] - rev)
	w.tackle.command({"id": "bg_stay0", "slack": 0.2})
	w.step(1.0 / 60)
	w.after_step()
	ok("and moves again when somebody slackens it", w.tackle.ropes["bg_stay0"]["rev"] > rev)
	w.dispose()
	var f := FileAccess.open(OS.get_cmdline_user_args()[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": n, "failed": bad.size(), "first": bad}))
	f.close()
	quit()
