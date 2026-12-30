extends SceneTree
## godot --headless --path engine/godot -s tests/talents.gd -- <repo root> <out.json> [--shots <dir>]
## The talent trees (runtime/talents.gd): the shape of every authored tree, what a tree gives away before the story does, a level-up
## spent with keys only, saves, and a character who gets a tree from data alone. --shots draws the tab (xvfb-run, without --headless).

const Content := preload("res://runtime/content.gd")
const World := preload("res://runtime/world.gd")
const Assets := preload("res://view/assets.gd")
const Hud := preload("res://view/hud.gd")
const MenuView := preload("res://view/menu.gd")
const DT := 1.0 / 30

var c
var w
var checks := 0
var bad := []
var shots := ""


func ok(name: String, yes: bool, got = null) -> void:
	checks += 1
	if not yes:
		bad.append("%s: %s" % [name, str(got).left(300)])


## a quiet room with one person in it; own: the program's own menu rows are there, as in the game
func begin(who: String, flags := [], own := true) -> void:
	if w != null:
		w.dispose()
	w = World.new(c)
	w.hero = who
	w.start_level("test_utilities")
	w.party = [who]
	w.chars[who] = w.combat.new_char(who)
	w.flags = {}                 # the test level comes with powers of its own
	for f in flags:
		w.flags[f] = true
	w.combat.sync_story_grants()
	w.stat = w.combat.char_stat(who)
	w.dlg = []
	w.run = null
	w.cinema.reset()
	if own:
		w.menu.system = [{"header": true, "label": "Game"}]


func press(k: String) -> void:
	w.press(k, true)
	w.step(DT)
	w.press(k, false)


func grants(who: String) -> Array:
	return c.data["CHARS"][who]["story_grants"].map(func(g): return g.get("flag")).filter(func(f): return f != null)


func open_in_trees(who: String) -> Array:
	var out := []
	for T in w.menu.talents.trees(w, who):
		out += T["nodes"].values().filter(func(n): return n["state"] == "open").map(func(n): return n["id"])
	out.sort()
	return out


func options(who: String) -> Array:
	var out: Array = w.arts.options(who) if w.arts.is_open(who) else []
	out.sort()
	return out


func shape(who: String) -> void:
	for T in w.menu.talents.trees(w, who):
		var N: Dictionary = T["nodes"]
		var spots := {}
		for n in N.values():
			ok("%s %s has a place of its own" % [who, n["id"]], n["x"] >= 0 and n["y"] >= 0 and not spots.has([n["x"], n["y"]]), [n["x"], n["y"]])
			spots[[n["x"], n["y"]]] = true
			for p in n["from"]:
				ok("%s stands right of %s" % [n["id"], p], not N.has(p) or N[p]["x"] < n["x"])
		if N.is_empty():
			continue
		var seen := {N.keys()[0]: true}
		var todo := [N.values()[0]]
		while not todo.is_empty():
			var n: Dictionary = todo.pop_back()
			for d in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var to = w.menu.talents.beside(T, n, d[0], d[1])
				if to != null and not seen.has(to["id"]):
					seen[to["id"]] = true
					todo.append(to)
		ok("the arrows reach all of " + T["id"], seen.size() == N.size(), N.keys().filter(func(k): return not seen.has(k)))


func authored() -> void:
	for who in ["evan", "alex", "sophetia"]:
		begin(who, grants(who))
		var T: Array = w.menu.talents.trees(w, who)
		ok(who + " has three trees", T.size() == 3)
		for q in T:
			ok(q["id"] + " shows whole once the story has given its powers", q["nodes"].size() == c.data["ARTTREES"][q["id"]]["nodes"].size(), q["nodes"].keys())
		shape(who)
		var turns := 0
		while not options(who).is_empty() and turns < 60:      # everything can be learned, one choice at a time
			ok(who + " trees offer what the rules offer", open_in_trees(who) == options(who), [open_in_trees(who), options(who)])
			w.chars[who]["pending"] = 1
			ok(who + " learns", w.arts.apply_choice(who, "art", options(who)[0]))
			turns += 1
		var left := []
		for q in w.menu.talents.trees(w, who):
			left += q["nodes"].values().filter(func(n): return n["state"] != "known").map(func(n): return n["id"])
		ok(who + " can learn every node", left.is_empty(), left)


