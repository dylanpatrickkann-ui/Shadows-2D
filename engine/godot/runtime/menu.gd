extends RefCounted
## The game menu (design/rules/menu.md): tabs, rows, equipment, items, Arts loadout. State and rules only; view/menu.gd draws it.
## The world waits while it is open. A row is {label, right, dim, hint, pick, alt, detail} or {header}. "Talents" (talents.gd), "Controls"
## and "System" are the tabs the page does not have; they show once the program has set up its own rows, so the page's recordings still apply.

const RB := preload("res://runtime/room_builder.gd")
const Talents := preload("res://runtime/talents.gd")
const TABS := [["character", "Character"], ["stats", "Stats"], ["equipment", "Equipment"], ["inventory", "Inventory"], ["powers", "Powers"], ["talents", "Talents"], ["quests", "Quests"], ["controls", "Controls"], ["system", "System"]]
const OWN := ["talents", "controls", "system"]      ## not on the page
const KINDS := [["key", "Key items"], ["consumable", "Consumables"], ["weapon", "Weapons"], ["gear", "Gear"], ["material", "Materials"], ["other", "Other"]]
const KIND := {"active": "Active", "toggle": "Toggle", "passive": "Passive", "utility": "Utility", "basic": "Basic attack", "foundation": "Foundation"}

var w                       ## World
var is_open := false
var tab := "character"
var who := ""
var sel := {}
var msg := {"s": "", "t": 0.0}
var talents := Talents.new()
var system := []            ## rows the program adds: [{label, right (Callable or text), pick, alt}]
var controls: Callable      ## the rows of "Controls", from the program


func open() -> void:
	is_open = true
	w.audio.emit("ui_open")
	who = w.hero
	msg["t"] = 0.0
	talents.inside = false
	talents.armed = ""


func say(s: String) -> bool:
	msg = {"s": s, "t": 2.2}
	return false


func ch(id := "") -> Dictionary:
	return w.chars[id if id else who]


func name_of(id: String) -> String:
	return w.c.data["CHARS"].get(id, {}).get("name", id)


func hp_of(id: String) -> float:
	return w.p.hp if id == w.hero else (ch(id)["hp"] if ch(id)["hp"] != null else w.combat.char_stat(id)["max_hp"])


func tabs() -> Array:
	return TABS if has_own() else TABS.filter(func(t): return not OWN.has(t[0]))


func has_own() -> bool:
	return not system.is_empty()


func _locked(rule) -> bool:
	if rule and rule.get("edit_out_of_combat_only") and w.in_combat:
		say("Not in the middle of a fight.")
		return true
	return false


static func can_pick(r) -> bool:
	return r != null and not r.has("header")


func index(L: Array) -> int:        ## the selected row, never a header
	var i := mini(sel.get(tab, 0), L.size() - 1)
	if i < 0:
		return -1
	if not can_pick(L[i]):
		for j in range(i + 1, L.size()):
			if can_pick(L[j]):
				return j
		for j in L.size():
			if can_pick(L[j]):
				return j
		return -1
	return i


func _move(L: Array, i: int, d: int) -> int:
	for k in range(1, L.size() + 1):
		var j := posmod(i + d * k, L.size())
		if can_pick(L[j]):
			return j
	return i


func step(dt: float) -> void:
	if not w.party.has(who):
		who = w.hero
	if msg["t"] > 0:
		msg["t"] -= dt
	var P: Dictionary = w.pressed
	w.pressed = {}
	if P.get("inv") or P.get("close"):
		is_open = false
		w.audio.emit("ui_close")
		return
	if P.get("who") or P.get("switch"):
		who = P["who"] if P.get("who") else w.party[(w.party.find(who) + 1) % w.party.size()]
		talents.armed = ""
	if tab == "talents" and has_own() and not P.get("tab") and not P.get("who") and not P.get("switch") and talents.step(self, P):
		return
	var T := tabs()
	var ti := 0
	for i in T.size():
		if T[i][0] == (P["tab"] if P.get("tab") else tab):
			ti = i
	if not P.get("tab"):
		ti = posmod(ti + (-1 if P.get("left") else (1 if P.get("right") else 0)), T.size())
	tab = T[ti][0]
	if P.get("left") or P.get("right") or P.get("tab"):
		talents.inside = false
		w.audio.emit("ui_move")
	var L := rows()
	var i := index(L)
	if i < 0:
		return
	if P.get("up"):
		i = _move(L, i, -1)
	if P.get("down"):
		i = _move(L, i, 1)
	if P.get("up") or P.get("down"):
		w.audio.emit("ui_move")
	var go: bool = P.get("use", false) or P.get("jump", false)
	if P.get("pick") != null and P["pick"] < L.size() and can_pick(L[P["pick"]]):
		go = go or P["pick"] == i
		i = P["pick"]
	sel[tab] = i
	if go and L[i].get("pick"):
		w.audio.emit("ui_pick")
		L[i]["pick"].call()
	elif P.get("attack") and L[i].get("alt"):
		L[i]["alt"].call()


