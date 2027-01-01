extends Node2D
## Draws the world: backdrop, light, contact shadows, depth-sorted actors and props, effects, world-anchored labels.
##
## Native: textures and quads (GPU), node transforms, modulate, shaders, clipping.
## Kept from the page: the oblique projection and the paint order. Order is the pair (depth k, height h), then list order; a
## Y-sorted node compares only y, so the stage computes the order and hands it to the renderer as draw indices.

const Figure := preload("res://view/figure.gd")
const RB := preload("res://runtime/room_builder.gd")
const Layer := preload("res://view/layer.gd")
const Lighting := preload("res://view/lighting.gd")
const Pose := preload("res://view/pose.gd")
const Atmosphere := preload("res://view/atmosphere.gd")
const ArtsView := preload("res://view/arts_view.gd")
const ForesightView := preload("res://view/foresight_view.gd")
const EffectsView := preload("res://view/effects_view.gd")
const Puppet := preload("res://view/puppet.gd")
const FogView := preload("res://view/fog_view.gd")
const SystemsView := preload("res://view/systems_view.gd")
const Facade := preload("res://view/facade.gd")
const FT := RB.FT
const D := RB.D
const W := 960.0
const H := 544.0
const HEADROOM := 80.0

var w
var assets
var pose
var lighting
var frame: Node2D           ## zoom + camera offset
var backdrop: Layer
var bg_light: Layer
var floor_layer: Layer
var actors: Node2D
var front: Layer
var world_light: Layer
var glow: Layer
var air: Layer
var mask: Layer
var walls: Node2D           ## wall-layer props: part of the scenery, under the light map, never tinted
var pools := {}             ## container -> [sprites, used]
var backdrop_key = null
var drawn_room = null
var light_mat := ShaderMaterial.new()
var glow_tex: GradientTexture2D
var facade                  ## streets and interiors composed from a recipe
var facade_now := {}        ## the room's recipe, empty for every other room
var bake_over: Layer        ## on top of the room's grade
var sky: SubViewport
var sky_layer: Layer
var sky_over: Layer
var bake: SubViewport       ## a kit room's fixed background at logical size, like the page's cached canvas
var bake_layer: Layer
var motion := {}            ## moving scenery of the room: {speed, tw, layers, order, masks, ax, ay}
var white: ImageTexture
var atmosphere
var arts_view
var systems_view
var effects_view
var puppet                  ## loose-limbed figures, ropes, sails, foam
var fog_view
var fog_back: Layer
var fog_front: Layer
var fx_back: Layer           ## drawn effects behind the actors
var fx_front: Layer
var light_floor: Layer       ## Sophetia's light, added to the picture: on the floor and in front
var light_front: Layer
var zones: Layer             ## what a light zone does to everything drawn before it
var zones_copy: BackBufferCopy
var zones_mat := ShaderMaterial.new()
var foresight_view
var dark: Layer              ## blindfold or mind sweep: the room falls away
var ghost: Node2D            ## the hero, still felt under a blindfold
var ghost_mat := ShaderMaterial.new()
var marks: Layer
var still := false          ## picture tests: nothing that drifts
var fill: Layer
var motion_t := 0.0
var motion_room = null


var label_font := FontFile.new()


func setup(world, a) -> void:
	label_font.data = FileAccess.get_file_as_bytes("res://fonts/barlow-latin-600-normal.woff2")
	label_font.oversampling = 4.0
	w = world
	assets = a
	pose = Pose.new()
	pose.setup(w, a)
	lighting = Lighting.new()
	lighting.w = w
	atmosphere = Atmosphere.new()
	atmosphere.setup(w, a, lighting)
	arts_view = ArtsView.new()
	arts_view.setup(w, a)
	systems_view = SystemsView.new()
	systems_view.setup(w)
	effects_view = EffectsView.new()
	effects_view.setup(w, a)
	puppet = Puppet.new()
	puppet.setup(w, a)
	fog_view = FogView.new()
	fog_view.setup(w, a)
	foresight_view = ForesightView.new(w)
	ghost_mat.shader = preload("res://view/grade.gdshader")
	ghost_mat.set_shader_parameter("saturation", 0.0)
	ghost_mat.set_shader_parameter("brightness", 1.6)
	light_mat.shader = preload("res://view/light_map.gdshader")
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.35, Color(1, 1, 1, 0.45))
	glow_tex = GradientTexture2D.new()
	glow_tex.gradient = g
	glow_tex.fill = GradientTexture2D.FILL_RADIAL
	glow_tex.fill_from = Vector2(0.5, 0.5)
	glow_tex.fill_to = Vector2(1.0, 0.5)
	var px := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	px.fill(Color.WHITE)
	white = ImageTexture.create_from_image(px)
	fill = Layer.new()
	fill.paint = func(ci): if w.room.cam: ci.draw_rect(Rect2(0, 0, W, H), Color(w.room.cam["fill"]))
	add_child(fill)
	bake = SubViewport.new()
	bake.transparent_bg = true
	bake.disable_3d = true
	bake.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(bake)
	bake_layer = Layer.new()
	bake_layer.paint = func(ci): _paint_kit(ci, w.room) if facade_now.is_empty() else facade.paint(ci, facade_now, w.rk.length() * 7919)
	bake_layer.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	bake.add_child(bake_layer)
	facade = Facade.new()
	facade.setup(w, a)
	bake_over = Layer.new()
	bake_over.paint = func(ci): if not facade_now.is_empty(): facade.paint_over(ci, facade_now)
	bake_over.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	bake.add_child(bake_over)
	sky = SubViewport.new()
	sky.disable_3d = true
	sky.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(sky)
	sky_layer = Layer.new()
	sky_layer.paint = func(ci): if facade_now.has("sky"): facade.paint_sky(ci, facade_now)
	sky_layer.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sky.add_child(sky_layer)
	sky_over = Layer.new()
	sky_over.paint = func(ci): if facade_now.has("sky"): facade.paint_haze(ci, facade_now)
	sky.add_child(sky_over)
	frame = Node2D.new()
	add_child(frame)
	backdrop = _layer(_paint_backdrop)
	walls = Node2D.new()
	frame.add_child(walls)
	bg_light = _layer(_paint_light)
	bg_light.material = light_mat
	fog_back = _layer(fog_view.paint.bind("back"))
	floor_layer = _layer(_paint_floor)
	light_floor = _layer(arts_view.light_floor)
	fx_back = _layer(effects_view.paint.bind("back"))
	actors = Node2D.new()
	frame.add_child(actors)
	fog_front = _layer(fog_view.paint.bind("front"))
	fx_front = _layer(effects_view.paint.bind("front"))
	front = _layer(_paint_front)
	light_front = _layer(arts_view.light_front)
	for l in [light_floor, light_front]:
		l.material = CanvasItemMaterial.new()
		l.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for l in [floor_layer, fog_back, fog_front, fx_back, fx_front]:
		l.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	world_light = _layer(_paint_light)
	world_light.material = light_mat
	zones_copy = BackBufferCopy.new()
	zones_copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	frame.add_child(zones_copy)
	zones_mat.shader = preload("res://view/zones.gdshader")
	zones = _layer(_paint_light)
	zones.material = zones_mat
	dark = _layer(foresight_view.dark)
	ghost = Node2D.new()
	frame.add_child(ghost)
	marks = _layer(foresight_view.paint)
	air = _layer(atmosphere.paint)
	glow = _layer(_paint_glow)
	glow.material = CanvasItemMaterial.new()
	glow.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	mask = Layer.new()
	mask.paint = _paint_mask
	add_child(mask)


func _layer(f: Callable) -> Layer:
	var l := Layer.new()
	l.paint = f
	frame.add_child(l)
	return l


## moving scenery follows the game's clock, also while nothing is drawn (tests)
func travel() -> void:
	if motion_room != w.room:
		motion_room = w.room
		motion = _motion_of(w.room)
		motion_t = w.t
	if not motion.is_empty():
		_motion_step(clampf(w.t - motion_t, 0.0, 0.1))
		motion_t = w.t