func secrets() -> void:
	begin("evan")
	ok("nothing before the Awakening", w.menu.talents.trees(w, "evan").is_empty(), [w.flags, w.arts.is_open("evan"), w.chars["evan"]["story"]])
	begin("evan", ["awakening_evan"])
	var T: Array = w.menu.talents.trees(w, "evan")
	ok("Shadow is open, Sketch and Eldritch sealed", not T[0]["sealed"] and T[1]["sealed"] and T[2]["sealed"] and T[1]["nodes"].is_empty(), T.map(func(q): return q["sealed"]))
	ok("the form still to come hides what grows from it", T[0]["nodes"].has("shadow_blade") and T[0]["nodes"]["shadow_blade"]["state"] == "story" and not T[0]["nodes"].has("evan_shadow_lance"), T[0]["nodes"].keys())
	begin("alex", ["awakening_alex", "power_chronokinesis_alex"])
	T = w.menu.talents.trees(w, "alex")
	ok("Time Stop is a question mark, its upgrades are not there", T[1]["nodes"]["time_stop"]["state"] == "story" and not T[1]["nodes"].has("alex_time_economy") and T[1]["nodes"]["alex_temporal_drag"]["state"] == "open", T[1]["nodes"].keys())
	ok("Devour's tree is sealed", T[2]["sealed"])


func keys_only() -> void:
	begin("evan", grants("evan"))
	var M = w.menu
	w.combat.grant_xp(100)
	w.step(DT)
	ok("the level-up asks", not w.dlg.is_empty() and w.dlg[0]["ch"].size() == 3, w.dlg)
	press("up")                 # from Body to the last answer
	press("use")
	ok("Art opens the trees", M.is_open and M.tab == "talents" and M.talents.inside and M.who == "evan", [M.is_open, M.tab])
	ok("at something to learn", M.talents.node(w, "evan")["state"] == "open")
	press("inv")
	w.step(DT)
	ok("closing without a choice brings the question back", not M.is_open and not w.dlg.is_empty() and w.chars["evan"]["pending"] == 1)
	press("up")
	press("use")
	var P: Dictionary = M.talents._place("evan")
	P["evan_shadow"] = "evan_piercing_edge"
	press("use")
	ok("a locked node says what it needs", M.is_open and M.msg["s"] == "Needs Shadow Lance." and w.chars["evan"]["pending"] == 1, M.msg)
	press("left")
	ok("left leads to what it grows from", M.talents.node(w, "evan")["id"] == "evan_shadow_lance")
	press("use")
	ok("one press only asks", M.talents.armed == "evan_shadow_lance" and not w.arts.knows("evan", "evan_shadow_lance"))
	press("down")
	ok("moving on takes the question back", M.talents.armed == "")
	press("up")
	ok("back again", M.talents.node(w, "evan")["id"] == "evan_shadow_lance", M.talents.node(w, "evan")["id"])
	press("use")
	press("use")
	var q: Dictionary = w.chars["evan"]
	ok("the second press learns it", q["learned"] == ["evan_shadow_lance"] and q["pending"] == 0 and q["loadout"].has("evan_shadow_lance") and not M.is_open, q["learned"])
	ok("and says so", not w.dlg.is_empty() and w.dlg[0]["s"] == "Evan learned Shadow Lance.", w.dlg)
	press("use")
	var doc: Dictionary = JSON.parse_string(JSON.stringify(w.serialize()))
	var z := World.new(c)
	z.load_game(doc)
	ok("a save keeps it", z.arts.knows("evan", "evan_shadow_lance") and z.arts.options("evan").has("evan_piercing_edge"))
	z.dispose()
	# looking without a choice to spend
	press("inv")
	M.tab = "talents"
	press("right")
	ok("outside the tree the arrows change tabs", M.tab == "quests", M.tab)
	press("left")
	press("down")
	ok("down goes into the tree", M.talents.inside)
	for i in 6:
		press("left")
	ok("left past the first column leads out, then to the next tab", M.tab != "talents" and not M.talents.inside, M.tab)
	M.tab = "talents"
	P["tree"] = 0
	P["evan_shadow"] = "evan_shadow_cleave"
	press("down")
	press("use")
	press("use")
	ok("nothing is learned without a level-up", w.chars["evan"]["learned"].size() == 1 and M.is_open, M.msg)
	w.chars["evan"]["pending"] = 1
	w.in_combat = true
	ok("nor in a fight", M.talents.why_not(w, "evan", M.talents.node(w, "evan")) == "Not in the middle of a fight.")
	w.in_combat = false
	press("attack")
	ok("J shows the next tree", M.talents.tree(w, "evan")["id"] == "evan_sketch")
	w.pressed = {"tree": 0}
	w.step(DT)
	w.pressed = {"node": "evan_shadow_counter"}
	w.step(DT)
	ok("a click selects", M.talents.node(w, "evan")["id"] == "evan_shadow_counter" and M.talents.armed == "")
	for i in 2:
		w.pressed = {"node": "evan_shadow_counter"}
		w.step(DT)
	ok("two more clicks learn", w.arts.knows("evan", "evan_shadow_counter"))
	begin("evan", grants("evan"), false)
	ok("the page's menu stays as it was", not w.menu.tabs().any(func(t): return t[0] == "talents"))
	w.combat.grant_xp(100)
	w.step(DT)
	press("up")
	press("use")
	ok("and its list too", not w.menu.is_open and w.dlg[0]["s"] == "Which Art?")


