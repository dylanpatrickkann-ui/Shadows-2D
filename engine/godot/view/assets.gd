extends RefCounted
## Artwork by repo path. Files are the ones the page loads, read as they are: no import step, no .import files, nothing
## re-encoded. Rooms decode their art on worker threads before they show; what no nearby room needs is released past a budget.

var c                       ## Content
var root := ""              ## folder the repo paths are relative to
var tex := {}               ## path -> ImageTexture
var used := {}              ## path -> serial of the last room that needed it
var serial := 0
var budget := 512 * 1048576
var bytes := 0
var missing := {}
var pending := {}           ## path -> [task id, box]
var regions := {}


func _init(content) -> void:
	c = content
	# in the repo the project sits two folders below the artwork; an exported build has it packed under res://assets
	root = ProjectSettings.globalize_path("res://").path_join("../..").simplify_path()
	if not DirAccess.dir_exists_absolute(root.path_join("art")):
		root = OS.get_executable_path().get_base_dir().path_join("assets")


func _decode(path: String, box: Array) -> void:
	var im := read(root.path_join(path))
	if im != null:
		if im.get_format() != Image.FORMAT_RGBA8:
			im.convert(Image.FORMAT_RGBA8)
		if box[1]:
			im.generate_mipmaps()
		box[0] = im


## By content, not by name: 13 plates of the opening are WebP files called .png. Browsers look at the bytes; Image.load does not.
static func read(file: String) -> Image:
	var b := FileAccess.get_file_as_bytes(file)
	if b.size() < 16:
		return null
	var im := Image.new()
	var err: int
	if b[0] == 0x89:
		err = im.load_png_from_buffer(b)
	elif b[0] == 0xFF:
		err = im.load_jpg_from_buffer(b)
	else:
		err = im.load_webp_from_buffer(b)
	return im if err == OK else null


func request(path: String, mip := false) -> void:
	if path == "" or tex.has(path) or pending.has(path) or missing.has(path):
		return
	var box := [null, mip]
	pending[path] = [WorkerThreadPool.add_task(_decode.bind(path, box)), box]


func poll(wait := false) -> void:
	for path in pending.keys():
		var q: Array = pending[path]
		if not wait and not WorkerThreadPool.is_task_completed(q[0]):
			continue
		_finish(path)


func _finish(path: String) -> void:
	var q: Array = pending[path]
	WorkerThreadPool.wait_for_task_completion(q[0])
	pending.erase(path)
	if q[1][0] == null:
		missing[path] = true
		push_error("missing artwork " + path)
		return
	tex[path] = ImageTexture.create_from_image(q[1][0])
	bytes += q[1][0].get_data_size()
	used[path] = serial


func texture(path: String, mip := false) -> ImageTexture:
	if not tex.has(path):
		if missing.has(path):
			return null
		request(path, mip)
		_finish(path)
	return tex.get(path)


## [texture, region, x offset, y offset, size x, size y] of one cell of a sheet, in logical pixels from the feet anchor
func cell(kind: String, sheet: String, frame: String) -> Array:
	var key := kind + "|" + sheet + "|" + frame
	if regions.has(key):
		return regions[key]
	var q = c.sheet(kind, sheet).get(frame)
	var out := []
	if q != null:
		var a: Dictionary = c.atlas(q[0])
		var col := int(a["cols"])
		out = [a["src"], Rect2((q[1] % col) * a["cw"], (q[1] / col) * a["cell"], a["cw"], a["cell"]), a["cw"] / a["res"], a["cell"] / a["res"]]
	regions[key] = out
	return out


## what a room shows: paintings, kit atlases and character sheets, read from the content itself
func room_art(w, R) -> Dictionary:
	var out := {}
	if R.painting:
		out[R.painting["image"]] = R.painting["smooth"]
		for l in R.painting["layers"]:
			out[str(l["image"]).trim_prefix("@asset:")] = false
	for b in R.background:
		_kit(out, b.get("sprite"))
	for P in R.props:
		_kit(out, P.env)
		for s in (P.states if P.states else []):
			_kit(out, s.get("sprite"))
		for k in (P.anims if P.anims else {}):
			for f in P.anims[k].get("frames", []):
				_kit(out, f)
		if P.composite:
			out[str(P.composite["image"]).trim_prefix("@asset:")] = false
	for n in R.npcs:
		if n.sheet:
			_sheet(out, "nsh", n.sheet)
	for en in R.encounters:
		for wv in en["d"].get("waves", []):
			for s in wv["spawns"]:
				var d = c.enemy(s["enemy_type"])
				var q = d.get("render", {}).get("cast") if d else null
				if q:
					_sheet(out, "castset", q)
	for id in w.party + [w.hero]:
		_sheet(out, "spr", id)
	return out


func _kit(out: Dictionary, n) -> void:
	var f = c.kit_frame(n)
	if f:
		out[c.kit_image(f)] = true     # dense kits are drawn smaller than they are: mipmaps


func _sheet(out: Dictionary, kind: String, n) -> void:
	for i in c.tables[kind].get(n, []):
		out[c.atlas(int(i))["src"]] = false


## everything the room needs is decoded when this returns; neighbours follow in the background
func enter_room(w) -> void:
	serial += 1
	var need := room_art(w, w.room)
	for k in need:
		request(k, need[k])
	poll_for(need)
	for k in need:
		used[k] = serial
	var near := {}
	for ex in w.room.exits:
		if w.rooms.has(ex.get("to_room")):
			near.merge(room_art(w, w.rooms[ex["to_room"]]))
	for k in near:
		request(k, near[k])
		used[k] = serial
	if bytes > budget:
		var L := tex.keys()
		L.sort_custom(func(a, b): return used.get(a, 0) < used.get(b, 0))
		for k in L:
			if bytes <= budget or used.get(k, 0) >= serial:
				break
			bytes -= tex[k].get_image().get_data_size() if tex[k].has_mipmaps() else tex[k].get_width() * tex[k].get_height() * 4
			tex.erase(k)


func poll_for(need: Dictionary) -> void:
	for k in need:
		if pending.has(k):
			_finish(k)