## one drawn frame, after World.after_step()
func render() -> void:
	var R = w.room
	travel()
	if drawn_room != R:
		drawn_room = R
		assets.enter_room(w)
		lighting.enter_room()
		backdrop_key = null
		fill.queue_redraw()
		facade_now = {} if R.painting else facade.of(R)
		if not R.painting and motion.is_empty():
			bake.size = Vector2i(int(maxf(ceilf(R.w), W)), int(H))
			bake_layer.material = facade.material(facade_now.get("grade"))
			bake_over.queue_redraw()
			if facade_now.has("sky"):
				sky.size = facade.sky_size(facade_now)
				sky_layer.material = bake_layer.material
				sky_layer.queue_redraw()
				sky_over.queue_redraw()
				sky.render_target_update_mode = SubViewport.UPDATE_ONCE
			bake_layer.queue_redraw()
			bake.render_target_update_mode = SubViewport.UPDATE_ONCE
	if not motion.is_empty():
		backdrop.queue_redraw()
	assets.poll()
	var q: Dictionary = w.quake
	var shake := Vector2.ZERO
	if q["t"] > 0 and w.cinema.cine == null:
		var a: float = q["a"] * q["t"] / q["d"]
		shake = Vector2(roundf(sin(w.t * 71.3) * a), roundf(sin(w.t * 53.7 + 1.3) * a * 0.6))
	var z: float = w.V["zoom"]
	frame.scale = Vector2(z, z)
	frame.position = Vector2(w.V["ox"], w.V["oy"]) + shake * z
	var key := [R]
	for l in (R.painting["layers"] if R.painting else []):
		key.append(w.cond(l.get("if")))
	if facade_now.has("sky"):
		key.append(w.V["ox"])
	if key != backdrop_key:
		backdrop_key = key
		backdrop.queue_redraw()
	# camera rooms copy pixels (nearest) unless the plate asks for smoothing; rooms without a camera object always filter
	backdrop.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if motion.get("dense", false) or (R.painting and R.painting["smooth"]) \
		else (CanvasItem.TEXTURE_FILTER_NEAREST if R.cam or not R.painting else CanvasItem.TEXTURE_FILTER_LINEAR)
	lighting.refresh()
	lighting.begin()
	view = Rect2(-frame.position / z, Vector2(W, H) / z).grow(24.0)
	var layered: bool = lighting.layered
	bg_light.visible = layered and lighting.inf["background"] > 0.02
	world_light.visible = lighting.screen_model()
	if bg_light.visible:
		lighting.apply(light_mat, "bg", lighting.inf["background"])
	elif world_light.visible:
		lighting.apply(light_mat, "all", 1.0)
	_actors()
	floor_layer.queue_redraw()
	front.queue_redraw()
	for on in [[fog_back, fog_view.any("back")], [fog_front, fog_view.any("front")], [fx_back, effects_view.any("back")], [fx_front, effects_view.any("front")], [light_floor, arts_view.lit() and not w.arts.prisms.is_empty()],
			[light_front, arts_view.lit() or not w.arts.beams.is_empty()], [zones, not lighting.zones.is_empty() and lighting.apply_zones(zones_mat)]]:
		on[0].visible = on[1]
		if on[1]:
			on[0].queue_redraw()
	zones_copy.visible = zones.visible
	dark.visible = w.foresight.blind or w.senses.sweep != null
	ghost.visible = w.foresight.blind
	marks.visible = foresight_view.active()
	if dark.visible:
		dark.queue_redraw()
	if marks.visible:
		marks.queue_redraw()
	var C = w.cinema.cine
	atmosphere.update()
	air.visible = not still and not atmosphere.emitters.is_empty()
	if air.visible:
		air.queue_redraw()
	glow.visible = (not still and atmosphere.active()) or (C != null and not C["beams"].is_empty()) or not lighting.emissive.is_empty() or lighting.src.any(func(L): return L["glow"] > 0)
	if glow.visible:
		glow.queue_redraw()
	mask.queue_redraw()


# ------------------------------------------------------------------ backdrop
func _paint_backdrop(ci: Node2D) -> void:
	var R = w.room
	if R.painting:
		var tx: ImageTexture = assets.texture(R.painting["image"], R.painting["smooth"])
		if tx:
			var s: float = R.painting["height"] / tx.get_height()
			ci.draw_texture_rect(tx, Rect2(0, R.painting["top"], tx.get_width() * s, R.painting["height"]), false)
			for l in R.painting["layers"]:
				if w.cond(l.get("if")):
					var lt: ImageTexture = assets.texture(str(l["image"]).trim_prefix("@asset:"))
					if lt:
						ci.draw_texture_rect(lt, Rect2(l["x"] * s, R.painting["top"] + l["y"] * s, lt.get_width() * s, lt.get_height() * s), false)
		return
	if facade_now.has("sky"):       # behind the street, at its own speed
		var left: float = -w.V["ox"] / w.V["zoom"]
		ci.draw_texture(sky.get_texture(), Vector2(left - RB.jsround(left * facade_now["par"]), 0))
	if motion.is_empty():
		ci.draw_texture(bake.get_texture(), Vector2.ZERO)
		for e in R.background:
			if e.get("direct"):
				_entry(ci, e, R)
	else:
		_paint_motion(ci, R)


## A room assembled from kit pieces: "background" entries in list order (kitBg on the page)
func _paint_kit(ci: Node2D, R) -> void:
	var wd := ceilf(R.w)
	var y0: float = roundf(R.cam["y0"]) if R.cam else 0.0
	var y1: float = roundf(R.cam["y1"]) if R.cam else H
	var dark := Color("#17111a")
	ci.draw_rect(Rect2(0, y0, wd, y1 - y0), dark)
	for e in R.background:
		if not e.get("direct"):
			_entry(ci, e, R)
	_kit_edges(ci, R)


func _kit_edges(ci: Node2D, R) -> void:
	var wd := ceilf(R.w)
	var y0: float = roundf(R.cam["y0"]) if R.cam else 0.0
	var y1: float = roundf(R.cam["y1"]) if R.cam else H
	var f1 := RB.jsround(R.floor_y[1])
	var dark := Color("#17111a")
	ci.draw_rect(Rect2(0, f1, wd, y1 - f1), dark)
	for q in [Rect2(0, y0, wd, 2), Rect2(0, y0, 2, y1 - y0), Rect2(wd - 2, y0, 2, y1 - y0)]:
		ci.draw_rect(q, dark)


## code-drawn night towers (rooms without a skyline sprite), with the page's own little generator
func _towers(ci: Node2D, x: float, y: float, ew: float, eh: float) -> void:
	var seed_ := [int(x * 31 + y)]
	var r := func() -> float:
		seed_[0] = fmod(float(seed_[0]) * 16807.0, 2147483647.0)
		return float(seed_[0]) / 2147483647.0
	var i := 0.0
	while i < ew:
		var bh := RB.jsround(eh * (0.3 + r.call() * 0.45))
		ci.draw_rect(Rect2(x + i, y - bh, 5, bh), Color("#14122a"))
		for k in 3:
			if r.call() < 0.5:
				var a: float = floorf(r.call() * 3)
				var b: float = floorf(r.call() * (bh - 5))
				ci.draw_rect(Rect2(x + i + 1 + a, y - bh + 3 + b, 1, 1), Color(1, 0.784, 0.431, 0.75))
		i += 6


## scenery nobody has drawn yet: a flat wall or a plain floor (phStatic on the page)
func _plain(ci: Node2D, e: Dictionary, R) -> void:
	var P: Dictionary = e["placeholder"]
	var wd := ceilf(R.w)
	if P.get("kind") == "floor":
		var f0 := RB.jsround(R.floor_y[0])
		var f1 := RB.jsround(R.floor_y[1])
		ci.draw_rect(Rect2(0, f0, wd, f1 - f0), Color(P.get("color", "#4a3a30")))
		var y := f0 + 6
		while y < f1:
			ci.draw_rect(Rect2(0, y, wd, 1), Color(P["line"]) if P.get("line") else Color(0, 0, 0, 0.18))
			y += 8
	elif P.get("kind") == "panel":
		var at: Dictionary = e["pos"] if e.get("pos") else {"x": 0.0, "y": RB.FY0}
		var sz: Dictionary = e["size"] if e.get("size") else {"w": R.jw, "h": 100.0}
		var x := RB.jsround(RB.jx(at["x"]))
		var yb := RB.jsround(FT + RB.jz(at["y"]))
		var ew := RB.jsround(RB.jx(sz["w"]))
		var eh := RB.jsround(RB.jx(sz["h"]))
		ci.draw_rect(Rect2(x, yb - eh, ew, eh), Color(P.get("color", "#3a3040")))
		if P.get("stripe"):
			ci.draw_rect(Rect2(x, yb - RB.jsround(eh * 0.32), ew, maxf(1.0, RB.jsround(RB.jx(w.nn(P.get("stripe_h"), 4.0))))), Color(P["stripe"]))


func _entry(ci: Node2D, e: Dictionary, R) -> void:
	if e.get("placeholder"):
		_plain(ci, e, R)
		return
	if e.get("exterior"):
		_exterior(ci, e)
		return
	var f = w.c.kit_frame(e.get("sprite"))
	if f == null:
		return
	var wd := ceilf(R.w)
	var fw: float = f["w"]
	var fh: float = f["h"]
	if e.get("floor"):
		var y := RB.jsround(R.floor_y[0])
		var f1 := RB.jsround(R.floor_y[1])
		while y < f1:
			var x := 0.0
			while x < wd:
				_piece(ci, f, x, y, minf(fw, wd - x), minf(fh, f1 - y))
				x += fw
			y += fh
		return
	if e.get("pos") == null:
		return
	var x0 := RB.jsround(RB.jx(e["pos"]["x"]))
	var yb := RB.jsround(FT + RB.jz(e["pos"]["y"]))
	for r in int(w.nn(e.get("rows"), 1)):
		var yr := yb - r * fh
		if e.get("repeat_x"):
			var x1: float = RB.jsround(RB.jx(e["to_x"])) if e.get("to_x") != null else wd
			var x := x0
			while x < x1:
				_piece(ci, f, x, yr - fh, minf(fw, x1 - x), fh)
				x += fw
		else:
			_piece(ci, f, x0, yr - fh, fw, fh)