func others() -> void:          ## someone new: content alone, no code
	begin("tulio")
	ok("no nodes yet, no trees", w.menu.talents.trees(w, "tulio").is_empty())
	var L := []
	for i in 14:                # a trunk of seven, seven branches from its foot, and one node with two parents
		var a: Dictionary = c.data["ABILITIES"]["evan_shadow_lance"].duplicate(true)
		a["id"] = "zz_t%d" % i
		a["name"] = "Lesson %d" % (i + 1)
		a["owner"] = ["tulio"]
		a["prerequisites"] = [] if i == 0 else (["zz_t%d" % (i - 1)] if i < 7 else ["zz_t0"])
		if i == 13:
			a["prerequisites"] = ["zz_t7", "zz_t2"]
		c.data["ABILITIES"][a["id"]] = a
		L.append(a["id"])
	c.data["ARTTREES"]["tulio_bladework"]["nodes"] = L
	begin("tulio")
	w.arts.learn("tulio", "zz_t0", true)
	var T: Array = w.menu.talents.trees(w, "tulio")
	ok("the tree is there", T.size() == 1 and T[0]["nodes"].size() == 14 and T[0]["cols"] == 7 and T[0]["rows"] == 7, T.map(func(q): return [q["nodes"].size(), q["cols"], q["rows"]]))
	ok("two parents: right of both", T[0]["nodes"]["zz_t13"]["x"] == 3 and T[0]["nodes"]["zz_t13"]["needs"].size() == 2)
	shape("tulio")
	w.combat.grant_xp(100)
	w.step(DT)
	press("up")
	press("use")
	press("use")
	press("use")
	ok("and is played the same way", w.chars["tulio"]["learned"].size() == 1 and w.chars["tulio"]["pending"] == 0, w.chars["tulio"]["learned"])


func shot(name: String, sel = null, tree := 0) -> void:
	var assets := Assets.new(c)
	var at := Node2D.new()
	at.scale = Vector2(2, 2)
	root.add_child(at)
	var hud = Hud.new()
	at.add_child(hud)
	hud.setup(w, assets)
	hud.visible = false
	var v = MenuView.new()
	at.add_child(v)
	v.setup(w, hud, assets)
	w.dlg = []
	if not w.menu.is_open:
		w.menu.open()
	w.menu.tab = "talents"
	w.menu.talents.inside = sel != null
	var P: Dictionary = w.menu.talents._place(w.hero)
	P["tree"] = tree
	if sel != null:
		P[w.menu.talents.tree(w, w.hero)["id"]] = sel
	v.render()
	await process_frame
	await process_frame
	root.get_texture().get_image().save_png(shots + "/" + name + ".png")
	at.queue_free()
	await process_frame


func pictures() -> void:
	DirAccess.make_dir_recursive_absolute(shots)
	others()
	await shot("tulio_fixture", "zz_t6")
	begin("evan", grants("evan"))
	w.chars["evan"]["learned"] = []
	w.arts.learn("evan", "evan_shadow_lance", false)
	w.chars["evan"]["pending"] = 1
	await shot("evan_shadow", "evan_shadow_cleave")
	await shot("evan_sketch", "evan_reinforced_lines", 1)
	begin("alex", ["awakening_alex", "power_chronokinesis_alex"])
	await shot("alex_time_early", "time_stop", 1)
	await shot("alex_sealed", null, 2)
	begin("alex", grants("alex"))
	await shot("alex_time", "alex_time_economy", 1)
	begin("sophetia")
	w.arts.learn("sophetia", "sophetia_aegis", false)
	await shot("sophetia_element", "sophetia_crystalline_spears", 0)
	await shot("sophetia_warding", "sophetia_layered_ward", 1)


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	c = Content.new()
	c.load_bundle()
	if a.has("--shots"):
		shots = a[a.find("--shots") + 1]
		await pictures()
	else:
		authored()
		secrets()
		keys_only()
		others()
	w.dispose()
	var f := FileAccess.open(a[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks": checks, "bad": bad.slice(0, 20)}))
	f.close()
	quit()