func rows() -> Array:
	match tab:
		"equipment": return _equipment()
		"inventory": return _inventory()
		"powers": return _powers()
		"quests": return _quests()
		"system": return system
		"controls": return controls.call() if controls.is_valid() else []
	return []


func empty_text() -> String:
	match tab:
		"equipment": return "Nothing to equip."
		"quests": return "Nothing on your list."
		"inventory": return "Lint. A lighter that doesn't work."
		"powers", "talents": return "No powers yet." if w.combat.is_warlock(who) and not w.arts.is_open(who) else "No powers learned yet."
	return ""


# ------------------------------------------------------------------ equipment
func _item(iid) -> Dictionary:
	return w.nn(w.c.data["ITEMS"].get(iid), {})


func _has(iid) -> bool:
	return w.inv.any(func(i): return i["id"] == iid)


func _slots() -> Array:
	return w.nn(w.c.data["RULES"].get("equipment"), {}).get("slots", [])


func owner_of(iid):
	for id in w.party:
		if ch(id)["equip"].values().has(iid):
			return id
	return null


func can_equip(id: String, iid) -> bool:
	var e = _item(iid).get("equip")
	return e != null and _has(iid) and _slots().any(func(s): return s["id"] == e["slot"]) and (not e.get("who") or e["who"].has(id))


func equip(iid) -> bool:
	if _locked(w.c.data["RULES"].get("equipment")):
		return false
	if not can_equip(who, iid):
		return say(name_of(who) + " can't use that.")
	for id in w.party:
		for s in ch(id)["equip"].keys():
			if ch(id)["equip"][s] == iid:
				ch(id)["equip"][s] = null
				_after(id)
	ch()["equip"][_item(iid)["equip"]["slot"]] = iid
	_after(who)
	return true


func unequip(slot: String) -> bool:
	if _locked(w.c.data["RULES"].get("equipment")) or not ch()["equip"].get(slot):
		return false
	ch()["equip"][slot] = null
	_after(who)
	return true


func _after(id: String) -> void:
	if id == w.hero:
		w.combat.refresh_stat()


func preview(slot: String, iid) -> Dictionary:       ## the numbers with one slot changed
	var keep: Dictionary = ch()["equip"]
	ch()["equip"] = keep.duplicate()
	ch()["equip"][slot] = iid
	var s: Dictionary = w.combat.char_stat(who)
	ch()["equip"] = keep
	return s