# --- moving scenery (background entries with "motion"; design/rules/animated-backgrounds-and-perception.md)
func _motion_of(R) -> Dictionary:
	if R.painting or not R.background.any(func(e): return e.get("motion")):
		return {}
	var bm: Dictionary = w.nn(R.data.get("background_motion"), {})
	var masks := {}
	for id in w.nn(bm.get("masks"), {}):
		masks[id] = bm["masks"][id].map(func(q):
			var a := RB.jsround(RB.jx(q["w"]))
			var b := RB.jsround(RB.jx(q["h"]))
			return Rect2(RB.jsround(RB.jx(q["x"])), RB.jsround(FT + RB.jz(q["y"])) - b, a, b))
	var dense: bool = R.background.any(func(e): var f = w.c.kit_frame(e.get("sprite")); return f and w.nn(f.get("res"), 1.0) > 1)
	return {"dense": dense, "speed": RB.jx(w.nn(bm.get("speed"), 0.0)), "masks": masks, "pause": bm.get("in_dialogue") == "pause", "phase": {}, "tw": null,
		"ax": RB.jx(bm["camera_anchor_x"]) if bm.get("camera_anchor_x") != null else RB.jsround(R.w) / 2, "ay": FT + RB.jz(bm["camera_anchor_y"]) if bm.get("camera_anchor_y") != null else null}


func _motion_step(dt: float) -> void:
	var q = w.scene_speed       # effect background_speed: {target, duration, ease, t0}
	if q != null and not is_same(q, motion["tw"]):
		motion["tw"] = q
		motion["from"] = motion["speed"]
	if q != null:
		var u: float = clampf((w.t - q["t0"]) / q["dur"], 0, 1) if q["dur"] > 0 else 1.0
		motion["speed"] = lerpf(motion["from"], RB.jx(q["target"]), u if q["linear"] else u * u * (3 - 2 * u))
	if motion["pause"] and not w.dlg.is_empty():
		return
	var i := 0
	for e in w.room.background:
		var m = e.get("motion")
		if m:
			var v: Dictionary = w.nn(m.get("velocity"), {})
			var ph: Array = motion["phase"].get(i, [RB.jx(w.nn(m.get("initial_phase"), 0.0)), 0.0])
			ph[0] += dt * (motion["speed"] * w.nn(m.get("travel_factor"), 1.0) + RB.jx(w.nn(v.get("x"), 0.0)))
			ph[1] += dt * RB.jx(w.nn(v.get("y"), 0.0))
			motion["phase"][i] = ph
		i += 1


func _paint_motion(ci: Node2D, R) -> void:
	var z: float = w.V["zoom"]
	var top: float = roundf(R.cam["y0"]) if R.cam else 0.0
	ci.draw_rect(Rect2(0, top, ceilf(R.w), (roundf(R.cam["y1"]) if R.cam else H) - top), Color("#17111a"))
	var cx: float = (W / 2 - w.V["ox"]) / z - motion["ax"]
	var cy: float = (H / 2 - w.V["oy"]) / z - motion["ay"] if motion["ay"] != null else 0.0
	for i in R.background.size():
		var e: Dictionary = R.background[i]
		var m = e.get("motion")
		if not m:
			_entry(ci, e, R)
			continue
		var f = w.c.kit_frame(e.get("sprite"))
		if f == null:
			continue
		var fw: float = f["w"]
		var fh: float = f["h"]
		if e.get("size"):
			fw = maxf(1.0, RB.jsround(RB.jx(e["size"]["w"])))
			fh = maxf(1.0, RB.jsround(RB.jx(e["size"]["h"])))
		var per := maxf(1.0, RB.jsround(fw + RB.jx(w.nn(m.get("gap"), 0.0))))
		var ph: Array = motion["phase"].get(i, [RB.jx(w.nn(m.get("initial_phase"), 0.0)), 0.0])
		var pos: Dictionary = w.nn(e.get("pos"), {"x": 0.0, "y": RB.FY0})
		var ox: float = RB.jx(pos["x"]) - ph[0] + cx * w.nn(m.get("camera_factor"), 0.0)
		var oy: float = RB.jsround(FT + RB.jz(pos["y"]) - fh + ph[1] + cy * w.nn(m.get("camera_factor_y"), 0.0))
		var rects: Array = motion["masks"].get(m.get("mask"), [Rect2(0, 0, maxf(R.w, W), H)])
		var bx := INF
		for q in rects:
			bx = minf(bx, q.position.x)
		var rep: bool = m.get("repeat_x") != false
		if rep:
			ox = bx + fposmod(ox - bx, per) - per
		ox = RB.jsround(ox)
		var col := Color(1, 1, 1, w.nn(m.get("alpha"), 1.0))
		if m.get("tint"):    # the page recolours the frame pixel by pixel and keeps lit windows; this is its average effect
			var am: float = m["tint"].get("amount", 0.62) if m["tint"] is Dictionary else 0.62
			col = Color(lerpf(1, 0.094 * 1.6, am), lerpf(1, 0.137 * 1.6, am), lerpf(1, 0.29 * 1.6, am), col.a)
		var tx: ImageTexture = assets.texture(w.c.kit_image(f), true)
		var r: float = w.nn(f.get("res"), 1.0)
		for q in rects:
			var x := ox
			while x < q.end.x:
				var d := Rect2(x, oy, fw, fh).intersection(q)
				if d.has_area():
					var k := Vector2(f["w"] * r / fw, f["h"] * r / fh)
					ci.draw_texture_rect_region(tx, d, Rect2(Vector2(f["x"], f["y"]) + (d.position - Vector2(x, oy)) * k, d.size * k), col)
				if not rep:
					break
				x += per
	_kit_edges(ci, R)


func _piece(ci: Node2D, f: Dictionary, x: float, y: float, sw: float, sh: float) -> void:
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true)
	if tx:
		var r: float = w.nn(f.get("res"), 1.0)
		ci.draw_texture_rect_region(tx, Rect2(RB.jsround(x), RB.jsround(y), sw, sh), Rect2(f["x"], f["y"], sw * r, sh * r))


func _exterior(ci: Node2D, e: Dictionary) -> void:
	if e.get("size") == null:
		return
	var x := RB.jsround(RB.jx(e["pos"]["x"]))
	var y := RB.jsround(FT + RB.jz(e["pos"]["y"]))
	var ew := RB.jsround(RB.jx(e["size"]["w"]))
	var eh := RB.jsround(RB.jx(e["size"]["h"]))
	var a: Array = ["#3a4a7a", "#d08a5a"] if e["exterior"] == "dusk" else ["#9fb8d0", "#e8dcc0"]
	if e["exterior"] == "night":
		var m := y - eh * 0.3
		var c0 := Color("#090b22")
		var c1 := Color("#1e1a44")
		var c2 := Color("#3a2a5a")
		ci.draw_polygon([Vector2(x, y - eh), Vector2(x + ew, y - eh), Vector2(x + ew, m), Vector2(x, m)], [c0, c0, c1, c1])
		ci.draw_polygon([Vector2(x, m), Vector2(x + ew, m), Vector2(x + ew, y), Vector2(x, y)], [c1, c1, c2, c2])
	else:
		ci.draw_polygon([Vector2(x, y - eh), Vector2(x + ew, y - eh), Vector2(x + ew, y), Vector2(x, y)], [Color(a[0]), Color(a[0]), Color(a[1]), Color(a[1])])
	var f = w.c.kit_frame(e.get("sprite"))
	if f == null:
		if e["exterior"] == "night":
			_towers(ci, x, y, ew, eh)
		return
	var box := Rect2(x, y - eh, ew, eh)
	var tx: ImageTexture = assets.texture(w.c.kit_image(f), true)
	var r: float = w.nn(f.get("res"), 1.0)
	var sx: float = x + RB.jsround(RB.jx(w.nn(e.get("sprite_x"), 0.0)))
	var by: float = y + RB.jsround(RB.jx(w.nn(e.get("sprite_drop"), 0.0))) - f["h"]
	var xx: float = sx - f["w"] if sx > x else sx
	while xx < x + ew:
		var d := Rect2(xx, by, f["w"], f["h"]).intersection(box)
		if d.has_area():
			ci.draw_texture_rect_region(tx, d, Rect2(Vector2(f["x"], f["y"]) + (d.position - Vector2(xx, by)) * r, d.size * r))
		xx += f["w"]


