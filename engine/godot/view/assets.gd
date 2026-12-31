extends RefCounted
## Artwork by repo path. Files are the ones the page loads, read as they are: no import step, no .import files, nothing
## re-encoded. Rooms decode their art on worker threads before they show; what no nearby room needs is released past a budget.

var c                       ## Content
var root := ""              ## folder the repo paths are relative to
var tex := {}               ## path -> ImageTexture
var used := {}              ## path -> serial of the last room that needed it
var serial := 0
var budget := 272 * 1048576   ## artwork only; with about 130 MB of render targets this stays near the 400 MB of engine/shared/asset_policy.json
var bytes := 0
var missing := {}
var only := {}              ## tests: the files a build carries; anything else counts as missing
var pending := {}           ## path -> [task id, box]
var regions := {}
var packs := {}             ## sheet path -> [file, cell w, cell h, columns, boxes]: sheets without their empty space
var seen_at := {}           ## path -> time of the file that was read
var sizes := {}             ## path -> bytes on the graphics card


func _init(content) -> void:
	c = content
	if FileAccess.file_exists("res://data/packs.json"):
		packs = JSON.parse_string(FileAccess.get_file_as_string("res://data/packs.json"))
	# in the repo the project sits two folders below the artwork; a build carries it in content.pck under the same paths
	root = "res://" if OS.has_feature("template") else ProjectSettings.globalize_path("res://").path_join("../..").simplify_path()


func _file(path: String) -> String:
	return "res://data/" + packs[path][0] if packs.has(path) else root.path_join(path)


## the content was written again (live preview): forget what was looked up, and the pictures whose file changed
func fresh() -> void:
	regions = {}
	missing = {}
	if FileAccess.file_exists("res://data/packs.json"):
		packs = JSON.parse_string(FileAccess.get_file_as_string("res://data/packs.json"))
	for path in tex.keys():
		var now := FileAccess.get_modified_time(_file(path))
		if seen_at.get(path, now) != now:
			bytes -= sizes[path]
			tex.erase(path)


func _decode(path: String, box: Array) -> void:
	var im := read(_file(path))
	if im != null:
		if im.get_format() != Image.FORMAT_RGBA8:
			im.convert(Image.FORMAT_RGBA8)
		if box[1]:
			im.generate_mipmaps()
		box[0] = im


## By content, not by name: a file's extension is not always its format.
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
	if not only.is_empty() and not only.has("data/" + packs[path][0] if packs.has(path) else path):
		missing[path] = true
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
	sizes[path] = q[1][0].get_data_size()
	bytes += sizes[path]
	if not OS.has_feature("template"):
		seen_at[path] = FileAccess.get_modified_time(_file(path))
	if not used.has(path):
		used[path] = serial


func texture(path: String, mip := false) -> ImageTexture:
	if not tex.has(path):
		if missing.has(path):
			return null
		request(path, mip)
		if missing.has(path):
			return null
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


## where a cell's drawing sits: [region, offset in the cell]. The cell itself when its sheet is not packed.
func packed(path: String, src: Rect2) -> Array:
	var P = packs.get(path)
	if P == null:
		return [src, Vector2.ZERO]
	var b: Array = P[4][int(src.position.y / P[2]) * int(P[3]) + int(src.position.x / P[1])]
	return [Rect2(b[0], b[1], b[2], b[3]), Vector2(b[4], b[5])]


## what a room shows: paintings, kit atlases and character sheets, read from the content itself
func room_art(w, R) -> Dictionary:
	var out := {}
	if R.painting:
		out[R.painting["image"]] = R.painting["smooth"]
		for l in R.painting["layers"]:
			out[str(l["image"]).trim_prefix("@asset:")] = false
	for b in R.background:
		_kit(out, b.get("sprite"))
		if c.data["facades"].has(b.get("sprite")):      # a composed street: the kits its recipe names
			_recipe(out, c.data["facades"][b["sprite"]])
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
		if n.sheet and w.rigs.has(n.sheet):       # loose parts: one small kit for everybody
			var q: Dictionary = w.rigs.people[n.sheet]
			_kit(out, q["rig"]["prefix"] + q["man"]["build"] + "_torso")
			for side in q["man"].get("hold", {}):
				_kit(out, q["man"]["hold"][side].get("frame"))
		elif n.sheet:
			_sheet(out, "nsh", n.sheet)
	for en in R.encounters:
		for wv in en["d"].get("waves", []):
			for s in wv["spawns"]:
				var d = c.enemy(s["enemy_type"])
				if not d:
					continue
				var look: Dictionary = c.merge(d.get("render", {}), s["render"]) if s.get("render") else d.get("render", {})      # a spawn may wear another sheet
				if look.get("cast"):
					_sheet(out, "castset", look["cast"])
				if look.get("projectile"):
					_kit(out, look["projectile"]["frame"])
	for id in w.party + [w.hero]:
		_sheet(out, "spr", id)
	for id in w.wardrobe.appearance.values():      # what a story made someone wear
		var q = w.wardrobe.sheet(id)
		if q:
			_sheet(out, q["kind"], q["sheet"])
	if w.hero == "alex":
		for q in ["art/atlases/prototype/alex_combat_atlas.webp", "art/atlases/prototype/alex_combat_fx_atlas.webp"]:
			out[q] = true
	for q in w.nn(w.nn(R.data.get("fog"), {}).get("layers"), []):
		_kit(out, q.get("sprite"))
	return out


func _recipe(out: Dictionary, v) -> void:
	if v is String:
		_kit(out, v)
		if c.data["types"].has(v):
			_recipe(out, c.data["types"][v])
	elif v is Dictionary:
		for k in v:
			_recipe(out, v[k])
	elif v is Array:
		for q in v:
			_recipe(out, q)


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
	_release(budget)
	if bytes > budget * 0.8:       # a heavy room: what comes next is read when it is entered
		return
	var near := {}
	for ex in w.room.exits:
		if w.rooms.has(ex.get("to_room")):
			near.merge(room_art(w, w.rooms[ex["to_room"]]))
	for k in near:
		if not need.has(k):
			request(k, near[k])
			used[k] = serial - 0.5


func _release(limit: float) -> void:       ## oldest first, never what the present room needs
	if bytes <= limit:
		return
	var L := tex.keys()
	L.sort_custom(func(a, b): return used.get(a, 0) < used.get(b, 0))
	for k in L:
		if bytes <= limit or used.get(k, 0) >= serial:
			break
		bytes -= sizes[k]
		tex.erase(k)


func poll_for(need: Dictionary) -> void:
	for k in need:
		if pending.has(k):
			_finish(k)
