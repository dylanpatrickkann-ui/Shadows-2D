extends RefCounted
## The talent trees of the menu (design/rules/menu.md "Talents"): what each character's three Art trees look like right now, moving
## through them, and spending a level-up's Art choice on a node. Rules only; view/talent_tree.gd draws it. Nobody is named here:
## a tree appears for whoever has nodes in content/trees, and its shape follows from the prerequisites in content/abilities.
##
## A node is "known", "open" (can be learned), "locked" (needs another node first) or "story". A story power that has not been
## given yet shows as "?" and what grows from it does not show at all; a tree with nothing known in it is sealed. The menu never
## tells what the story has yet to tell.

var inside := false         ## the arrows move through the tree, not between tabs
var at := {}                ## character -> {"tree": index, tree id -> node}
var armed := ""             ## the node a second press learns: there is no way back


func _place(id: String) -> Dictionary:
	if not at.has(id):
		at[id] = {"tree": 0}
	return at[id]


# ------------------------------------------------------------------ what there is
## [{id, name, sealed, known, nodes: {ability: {id, x, y, state, from, needs}}, cols, rows}]; x = steps from a root, y = row
func trees(w, id: String) -> Array:
	var out := []
	var AB: Dictionary = w.c.data["ABILITIES"]
	if not w.arts.is_open(id):
		return out
	var can: Array = w.arts.options(id)
	for t in w.nn(w.c.data["CHARS"][id].get("trees"), []):
		var T = w.c.data["ARTTREES"].get(t)
		if T == null:
			continue
		var all: Array = T["nodes"].filter(func(a): return AB.has(a) and w.arts.owns(AB[a], id))
		if all.is_empty():
			continue
		var known: int = all.filter(func(a): return w.arts.knows(id, a)).size()
		var q := {"id": t, "name": T["name"], "sealed": known == 0, "known": known, "nodes": {}, "cols": 0, "rows": 0}
		if known > 0:
			for a in all:
				if not _hidden(w, id, a, []):
					var need: Array = w.nn(AB[a].get("prerequisites"), []).filter(func(p): return AB.has(p))
					q["nodes"][a] = {"id": a, "x": -1, "y": -1, "from": need.filter(func(p): return all.has(p)), "needs": need.filter(func(p): return not w.arts.knows(id, p)),
						"state": "known" if w.arts.knows(id, a) else ("story" if _granted(AB[a]) else ("open" if can.has(a) else "locked"))}
			_lay_out(q)
		out.append(q)
	return out


static func _granted(a: Dictionary) -> bool:
	return a.get("unlock") != null and a["unlock"].get("art") is bool and a["unlock"]["art"] == false


## something it grows from is a story power still to come
func _hidden(w, id: String, aid: String, seen: Array) -> bool:
	var AB: Dictionary = w.c.data["ABILITIES"]
	if w.arts.knows(id, aid) or seen.has(aid):
		return false
	for p in w.nn(AB[aid].get("prerequisites"), []):
		if AB.has(p) and not w.arts.knows(id, p) and (_granted(AB[p]) or _hidden(w, id, p, seen + [aid])):
			return true
	return false


## columns by the longest way from a root, one row for every branch; a node stands on the row of its first child
static func _lay_out(q: Dictionary) -> void:
	var N: Dictionary = q["nodes"]
	for a in N:
		if N[a]["x"] < 0:
			_column(N, a, [])
		q["cols"] = maxi(q["cols"], N[a]["x"] + 1)
	for a in N:
		if N[a]["from"].is_empty() or not N.has(N[a]["from"][0]):
			q["rows"] = _row(N, a, q["rows"])
	for a in N:                  # only a circle of prerequisites leaves one over; the validator refuses those
		if N[a]["y"] < 0:
			N[a]["y"] = q["rows"]
			q["rows"] += 1


static func _column(N: Dictionary, a: String, seen: Array) -> int:
	if N[a]["x"] < 0:
		var x := 0
		for p in N[a]["from"]:
			if N.has(p) and not seen.has(p):
				x = maxi(x, _column(N, p, seen + [a]) + 1)
		N[a]["x"] = x
	return N[a]["x"]


static func _row(N: Dictionary, a: String, y: int) -> int:      ## the next free row
	N[a]["y"] = y
	var next := y
	for b in N:
		if N[b]["y"] < 0 and not N[b]["from"].is_empty() and N[b]["from"][0] == a:
			next = _row(N, b, next)
	return maxi(next, y + 1)