# ------------------------------------------------------------------ actors and props
func _put(list: Array, k: float, h: float, q: Dictionary, x: float, y: float, scale := 1.0, alpha := 1.0, tint := Color.WHITE, rot := 0.0) -> void:
	if q.is_empty():
		return
	if q.has("hang"):         # on a rope: the rope already knows which ship it is tied to
		x = q["hang"]["at"].x
		y = q["hang"]["at"].y
		rot = q["hang"]["rot"]
		q["exact"] = true
	elif carried != null:
		q["rig"] = carried
	var src: Rect2 = q["rect"]
	var flip: bool = q["flip"]
	rot += q.get("turn", 0.0)
	if q.get("left"):
		var i: Array = assets.cell("nsh", q.get("sheet", ""), q["left"])
		if not i.is_empty():
			src = i[1]
	var tx: ImageTexture = assets.texture(q["src"], q.get("mip", false))
	if tx == null:
		return
	if src.get_area() > 1.5e6:      # plate-sized pieces are never tinted per entity (they are lit as scenery)
		tint = Color.WHITE
	var sc: float = scale * q.get("scale", 1.0)
	var off := Vector2(-q["ax"] * sc, -q["ay"] * sc)
	var at := Vector2(RB.jsround(x + q.get("dx", 0.0)), RB.jsround(y + q.get("dy", 0.0))) + off.rotated(rot)
	if rot == 0.0 and sc == 1.0:
		at = Vector2(RB.jsround(x + off.x + q.get("dx", 0.0)), RB.jsround(y + off.y + q.get("dy", 0.0)))
	if q.get("exact"):       # smoothed plates are placed between pixels
		var sq: float = q.get("squash", 1.0)
		at = Vector2(x, y) + Vector2(off.x * sq, off.y).rotated(rot)
	elif q.get("mirror") and rot == 0.0:      # props with flip_x are mirrored about their own position after rounding
		at.x = 2 * x - at.x - q["w"] * sc
	var rig: Variant = q.get("rig")
	if rig != null:
		at = rig * at
		rot += rig.get_rotation()
		sc *= rig.get_scale().x
	var sz := Vector2(q["w"] * sc * q.get("squash", 1.0) / src.size.x, q["h"] * sc / src.size.y)
	var T: Array = assets.packed(q["src"], src)
	if T[0] != src:
		if T[0].size.x == 0.0:
			return
		at += (Vector2(src.size.x - T[1].x - T[0].size.x if flip else T[1].x, T[1].y) * sz).rotated(rot)
		src = T[0]
	if q.get("clip_y") != null and rot == 0.0:      # someone behind a counter: nothing below its edge
		src.size.y = minf(src.size.y, maxf(0.0, (q["clip_y"] - at.y) / sz.y))
	list.append([k, h, list.size(), tx, src, flip, sz, q.get("nearest", true), rot, at, Color(tint.r, tint.g, tint.b, alpha), q.get("mat")])


## something that paints itself (a figure, a rope, a sail) at its place in the paint order
## `sig`: everything the drawing depends on. While it stays the same the finished drawing is used again; null: it moves all the time
func _own(list: Array, k: float, h: float, at: Vector2, size: Vector2, rot: float, paint: Callable, rig: Variant = null, sig: Variant = null) -> void:
	if rig != null:
		at = rig * at
		rot += rig.get_rotation()
		size *= rig.get_scale().x
	list.append([k, h, list.size(), null, Rect2(), false, size, false, rot, at, Color.WHITE, null, null, paint, sig])


func _quad(list: Array, k: float, x: float, y: float, a: float, b: float, col: Color) -> void:
	list.append([k, 0.0, list.size(), white, Rect2(0, 0, 1, 1), false, Vector2(a, b), true, 0.0, Vector2(x, y), col, null])


## The pool's sprites are taken in paint order, so child order is paint order and nothing has to be re-sorted by the engine.
func _show(list: Array, into: Node2D) -> void:
	if not pools.has(into):
		pools[into] = [[], 0]
	var pool: Array = pools[into][0]
	for i in list.size():
		if i == pool.size():
			var n := Sprite2D.new()
			n.centered = false
			n.region_enabled = true
			into.add_child(n)
			pool.append(n)
		var q: Array = list[i]
		var s: Sprite2D = pool[i]
		s.visible = true
		s.texture = q[3]
		s.region_rect = q[4]
		s.flip_h = q[5]
		s.scale = q[6]
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if q[7] else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		s.rotation = q[8]
		s.position = q[9]
		s.self_modulate = q[10]
		s.material = q[11]
		var F = figures.get(s)
		var own = painters.get(s)
		if q.size() > 13:
			if own == null:
				own = Layer.new()
				own.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
				s.add_child(own)
				painters[s] = own
			own.visible = true
			if q[14] == null or own.sig != q[14]:
				own.paint = q[13]
				own.sig = q[14]
				own.queue_redraw()
		elif own != null:
			own.visible = false
		if q.size() > 12 and q[12] != null:
			if F == null:
				F = Figure.new()
				s.add_child(F)
				figures[s] = F
			F.show_enemy(w, q[12][0], q[12][1], q[12][2])
		elif F != null:
			F.visible = false
	for i in range(list.size(), pools[into][1]):
		pool[i].visible = false
	pools[into][1] = list.size()


var painters := {}              ## pool sprite -> the self-painting layer hanging under it
var figures := {}               ## pool sprite -> the code-drawn enemy hanging under it
var carried: Variant = null     ## rig transform of the prop or actor being placed
var view := Rect2()             ## what the camera shows, in stage coordinates, with a little room around it


## nothing of a drawing that reaches `far` from this point can be in the picture
func _away(at: Vector2, far: float) -> bool:
	if carried != null:
		at = carried * at
		far *= carried.get_scale().x
	return not view.grow(far).has_point(at)


