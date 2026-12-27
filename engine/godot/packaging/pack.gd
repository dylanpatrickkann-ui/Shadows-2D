extends SceneTree
## godot --headless --path engine/godot -s packaging/pack.gd -- <list.json> <out.pck>     (called by tools/godot/export.py)
## list: {path inside the pack: file on disk}

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var L: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[0]))
	var P := PCKPacker.new()
	var err := P.pck_start(a[1])
	for k in L:
		err = err | P.add_file("res://" + k, L[k])
	quit(1 if err | P.flush() else 0)
