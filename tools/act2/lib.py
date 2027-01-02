"""Authoring library for the Act II greybox campaign (tools/layout_act2_campaign.py).

A level is written as rooms + a tree of connections + people + quests made of steps. This module turns that into the existing
formats: shadows2d.level/1, dialogue/1, cinematic/1, quest/1, memory/1, item/2. It adds no runtime mechanic of its own.

Conventions
  * Progress lives in quest objectives (quest:<id>:... flags); only region, power, boss and discovery outcomes get story flags.
  * Text that the author still has to write is a stage direction "[Placeholder: ...]". Quoted lines are used only where an approved
    document contains them; said(..., src=...) names it.
  * What is a stand-in says so: people without art are "Name (stand-in)", things without art are labelled dashed boxes.
"""
import json
from pathlib import Path

from . import xp

ROOT = Path(__file__).resolve().parent.parent.parent
TOP, BOT = 236, 340
HQ = "design/gdd/hub_and_side_quest_design.md"
BP = "design/book_one_boss_planning.md"

# ---------------------------------------------------------------- people: key -> (name, sheet, has approved art)
CAST = {
    "evan": ("Evan", "evan_companion", True), "alex": ("Alex", "alex_companion", True), "emera": ("Emera", "emera", True),
    "rose": ("Rose", "rose", True), "veraken": ("Veraken", "veraken", True), "sophetia": ("Sophetia", "sophetia", True), "xeras": ("Xeras", "xeras", True), "sadem": ("Dr. Sadem", "sadem", True),
    "rainoc": ("Rainoc", "rainoc", True), "case": ("Case", "case", True), "mays": ("Mays", "mays", True),
    "tulio": ("Tulio", "tulio", True), "gretta": ("Gretta", "gretta", True), "yarth": ("Yarth", "yarth", True),
    "monte": ("Captain Monte", "civ_ardenne_09", False), "sergeant": ("Sergeant", "imperial_guard_d", True),
    "beyond": ("...", None, False), "narrator_voice": ("...", None, False), "knight": ("Knight", None, False), "scholar": ("Guild scholar", None, False), "officer": ("Imperial officer", None, False), "gareth": ("Gareth", None, False),
}


def face(who):
    """Has a portrait: everybody with approved art but the crow and the Imperial soldiers."""
    return CAST.get(who, (0, 0, False))[2] and who not in ("yarth", "sergeant")


def civ(town, n, role):
    """An ordinary resident: approved civilian sheet, role name only (no invented proper names)."""
    return (role, f"civ_{town}_{n:02d}", True)


def beat(text):
    return {"speaker": "narrator", "text": f"*[Placeholder: {text}]*"}


def said(who, text, src):
    return {"speaker": who, "text": text, "_source": src}


def area(x, y, w, h):
    return {"x": x, "y": y, "w": w, "h": h}


def full(x, w):
    return area(x, TOP, w, BOT - TOP)


def bark(text):
    return {"bark": {"speaker": "narrator", "text": text}}


# ---------------------------------------------------------------- scenery: approved rooms to borrow from, or a plain greybox
_SRC = {}


def _src(key):
    if key not in _SRC:
        lvl, rid = key.split(":")
        d = json.loads((ROOT / f"content/levels/{lvl}/{lvl}.level.json").read_text(encoding="utf-8"))
        _SRC[key] = next(r for r in d["rooms"] if r["id"] == rid)
    return _SRC[key]


SCENES = {  # key: (level:room, x offset, usable width)
    "camp": ("test_imperial:imp_ostet_camp", 0, 1700), "garrison": ("test_imperial:imp_garrison", 0, 1900), "road": ("test_imperial:imp_refugee_road", 0, 1600),
    "abandoned": ("test_imperial:imp_abandoned", 0, 1300), "tavern": ("test_imperial:imp_tavern", 0, 820), "ostet": ("test_settlement:set_ostet", 0, 2100),
    "rural": ("test_settlement:set_rural", 0, 2000), "calais": ("test_settlement:set_calais", 0, 2200), "ardenne": ("test_settlement:set_ardenne", 0, 2200),
    "home": ("test_settlement:set_interiors", 360, 700), "smithy": ("test_settlement:set_interiors", 760, 700), "guild": ("test_settlement:set_interiors", 1040, 460),
    "forest": ("test_wilderness:wild_clearing", 0, 1400), "mist": ("test_wilderness:wild_mist", 0, 1000),
    "haven": ("level1_errand:residential_street", 0, 1280), "haven_diner": ("level1_errand:diner", 0, 800),
}
GREY = {  # wall, stripe, floor of a plain greybox room
    "ship": ("#3b3026", "#4a3c2e", "#5a4632"), "deck": ("#6f8aa0", "#5f7a90", "#6a523a"), "cell": ("#23252c", "#2c2f38", "#33363f"), "chamber": ("#2e2430", "#3c2f3e", "#4a3a34"),
    "stone": ("#3a3a40", "#46464e", "#4c4a48"), "cave": ("#1d1b22", "#26232c", "#322d30"), "crypt": ("#22242c", "#2d303a", "#3a3a40"), "tower": ("#33323a", "#403f4a", "#48443f"),
    "ruin": ("#3f3b3a", "#4b4644", "#55504a"), "interior": ("#4a3a2c", "#3a2d22", "#6b5136"), "night": ("#141a2a", "#1b2236", "#26302c"), "beach": ("#8aa0ac", "#7b929e", "#a8967a"),
    "temple": ("#2f2730", "#3d333e", "#463c42"), "dream": ("#1a1016", "#2a141c", "#24161c"), "tunnel": ("#2a2622", "#36302a", "#3e362e"), "clinic": ("#aab4b8", "#98a4a8", "#8a9296"), "sun": ("#4a0e14", "#6a141c", "#2a0c10"),
}
_DROP = ("solid", "height", "footprint", "blocks_drone", "examine", "states", "if", "tags", "telekinesis", "breakable", "utility_label", "notes", "_notes")