func _actors() -> void:
	var list := []
	var wall_list := []
	var p = w.p
	var R = w.room
	for b in R.blocks:      # the only collider with a look of its own: placeholder hospital walls, cut low so the guard stays visible
		if b.art == "hospital_wall":
			var yt: float = FT + b.z - 26
			var yf: float = yt + b.d
			var k: float = b.z + b.d
			_quad(list, k, b.x, yf, b.w, 26, Color("#556471"))
			_quad(list, k, b.x, yt, b.w, b.d, Color("#8d9ba9"))
			_quad(list, k, b.x, yt, b.w, 2, Color(1, 0.88, 0.745, 0.18))
			_quad(list, k, b.x, yf, b.w, 2, Color(0, 0, 0, 0.35))
			for q in [[b.x, yt, b.w, 2.0], [b.x, yf + 24, b.w, 2.0], [b.x, yt, 2.0, b.d + 26], [b.x + b.w - 2, yt, 2.0, b.d + 26]]:
				_quad(list, k, q[0], q[1], q[2], q[3], Color(0.04, 0.024, 0.055, 0.8))
	for P in R.props:
		if (P.cond != null and not w.cond(P.cond)) or P.hid or (P.wall and not (P.top or P.states or P.layer == "wall" or P.elev or P.anims or P.haze)):
			continue
		carried = w.cinema.rig_of("props", P.id)
		if P.layer == "wall":
			_prop(wall_list, P, 0.0)     # list order
		else:
			_prop(list, P, P.zf + P.sort_off)
	carried = null
	_show(wall_list, walls)
	for e in R.enemies:
		if e.gone or (e.hidden and not e.dead) or (e.dead and e.dead_t > 2.2 and not e.spared and not w.combat.look(e).get("keep_wreck")):
			continue
		var y: float = FT + e.z - e.y
		var t: Color = lighting.tint(e.x, y - 20, "characters")
		if e.flash > 0 and not e.dead:
			t = Color(1.8, 1.8, 1.8)
		var LK: Dictionary = w.combat.look(e)
		var shape: String = w.nn(LK.get("kind"), "drone" if e.ai == null else "figure")
		if shape == "drone":
			var st0: String = e.state
			if e.ai != null:
				st0 = "windup" if e.ph == "tell" else ("charge" if e.ph == "active" else ("stall" if e.st == e.ai["stagger"]["state"] else "hover"))
			_drone(list, e, t, st0, w.nn(LK.get("scale"), 1.0))
		elif shape != "sprite":
			list.append([e.z, e.y, list.size(), null, Rect2(), false, Vector2.ONE, true, 0.0, Vector2.ZERO, Color.WHITE, null, [e, lighting.tint(e.x, y - 20, "characters"), 0.42 + 0.12 * sin(w.t * 20 + e.x) if e.illusion else 1.0]])
		else:
			_put(list, e.z, e.y, pose.enemy(e), RB.jsround(e.x), FT + e.z - (e.y - e.ty), 1.0, 0.42 + 0.12 * sin(w.t * 20 + e.x) if e.illusion else 1.0, t)
	for n in w.npcs_here():
		var y: float = FT + n.z - n.y
		carried = w.cinema.rig_of("actors", n.id)
		var q: Dictionary = pose.npc(n)
		if q.has("frame"):
			w.audio.frame(n, q["sheet"], q["frame"])
		if n.clip_below != null:
			q["clip_y"] = n.clip_below
		var seat: Dictionary = pose.seat(n.id, q)
		var k: float = n.z + (18 if n.sit else 0) + n.sort_off + _nearer(seat)
		var t: Color = lighting.tint(n.x, y - 30, "characters")
		if n.sheet and w.rigs.has(n.sheet) and not n.pair_hidden:
			if _away(Vector2(n.x, y), 150.0 * n.scale):
				continue
			var m: Array = w.tackle.motion_of(n)
			var z: float = n.scale * w.rigs.people[n.sheet]["man"].get("scale", 1.0)
			_own(list, k, n.y, Vector2(n.x, y), Vector2(-z if n.face <= 0 else z, z), 0.0, puppet.figure.bind(n.sheet, w.rigs.at(n.sheet, m[0], m[1]), t, m[0] in ["aim", "threaten", "drunk"]), carried)
			continue
		_held(list, k, n.y, n.id, q, "behind", n.x, y, n.face, n.scale, t)
		_put(list, k, n.y, q, n.x, y, n.scale, 1.0, t)
		_held(list, k, n.y, n.id, q, "front", n.x, y, n.face, n.scale, t)
	carried = w.cinema.rig_of("actors", "hero")
	if not p.hidden and not R.hide_hero and not p.pair_hidden:
		var q: Dictionary = pose.hero()
		if q.has("frame"):
			w.audio.frame(p, q["sheet"], q["frame"])
		var y: float = FT + p.z - p.y
		var seat: Dictionary = pose.seat("hero", q)
		var k: float = p.z + _nearer(seat)
		if p.hide_below != null:
			k = p.hide_below["z"] + 0.5
		else:
			for b in w.solids():
				if w.ov(p.x, p.z, b) and p.y >= b.h - 6:
					k = maxf(k, b.z + b.d + 0.5)
		var t: Color = lighting.tint(p.x, y - 30, "characters")
		if p.dash != null:
			for i in [0.06, 0.03]:
				_put(list, k, p.y, q, p.x - p.dash["vx"] * i, y, R.hero_scale, 0.3, t)
		var rot: float = sin(w.t * 2.1) * 0.07 + (p.lurch["vx"] * 0.0008 if p.lurch != null else 0.0) if w.drunk else 0.0
		if w.foresight.blind:
			var felt := []
			_put(felt, k, p.y, q.merged({"mat": ghost_mat}, true), p.x, y, R.hero_scale, 0.6)
			_show(felt, ghost)
		if not q.is_empty() and not q.has("held") and q.get("kind") == "spr" and not w.wardrobe.attach.get("hero", []).is_empty():
			q["held"] = pose.drawn(q["frame"])
		var a: float = 0.45 if p.inv > 0 and p.dash == null and w.alex.ko == null and int(floor(w.t * 16)) % 2 else (0.15 if p.tp != null and w.alex.frame == null else 1.0)
		_held(list, k, p.y, "hero", q, "behind", p.x, y, p.face, R.hero_scale, t)
		_put(list, k, p.y, q, p.x, y, R.hero_scale, a, t, rot)
		_held(list, k, p.y, "hero", q, "front", p.x, y, p.face, R.hero_scale, t)
	_rigging(list)
	list.sort_custom(func(a, b): return a[0] < b[0] if a[0] != b[0] else (a[1] < b[1] if a[1] != b[1] else a[2] < b[2]))
	carried = null
	_show(list, actors)


## how much nearer to the eye an entry of "seating" puts somebody in the paint order
func _nearer(S: Dictionary) -> float:
	return (w.nn(S.get("y"), 0.0) + w.nn(S.get("sort"), 0.0)) * RB.K


## the entry of "seating" somebody is drawn by now ({} for everybody else): their shadow follows it
func _seated(who: String, q: Dictionary) -> Dictionary:
	return pose.seat(who, q) if w.room.data.get("seating") else {}


## ropes and foam of the room and of the running scene
func _rigging(list: Array) -> void:
	carried = null
	for id in w.tackle.ropes:
		var q: Dictionary = w.tackle.ropes[id]
		if q["on"] and q["pts"].size() > 0:
			if not view.intersects(q["box"]):
				continue
			var m: Vector2 = q["pts"][q["pts"].size() / 2]
			var t: Color = lighting.tint(m.x, m.y, "props")
			_own(list, w.jz(w.nn(q["d"].get("depth"), 340.0)), 0.0, Vector2.ZERO, Vector2.ONE, 0.0, puppet.rope.bind(q, t), null, [w.room, id, q["rev"], q["cut"], q["d"], t])
	for b in w.cinema.cine["beams"] if w.cinema.cine != null else []:      # shadow is painted among the people, light over them (_beams)
		if b["k"] == "strokes" and b["t"] < b["d"] and not b["v"].get("light"):
			_own(list, w.jz(w.nn(b["v"].get("depth"), 340.0)), 0.0, Vector2.ZERO, Vector2.ONE, 0.0, _strokes.bind(b))
	for d in w.nn(w.room.data.get("rigging"), []):
		if d.get("kind") in ["foam", "prints"] and (d.get("if") == null or w.cond(d["if"])):
			var A: Variant = w.tackle.spot(d["from"])
			var B: Variant = w.tackle.spot(d["to"])
			if A != null and B != null and view.grow(40.0).intersects(Rect2(A, Vector2.ZERO).expand(B).grow(1.0)):
				var t: Color = lighting.tint((A.x + B.x) / 2, A.y, "props")
				_own(list, w.jz(w.nn(d.get("depth"), 340.0)), 0.0, Vector2.ZERO, Vector2.ONE, 0.0, (puppet.foam if d["kind"] == "foam" else puppet.prints).bind(d, A, B, t), null,
					null if d["kind"] == "foam" else [d, A, B, t])


## how far a ship under someone's feet has carried them, for their shadow
func _afloat(id: String, x: float, y: float) -> Vector2:
	var r: Variant = w.tackle.vessel_of("actors", id)
	return r * Vector2(x, y) - Vector2(x, y) if r != null else Vector2.ZERO


## what someone holds, at the anchor of the frame they show (content/attachments; anchors live in the costume)
func _held(list: Array, k: float, h: float, key: String, q: Dictionary, layer: String, x: float, y: float, face: int, scale: float, tint: Color) -> void:
	var F = q.get("held")
	for id in (w.wardrobe.attach.get(key, []) if F else []):
		var A: Dictionary = w.wardrobe.fx.attachment({"attachment": id, "costume": F[0], "anim": F[1], "frame": F[2], "face": face})
		var f = w.c.kit_frame(A["sprite"]["frame"]) if A["ok"] and not A["hidden"] and A["draw"] == layer and A["sprite"] else null
		if f:
			var r: float = w.nn(f.get("res"), 1.0)
			_put(list, k, h, {"src": w.c.kit_image(f), "rect": Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), "w": f["w"], "h": f["h"], "ax": f["w"] / 2, "ay": f["h"] / 2, "flip": A["flip"], "nearest": false, "mip": true},
				x + A["x"] * scale, y + A["y"] * scale, A["scale"] * scale, 1.0, tint, deg_to_rad(A["rotate"]))


