extends RefCounted
## Draws runtime/effects.gd: pieces of effect sheets at any turn and stretch, behind the actors or over them. A new sheet needs no
## line here: its frames are kit frames (art/registry.json) with an offset from their anchor.

const FT := preload("res://runtime/room_builder.gd").FT
const Effects := preload("res://runtime/effects.gd")

var w                       ## World
var assets


func setup(world, a) -> void:
	w = world
	assets = a


## one frame, its anchor at (x, y), turned by rot, sx along and sy across; mirrored for face < 0
func blit(ci: Node2D, n: String, x: float, y: float, rot: float, sx: float, sy: float, face: int, alpha := 1.0) -> void:
	var f = w.c.kit_frame(n)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true) if f else null
	if tx == null:
		return
	var r: float = w.nn(f.get("res"), 1.0)
	ci.draw_set_transform_matrix(Transform2D(rot, Vector2(-sx if face < 0 else sx, sy), 0.0, Vector2(x, y)))
	ci.draw_texture_rect_region(tx, Rect2(w.nn(f.get("ox"), 0.0), w.nn(f.get("oy"), 0.0), f["w"], f["h"]), Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), Color(1, 1, 1, alpha))
	ci.draw_set_transform(Vector2.ZERO)


func any(layer: String) -> bool:
	return w.effects.live.any(func(e): return e["layer"] == layer) or (layer == "front" and w.alex.mine() and not w.arts.shots.is_empty())


func paint(ci: Node2D, layer: String) -> void:
	for e in w.effects.live:
		if e["layer"] != layer:
			continue
		var a := Effects.opacity(e)
		if a <= 0.003:
			continue
		if e["shape"] == "tendril":
			_tendril(ci, e["data"].get("line"), a)
		elif not e["frames"].is_empty():
			blit(ci, e["frames"][e["i"]], e["x"], FT + e["z"] - e["y"], e["rot"] * (-1 if e["face"] < 0 else 1), e["scale"], e["scale"], e["face"], a)
	if layer == "front" and w.alex.mine():
		for s in w.arts.shots:
			if s["id"] == "shadow_bolt":
				var P: Dictionary = w.alex.J["abilities"]["bolt_cast"]["projectile"]
				var face: int = -1 if s["vx"] < 0 else 1
				blit(ci, P["anim"] + str(int(floor((w.t - w.alex.bolt_since(s)) * P["fps"])) % 6), s["x"], FT + s["z"] - s["y"], atan2(s["vz"] * 0.6, absf(s["vx"])) * face, P["scale"], P["scale"], face)


## Shadow Grasp: lengths of tendril from the hand, and the claw at their end
func _tendril(ci: Node2D, L, a: float) -> void:
	if L == null:
		return
	var A: Vector2 = L[0]
	var D: Vector2 = L[1] - A
	var d := D.length()
	if d < 2:
		return
	var lg: float = w.alex.fxf["fx_grasp_tendril0"]["length"]
	var n := maxi(1, ceili(d / (lg * 0.85)))
	var face: int = -1 if D.x < 0 else 1
	var turn: float = D.angle() - (PI if face < 0 else 0.0)
	for i in n:
		blit(ci, "fx_grasp_tendril0", A.x + D.x * i / n, A.y + D.y * i / n + sin(w.t * 14 + i * 1.7) * 1.2, turn, d / n / lg * 1.05, w.alex.J["abilities"]["tendril_grasp"]["tendril"]["thickness"], face, a)
	if L[2]:
		var e: Vector2 = L[1] - D.normalized() * 8
		blit(ci, "fx_grasp_tendril1", e.x, e.y, turn, 0.8, 0.8, face, a)
