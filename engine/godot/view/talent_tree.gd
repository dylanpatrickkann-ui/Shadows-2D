extends RefCounted
## Draws the menu's Talents tab (runtime/talents.gd) with the helpers of view/menu.gd: tree names on top, the tree from left to right,
## the selected node below. Any number of branches or steps fits: the tree scrolls to the selected node.

const ROW := 44.0          ## five rows fit without scrolling
const BOX := Vector2(146, 34)
const FOOT := 122.0          ## height of the description
const TOP := 40.0
const GOLD := Color("#d8c8a8")

var off := {}                ## tree -> scroll, in rows and columns


func draw(V, M) -> void:
	var w = V.w
	var R = M.talents
	var C: Rect2 = V.C
	var T: Array = R.trees(w, M.who)
	if T.is_empty():
		V.para(M.empty_text(), C.position.x, C.position.y + 24, C.size.x, "b4i", 17, V.FAINT)
		return
	var now: Dictionary = R.tree(w, M.who)
	var pending: int = w.chars[M.who]["pending"]
	var x := C.position.x
	for i in T.size():
		var on: bool = T[i]["id"] == now["id"]
		var s: String = "? ? ?" if T[i]["sealed"] else T[i]["name"]
		var q: float = V.hud.width(s, "o6", 16) + 24
		if on:
			V.rect(x, C.position.y, q, 28, V.HI)
			V.rect(x, C.position.y + 26, q, 2, V.ACC)
		V.text(s, x + q / 2, C.position.y + 20, "o6", 16, V.TXT if on else V.DIM, 1)
		if pending > 0 and T[i]["nodes"].values().any(func(n): return n["state"] == "open"):
			V.draw_circle(Vector2(x + q - 4, C.position.y + 5), 3, V.ACC)
		V.hits.append([Rect2(x, C.position.y, q, 28), {"tree": i}])
		x += q + 8
	V.text("%d Art choice%s to spend" % [pending, "s" if pending > 1 else ""] if pending > 0 else "One Art, Body or Mind choice per level", C.end.x, C.position.y + 20, "b6" if pending > 0 else "b4", 13, GOLD if pending > 0 else V.FAINT, 2)
	if now["sealed"]:
		V.para("Nothing here yet.", C.position.x, C.position.y + TOP + 30, C.size.x, "b4i", 17, V.FAINT)
		return
	_graph(V, M, now, R.node(w, M.who), Rect2(C.position.x, C.position.y + TOP, C.size.x, C.size.y - TOP - FOOT))
	_about(V, M, R.node(w, M.who), Rect2(C.position.x, C.end.y - FOOT + 6, C.size.x, FOOT - 6))