func _prop(list: Array, P, k: float) -> void:
	var moved := Vector2.ZERO        # a chair that goes with the one who sits on it
	for S in w.nn(w.room.data.get("seating"), []):
		if S.get("prop") == P.id:
			moved = Vector2(w.nn(S.get("x"), 0.0), w.nn(S.get("y"), 0.0) - w.nn(S.get("h"), 0.0)) * RB.K
			k += _nearer(S)
	var y: float = FT + P.zf - P.elev
	var n = null if P.composite else pose.prop_sprite(P)
	var f = w.c.kit_frame(n) if n != null else null
	var b := Vector2.ZERO
	if f != null:
		b = lighting.prop_base(P) + moved
		if _away(Vector2(b.x, FT + P.zf - P.elev), (f["w"] + f["h"] + absf(b.y - FT - P.zf)) * 2.0 * maxf(1.0, P.scale)):
			return
	var tint: Color = Color.WHITE if P.unlit or P.layer == "wall" else lighting.tint(P.cx, y - 12, "props")
	if P.composite:
		var tx: ImageTexture = assets.texture(str(P.composite["image"]).trim_prefix("@asset:"))
		if tx == null:
			return
		var C: Dictionary = P.composite
		var cols: float = w.nn(C.get("columns"), 1.0)
		var cw: float = tx.get_width() / cols
		var ch: float = tx.get_height() / w.nn(C.get("rows"), 1.0)
		var pf = w.cinema.cine["prop_frame"] if w.cinema.cine != null else null
		var i: float = pf["index"] if pf and pf.get("id") == P.id else 0.0
		var r := Rect2(fmod(i, cols) * cw, floorf(i / cols) * ch, cw, ch)
		if C.get("crop"):
			r = Rect2(C["crop"][0], C["crop"][1], C["crop"][2], C["crop"][3])
		var dw := RB.jx(C["width"])
		var dh := RB.jx(C["height"])
		_put(list, k, 0.0, {"src": str(C["image"]).trim_prefix("@asset:"), "rect": r, "w": dw, "h": dh, "ax": dw / 2, "ay": dh, "flip": RB.yes(C.get("flip_x")), "nearest": not C.get("smooth"), "exact": true}, P.cx, y, 1.0, P.alpha, tint)
		return
	if f == null:
		for part in P.m.get("parts", []):   # legacy prop board
			var q = w.c.tables["propr"].get("%d_%d" % [part[0], part[1]])
			if q:
				var s: float = P.m["s"]
				var dx: float = part[2] * s / 0.5 if part.size() > 2 else 0.0
				var dy: float = part[3] * s / 0.5 if part.size() > 3 else 0.0
				_put(list, k, 0.0, {"src": "art/atlases/prototype/haven_props.png", "rect": Rect2(q[0], q[1], q[2], q[3]), "w": q[2] * s, "h": q[3] * s, "ax": q[2] * s / 2, "ay": q[3] * s, "flip": false, "nearest": false},
					P.cx + dx, y - P.m.get("lift", 0.0) - P.m.get("pole", 0.0) - dy, 1.0, 1.0, tint)
		return
	var r: float = w.nn(f.get("res"), 1.0)
	var ax: float = f["w"] / 2.0
	var ay: float = f["h"]
	if f.get("pivot") is Array:
		ax = f["pivot"][0]
		ay = f["pivot"][1]
	var yy: float = b.y - P.elev
	if P.scale != 1.0:       # scaled about its authored floor point, as the page does
		yy = P.wy - P.elev + (b.y - P.wy) * P.scale
	if P.data.get("cloth") and f.get("anchors") and f["anchors"].has("clew"):
		_own(list, k, 0.0, Vector2(b.x, yy), Vector2(P.scale, P.scale), P.rot, puppet.sail.bind(f, P.data["cloth"], Color(tint.r, tint.g, tint.b, P.alpha)), carried)
		return
	_put(list, k, 0.0, {"src": w.c.kit_image(f), "rect": Rect2(f["x"], f["y"], f["w"] * r, f["h"] * r), "w": f["w"], "h": f["h"], "ax": ax, "ay": ay, "flip": P.flip_x, "nearest": r == 1.0, "mat": _special(P), "mirror": P.flip_x}, b.x, yy + (0.0 if P.scale == 1.0 else moved.y * (1 - P.scale)), P.scale, P.alpha, tint, P.rot)


var specials := {}


func _special(P) -> Material:      ## grade, haze or blend mode; one material shared by every prop that asks for the same
	var g = null
	if w.room.data.get("grade") and not (P.top or P.states or P.layer == "wall" or P.elev or P.anims or P.haze) and w.room.background.any(func(e): return w.c.data["facades"].has(e.get("sprite"))):
		g = w.room.data["grade"]
	if not P.haze and not P.blend and not g:
		return null
	var key := JSON.stringify([P.haze, P.blend, g])
	if specials.has(key):
		return specials[key]
	if P.blend and not P.haze:
		var m := CanvasItemMaterial.new()
		m.blend_mode = {"lighter": CanvasItemMaterial.BLEND_MODE_ADD, "screen": CanvasItemMaterial.BLEND_MODE_ADD, "multiply": CanvasItemMaterial.BLEND_MODE_MUL}.get(P.blend, CanvasItemMaterial.BLEND_MODE_MIX)
		specials[key] = m
		return m
	var m := ShaderMaterial.new()
	m.shader = preload("res://view/grade.gdshader")
	var q: Array = lighting.rgb(P.haze.get("color", "#b9c2cc") if P.haze else w.nn(g.get("tint"), "#ffffff"))
	m.set_shader_parameter("air", Vector3(q[0], q[1], q[2]))
	m.set_shader_parameter("amount", clampf(w.nn(P.haze.get("amount"), 0.35) if P.haze else w.nn(g.get("tint_alpha"), 0.0), 0, 1))
	if g:
		m.set_shader_parameter("saturation", w.nn(g.get("saturate"), 1.0))
		m.set_shader_parameter("brightness", w.nn(g.get("brightness"), 1.0))
	specials[key] = m
	return m


func _drone(list: Array, e, tint: Color, state: String, size: float) -> void:
	var A = null
	for a in w.c.tables["atlases"]:
		if a["src"].ends_with("drone_illustrated_atlas.webp"):
			A = a
	if A == null:
		return
	var i := 6 if e.dead else ((4 if int(floor(w.t * 14)) % 2 else 5) if state == "windup" else int(floor(w.t * 28)) % 4)
	var names: Array = ["hover0", "hover1", "hover2", "hover3", "charge0", "charge1", "disabled"]
	var j: int = A["names"].find(names[i])
	if j < 0:
		j = i % A["names"].size()
	var m = w.c.meta("drone_illustrated")
	var col := int(A["cols"])
	var q := {"src": A["src"], "rect": Rect2((j % col) * A["cw"], (j / col) * A["cell"], A["cw"], A["cell"]), "w": A["cw"] / A["res"], "h": A["cell"] / A["res"], "ax": m["ax"] if m else 23.0, "ay": m["ay"] if m else 34.0, "flip": e.face <= 0}
	var rot: float = minf(1.2, e.dead_t * 2) * e.face if e.dead else (0.28 * e.face if state == "charge" else (sin(w.t * 20) * 0.12 if state == "stall" else sin(w.t * 3) * 0.04))
	_put(list, e.z, e.y, q, e.x, FT + e.z - e.y, w.room.enemy_scale * size, maxf(0.0, 1 - (e.dead_t - 1.2)) if e.dead else 1.0, tint, rot)


# ------------------------------------------------------------------ floor marks, effects, light
static func ellipse(ci: Node2D, x: float, y: float, rx: float, ry: float, col: Color) -> void:
	ci.draw_set_transform(Vector2(x, y), 0.0, Vector2(1.0, ry / rx))
	ci.draw_circle(Vector2.ZERO, rx, col)
	ci.draw_set_transform(Vector2.ZERO)


