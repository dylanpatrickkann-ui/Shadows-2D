extends RefCounted
## The exported masters (tools/godot/build_content.py). Read-only: the runtime never writes to them.

var data := {}
var tables := {}
var frame_index := {}     ## sheet name -> {frame name -> [atlas number, cell]}
var ai_cache := {}
var enc_index := {}


func load_bundle(path := "res://data/content.json") -> bool:
	if not FileAccess.file_exists(path):
		push_error("No content bundle. Run: python tools/godot/build_content.py")
		return false
	data = JSON.parse_string(FileAccess.get_file_as_string(path))
	tables = data["tables"]
	return data.get("format") == "shadows2d.godot_bundle/1"


func level_table(id: String) -> Dictionary:
	return tables["levels"].get(id, {})


func kit_frame(n):
	return data["frames"].get(n) if n != null else null


func kit_image(f: Dictionary) -> String:
	return str(tables["kit_images"][int(f.get("im", 0))]).get_slice("#", 0)


func meta(k):
	return tables["meta"].get(k)


## Frames of a sprite sheet by name. Several atlases can feed one sheet (illustrated replacements): later ones win.
func sheet(kind: String, name: String) -> Dictionary:
	var key := kind + ":" + name
	if frame_index.has(key):
		return frame_index[key]
	var list = tables[kind] if kind in ["ns", "chk"] else tables[kind].get(name, [])
	var out := {}
	for i in list:
		var a: Dictionary = tables["atlases"][int(i)]
		var skip = a.get("skip")
		for j in a["names"].size():
			var n: String = a["names"][j]
			if skip == null or not skip.has(n):
				out[n] = [int(i), j]
	frame_index[key] = out
	return out


func encounters(level: String) -> Dictionary:          ## {room: [encounter data]} of one level
	if not enc_index.has(level):
		var o := {}
		for r in data["levels"][level]["rooms"]:
			if r.get("encounters"):
				o[r["id"]] = r["encounters"]
		enc_index[level] = o
	return enc_index[level]


func atlas(i: int) -> Dictionary:
	return tables["atlases"][i]


func enemy(k):
	return data["ENEMIES"].get(k)


# ----- enemy AI definitions: modules, then the enemy, then the spawn patch (design/rules/enemy-ai.md)
static func merge(a, b):
	if b == null:
		return null
	if not (b is Dictionary) or not (a is Dictionary):
		return b.duplicate(true) if b is Dictionary or b is Array else b
	var o: Dictionary = a.duplicate()
	for k in b:
		var v = merge(a.get(k), b[k])
		if v == null:
			o.erase(k)
		else:
			o[k] = v
	return o


func _layer(base, src):
	for m in src.get("use", []):
		if data["AIMOD"].has(m):
			base = _layer(base, data["AIMOD"][m])
		else:
			push_warning("[ai] unknown module %s" % m)
	var own: Dictionary = src.duplicate()
	own.erase("use")
	own.erase("add_reactions")
	var o = merge(base, own)
	if src.has("add_reactions"):
		o["reactions"] = o.get("reactions", []) + src["add_reactions"]
	return o


func ai_def(k: String, patch):
	var d = enemy(k)
	if d == null or not d.has("ai"):
		return null
	var key := k + "|" + (JSON.stringify(patch) if patch else "")
	if ai_cache.has(key):
		return ai_cache[key]
	var def = _layer({}, d["ai"])
	if patch:
		def = _layer(def, patch)
	var states := {"staggered": {"move": {"type": "hold"}, "anim": "stagger", "y": 24.0}}
	states.merge(def.get("states", {}), true)
	def["states"] = states
	for q in [["attacks", {}], ["reactions", []], ["phases", []]]:
		if not def.has(q[0]):
			def[q[0]] = q[1]
	var senses := {"aggro_px": 320.0, "leash_px": 0.0, "ignore_above": 60.0}
	senses.merge(def.get("senses", {}), true)
	def["senses"] = senses
	var st := {"state": "staggered", "resume": null, "cooldown_s": 0.0, "resist": 0.0}
	st.merge(def.get("stagger", {}), true)
	def["stagger"] = st
	ai_cache[key] = def
	return def