func _equipment() -> Array:
	if _slots().is_empty():
		return []
	var out := [{"header": true, "label": "Equipped"}]
	for s in _slots():
		var iid = ch()["equip"].get(s["id"])
		iid = iid if iid and _has(iid) else null
		var fits: Array = w.inv.map(func(i): return i["id"]).filter(func(i): return can_equip(who, i) and _item(i)["equip"]["slot"] == s["id"])
		var cycle := func():
			if fits.is_empty():
				say("Nothing for that slot.")
				return
			var o := [null] + fits
			var n = o[(o.find(iid) + 1) % o.size()]
			if n:
				equip(n)
			else:
				unequip(s["id"])
		out.append({"label": s["name"], "right": _item(iid)["name"] if iid else "—", "bright": iid != null, "hint": ("{use} cycle" if not fits.is_empty() else "") + ("   {alt} remove" if iid else ""), "pick": cycle, "alt": func(): unequip(s["id"]),
			"detail": {"kind": "slot", "slot": s, "item": iid, "fits": fits.size()}})
	var gear: Array = w.inv.filter(func(i): return _item(i["id"]).get("equip"))
	if not gear.is_empty():
		out.append({"header": true, "label": "Gear in pockets"})
	for g in gear:
		var iid: String = g["id"]
		var own = owner_of(iid)
		var ok := can_equip(who, iid)
		var e: Dictionary = _item(iid)["equip"]
		out.append({"label": _item(iid)["name"], "dim": not ok, "right": "on " + name_of(own) if own else _slot_name(e["slot"]), "hint": ("{alt} remove" if own == who else "{use} equip") if ok else "can't use",
			"pick": func():
				if own != who:
					equip(iid),
			"alt": func():
				if own == who:
					unequip(e["slot"]),
			"detail": {"kind": "gear", "item": iid, "own": own, "ok": ok, "slot": e["slot"], "slot_name": _slot_name(e["slot"])}})
	return out


func _slot_name(id: String) -> String:
	for s in _slots():
		if s["id"] == id:
			return s["name"]
	return id


# ------------------------------------------------------------------ inventory
func item_effects(it: Dictionary) -> Array:
	if not it.get("effect") or not it.get("usable"):
		return []
	var out := []
	for k in it["effect"]:
		var v = it["effect"][k]
		if not (v is String and v.begins_with("TODO")):
			out.append({k: v})
	return out


func use_item(iid: String) -> bool:
	var it := _item(iid)
	var E := item_effects(it)
	if E.is_empty():
		return say("Can't use that here.")
	w.run_effects(E)
	if it.get("kind") == "consumable":
		for i in w.inv.duplicate():
			if i["id"] == iid:
				if w.nn(i.get("qty"), 1) > 1:
					i["qty"] -= 1
					i["rewards"] = w.nn(i.get("rewards"), []).slice(1)
				else:
					w.inv.erase(i)
	say("Used %s." % it["name"])
	return true


func _inventory() -> Array:
	var out := []
	for q in KINDS:
		var L: Array = w.inv.filter(func(i): return w.nn(_item(i["id"]).get("kind"), "other") == q[0])
		if L.is_empty():
			continue
		out.append({"header": true, "label": q[1]})
		for i in L:
			var it := _item(i["id"])
			var own = owner_of(i["id"])
			var usable := not item_effects(it).is_empty()
			var n: int = int(w.nn(i.get("qty"), 1))
			out.append({"label": i["name"] + (" ×%d" % n if n > 1 else ""), "right": "on " + name_of(own) if own else (w.num(it["price_marks"]) + " m" if it.get("price_marks") else ""), "hint": "{use} use" if usable else "",
				"pick": use_item.bind(i["id"]) if usable else null, "detail": {"kind": "item", "item": i, "own": own, "group": q[1].trim_suffix("s"), "keep": not usable and it.get("kind") == "key"}})
	return out


# ------------------------------------------------------------------ quests of the hub the party is in
func _quests() -> Array:
	var J: Array = w.quests.journal()
	var out := []
	if w.goal:
		out = [{"header": true, "label": "Now"}, {"label": w.goal if w.goal.length() <= 34 else w.goal.left(33).strip_edges(false, true) + "…", "hint": "", "detail": {"kind": "goal", "text": w.goal}}]
	for g in [["Main", func(q): return q["section"] == "active" and q["mandatory"]], ["Side", func(q): return q["section"] == "active" and not q["mandatory"]],
			["Done", func(q): return q["section"] in ["completed", "archived"]], ["Failed", func(q): return q["section"] == "failed"]]:
		var L: Array = J.filter(g[1])
		if not L.is_empty():
			out.append({"header": true, "label": g[0]})
		for q in L:
			var need: Array = q["objectives"].filter(func(o): return not o["optional"])
			var fin: bool = q["section"] != "active"
			out.append({"label": q["title"], "dim": fin, "hint": "", "right": "" if fin else ("ready" if q["turn_in"] else "%d / %d" % [need.filter(func(o): return o["done"]).size(), need.size()]), "detail": {"kind": "quest", "quest": q}})
	return out