func _paint_floor(ci: Node2D) -> void:
	var p = w.p
	var R = w.room
	var hz = lighting.cfg.get("atmosphere", {}).get("haze") if lighting.cfg else null
	if hz:       # depth haze: strongest at the back plane, fading toward the front of the floor
		var q := Color(hz.get("color", "#b8c0cc"))
		var far: float = w.nn(hz.get("far"), 0.25)
		var x0: float = R.cam["x0"] if R.cam else 0.0
		var x1: float = R.cam["x1"] if R.cam else maxf(W, R.w)
		var ys := [minf(0.0, R.cam["y0"] if R.cam else 0.0), FT, FT + D, maxf(H, R.cam["y1"] if R.cam else H)]
		var al := [w.nn(hz.get("top"), far), far, w.nn(hz.get("near"), 0.0), w.nn(hz.get("near"), 0.0)]
		for i in 3:
			ci.draw_polygon([Vector2(x0, ys[i]), Vector2(x1, ys[i]), Vector2(x1, ys[i + 1]), Vector2(x0, ys[i + 1])], [Color(q, al[i]), Color(q, al[i]), Color(q, al[i + 1]), Color(q, al[i + 1])])
	var sh: Color = Color(0, 0, 0, 0.3)
	var soft = lighting.cfg.get("shadows") if lighting.cfg else null
	for q in (w.nn(soft.get("props"), []) if soft else []):
		var P = w.prop(q["prop"])
		if P and not P.hid:
			atmosphere.shadow(ci, P.cx, P.zf, 0.0, w.nn(q.get("w"), 30.0) / 2, w.nn(q.get("d"), 8.0) / 2, P.elev, q.get("opacity"))
	for n in w.npcs_here():
		var M = w.c.meta(n.sheet) if n.sheet else null
		if n.pair_hidden or (n.act != null and not n.act["anim"]["shadow"]):
			continue
		if n.clip_below == null and not pose.staged(n.id) and not (M and w.nn(M.get("no_shadow"), []).has(n.anim)):
			var seat := _seated(n.id, pose.npc(n)) if w.room.data.get("seating") else {}
			if seat.get("shadow") == false:
				continue
			var sea := _afloat(n.id, n.x, FT + n.z - n.y) + Vector2(w.nn(seat.get("x"), 0.0), w.nn(seat.get("y"), 0.0)) * RB.K
			if not atmosphere.shadow(ci, n.x + sea.x, n.z + sea.y, n.y, 20.0 if n.sit else 13.0, 4.0):
				ellipse(ci, n.x + sea.x, FT + n.z - n.y + sea.y, 20.0 if n.sit else 13.0, 4.0, sh)
	for e in R.enemies:
		if e.emerge != null and e.hidden and not e.dead:       # where it is about to come out
			var u: float = 1 - e.emerge["t"] / maxf(0.01, e.emerge["T"])
			ellipse(ci, e.emerge["x"], FT + e.emerge["z"], 10 + 26 * u, (10 + 26 * u) * 0.32, Color(Color(e.emerge["col"]), 0.35 + 0.45 * u))
			_ring(ci, e.emerge["x"], FT + e.emerge["z"], 10 + 26 * u, (10 + 26 * u) * 0.32, Color("#b48cff", 0.6), 2.0)
		if not e.gone and not e.hidden and not (e.dead and e.dead_t > 2.2 and not e.spared):
			var q: Dictionary = w.combat.look(e)
			var s: float = q.get("shadow", w.nn(q.get("w"), 40.0) * 0.6 if q.get("kind") == "sprite" else 16.0)
			if not atmosphere.shadow(ci, e.x, e.z, 0.0, s, s / 4, e.y):
				ellipse(ci, e.x, FT + e.z, maxf(2.0, s - e.y * 0.08), s / 4, sh)
	if not p.hidden and not R.hide_hero and p.hide_below == null and not pose.staged("hero"):
		var gy: float = maxf(0.0, w.ground_at(p.x, p.z, p.y + 1))
		var seat := _seated("hero", pose.hero()) if w.room.data.get("seating") else {}
		var sea := _afloat("hero", p.x, FT + p.z - gy) + Vector2(w.nn(seat.get("x"), 0.0), w.nn(seat.get("y"), 0.0)) * RB.K
		if seat.get("shadow") == false:
			pass
		elif not atmosphere.shadow(ci, p.x + sea.x, p.z + sea.y, gy, 14.0, 4.0, p.y - gy):
			ellipse(ci, p.x + sea.x, FT + p.z - gy + sea.y, 14 - minf(8.0, (p.y - gy) * 0.06), 4.0, Color(sh, 0.35))
	if w.wardrobe.pair != null and w.wardrobe.pair["plan"]["combined"] != null:
		var o = w.wardrobe.pair["acts"][w.wardrobe.pair["anchor"]]["o"]
		ellipse(ci, o.x, FT + o.z - o.y, 24.0, 5.0, sh)
	if w.cinema.cine != null:       # a scene's own pose brings a shadow when it asks for one
		for q in w.npcs_here() + [p]:
			var A = w.cinema.actor_for("hero" if q == p else q.id)
			var P = w.nn(w.cinema.cine["J"].get("poses"), {}).get(A["pose"]) if A != null and A["pose"] else null
			if P and P.get("shadow"):
				pose_shadow(ci, q, A["scale"] * (R.hero_scale if q == p else 1.0))
	arts_view.floor_(ci)
	systems_view.view = view
	systems_view.floor_(ci)
	for P in R.props:        # an object nobody has drawn yet: a labelled box
		if P.data.get("placeholder_box") and not P.hid and (P.cond == null or w.cond(P.cond)):
			var B = P.data.get("breakable")
			var tk = P.data.get("telekinesis")
			var q := Vector2(30 if B or tk else 26, 34 if tk and tk.get("activate") else 26)
			var at := Vector2(P.cx - q.x / 2, FT + P.zf - P.elev - q.y)
			ci.draw_rect(Rect2(at, q), Color("#7a4030" if B and B.get("explode") else "#7a6a50", 0.95))
			for r in [[at, at + Vector2(q.x, 0)], [at + Vector2(q.x, 0), at + q], [at + q, at + Vector2(0, q.y)], [at + Vector2(0, q.y), at]]:
				ci.draw_dashed_line(r[0], r[1], Color("#e0d0a8", 0.95), 1.0, 4.0)
			var s: String = P.label if P.label else str(P.id)
			var tw: float = label_font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
			ci.draw_rect(Rect2(P.cx - tw / 2 - 3, at.y - 14, tw + 6, 12), Color(0.047, 0.035, 0.07, 0.7))
			ci.draw_string(label_font, Vector2(P.cx - tw / 2, at.y - 5), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color("#efe6dc"))
	for z in w.zones:
		var live: bool = z["t"] >= z["delay"]
		var u: float = minf(1.0, z["t"] / z["delay"])
		var q := Color(z["col"])
		var k: float = 1.0 if live else u
		ellipse(ci, z["x"], FT + z["z"], maxf(1.0, z["r"] * k), maxf(0.4, z["r"] * 0.42 * k), Color(q, 0.45 if live else 0.22))
		ci.draw_set_transform(Vector2(z["x"], FT + z["z"]), 0.0, Vector2(1, 0.42))
		ci.draw_arc(Vector2.ZERO, z["r"], 0, TAU, 40, Color(q, 0.9 if live else 0.55), 2.0)
		ci.draw_set_transform(Vector2.ZERO)
	for f in w.vfx:
		if f["ground"]:
			_vfx(ci, f)


func pose_shadow(ci: Node2D, q, size: float) -> void:
	var seat := _seated("hero" if q == w.p else q.id, pose.hero() if q == w.p else pose.npc(q)) if w.room.data.get("seating") else {}
	if seat.get("shadow") == false:
		return
	ellipse(ci, q.x + w.nn(seat.get("x"), 0.0) * RB.K, FT + q.z - q.y + (w.nn(seat.get("y"), 0.0) - w.nn(seat.get("h"), 0.0)) * RB.K, 16.0 * size, 4.0, Color(0, 0, 0, 0.3))


func _vfx(ci: Node2D, f: Dictionary) -> void:
	var F = w.c.data["GFX"]["frames"].get(f["fr"][mini(f["fr"].size() - 1, int(floor(f["t"] * f["fps"])))])
	var tx: ImageTexture = assets.texture("art/atlases/prototype/" + w.c.data["GFX"]["atlas"]) if F else null
	if tx == null:
		return
	var r: float = w.nn(F.get("res"), 1.0)
	var u: float = f["t"] / f["life"]
	var fw: float = F["w"] * f["sc"]
	var fh: float = F["h"] * f["sc"] * f["ys"]
	var y: float = FT + f["z"] - (0.0 if f["ground"] else f["y"] + f["rise"] * u)
	ci.draw_texture_rect_region(tx, Rect2(f["x"] - fw / 2, y - fh * (0.62 if f["ground"] else 0.5), -fw if f["flip"] else fw, fh), Rect2(F["x"], F["y"], F["w"] * r, F["h"] * r), Color(1, 1, 1, 1.0 if f["ground"] else minf(1.0, (1 - u) * 2.5)))


static func _ring(ci: Node2D, x: float, y: float, rx: float, ry: float, col: Color, width: float) -> void:
	var L := PackedVector2Array()
	for i in 41:
		L.append(Vector2(x + cos(i * TAU / 40) * rx, y + sin(i * TAU / 40) * ry))
	ci.draw_polyline(L, col, width, true)


func _paint_front(ci: Node2D) -> void:
	arts_view.front(ci)
	systems_view.front(ci)
	for e in w.room.enemies:
		if e.absorb != null and not e.dead:
			_ring(ci, e.x, FT + e.z - e.y, 30, 44, Color("#a9c4ff", 0.35 + 0.4 * e.absorb["hp"] / e.absorb["max"]), 2.5)
		if e.rally != null and not e.dead:
			ci.draw_rect(Rect2(e.x - 6, FT + e.z - e.y - 52, 12, 3), Color("#ffd060", 0.8))
			ci.draw_rect(Rect2(e.x - 1.5, FT + e.z - e.y - 57, 3, 12), Color("#ffd060", 0.8))
		if e.illusion and not e.dead:            # a false image has a broken outline on the floor
			var q := Color("#8a7ab0", 0.55 + 0.25 * sin(w.t * 20 + e.x))
			for i in 14:
				var a := i * TAU / 14
				ci.draw_line(Vector2(e.x + cos(a) * 20, FT + e.z + sin(a) * 7), Vector2(e.x + cos(a + 0.17) * 20, FT + e.z + sin(a + 0.17) * 7), q, 2.0, true)
	for f in w.vfx:
		if not f["ground"]:
			_vfx(ci, f)
	for s in w.shots:
		var y: float = FT + s["z"] - s["y"]
		ellipse(ci, s["x"], FT + s["z"], s["r"], 2.5, Color(0, 0, 0, 0.25))
		var drawn = w.combat.look(s["owner"]).get("projectile") if s["owner"] != null else null
		if drawn:                    # an arrow: it leaves the bow at the hand's height and settles on the line it hits on
			y -= drawn.get("lift", 0.0) * clampf(1 - (absf(s["x"] - s["owner"].x) - 14) / 140, 0, 1)
			arts_view._fx(ci, drawn["frame"], s["x"], y, 1, 1, Vector2(s["vx"], s["vz"]).angle(), 1.0)
			continue
		ci.draw_circle(Vector2(s["x"], y), s["r"] + 3, Color(Color(s["col"]), 0.35))
		ci.draw_circle(Vector2(s["x"], y), s["r"] * 0.55, Color("#fff6d8"))
	for f in w.fx:
		var y: float = FT + f["z"] - f["y"]
		if f.get("smoke"):
			ci.draw_circle(Vector2(f["x"] + sin(f["t"] * 4) * 3, y), 4 + (1.6 - f["t"]) * 5, Color(0.784, 0.769, 0.824, clampf(f["t"] * 0.22, 0, 1)))
		elif f.get("sm"):
			ci.draw_rect(Rect2(RB.jsround(f["x"]), RB.jsround(y), 1, 1), Color(f["col"]))
		else:
			ci.draw_rect(Rect2(f["x"] - 1, y - 1, 3, 3), Color(f["col"]))