func _graph(V, M, T: Dictionary, sel: Dictionary, D: Rect2) -> void:
	var w = V.w
	var N: Dictionary = T["nodes"]
	var rows := int(D.size.y / ROW)
	var cols: int = mini(T["cols"], 4)
	var step: float = (D.size.x - BOX.x) / 3.0
	var o: Vector2i = off.get(T["id"], Vector2i.ZERO)
	o.x = clampi(o.x, maxi(0, sel["x"] - cols + 1), sel["x"])
	o.y = clampi(o.y, maxi(0, sel["y"] - rows + 1), sel["y"])
	off[T["id"]] = o
	var pos := func(n): return D.position + Vector2((n["x"] - o.x) * step, (n["y"] - o.y) * ROW + 4)
	var seen := func(n): return n["x"] >= o.x and n["x"] < o.x + 4 and n["y"] >= o.y and n["y"] < o.y + rows
	for n in N.values():
		for p in n["from"]:
			if not N.has(p) or not seen.call(n) or N[p]["x"] < o.x:
				continue
			var col: Color = V.EDGE if n["state"] == "known" else (V.ACC if n["state"] == "open" else V.LINE)
			var a: Vector2 = pos.call(N[p]) + Vector2(BOX.x, BOX.y / 2)
			var b: Vector2 = pos.call(n) + Vector2(0, BOX.y / 2)
			var m := b.x - (step - BOX.x) / 2
			a.y = maxf(a.y, D.position.y)
			for l in [[a, Vector2(m, a.y)], [Vector2(m, a.y), Vector2(m, b.y)], [Vector2(m, b.y), b]]:
				V.draw_line(l[0], l[1], col, 2.0)
	for n in N.values():
		if not seen.call(n):
			continue
		var a: Dictionary = w.c.data["ABILITIES"][n["id"]]
		var r := Rect2(pos.call(n), BOX)
		var on: bool = n["id"] == sel["id"]
		var known: bool = n["state"] == "known"
		var open: bool = n["state"] == "open"
		V.draw_rect(r, Color("#3a2a22") if known else (Color("#2a1c26") if open else Color("#17111d")))
		V.draw_rect(r, V.EDGE if known else (V.ACC if open else V.LINE), false, 1.5)
		if on:
			V.draw_rect(r.grow(3), V.TXT if M.talents.inside else V.FAINT, false, 2.0)
		var c := r.position + Vector2(13, BOX.y / 2)
		if a["kind"] == "modifier" and n["state"] != "story":      # an upgrade is a diamond, an Art of its own a disc
			var d := PackedVector2Array([c + Vector2(0, -6), c + Vector2(6, 0), c + Vector2(0, 6), c + Vector2(-6, 0)])
			if known:
				V.draw_colored_polygon(d, V.EDGE)
			else:
				V.draw_polyline(d + PackedVector2Array([d[0]]), V.ACC if open else V.FAINT, 1.5)
		elif known:
			V.draw_circle(c, 5.5, V.EDGE)
		else:
			V.draw_arc(c, 5, 0, TAU, 20, V.ACC if open else V.FAINT, 1.5)
		var s: String = "?" if n["state"] == "story" else a["name"]
		var size := 14
		while size > 9 and V.hud.width(s, "b6", size) > BOX.x - 30:
			size -= 1
		V.text(s, r.position.x + 25, r.position.y + 22, "b6", size, V.TXT if known or open else V.FAINT)
		V.hits.append([r, {"node": n["id"]}])
	for q in [[o.y > 0, Vector2(D.get_center().x, D.position.y - 1), "▲"], [o.y + rows < T["rows"], Vector2(D.get_center().x, D.end.y + 2), "▼"],
			[o.x > 0, Vector2(D.position.x - 6, D.get_center().y), "◀"], [o.x + 4 < T["cols"], Vector2(D.end.x + 6, D.get_center().y), "▶"]]:
		if q[0]:
			V.text(q[2], q[1].x, q[1].y, "b4", 10, V.DIM, 1)


func _about(V, M, n: Dictionary, D: Rect2) -> void:
	var w = V.w
	V.rect(D.position.x, D.position.y, D.size.x, D.size.y, Color(0.118, 0.086, 0.149, 0.9))
	var x := D.position.x + 12
	var a := D.size.x - 24
	var y := D.position.y + 26
	if n["state"] == "story":
		V.text("?", x, y, "o7", 20)
		V.para("Nothing here yet.", x, y + 28, a, "b4i", 15, V.FAINT)
		return
	var q: Dictionary = w.c.data["ABILITIES"][n["id"]]
	V.text(q["name"], x, y, "o7", 20)
	var bits := [("Form" if q.get("exclusive") else "Upgrade") + " of " + w.c.data["ABILITIES"][q["modifies"]]["name"] if q["kind"] == "modifier" else M.KIND.get(q["kind"], q["kind"])]
	var cost: String = M.cost_line(q)
	if cost:
		bits.append(cost)
	V.text("  ·  ".join(bits), x + a, y, "b4", 13, V.DIM, 2)
	V.para(str(w.nn(q.get("description"), "")), x, y + 26, a)
	var no: String = M.talents.why_not(w, M.who, n)
	var s := no
	var col: Color = V.DIM
	if n["state"] == "known":
		s = "Learned" if w.chars[M.who]["learned"].has(n["id"]) else "Yours"
		col = V.GOOD
	elif no == "":
		s = V.keys("Learn it for good? {use} yes" if M.talents.armed == n["id"] else "{use} learn")
		col = GOLD
	V.text(s, x, D.end.y - 12, "b6", 14, col)