def scenery(key, rid, w):
    """Look of a room. Returns (dict of room fields, props, source label). Borrowed scenery is decoration only: never solid."""
    if key == "ostet_cave":      # approved scenery composed for this one room (Subterranean EDK, 2027-01-01); decoration only
        from cave_look import e2_cave
        look_, props = e2_cave()
        return look_, props, "Subterranean EDK (tools/cave_look.py)"
    if key in GREY:
        wall, stripe, floor = GREY[key]
        return ({"style": {"d": "kit", "grid": [0, 0]}, "background": [
            {"placeholder": {"kind": "panel", "color": wall, "stripe": stripe}, "pos": {"x": 0, "y": 196}, "size": {"w": w, "h": 196}, "notes": "greybox wall"},
            {"placeholder": {"kind": "floor", "color": floor}, "notes": "greybox floor"}]}, [], f"greybox ({key})")
    src, x0, sw = SCENES[key]
    s = _src(src)
    out = {k: json.loads(json.dumps(s[k])) for k in ("style", "background", "background_motion", "ambient") if k in s}
    if x0:   # a slice of a long validation room: its plain wall is rebuilt at this room's width
        out["background"] = [b for b in out["background"] if (b.get("placeholder") or {}).get("kind") != "panel"]
        pan = next((b for b in s["background"] if (b.get("placeholder") or {}).get("kind") == "panel"), None)
        if pan:
            out["background"].insert(0, {**json.loads(json.dumps(pan)), "size": {"w": w, "h": 196}})
    props = []
    for p in s.get("props", []):
        x = p["pos"].get("x", 0) - x0
        if p["pos"].get("y", 0) > 240 or not -40 <= x <= min(w, sw) + 60 or p.get("top") or p.get("on_top") or p.get("sprite") == "placeholder" or p.get("composite"):
            continue
        q = json.loads(json.dumps({k: v for k, v in p.items() if k not in _DROP}))
        q["pos"]["x"] = x
        props.append({**q, "id": f"{rid}_bg_{p.get('id') or len(props)}", "solid": False})
    fl = (s.get("floor") or {}).get("tile")
    if fl:
        out["_tile"] = fl
    return out, props, src


# ---------------------------------------------------------------- steps of a quest
class Step:
    def __init__(self, kind, oid, title, **k):
        self.kind, self.oid, self.title, self.k = kind, oid, title, k


def talk(npc, oid, title, *lines, fx=(), choices=None):
    return Step("talk", oid, title, npc=npc, lines=lines, fx=list(fx), choices=choices)


def look(room, oid, title, text, box=None, kit=None, fx=(), stay=True, label="Examine", leaves=None, up=0):
    """leaves: an approved piece that stands on the spot (up px above the floor) once the step is done."""
    return Step("look", oid, title, room=room, text=text, box=box, kit=kit, fx=list(fx), stay=stay, label=label, leaves=leaves, up=up)


def take(room, oid, title, item, text, box=None, kit=None, fx=()):
    return Step("take", oid, title, room=room, item=item, text=text, box=box, kit=kit, fx=list(fx), stay=False, label="Take")


def pull(room, oid, title, box, text, kit=None, fx=(), by_hand=False):
    """Telekinesis on an authored object; by_hand adds the ordinary fallback."""
    return Step("pull", oid, title, room=room, box=box, kit=kit, text=text, fx=list(fx), by_hand=by_hand)


def glyph(room, oid, title, box, reading, clue, slots, solution, fx=()):
    return Step("glyph", oid, title, room=room, box=box, reading=reading, clue=clue, slots=slots, solution=solution, fx=list(fx))


def scry(room, oid, title, direction, confidence, text, fx=()):
    return Step("scry", oid, title, room=room, direction=direction, confidence=confidence, text=text, fx=list(fx))


def sense(room, oid, title, kind, text, fx=()):
    return Step("sense", oid, title, room=room, mind=kind, text=text, fx=list(fx))


def trail(room, oid, title, text, fx=()):
    return Step("trail", oid, title, room=room, text=text, fx=list(fx))


def fight(room, oid, title, foes, boss=False, res=None, text=None, fx=(), waves=None, pre=(), type_="clear_encounter", **k):
    return Step("fight", oid, title, room=room, foes=foes, boss=boss, res=res, text=text, fx=list(fx), waves=waves, pre=list(pre), otype=type_, enc=k)


def scene(room, oid, title, *lines, fx=(), staged=True, needs=(), choices=None):
    """A story scene that starts by itself as soon as its turn comes. staged: a cinematic scaffold; else a plain conversation."""
    return Step("scene", oid, title, room=room, lines=lines, fx=list(fx), staged=staged, needs=list(needs), choices=choices)


def memory(room, oid, title, mid, fragments, source, fx=()):
    return Step("memory", oid, title, room=room, mid=mid, fragments=fragments, source=source, fx=list(fx))


def commit(room, oid, title, what, label="Decide", needs=None, needs_text=""):
    """The point of no return. needs: another quest that has to be finished first (the prompt says so)."""
    return Step("commit", oid, title, room=room, what=what, label=label, needs=needs, needs_text=needs_text)


def drill(room, oid, title, trainer, steps, text, blindfold=False, ai=None):
    return Step("drill", oid, title, room=room, trainer=trainer, steps=steps, text=text, blindfold=blindfold, ai=ai)


def par(*steps):
    return list(steps)


def foe(kind, x, y=None, sid=None, hostile=True, **k):
    """hostile: this fight is authored as one, whatever the creature's usual allegiance (null removes its disposition rules)."""
    ai = k.pop("ai", None)
    if hostile:
        ai = {**(ai or {}), "disposition": None}
    return {**({"id": sid} if sid else {}), "enemy_type": kind, "pos": {"x": x, "y": y or 290}, **({"ai": ai} if ai else {}), **k}


