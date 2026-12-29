extends RefCounted
## Room fog (design/rules/room-fog.md): strips of a fog drawing, tiled across the view and drifting, behind the people or in front of
## them, and an even veil. A cinematic may thin or thicken all of it (w.fog). Never collides, never saved.

const RB := preload("res://runtime/room_builder.gd")

var w                       ## World
var assets


func setup(world, a) -> void:
	w = world
	assets = a


func _is(q: Dictionary, depth: String, none: String) -> bool:
	return (q["depth"] if q.get("depth") in ["front", "back"] else none) == depth


func any(depth: String) -> bool:
	var F = w.room.data.get("fog")
	return F is Dictionary and w.fog > 0 and ((F.get("veil") and _is(F["veil"], depth, "front")) or w.nn(F.get("layers"), []).any(func(q): return _is(q, depth, "back")))


func paint(ci: Node2D, depth: String) -> void:
	var F: Dictionary = w.room.data["fog"]
	var z: float = w.V["zoom"]
	var view := Rect2(-w.V["ox"] / z, -w.V["oy"] / z, w.W / z, w.H / z)
	for q in w.nn(F.get("layers"), []):
		var f = w.c.kit_frame(q.get("sprite")) if _is(q, depth, "back") and w.cond(q.get("if")) else null
		var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
		if tx == null:
			continue
		var at: float = w.jx(w.nn(q.get("x"), 0.0)) + w.nn(q.get("speed"), 0.0) * RB.K * w.t + view.position.x * (1 - w.nn(q.get("parallax"), 1.0))
		var y := RB.jsround((RB.FT + w.jz(q["y"]) if q.get("y") != null else w.room.floor_y[1]) - f["h"] + sin(w.t * TAU / w.nn(q.get("bob_period"), 8.0)) * w.nn(q.get("bob"), 0.0) * RB.K)
		var r: float = w.nn(f.get("res"), 1.0)
		var col := Color(1, 1, 1, minf(1.0, w.nn(q.get("alpha"), 1.0) * w.fog))
		var x := RB.jsround(view.position.x + fposmod(at - view.position.x, f["w"]) - f["w"])
		var top: float = y - ceilf((y - view.position.y) / f["h"]) * f["h"] if q.get("repeat_y") else y
		while x < view.end.x:
			var yy := top
			while yy == top or (q.get("repeat_y") and yy < view.end.y):
				ci.draw_texture_rect_region(tx, Rect2(x, yy, f["w"], f["h"]), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), col)
				yy += f["h"]
			x += f["w"]
	var V = F.get("veil")
	if V and _is(V, depth, "front"):
		ci.draw_rect(view, Color(Color(w.nn(V.get("color"), "#c9d0d6")), minf(1.0, w.nn(V.get("alpha"), 0.15) * w.fog)))