func _paint_light(ci: Node2D) -> void:
	var R = w.room
	var y0: float = R.cam["y0"] if R.cam else 0.0      # like the page: headroom above the bounds stays unlit
	var y1: float = R.cam["y1"] if R.cam else H
	var x0: float = R.cam["x0"] if R.cam else 0.0
	var x1: float = R.cam["x1"] if R.cam else maxf(R.w, W)
	ci.draw_rect(Rect2(x0, y0, x1 - x0, y1 - y0), Color.WHITE)


## lines drawn in the air or on the ground, one after the other (step "strokes"): shadow, chalk, a glyph, a web of light
func _strokes(ci: Node2D, b: Dictionary) -> void:
	var v: Dictionary = b["v"]
	var A: Variant = w.cinema.beam_point(v.get("at"))
	if A == null:
		return
	var draw: float = maxf(0.01, w.nn(v.get("t"), 1.0))
	var gone: float = clampf((b["t"] - draw - w.nn(v.get("hold"), 1.0)) / maxf(0.01, w.nn(v.get("fade"), 0.6)), 0.0, 1.0)
	var k: float = RB.K * w.nn(v.get("scale"), 1.0)
	var flat: float = 0.36 if v.get("flat") else 1.0        # on the ground, seen from above and in front
	var sway: float = w.nn(v.get("sway"), 0.0) * RB.K
	var wd: float = w.nn(v.get("width"), 2.0) * RB.K
	var col := Color(v.get("color", "#120a1c"))
	var rim := Color(v.get("glow", "#7a3fb0"))
	var L := []
	var all := 0.0
	for l in w.nn(v.get("lines"), []):
		var q := PackedVector2Array()
		for i in l.size():
			var n: float = i + L.size() * 9.0
			q.append(A + Vector2(l[i][0], -l[i][1] * flat) * k + Vector2(sin(b["t"] * 2.1 + n * 0.22), cos(b["t"] * 1.7 + n * 0.17)) * (sway + gone * 7.0 * RB.K) + Vector2(0, -gone * 9.0 * RB.K * flat))
		L.append(q)
		for i in q.size() - 1:
			all += q[i].distance_to(q[i + 1])
	var left: float = all * clampf(b["t"] / draw, 0.0, 1.0)
	for q in L:
		var seen := PackedVector2Array()
		for i in q.size() - 1:
			if left <= 0:
				break
			var d: float = q[i].distance_to(q[i + 1])
			if seen.is_empty():
				seen.append(q[i])
			seen.append(q[i].lerp(q[i + 1], clampf(left / maxf(d, 0.001), 0.0, 1.0)))
			left -= d
		if seen.size() < 2:
			break
		for r in [[wd * 2.6, rim, 0.22], [wd * 1.5, rim, 0.4], [wd, col, 0.95]]:
			if v.get("taper"):
				for i in seen.size() - 1:
					ci.draw_line(seen[i], seen[i + 1], Color(r[1], r[2] * (1 - gone)), r[0] * lerpf(1.6, 0.35, float(i) / seen.size()), true)
			else:
				ci.draw_polyline(seen, Color(r[1], r[2] * (1 - gone)), r[0], true)


func _beams(ci: Node2D, C: Dictionary) -> void:
	for b in C["beams"]:
		if b["t"] >= b["d"]:
			continue
		if b["k"] == "strokes":
			if b["v"].get("light"):
				_strokes(ci, b)
			continue
		var v: Dictionary = b["v"]
		var col := Color(v.get("color", "#ffd890"))
		if b["k"] == "motes":
			var A: Variant = w.cinema.beam_point(v.get("at"))
			if A == null:
				continue
			var n := int(w.nn(v.get("n"), 9))
			var r: float = w.nn(v.get("radius"), 9.0) * RB.K
			var al := clampf(minf(b["t"] / 0.2, (b["d"] - b["t"]) / 0.2), 0, 1)
			for i in n:
				var a: float = b["t"] * (1.6 + (i % 3) * 0.55) + i * 2.399
				var q: float = r * (0.35 + 0.65 * ((i * 7) % n) / n) * (0.85 + 0.15 * sin(b["t"] * 5 + i))
				var s: float = (0.75 + (i % 3) * 0.35) * (0.75 + 0.25 * sin(b["t"] * 9 + i * 1.7)) * 3.2
				var c: Color = Color(["#ffb7d8", "#a8e4ff"][i % 2]) if v.get("prism") and i % 3 else col
				ci.draw_texture_rect(glow_tex, Rect2(A.x + cos(a) * q - s, A.y + sin(a) * q * 0.72 - s, 2 * s, 2 * s), false, Color(c, al * 0.9))
			continue
		var A: Variant = w.cinema.beam_point(v.get("from"))
		var B0: Variant = w.cinema.beam_point(v.get("to"))
		if A == null or B0 == null:
			continue
		var B1: Variant = w.cinema.beam_point(v["sweep"]) if v.get("sweep") else B0
		var B: Vector2 = B0.lerp(B1 if B1 != null else B0, b["t"] / b["d"])
		var al := clampf(minf(b["t"] / 0.05, (b["d"] - b["t"]) / 0.09), 0, 1) * (0.9 + 0.1 * sin(b["t"] * 70))
		var wd: float = w.nn(v.get("width"), 1.2)
		for q in [[wd * 5, col, 0.16], [wd * 2.2, col, 0.5], [wd * 0.8, Color("#fffaf0"), 1.0]]:
			ci.draw_line(A, B, Color(q[1], al * q[2]), q[0])
		for q in [[A, wd * 3.2], [B, wd * 5]]:
			ci.draw_texture_rect(glow_tex, Rect2(q[0].x - q[1], q[0].y - q[1], 2 * q[1], 2 * q[1]), false, Color(col, al * 0.9))


func _paint_glow(ci: Node2D) -> void:
	if not still:
		atmosphere.paint_light(ci)
	if w.cinema.cine != null:
		_beams(ci, w.cinema.cine)
	for E in lighting.emissive:
		var P = lighting.point(E)
		if P != null:
			_dot(ci, P, E["r"], E["col"], lighting.level(E))
	for L in lighting.src:
		if L["glow"] > 0 and not L["neg"]:
			var P = lighting.point(L)
			var k: float = lighting.level(L)
			if P != null and k > 0:
				_dot(ci, P, 6.0, L["col"], L["glow"] * k / L["i"] if L["i"] else 0.0)


func _dot(ci: Node2D, P: Vector2, r: float, q: Array, a: float) -> void:
	ci.draw_texture_rect(glow_tex, Rect2(P.x - r, P.y - r, 2 * r, 2 * r), false, Color(q[0], q[1], q[2], clampf(a, 0, 1)))


## outside a camera room's bounds: its fill colour, over everything the world drew there
func _paint_mask(ci: Node2D) -> void:
	var g = lighting.cfg.get("atmosphere", {}).get("gradient") if lighting.cfg else null
	if g:
		var a := Color(Color(g.get("top", "#000000")), w.nn(g.get("top_alpha"), 0.0))
		var b := Color(Color(g.get("bottom", "#000000")), w.nn(g.get("bottom_alpha"), 0.0))
		ci.draw_polygon([Vector2(0, 0), Vector2(W, 0), Vector2(W, H), Vector2(0, H)], [a, a, b, b])
	if w.room.d == "diner":
		ci.draw_rect(Rect2(0, 0, W, H), Color(1, 0.745, 0.431, 0.07))
	var C = w.room.cam
	if C == null:
		return
	var z: float = w.V["zoom"]
	var x0: float = maxf(0.0, RB.jsround(w.V["ox"] + z * C["x0"]))
	var y0: float = maxf(0.0, RB.jsround(w.V["oy"] + z * (C["y0"] - HEADROOM)))
	var x1: float = minf(W, RB.jsround(w.V["ox"] + z * C["x1"]))
	var y1: float = minf(H, RB.jsround(w.V["oy"] + z * C["y1"]))
	var q := Color(C["fill"])
	for r in [Rect2(0, 0, W, y0), Rect2(0, y1, W, H - y1), Rect2(0, 0, x0, H), Rect2(x1, 0, W - x1, H)]:
		if r.size.x > 0 and r.size.y > 0:
			ci.draw_rect(r, q)