# ------------------------------------------------------------------ where the player is
func tree(w, id: String):
	var T := trees(w, id)
	if T.is_empty():
		return null
	return T[clampi(_place(id)["tree"], 0, T.size() - 1)]


func node(w, id: String):
	var T = tree(w, id)
	if T == null or T["nodes"].is_empty():
		return null
	var a = _place(id).get(T["id"])
	return T["nodes"][a] if a != null and T["nodes"].has(a) else T["nodes"].values()[0]


static func beside(T: Dictionary, n: Dictionary, dx: int, dy: int):      ## the node an arrow leads to, or null
	var N: Dictionary = T["nodes"]
	if dx < 0 and not n["from"].is_empty() and N.has(n["from"][0]):
		return N[n["from"][0]]
	var best = null
	var least := INF
	for q in N.values():
		var x: int = q["x"] - n["x"]
		var y: int = q["y"] - n["y"]
		if dx > 0 and not q["from"].has(n["id"]) or dx < 0 and x >= 0 or dy != 0 and y * dy <= 0:
			continue
		var far: float = absi(y) * 100 + absi(x) if dy != 0 else absi(x) * 100 + absi(y)
		if far < least:
			least = far
			best = q
	return best


# ------------------------------------------------------------------ learning
func why_not(w, id: String, n: Dictionary) -> String:        ## "" when it can be learned now
	match n["state"]:
		"known": return "Already learned."
		"story": return "This one can't be chosen."
		"locked": return "Needs %s." % ", ".join(n["needs"].map(func(p): return w.c.data["ABILITIES"][p]["name"]))
	if w.chars[id]["pending"] <= 0:
		return "Can be learned at the next level-up."
	if w.in_combat:
		return "Not in the middle of a fight."
	return "Not while they are down." if w.chars[id]["ko"] else ""


func _learn(M, n: Dictionary) -> void:
	var w = M.w
	var no := why_not(w, M.who, n)
	if no:
		armed = ""
		M.say(no)
	elif armed != n["id"]:
		armed = n["id"]
	else:
		armed = ""
		M.is_open = false
		inside = false
		w.arts._chosen(M.who, "art", n["id"], "%s learned %s." % [M.name_of(M.who), w.c.data["ABILITIES"][n["id"]]["name"]])


## a level-up's Art choice: the menu opens on the trees. Closing it without choosing brings the question back.
func choose(M, id: String) -> void:
	M.open()
	M.who = id
	M.tab = "talents"
	inside = true
	armed = ""
	var T := trees(M.w, id)
	var P := _place(id)
	for k in [P["tree"]] + range(T.size()):      # the tree looked at last, if it has something to learn
		if k >= T.size():
			continue
		var L: Array = T[k]["nodes"].values().filter(func(n): return n["state"] == "open")
		if not L.is_empty():
			P["tree"] = k
			if not L.any(func(n): return n["id"] == P.get(T[k]["id"])):
				P[T[k]["id"]] = L[0]["id"]
			return


# ------------------------------------------------------------------ keys: true when the press was used up here
func step(M, P: Dictionary) -> bool:
	var w = M.w
	var T := trees(w, M.who)
	if T.is_empty():
		inside = false
		return false
	var here := _place(M.who)
	here["tree"] = clampi(here["tree"], 0, T.size() - 1)
	var go: bool = P.get("use", false) or P.get("jump", false)
	if P.get("tree") != null or P.get("attack"):
		here["tree"] = clampi(P["tree"], 0, T.size() - 1) if P.get("tree") != null else (here["tree"] + 1) % T.size()
		armed = ""
		w.audio.emit("ui_move")
		return true
	var now: Dictionary = T[here["tree"]]
	var n = node(w, M.who)
	if n == null:                 # sealed: nothing to walk through
		inside = false
		return false
	if P.get("node") != null and now["nodes"].has(P["node"]):
		go = inside and P["node"] == n["id"]
		inside = true
		if not go:
			armed = ""
			here[now["id"]] = P["node"]
			w.audio.emit("ui_move")
			return true
	if not inside:
		if go or P.get("down"):
			inside = true
			w.audio.emit("ui_move")
			return true
		return false
	var dx := int(P.get("right", false)) - int(P.get("left", false))
	var dy := 0 if dx else int(P.get("down", false)) - int(P.get("up", false))
	if dx or dy:
		armed = ""
		var to = beside(now, n, dx, dy)
		if to != null:
			here[now["id"]] = to["id"]
		elif dx < 0 or dy < 0:    # out past the first column or the top row
			inside = false
		w.audio.emit("ui_move")
	elif go:
		w.audio.emit("ui_pick")
		_learn(M, n)
	return true