SECOND = {"cast": "irr_bandit_b_cast", "char": "irr_bandit_b"}     # the short-sword man (package A11, 2026-12-31): a look, nothing else


def two_bandits(foes):
    """Bandits come in two approved looks: every second one of a fight wears the other."""
    for i, f in enumerate([f for f in foes if f["enemy_type"] == "bandit"]):
        if i % 2:
            f["render"] = dict(SECOND)


# ---------------------------------------------------------------- one level
class Level:
    def __init__(self, lid, code, lead, title, goal, unit, order, summary, roster=None, disabled=None, dev=None, next_=None, hub=None, ko=None):
        self.id, self.code, self.lead, self.title, self.goal, self.unit, self.order, self.summary = lid, code, lead, title, goal, unit, order, summary
        self.roster = roster if roster is not None else {"evan": None, "alex": "alex", "sophetia": "sophetia"}[lead]
        self.disabled = disabled if disabled is not None else ([] if lead == "alex" else ["board"])
        self.dev, self.next, self.hub, self.ko = dev or {}, next_, hub, ko
        self.rooms, self.people, self.quests, self.dlg, self.cine, self.mem = {}, {}, {}, {}, {}, {}
        self.flags, self.art, self.needs, self.blockers, self.approved, self.discoveries, self.shops, self.order_q = {}, [], [], [], [], [], [], []
        self.start = None

    def rid(self, key):
        return f"{self.code}_{key}"

    # rooms ------------------------------------------------------
    def room(self, key, name, scene_, w=1000, note="", **k):
        rid = self.rid(key)
        look_, props, src = scenery(scene_, rid, w)
        tile = look_.pop("_tile", None)
        R = {"id": rid, "name": name, "size": {"w": w, "h": 360}, "floor": {"top": 190, "bottom": BOT, "walk_top": TOP + 6, **({"tile": tile} if tile else {})},
             "camera": {"mode": "follow", "zoom": 1, "outside_fill": "#0d0c10"}, "spawns": {"start": {"x": 70, "y": 300}}, **look_, "props": props,
             "npcs": [], "triggers": [], "encounters": [], "exits": [], "markers": {}, **k}
        if self.lead == "sophetia" and "hero_sprite" not in R:
            R["hero_sprite"] = "sophetia_standin"
        R["notes"] = f"GREYBOX ({self.unit}). Scenery: {src}. {note}".strip() + " Generated by tools/layout_act2_campaign.py."
        self.rooms[key] = {"R": R, "key": key, "src": src, "w": w, "slots": {"npc": [], "act": [], "door": []}, "links": 0, "left": None, "right": None}
        if self.start is None:
            self.start = key
        return self

    def connect(self, a, b, side=None, locked=None, bark_=None, label=None, back=True, oneway=False):
        """side of a: 'R' | 'L' | 'D' (a doorway in the back). b is entered at its left edge (right edge when it lies to the left)."""
        A, B = self.rooms[a], self.rooms[b]
        if side is None:
            side = "R" if A["right"] is None else "L" if A["left"] is None else "D"
        n = f"to_{b}"
        lock = {k: v for k, v in (("locked_if", locked), ("locked_bark", bark_)) if v}
        if side == "D":
            x = self.slot(a, "door", 130)
            A["R"]["exits"].append({"id": n, "kind": "door", "area": area(x - 26, TOP, 52, 22), "to_room": self.rid(b), "to_spawn": f"from_{a}", "label": label or B["R"]["name"], **lock})
            A["R"]["spawns"][f"from_{b}"] = {"x": x, "y": 272}
            A["R"]["props"].append({"id": f"{self.rid(a)}_way_{b}", "sprite": "wld_trail_signpost", "pos": {"x": x + 34, "y": 240}, "solid": False})
        else:
            A["right" if side == "R" else "left"] = b
            A["R"]["exits"].append({"id": n, "kind": "edge", "area": full(A["w"] - 12, 12) if side == "R" else full(0, 12), "to_room": self.rid(b), "to_spawn": f"from_{a}", **lock})
            A["R"]["spawns"][f"from_{b}"] = {"x": A["w"] - 60 if side == "R" else 60, "y": 300}
        far = "R" if side == "L" else "L"
        if B["left" if far == "L" else "right"] is not None:
            far = "R" if far == "L" else "L"
        if B["left" if far == "L" else "right"] is not None:
            far = "D"
        if far == "D":
            x = self.slot(b, "door", 130)
            spot, B["R"]["spawns"][f"from_{a}"] = area(x - 26, TOP, 52, 22), {"x": x, "y": 272}
        else:
            B["left" if far == "L" else "right"] = a
            spot, B["R"]["spawns"][f"from_{a}"] = (full(0, 12), {"x": 60, "y": 300}) if far == "L" else (full(B["w"] - 12, 12), {"x": B["w"] - 60, "y": 300})
        if back and not oneway:
            B["R"]["exits"].append({"id": f"to_{a}", "kind": "door" if far == "D" else "edge", "area": spot, "to_room": self.rid(a), "to_spawn": f"from_{b}", **({"label": A["R"]["name"]} if far == "D" else {})})
        return self

    def tree(self, spec):
        for a, bs in spec.items():
            for b in bs:
                self.connect(a, b)
        return self

    def slot(self, key, lane, gap=95):
        """Next free place on a lane: doors on the back wall, people in the middle, things to touch in front."""
        r = self.rooms[key]
        used, w = r["slots"][lane], r["w"]
        base = {"door": 190, "npc": 170, "act": 235}[lane]
        x = base + gap * len(used)
        if x > w - 80:
            x = base + gap // 2 + gap * (len(used) - int((w - 80 - base) // gap) - 1)
        used.append(x)
        return min(max(90, x), w - 70)

    # people -----------------------------------------------------
    def npc(self, room, key, who=None, idle=(), if_=None, x=None, face="left", **k):
        name, sheet, ok = who or CAST[key]
        x = x or self.slot(room, "npc", 120)
        P = {"key": key, "room": room, "name": name, "sheet": sheet, "ok": ok, "entries": [], "nodes": {}, "idle": list(idle), "x": x, "if": if_}
        self.people[key] = P
        shown = name if ok else f"{name} (stand-in)"
        did = f"a2d_{self.code}_{key}"
        P["dlg"], P["shown"] = did, shown
        R = self.rooms[room]["R"]
        if sheet:
            R["npcs"].append({"id": f"{self.code}_{key}", "character": sheet, "name": shown, "pos": {"x": x, "y": 276}, "facing": face, "anim": "idle", "dialogue": did, **({"if": if_} if if_ else {}), **k,
                              **({} if ok else {"notes": f"STAND-IN: {name} has no approved in-game sheet; {sheet} is borrowed."})})
        else:
            self.box(room, f"{self.code}_{key}", f"{name} (no art yet)", x, 262, if_=if_)
            R["triggers"].append({"id": f"talk_{key}", "area": area(x - 26, 262, 52, 34), "on": "interact", "once": False, "label": f"Talk to {name}", **({"if": if_} if if_ else {}), "effects": [{"start_dialogue": did}]})
        self.art.append(("character", name, sheet, ok))
        return self

    def say(self, npc, gate, lines, fx=(), choices=None, front=False):
        P = self.people[npc]
        n = f"n{len(P['nodes'])}"
        node = {"speaker": "narrator", "lines": [self._line(P, ln) for ln in lines]}
        if fx:
            node["effects"] = list(fx)
        if choices:
            node["choices"] = [{"text": t, "next": nx, **({"effects": f} if f else {}), **({"if": c} if c else {})} for t, nx, f, c in choices]
        else:
            node["next"] = "@end"
        P["nodes"][n] = node
        e = {"node": n, **({"if": gate} if gate else {})}
        P["entries"].insert(0, e) if front else P["entries"].append(e)
        return n

    def _line(self, P, ln):
        if isinstance(ln, str):
            ln = beat(ln)
        if ln["speaker"] == "narrator":
            self.needs.append((P["name"] if P else "scene", ln["text"].strip("*[]").replace("Placeholder: ", "")))
            return ln["text"]
        self.approved.append((ln["speaker"], ln["text"], ln.get("_source")))
        return {"speaker": ln["speaker"], "text": ln["text"]}

    def react(self, npc, cond, line):
        """A changed everyday line once something has happened. Never hides an offer or a quest step."""
        self.people[npc].setdefault("reacts", []).append((cond, line))
        return self

    # things -----------------------------------------------------
    def box(self, room, pid, label, x, y=300, if_=None, kit=None, **k):
        P = {"id": pid, "pos": {"x": x, "y": y}, "solid": False, **({"if": if_} if if_ else {}), **k}
        if kit:
            P = {**P, "sprite": kit}
        else:
            P = {**P, "sprite": "placeholder", "placeholder_box": True, "label": label}
            self.art.append(("prop", label, None, False))
        self.rooms[room]["R"]["props"].append(P)
        return P

    def deco(self, room, *items):
        """Approved props set in a room: (frame, x, y)."""
        for i, (f, x, y) in enumerate(items):
            self.rooms[room]["R"]["props"].append({"id": f"{self.rid(room)}_set_{len(self.rooms[room]['R']['props'])}", "sprite": f, "pos": {"x": x, "y": y}, "solid": False})
        return self

    def patrol(self, room, title, *foes, x=None, when=None):
        """The region's respawning fight, off the main road: beaten once per outing, back after a return to the home base (the "leaving the
        area" of book-one-checkpoints-rest-and-defeat.md). It pays XP every time (tools/act2/xp.py)."""
        r, H = self.rooms[room], self.rooms[self.home]["R"]
        eid, ref = f"{self.rid(room)}_patrol", {"room": self.rid(room), "id": f"{self.rid(room)}_patrol"}
        r["R"]["encounters"].append({"id": eid, "lock_room": True, "persistence": "resettable", "reset_on": ["level_start"], "waves": [{"spawns": list(foes)}], "on_clear": [{"xp": xp.PATROL[self.hub - 1]}], "notes": f"PATROL: {title}. Optional and repeatable."})
        fresh = {"not": {"encounter": ref}}
        r["R"]["triggers"].append({"id": f"go_{eid}", "area": full(x or int(r["w"] * .45), 60), "once": False, "until_ready": True, "if": {"all": [fresh, when]} if when else fresh, "effects": [{"start_encounter": eid}]})
        H["triggers"].append({"id": f"back_{eid}", "area": full(0, self.rooms[self.home]["w"]), "once": False, "until_ready": True, "if": {"encounter": ref}, "effects": [{"encounter": {"reset": f"{self.rid(room)}/{eid}"}}]})
        self._foes(foes)
        self.patrols = getattr(self, "patrols", []) + [(self.rid(room), title, xp.PATROL[self.hub - 1])]
        return self

    def _foes(self, foes):
        two_bandits(foes)
        for f in foes:
            self.art.append(("enemy", f["enemy_type"], None, None))

    def disc(self, n, room, label, text, reward=None, when=None, kit=None):
        """Discovery roster (book-one-discovery-placement.md). The claim is recorded; the items wait for the item runtime."""
        did, flag, x = f"disc_{n:03d}", f"disc_{n:03d}_found", self.slot(room, "act")
        g = {"not_flag": flag} if when is None else {"all": [{"not_flag": flag}, when]}
        self.box(room, f"{self.code}_{did}", label, x, 300, if_=when, kit=kit)
        self.rooms[room]["R"]["triggers"].append({"id": did, "area": area(x - 26, 284, 52, 40), "on": "interact", "once": False, "label": "Examine", "if": g,
                                                  "effects": [{"set_flag": flag}, bark(f"[Placeholder: {text}]" + (f" (Cache: {reward}. Items follow with the item system.)" if reward else ""))],
                                                  "notes": f"{did}; reward {reward or 'none (lore, shortcut or character moment)'}: draft roster, not granted yet"})
        self.flags[flag] = f"Discovery {did} claimed ({room})."
        self.discoveries.append((did, room, reward or "lore / shortcut / moment"))
        return self

    def rest(self, room, label="Bedroll", kit="imp_bed_military_bedroll"):
        x = self.slot(room, "act")
        self.box(room, f"{self.code}_rest", label, x, 304, kit=kit)
        self.rooms[room]["R"]["triggers"].append({"id": "rest", "area": area(x - 26, 284, 52, 44), "on": "interact", "once": False, "label": "Rest", "effects": [{"checkpoint": True}, bark("Rested. Progress saved.")],
                                                  "notes": "Checkpoint and rest at the hub's home base only. What a rest restores is still open."})
        self.home = room
        return self

    def shop(self, room, key, who, stock):
        self.npc(room, key, who)
        self.say(key, None, [f"{who[0]} shows what is for sale. Trading opens with crowns and the item system"])
        self.shops.append((who[0], room, stock))
        return self

    def travel(self, room):
        """The three-route table: change lead at a home base (content/rules routes; a lead who is a region ahead waits at the crossroads)."""
        others = [ld for ld in ("evan", "alex", "sophetia") if ld != self.lead]
        did = f"a2d_{self.code}_travel"
        opts = [{"text": f"*Continue with {ld.title()}*", "next": "@end", "if": {"route": {"lead": ld, "playable": True}}, "effects": [{"route": {"switch": ld}}]} for ld in others]
        self.dlg[did] = {"id": did, "format": "shadows2d.dialogue/1", "speakers": {}, "entry": [{"node": "a"}],
                         "nodes": {"a": {"speaker": "narrator", "lines": ["*Leave this road for now and pick up another.*"], "choices": [*opts, {"text": "*Stay*", "next": "@end"}]}}}
        x = self.slot(room, "act")
        self.box(room, f"{self.code}_travel", "Change route", x, 300, kit="imp_mil_campaign_map_table", if_={"route": {"lead": self.lead, "active": True}})
        self.rooms[room]["R"]["triggers"].append({"id": "travel", "area": area(x - 26, 284, 52, 40), "on": "interact", "once": False, "label": "Change route",
                                                  "if": {"route": {"lead": self.lead, "active": True}}, "effects": [{"start_dialogue": did}]})
        return self

    # quests -----------------------------------------------------
    def quest(self, n, title, giver, stages, mandatory=False, after=(), offer=None, reward="", blocked=None, summary="", done_text="", start=None, on_done=(), when=None, found=None):
        """n: 'q1'. stages: steps in order; a list holds steps that can be done in any order. giver None = starts by itself, or on
        entering the room `found`."""
        qid = f"act2_{self.code}_{n}"
        Q = {"n": n, "id": qid, "title": title, "giver": giver, "stages": [s if isinstance(s, list) else [s] for s in stages], "mandatory": mandatory, "after": [f"act2_{self.code}_{a}" for a in after],
             "offer": offer, "reward": reward, "blocked": blocked, "summary": summary, "done": done_text, "start": start, "on_done": list(on_done), "when": when, "found": found}
        self.quests[qid] = Q
        self.order_q.append(qid)
        if blocked:
            self.blockers.append((f"{self.unit}.{n}" if self.hub else self.unit, title, blocked))
        return self

    def _emit_quest(self, Q):
        qid, prev, stages, items = Q["id"], [], [], []
        avail = [{"quest": {"id": a, "state": "completed"}} for a in Q["after"]] + ([Q["when"]] if Q["when"] else [])
        for si, st in enumerate(Q["stages"]):
            objs = []
            for s in st:
                gate = {"all": [{"quest": {"id": qid, "state": "active"}}, *[{"objective": {"quest": qid, "id": o, "done": True}} for o in prev], {"objective": {"quest": qid, "id": s.oid, "done": False}}]}
                objs.append(self._emit_step(Q, s, gate, items))
            prev = [s.oid for s in st]
            stages.append({"id": f"s{si + 1}", "title": st[0].title, "objectives": objs})
        J = {"format": "shadows2d.quest/1", "id": qid, "title": Q["title"], "status": "implemented", "design": "A", "lead": self.lead,
             "scope": {"campaign": "book_one", "level": self.id, "hub": self.unit, "unit": f"{self.unit}.{Q['n']}" if self.hub else self.unit},
             "category": "main" if Q["mandatory"] else "side", "mandatory": Q["mandatory"], "notify": True}
        if avail:
            J["available_if"] = avail[0] if len(avail) == 1 else {"all": avail}
        if Q["found"]:   # discovered by walking in
            self.rooms[Q["found"]]["R"]["triggers"].append({"id": f"find_{Q['n']}", "area": full(0, self.rooms[Q["found"]]["w"]), "once": False, "until_ready": True, "if": {"quest": {"id": qid, "state": "available"}}, "effects": [{"quest": {"start": qid}}]})
        elif Q["giver"] is None:
            J["start"] = {"when": Q["start"] or (J.get("available_if") or {"flag": f"act2_{self.code}_arrived"})}
        else:
            did = self.people[Q["giver"]]["dlg"]
            J["givers"] = [{"npc": f"{self.code}_{Q['giver']}", "dialogue": did}] if self.people[Q["giver"]]["sheet"] else []
            self.say(Q["giver"], {"quest": {"id": qid, "state": "available"}}, [Q["offer"] or f"Offers the work: {Q['title']}"],
                     choices=[(f"*Take it on: {Q['title']}*", "@end", [{"quest": {"start": qid}}], None), ("*Not now*", "@end", None, None)])
        J["stages"] = stages
        if items:
            J["items"] = items
        J["rewards"] = [{"xp": Q["xp"]}] if Q.get("xp") else []
        if Q["on_done"]:
            J["on_complete"] = Q["on_done"]
        J["journal"] = {"summary": Q["summary"] or Q["title"], "completed": Q["done"] or f"{Q['title']}: done."}
        J["notes"] = f"GREYBOX from {HQ} ({self.unit} {Q['n']}). Reward category: {Q['reward'] or 'none'}; XP is a draft (tools/act2/xp.py); crowns and items are not set." + (f" BLOCKED: {Q['blocked']}" if Q["blocked"] else "")
        return J

    def _emit_step(self, Q, s, gate, items):
        qid, k = Q["id"], s.k
        done = {"quest": {"quest": qid, "objective": s.oid}}
        fx = [done, *k.get("fx", [])]
        O = {"id": s.oid, "type": "inspect", "title": s.title, "by_effect": True}
        sid = f"{Q['n']}_{s.oid}"
        room = k.get("room")
        R = self.rooms[room]["R"] if room else None
        if room:
            O["target"] = {"room": self.rid(room)}
        if s.kind == "talk":
            P = self.people[k["npc"]]
            O.update(type="talk", target={"npc": f"{self.code}_{k['npc']}"} if P["sheet"] else {"room": self.rid(P["room"])})
            if not P["sheet"]:
                O["type"] = "inspect"
            if k["choices"]:
                items += [e["give_item"] for _, f in k["choices"] for e in f if "give_item" in e]
                self.say(k["npc"], gate, k["lines"], choices=[(t, "@end", [*fx, *f], None) for t, f in k["choices"]], front=True)
            else:
                self.say(k["npc"], gate, k["lines"], fx=fx, front=True)
        elif s.kind in ("look", "take"):
            x = self.slot(room, "act")
            self.box(room, f"{self.code}_{sid}", k["box"] or s.title, x, 304, if_=None if k["stay"] else gate, kit=k["kit"])
            if k.get("leaves"):
                self.box(room, f"{self.code}_{sid}_done", None, x, 305, if_={"objective": {"quest": qid, "id": s.oid, "done": True}}, kit=k["leaves"], elev=k["up"])
            if s.kind == "take":
                iid, iname = k["item"]
                items.append(iid)
                ITEMS[iid] = (iname, f"{self.unit} {Q['title']}")
                fx.insert(0, {"give_item": iid})
                O["type"] = "acquire"
            self.needs.append((R["name"], k["text"]))
            R["triggers"].append({"id": sid, "area": area(x - 26, 284, 52, 44), "on": "interact", "once": False, "label": k["label"], "if": gate, "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]})
        elif s.kind == "pull":
            x = self.slot(room, "act")
            P = self.box(room, f"{self.code}_{sid}", k["box"], x, 304, if_=gate, kit=k["kit"])
            P.update(tags=["telekinesis"], telekinesis={"activate": True, "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]})
            O["type"] = "activate"
            if k["by_hand"]:
                R["triggers"].append({"id": f"{sid}_hand", "area": area(x - 26, 284, 52, 44), "on": "interact", "once": False, "label": "By hand", "if": gate, "effects": [*fx, bark("The slow way.")]})
        elif s.kind == "glyph":
            x = self.slot(room, "act")
            P = self.box(room, f"{self.code}_{sid}", k["box"], x, 262, if_=gate)
            P["arcane"] = {"interpretation": k["reading"], "clues": [k["clue"]], "slots": k["slots"], "solution": k["solution"], "effects": fx}
            O["type"] = "activate"
        elif s.kind == "scry":
            x = self.slot(room, "act")
            P = self.box(room, f"{self.code}_{sid}", "water bowl", x, 300, if_=gate)
            P["scry"] = {"device": "water_bowl", "direction": k["direction"], "confidence": k["confidence"], "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]}
            O["type"] = "activate"
        elif s.kind == "sense":
            R.setdefault("minds", []).append({"id": sid, "kind": k["mind"], "pos": {"x": int(self.rooms[room]["w"] * .6), "y": 268}, "if": gate, "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]})
            O["type"] = "activate"
        elif s.kind == "trail":
            w = self.rooms[room]["w"]
            R.setdefault("trails", []).append({"id": sid, "points": [{"x": int(w * f), "y": y} for f, y in ((.25, 300), (.45, 320), (.65, 296), (.82, 312))], "if": gate, "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]})
            x = int(w * .82)   # ordinary tracks: the same trail can be followed by eye, so no power is ever required
            self.box(room, f"{self.code}_{sid}", "tracks", x, 306, if_=gate)
            R["triggers"].append({"id": sid, "area": area(x - 30, 284, 60, 44), "on": "interact", "once": False, "label": "Follow the tracks", "if": gate, "effects": [*fx, bark(f"[Placeholder: {k['text']}]")]})
            O["type"] = "activate"
        elif s.kind == "fight":
            eid = f"{self.code}_{sid}"
            E = {"id": eid, "lock_room": True, "persistence": "permanent" if k["boss"] else "once", "waves": k["waves"] or [{"spawns": k["foes"]}]}
            if k["res"]:
                E["resolution"] = k["res"]
            if k["fx"]:
                E["on_clear"] = k["fx"]
            E.update(k["enc"])
            if k.get("xp"):
                E["rewards"] = [{"xp": k["xp"]}]
            R["encounters"].append(E)
            for w_ in E["waves"]:
                self._foes(w_["spawns"])
            pre = [bark(f"[Placeholder: {k['text']}]")] if k["text"] else []
            R["triggers"].append({"id": f"go_{eid}", "area": full(int(self.rooms[room]["w"] * .22), int(self.rooms[room]["w"] * .5)), "once": False, "until_ready": True, "if": gate, "effects": [*pre, *k["pre"], {"start_encounter": eid}]})
            O = {"id": s.oid, "type": k["otype"], "title": s.title, "target": {"room": self.rid(room), "encounter": eid}}
        elif s.kind in ("scene", "commit", "memory", "drill"):
            trig = {"id": sid, "area": full(0, self.rooms[room]["w"]), "once": False, "until_ready": True, "if": gate}
            if s.kind == "scene":
                did = f"a2d_{self.code}_{sid}"
                node = {"speaker": "narrator", "lines": [self._line(None, ln) for ln in k["lines"]], "next": "@end"}
                sp = sorted({ln["speaker"] for ln in node["lines"] if isinstance(ln, dict)})
                nodes = {}
                chunks = [node["lines"][i:i + 3] for i in range(0, len(node["lines"]), 3)]
                for i, c in enumerate(chunks):
                    nodes[f"n{i}"] = {"speaker": "narrator", "lines": c, "next": f"n{i + 1}" if i + 1 < len(chunks) else "@end"}
                last = nodes[f"n{len(chunks) - 1}"]
                if k["choices"]:
                    last.pop("next")
                    last["choices"] = [{"text": t, "next": "@end", "effects": f} for t, f in k["choices"]]
                self.dlg[did] = {"id": did, "format": "shadows2d.dialogue/1", "speakers": {p: {"name": CAST.get(p, (p.replace("_", " ").title(),))[0], **({} if face(p) else {"portrait": False})} for p in sp}, "entry": [{"node": "n0"}], "nodes": nodes}
                if k["staged"]:
                    cid = f"cine_a2_{self.code}_{sid}"
                    mid = int(self.rooms[room]["w"] / 2)
                    self.cine[cid] = {"format": "shadows2d.cinematic/1", "id": cid, "title": f"{self.unit}: {s.title}", "room": self.rid(room), "portraits": False, "skippable": True, "actors": {"hero": {"ref": "hero"}},
                                      "intro": [{"letterbox": True}, {"hold": .4}], "outro": [{"hold": .3}], "end": fx, "dialogue": did,
                                      "_notes": "SCAFFOLD: letterbox and placeholder text only. Staging, poses and final lines are missing." + (f" Needs: {'; '.join(k['needs'])}." if k["needs"] else "")}
                    trig["effects"] = [{"cinematic": cid}]
                    O.update(type="complete_cinematic", target={"cinematic": cid})
                    O.pop("by_effect")
                    self.art.append(("cinematic", s.title, cid, k["needs"]))
                else:
                    last["effects"] = fx if not k["choices"] else [done]
                    trig["effects"] = [{"start_dialogue": did}]
                    O["type"] = "complete_dialogue"
                    O.pop("target", None)
                R["triggers"].append(trig)
            elif s.kind == "memory":
                M = {"id": k["mid"], "format": "shadows2d.memory/1", "source": k["source"], "status": "draft", "canon": False, "_notes": "Placeholder fragments; the real text is the author's.",
                     "fragments": [{"text": f"[Placeholder: {f}]", **({"focus": True} if i == 1 else {})} for i, f in enumerate(k["fragments"])], "effects": fx}
                self.mem[k["mid"]] = M
                for f in k["fragments"]:
                    self.needs.append(("memory", f))
                R["triggers"].append({**trig, "effects": [{"memory": k["mid"]}]})
            elif s.kind == "drill":
                eid, inv = f"{self.code}_{sid}", f"{self.code}_{sid}"
                self.inv = getattr(self, "inv", {})
                self.inv[inv] = {"title": s.title, "clues": ["done"], "effects": []}
                R.setdefault("drills", []).append({"id": sid, "title": s.title, **({"blindfold": True} if k["blindfold"] else {}), "steps": k["steps"], "on_done": [{"clue": {"investigation": inv, "id": "done"}}]})
                R["encounters"].append({"id": eid, "lock_room": True, "persistence": "repeatable", "waves": [{"spawns": [foe(k["trainer"], int(self.rooms[room]["w"] * .44), 290, "tutor", ai=k["ai"])]}],
                                        "resolution": {"type": "investigate", "investigation": inv, "trainer": "tutor", "text": k["text"], "ends": "leave"}, "reactions": [{"on": "start", "do": [{"drill": sid}]}]})
                self._foes([{"enemy_type": k["trainer"]}])
                R["triggers"].append({**trig, "area": full(int(self.rooms[room]["w"] * .22), int(self.rooms[room]["w"] * .4)), "effects": [{"start_encounter": eid}]})
                O = {"id": s.oid, "type": "clear_encounter", "title": s.title, "target": {"room": self.rid(room), "encounter": eid}}
            else:   # the point of no return
                did = f"a2d_{self.code}_{sid}"
                side = [q for q in self.quests.values() if not q["mandatory"]]
                nodes = {"go": {"speaker": "narrator", "lines": [f"*{k['what']}*", "*There is no way back to this region afterwards.*"],
                                "choices": [{"text": "*Go on*", "next": "@end", "effects": [done]}, {"text": "*Not yet*", "next": "@end"}]}}
                entry = [{"node": "go"}]
                if side:
                    nodes["open"] = {"speaker": "narrator", "lines": [f"*{k['what']}*", "*There is unfinished work here, and no way back afterwards.*"], "choices": nodes["go"]["choices"]}
                    entry.insert(0, {"if": {"any": [{"quest": {"id": q["id"], "state": ["available", "active"]}} for q in side]}, "node": "open"})
                if k["needs"]:
                    nodes["first"] = {"speaker": "narrator", "lines": [f"*{k['needs_text']}*"], "next": "@end"}
                    entry.insert(0, {"if": {"not": {"quest": {"id": k["needs"], "state": "completed"}}}, "node": "first"})
                self.dlg[did] = {"id": did, "format": "shadows2d.dialogue/1", "speakers": {}, "entry": entry, "nodes": nodes}
                x = self.slot(room, "act")
                self.box(room, f"{self.code}_{sid}", s.title, x, 300, if_=gate)
                R["triggers"].append({"id": sid, "area": area(x - 26, 284, 52, 44), "on": "interact", "once": False, "label": k["label"], "if": gate, "effects": [{"start_dialogue": did}]})
        else:
            raise ValueError(s.kind)
        return O

    # output -----------------------------------------------------
    def arrive(self, *lines, needs=(), fx=()):
        """The opening of the level: plays once, then the main quest starts."""
        self.arrival = (lines, needs, list(fx))
        return self

    def build(self):
        flag = f"act2_{self.code}_arrived"
        self.flags[flag] = f"{self.title}: the arrival has played."
        lines, needs, fx = self.arrival
        fx = [*getattr(self, "floor", []), *fx]
        did, cid, R = f"a2d_{self.code}_arrival", f"cine_a2_{self.code}_arrival", self.rooms[self.start]["R"]
        L_ = [self._line(None, ln) for ln in lines]
        sp = sorted({ln["speaker"] for ln in L_ if isinstance(ln, dict)})
        ch = [L_[i:i + 3] for i in range(0, len(L_), 3)]
        self.dlg[did] = {"id": did, "format": "shadows2d.dialogue/1", "speakers": {p: {"name": CAST[p][0], **({} if face(p) else {"portrait": False})} for p in sp}, "entry": [{"node": "n0"}],
                         "nodes": {f"n{i}": {"speaker": "narrator", "lines": c, "next": f"n{i + 1}" if i + 1 < len(ch) else "@end"} for i, c in enumerate(ch)}}
        self.cine[cid] = {"format": "shadows2d.cinematic/1", "id": cid, "title": f"{self.unit}: arrival", "room": self.rid(self.start), "portraits": False, "skippable": True, "actors": {"hero": {"ref": "hero"}},
                          "intro": [{"letterbox": True}, {"hold": .4}], "outro": [{"hold": .3}], "end": [{"set_flag": flag}, *fx], "dialogue": did,
                          "_notes": "SCAFFOLD: letterbox and placeholder text only. Staging, poses and final lines are missing." + (f" Needs: {'; '.join(needs)}." if needs else "")}
        self.art.append(("cinematic", "Arrival", cid, list(needs)))
        R["triggers"].insert(0, {"id": "arrival", "area": full(0, self.rooms[self.start]["w"]), "once": False, "until_ready": True, "if": {"not_flag": flag}, "effects": [{"cinematic": cid}]})
        xp.assign(self)
        quests = [self._emit_quest(self.quests[q]) for q in self.order_q]
        for key, P in self.people.items():
            for c, ln in P.get("reacts", []):
                self.say(key, c, [ln])
            for ln in P["idle"] or [f"{P['name']}: an everyday line"]:
                self.say(key, None, [ln])
                break
            sp = sorted({ln["speaker"] for n in P["nodes"].values() for ln in n["lines"] if isinstance(ln, dict)})
            speakers = {p: {"name": CAST[p][0] if p in CAST else P["name"], **({} if face(p) else {"portrait": False})} for p in sp}
            speakers.setdefault(P["sheet"] or key, {"name": P["shown"], "portrait": False})
            nodes = {}
            for nid, n in P["nodes"].items():   # at most three lines a node
                c = [n["lines"][i:i + 3] for i in range(0, len(n["lines"]), 3)]
                for i, part in enumerate(c):
                    last = i + 1 == len(c)
                    nodes[nid if i == 0 else f"{nid}_{i}"] = {"speaker": "narrator", "lines": part, **({kk: vv for kk, vv in n.items() if kk not in ("speaker", "lines")} if last else {"next": f"{nid}_{i + 1}"})}
            self.dlg[P["dlg"]] = {"id": P["dlg"], "format": "shadows2d.dialogue/1", "speakers": speakers, "entry": P["entries"], "nodes": nodes}
        rooms = []
        for i, r in enumerate(self.rooms.values()):
            R = r["R"]
            R["style"] = {**R.get("style", {"d": "res"}), "grid": [i % 6, i // 6]}
            rooms.append({k: v for k, v in R.items() if v not in ([], {}, None)})
        J = {"format": "shadows2d.level/1", "id": self.id, "title": self.title, "order": self.order, "status": "draft", "region": "empire", "summary": self.summary, "goal": self.goal,
             "player": {"party": [self.lead], "hero": self.lead, "start_room": self.rid(self.start), "start_spawn": "start", "disabled": self.disabled, **({"roster": self.roster} if self.roster else {}), "knockout_text": self.ko or "Down. Again.", "show_goal": True},
             "dev_start": {"flags": self.dev.get("flags", []), "learn": self.dev.get("learn", [])}, "rooms": rooms,
             **({"investigations": self.inv} if getattr(self, "inv", None) else {}), **({"tracks": self.tracks} if getattr(self, "tracks", None) else {}), **({"end": self.end} if getattr(self, "end", None) else {}),
             "notes": f"Greybox of {self.unit} generated by tools/layout_act2_campaign.py (data in tools/act2/). Edit the generator, or adopt a room with tools/generated_guard.py."}
        return J, quests


ITEMS = {}