# ------------------------------------------------------------------ Arts
func cost_line(a: Dictionary) -> String:
	var q: Dictionary = w.nn(a.get("cost"), {})
	var b := []
	if q.get("sanity"):
		b.append(w.num(q["sanity"]) + " Sanity")
	if q.get("mana"):
		b.append(w.num(q["mana"]) + " Mana")
	if a.get("periodic") and a["periodic"].get("sanity_self_per_s"):
		b.append(w.num(absf(a["periodic"]["sanity_self_per_s"])) + " Sanity/s")
	if a.get("cooldown_s"):
		b.append("%.1f s" % a["cooldown_s"])
	return " · ".join(b)


func _powers() -> Array:
	var id := who
	if w.combat.is_warlock(id) and not w.arts.is_open(id):
		return []
	var AB: Dictionary = w.c.data["ABILITIES"]
	var q := ch()
	var all: Array = (q["story"] + q["learned"]).filter(func(a): return AB.has(a))
	var of := func(kinds): return all.filter(func(a): return AB[a]["kind"] in kinds)
	var out := []
	var act: Array = of.call(["active"])
	if not act.is_empty():
		out.append({"header": true, "label": "Equipped Arts"})
		for i in q["loadout"].size():
			var aid = q["loadout"][i]
			var cycle := func():
				if _locked(w.c.data["RULES"]["loadout"]):
					return
				var o := [null] + act
				var n = o[(o.find(aid) + 1) % o.size()]
				var j: int = q["loadout"].find(n) if n else -1
				if j >= 0:
					q["loadout"][j] = aid
				q["loadout"][i] = n
			out.append({"label": "{key:art%d}   %s" % [i + 1, AB[aid]["name"] if aid else "—"], "dim": not aid, "right": cost_line(AB[aid]) if aid else "", "hint": "{use} cycle   {alt} clear", "pick": cycle,
				"alt": func():
					if not _locked(w.c.data["RULES"]["loadout"]):
						q["loadout"][i] = null,
				"detail": {"kind": "art", "art": aid} if aid else {"kind": "text", "text": "Empty slot. Press {use} to put a known Art here."}})
	var tog: Array = of.call(["toggle"])
	if not tog.is_empty():
		out.append({"header": true, "label": "Toggles ({key:toggle})"})
		for aid in tog:
			var on: bool = q["toggles"].has(aid)
			out.append({"label": AB[aid]["name"], "right": "on" if on else "off", "bright": on, "hint": "{use} toggle" if id == w.hero else "", "pick": w.arts.toggle.bind(aid) if id == w.hero else null, "detail": {"kind": "art", "art": aid}})
	if not q["mods"].is_empty():
		out.append({"header": true, "label": "Forms & upgrades"})
		for aid in q["mods"]:
			out.append({"label": AB[aid]["name"], "right": "→ " + AB[AB[aid]["modifies"]]["name"], "hint": "", "detail": {"kind": "art", "art": aid}})
	var rest: Array = of.call(["passive", "utility", "basic", "foundation"])
	if not rest.is_empty():
		out.append({"header": true, "label": "Passives & utilities"})
		for aid in rest:
			out.append({"label": AB[aid]["name"], "right": KIND[AB[aid]["kind"]], "hint": "", "detail": {"kind": "art", "art": aid}})
	var ut: Array = w.nn(w.c.data["CHARS"][id].get("utilities"), []).filter(func(u): return w.c.data["UTILITIES"].has(u))
	if not ut.is_empty():
		out.append({"header": true, "label": "Talents"})
		for u in ut:
			var U: Dictionary = w.c.data["UTILITIES"][u]
			var s: String = w.nn(U.get("intent"), "")
			out.append({"label": U["name"], "hint": "", "detail": {"kind": "talent", "name": U["name"], "text": "" if s.begins_with("TODO") else s}})
	if q["pending"] > 0 and w.arts.is_open(id) and not w.arts.options(id).is_empty():
		out.append({"header": true, "label": "%d level-up choice%s waiting" % [q["pending"], "s" if q["pending"] > 1 else ""]})
	return out
