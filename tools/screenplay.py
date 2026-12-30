#!/usr/bin/env python3
"""Screenplay: write a whole scene as text, get its dialogue and its cinematic masters.

    python tools/screenplay.py write scene.play [--force]     # one file may hold many scenes
    python tools/screenplay.py show cine_a2_ts_arrival        # an existing scene, as text to read or start from
    python tools/screenplay.py orphans act2_alainne_arrival [--delete]     # talk and scenes nothing starts any more
    python tools/screenplay.py poses rose                     # the approved drawings a scene can name with @

(also ./shadows scene ...). The masters stay the ordinary files of the level (shadows2d.dialogue/1, shadows2d.cinematic/1) and are edited
in the Studio afterwards; the text is only a way in and is not kept in the repository. An existing file is replaced only with --force.
Guide: design/rules/screenplay.md.

A scene:
    === act2_alainne_arrival / cine_a2_av_arrival | 2.08: solid ground | av_edge | Ch. 8 "The Kid"
    cast alex=hero rose=npc:av_rose                    # who is on stage; poses come from tools/screenplay_poses.json
    voice yarth="Yarth"                                # somebody heard who is not on stage
    - fade 1 0; place alex 300 280 right; cam 300 280 40 2.2; fade 0 1; hold 0.6      # before the first line: the opening
    alex: Give me the keys.
    - pose rose @winded; on rose 3
    rose: There are no keys, remember? | I hotwired it.                               # | next box
    alex~: Don't you dare be dead.                                                    # ~ thought or telepathy
    - hold 0.4                                         # after the last line: the close
    end [{"checkpoint": true}]
    release 300 280 right
    note Anything worth keeping.
Plain ' \" -- ... are typeset as ’ “ ” — … in lines.
Words only, for what exists already (who may start it, what it does and where it goes on stay as they are):
    === level / talk dialogue_id     [n0] heads a node, then `who: text` lines and `? text` for its choices, in order
    === level / barks                `trigger_or_prop_id: text` or `id (who): text`
    === level / words quest_id | title      summary ..., completed ...
Directions only, for a scene whose words stand (new art, a new room): every direction is written anew, not one word, name or end is touched.
    === level / restage cine_id      cast and `- directions` as above; `> first words` stands where the spoken line that starts so stands; release optional
A line `draft` marks a scene or conversation as a proposal; `./shadows scene drafts` lists them all in one page. `end KEEP` keeps the end a scene has.
Without a room (=== level / a2d_id | title | | source) it is a conversation only; its end effects run on the last line.

The quest that strings the scenes together, and the places that start them (rewrites the quest's stages and those triggers, nothing else):
    === act2_alainne_arrival / quest act2_av_arrival | Slow us down is all
    step carry | Help Rose walk | use av_edge 180 262 60 50 "Help Rose" | cine_a2_av_carry     # a place with a key press
    step village | Find a tavern | at av_village | cine_a2_av_village                          # as soon as she is there; or: at room x y w h
    step lock | Work the lock (U) | other                                                      # something else reports it: a puzzle, a fight, a held guard
A scene named by a step reports its objective by itself and puts the next step's title on screen as the goal. A fifth field holds effects that run
before the scene (a flag that brings somebody into the room); declare such a flag with:  flag act2_ts_halt | What it means.

Directions (; one after the other, & together):
    place who x y [h=] [left|right] [@pose]     go who x y [v=speed|t=seconds] [left|right] [run]     pose who @frame|-     face who left|right|other
    on who[,who] zoom [h=] [t=] [fy=]           cam x y h zoom [t=] [fy=]                              hold s    fade to s [color]    shake amp s
    hide who   show who   prop id on|off [anim]   anim who name   sfx id [who]   music id|-   ambience id|-   any other step as {"json": ...}
    draw shape who|x y [h=] [t=] [hold=] [fade=] [scale=] [depth=] [flat] [light] [color=] [glow=]     lash who x y [h=] [t=] [hold=]     (a tendril from the hand to a place)
Poses: @frame, @sheet:frame, @a+b+c/8 (eight a second), @a+b+c/8! (once).
"""
import argparse
import json
import math
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
POSES = json.loads((ROOT / "tools/screenplay_poses.json").read_text(encoding="utf-8"))
WALK, RUN = 78, 170        # px a second when a direction gives neither speed nor time
NUM = re.compile(r"^-?\d*\.?\d+$")


class Bad(Exception):
    pass


_T = None


def frames(sheet):
    """Drawing names of a sheet, without the character's prefix -> the name the engine uses."""
    global _T
    if _T is None:
        import registry
        _T = registry.runtime_tables()
    kind = "nsh" if sheet in _T["nsh"] else "spr" if sheet in _T["spr"] else None
    out = {}
    for i in _T[kind][sheet] if kind else []:
        for n in _T["atlases"][i]["names"]:
            if n and (kind == "spr" or "__" not in n or n.startswith(sheet + "__")):
                out.setdefault(n.split("__")[-1], n)
    return out


def n(v):
    f = float(v)
    return int(f) if f == int(f) else f


class Scene:
    def __init__(self, head, where):
        self.where = where
        p = [q.strip() for q in head.split("|")] + ["", "", ""]
        if "/" not in p[0]:
            raise Bad(f"{where}: === level / id | title | room | source")
        self.level, self.id = (q.strip() for q in p[0].split("/", 1))
        self.title, self.room, self.source = p[1], p[2], p[3]
        self.cast, self.voices, self.poses, self.at = {}, {}, {}, {}
        self.intro, self.cues, self.outro, self.pending = [], {}, [], []
        self.nodes, self.end, self.release, self.notes, self.extra, self.draft = [], [], None, "", {}, False

    # ------------------------------------------------------------ people
    def add_cast(self, text):
        for q in shlex.split(text):
            who, _, ref = q.partition("=")
            ref, _, label = ref.partition(",")
            self.cast[who] = {"ref": "hero"} if ref == "hero" else {"ref": "npc", "npc": ref.removeprefix("npc:")}
            if label:
                self.voices[who] = label

    def pose(self, who, text):
        body, _, fps = text[1:].partition("/")
        once = fps.endswith("!")
        sheet, _, names = body.rpartition(":")
        names = names.split("+")
        sheets = [sheet] if sheet else POSES["sheets"].get(who, [who])
        if who in self.cast and not sheet and who not in POSES["sheets"]:
            sheets = [self.sheet_of(who)]
        for s in sheets:
            have = frames(s)
            if all(q in have for q in names):
                key = re.sub(r"\W", "_", f"{who}_{names[0]}" + (f"_{len(names)}" if len(names) > 1 else ""))
                P = {"atlas": s, "frames": [have[q] for q in names], "shadow": True}
                if fps:
                    P |= {"fps": n(fps.rstrip("!")), "once": once}
                if names[0] in POSES["left"].get(s, []):
                    P["mirror"] = True
                if self.poses.get(key, P) != P:
                    key += "_" + s
                self.poses[key] = P
                return key
        raise Bad(f"{self.where} {self.id}: no drawing {text} for {who} in {', '.join(sheets)} (python tools/screenplay.py poses {who})")

    def sheet_of(self, who):
        return self.person(who)["character"]

    def person(self, who):
        lv = json.loads((ROOT / f"content/levels/{self.level}/{self.level}.level.json").read_text(encoding="utf-8"))
        for r in lv["rooms"]:
            for q in r.get("npcs", []):
                if q["id"] == self.cast[who].get("npc"):
                    return q
        raise Bad(f"{self.where} {self.id}: nobody called {self.cast[who].get('npc')} in {self.level}")

    def on_stage(self, who):
        if who not in self.cast:
            raise Bad(f"{self.where} {self.id}: {who} is not in the cast")
        return who

    # ------------------------------------------------------------ directions
    def directions(self, text):
        out = []
        for part in split(text, ";"):
            lanes = [self.one(q) for q in split(part, "&")]
            out += lanes[0] if len(lanes) == 1 else [{"parallel": lanes}]
        return out

    def one(self, text):
        text = text.strip()
        if not text:
            return []
        if text.startswith("{"):
            return [shapes(json.loads(text))]
        if text.startswith("("):               # ( a; b ) a lane of its own
            return self.directions(text[1:-1])
        w = text.split()
        k, a = w[0], w[1:]
        opt = {q.split("=")[0]: q.split("=")[1] for q in a if "=" in q}
        pos = [q for q in a if "=" not in q and not q.startswith("@") and q not in ("left", "right", "run")]
        look = next((q for q in a if q in ("left", "right")), None)
        pose = next((q for q in a if q.startswith("@")), None)
        try:
            return self.step(k, pos, opt, look, pose, "run" in a)
        except (IndexError, ValueError) as e:
            raise Bad(f"{self.where} {self.id}: cannot read '{text}' ({e})") from None

    def step(self, k, a, opt, look, pose, run):
        if k == "place":
            who = self.on_stage(a[0])
            v = {"actor": who, "x": n(a[1]), "y": n(a[2])}
            self.at[who] = (v["x"], v["y"])
            if "h" in opt:
                v["h"] = n(opt["h"])
            if look:
                v["face"] = look
            out = [{"place": v}]
            return out + ([{"pose": {"actor": who, "pose": self.pose(who, pose)}}] if pose else [])
        if k == "go":
            who = self.on_stage(a[0])
            x, y = n(a[1]), n(a[2])
            if who not in self.at and self.cast[who]["ref"] == "npc":
                q = self.person(who)["pos"]
                self.at[who] = (q["x"], q["y"])
            x0, y0 = self.at.get(who, (None, None))
            self.at[who] = (x, y)
            speed = n(opt["v"]) if "v" in opt else RUN if run else WALK
            if self.cast[who]["ref"] == "hero" and "t" not in opt:
                return [{"pose": {"actor": who, "pose": None}}, {"walk": {"actor": who, "x": x, "y": y, "speed": speed, **({"face": look} if look else {})}}]
            if "t" not in opt and x0 is None:
                raise ValueError("place them first, or give t=")
            t = n(opt["t"]) if "t" in opt else round(((x - x0) ** 2 + (y - y0) ** 2) ** .5 / speed, 2)
            toward = ("left" if x < x0 else "right") if x0 is not None and x != x0 else look
            v = {"actor": who, "x": x, "y": y, "t": t, "ease": "linear", **({"face": toward} if toward else {})}
            if self.cast[who]["ref"] == "hero":
                return [{"move": v}]
            i = self.cast[who]["npc"]
            anim = lambda q: {"effects": [{"npc_anim": {"id": i, "anim": q}}]}      # noqa: E731
            out = [{"pose": {"actor": who, "pose": None}}, anim("run" if run else "walk"), {"move": v}, anim("idle")]
            return out + ([{"face": {"actor": who, "dir": look}}] if look and look != toward else [])
        if k == "pose":
            who = self.on_stage(a[0])
            return [{"pose": {"actor": who, "pose": self.pose(who, pose) if pose else None}}]
        if k == "face":
            who = self.on_stage(a[0])
            return [{"face": {"actor": who, "dir": look} if look else {"actor": who, "target": self.on_stage(a[1])}}]
        if k == "on":
            who = [self.on_stage(q) for q in a[0].split(",")]
            v = {"h": n(opt.get("h", 32)), "zoom": n(a[1]), "frame_y": n(opt.get("fy", .4)), "move": n(opt.get("t", 0))}
            return [{"focus": {"actor": who[0], **v}}] if len(who) == 1 else [{"focus_between": {"actors": who, **v}}]
        if k == "cam":
            return [{"shot": {"x": n(a[0]), "y": n(a[1]), "h": n(a[2]), "zoom": n(a[3]), "frame_y": n(opt.get("fy", .4)), "move": n(opt.get("t", 0))}}]
        if k in ("hold", "wait"):
            return [{"hold": n(a[0])}]
        if k == "fade":
            return [{"fade": {"to": n(a[0]), "duration": n(a[1]), **({"color": a[2]} if len(a) > 2 else {}), **({"wait": True} if "wait" in opt else {})}}]
        if k == "shake":
            return [{"shake": {"amp": n(a[0]), "t": n(a[1])}}]
        if k in ("hide", "show"):
            return [{k: {"actor": self.on_stage(a[0])}}]
        if k == "prop":
            return [{"prop": {"id": a[0], "visible": a[1] == "on", **({"anim": a[2]} if len(a) > 2 else {})}}]
        if k == "anim":
            return [{"effects": [{"npc_anim": {"id": self.cast[self.on_stage(a[0])]["npc"], "anim": a[1]}}]}]
        if k == "sfx":
            return [{"sfx": {"id": a[0], **({"at": self.on_stage(a[1])} if len(a) > 1 else {})}}]
        if k in ("draw", "lash"):
            who = a[0] if k == "lash" else a[1]
            v = {"at": {"actor": self.on_stage(who), "h": n(opt.get("h", 34)), "x": n(opt.get("x", 9))} if who in self.cast else {"x": n(a[1]), "y": n(a[2]), "h": n(opt.get("h", 0))}}
            if k == "draw":
                v["lines"] = POSES["shapes"][a[0]]
            else:
                if who not in self.at:
                    raise ValueError("place them first")
                v["at"] = {"x": self.at[who][0], "y": self.at[who][1], "h": 34}
                dx, dy = n(a[1]) - self.at[who][0], n(opt.get("h", 6)) - 34 - (n(a[2]) - self.at[who][1])
                v["lines"] = [[[round(dx * u + 5 * wave * (1 - u), 1), round(dy * u + 9 * wave * (1 - u), 1)] for u, wave in ((i / 14, math.sin(i * .9)) for i in range(15))]]
                v |= {"taper": True, "sway": 1.2, "width": 3.4, "t": .22, "hold": .7, "fade": .5, "depth": max(n(a[2]), self.at[who][1]) + 1}
            v |= {q: n(opt[q]) for q in ("t", "hold", "fade", "scale", "depth", "width", "sway") if q in opt} | {q: opt[q] for q in ("color", "glow") if q in opt}
            v |= {q: True for q in ("flat", "light", "wait") if q in a}
            return [{"strokes": v}]
        if k in ("music", "ambience"):
            return [{k: {"id": None if a[0] == "-" else a[0], **({"fade": n(opt["fade"])} if "fade" in opt else {})}}]
        raise ValueError("no such direction")

    # ------------------------------------------------------------ lines
    def line(self, who, mind, text):
        boxes = [typeset(q.strip()) for q in text.split("|")]
        i = f"n{len(self.nodes) + 1:02d}"
        spk = who + "_mind" if mind else who
        self.nodes.append((i, spk, boxes))
        if self.pending:
            if len(self.nodes) == 1 and self.room:
                self.intro = self.pending
            else:
                self.cues[i] = self.pending
            self.pending = []

    def speaker(self, spk):
        mind = spk.endswith("_mind")
        who = spk.removesuffix("_mind")
        S = {"name": self.voices.get(who, who.replace("_", " ").title())}
        if who in portraits():
            S["character"] = who
        else:
            S["portrait"] = False
        return S | ({"voice": "mind"} if mind else {})

    def files(self):
        base = ROOT / "content/levels" / self.level
        if not base.is_dir():
            raise Bad(f"{self.where}: no level {self.level}")
        did = self.id if not self.room else self.id.replace("cine_a2_", "a2d_") if self.id.startswith("cine_a2_") else self.id.replace("cine_", "dlg_", 1)
        out = {}
        if self.nodes:
            D = {"format": "shadows2d.dialogue/1", "id": did, "title": self.title.split(": ", 1)[-1][:1].upper() + self.title.split(": ", 1)[-1][1:],
                 "speakers": {}, "entry": [{"node": self.nodes[0][0]}], "nodes": {}}
            for k, (i, spk, boxes) in enumerate(self.nodes):
                if spk != "narrator":
                    D["speakers"][spk] = self.speaker(spk)
                D["nodes"][i] = {"speaker": spk, "lines": boxes}
                if not self.room and k == len(self.nodes) - 1 and self.end:
                    D["nodes"][i]["effects"] = self.end
                D["nodes"][i]["next"] = self.nodes[k + 1][0] if k + 1 < len(self.nodes) else "@end"
            if self.draft:
                D["notes"] = DRAFT
            elif self.source:
                D["notes"] = f"[C] Manuscript (Publish Cut), {self.source}, verbatim unless noted; dialogue tags omitted, long speeches split across boxes." + (" " + self.notes if self.notes and not self.room else "")
            out[base / "dialogue" / f"{did}.dialogue.json"] = D
        if self.room:
            if not self.nodes:
                self.intro, self.pending = self.pending, []
            C = {"format": "shadows2d.cinematic/1", "id": self.id, "title": self.title, "room": self.room, "skippable": True, "letterbox": True, "portraits": False}
            if self.nodes:
                C["dialogue"] = did
            C |= {"actors": self.cast, "poses": self.poses, "intro": self.intro, "cues": self.cues, "outro": self.pending, "end": self.end}
            if self.release:
                C["release"] = self.release
            C["notes"] = self.notes
            out[base / "cinematics" / f"{self.id}.cinematic.json"] = C
        return out


_P = None


def portraits():
    global _P
    if _P is None:
        f = ROOT / "art/atlases/prototype/portraits.json"
        _P = set((json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get("chars", {})) | {"sophetia"}
    return _P


class Quest:
    """=== level / quest id | title: stages, one objective each, and the trigger that starts each step's scene."""

    def __init__(self, head, where):
        p = [q.strip() for q in head.split("|")] + [""]
        self.where, self.level = where, p[0].split("/")[0].strip()
        self.id, self.title, self.steps, self.journal, self.flags = p[0].split("quest", 1)[1].strip(), p[1], [], {}, []

    def step(self, text):
        p = [q.strip() for q in text.split("|")] + ["", ""]
        if len(p) < 5:
            raise Bad(f"{self.where}: step id | title | where | scene | [effects before it]")
        self.steps.append(p[:4] + [json.loads(p[4]) if p[4] else []])

    def stale(self, t):
        """A place that waits for a step the quest no longer has, or that starts a fight a step here starts itself."""
        waits = [c["objective"]["id"] for c in (t.get("if") or {}).get("all", []) if "objective" in c and c["objective"].get("quest") == self.id and c["objective"].get("done") is False]
        steps = {o: w for o, _, w, *_ in self.steps}
        return any(o not in steps or steps[o].startswith("fight") and any("start_encounter" in e for e in t.get("effects", [])) for o in waits)

    def files(self):
        f = ROOT / f"content/quests/{self.id}.quest.json"
        Q = json.loads(f.read_text(encoding="utf-8"))
        lf = ROOT / f"content/levels/{self.level}/{self.level}.level.json"
        L = json.loads(lf.read_text(encoding="utf-8"))
        rooms = {r["id"]: r for r in L["rooms"]}
        ids = {q[0] for q in self.steps} | {o["id"] for s in Q["stages"] for o in s["objectives"]}
        short = self.id.split("_")[-1]
        for r in L["rooms"]:            # the triggers of the old and new steps make way; everything else in the room stays
            if "triggers" in r:
                r["triggers"] = [t for t in r["triggers"] if not (t["id"] in ids or t["id"] in {f"{short}_{i}" for i in ids} or self.stale(t))]
        had = {o["id"]: o for s in Q["stages"] for o in s["objectives"]}
        Q["title"], Q["stages"] = self.title or Q["title"], []
        Q["journal"] = Q.get("journal", {}) | self.journal
        prev = None
        for k, (oid, title, where, scene, before) in enumerate(self.steps, 1):
            w = shlex.split(where)
            O = {"id": oid, "type": "complete_cinematic" if scene.startswith("cine_") else "inspect", "title": title}
            if w[0] == "fight":
                O |= {"type": had.get(oid, {}).get("type", "clear_encounter"), "target": {"room": w[1], "encounter": w[2]}}
                if O["type"] not in ("clear_encounter", "survive", "protect", "defeat_boss"):
                    O["type"] = "clear_encounter"
            elif scene.startswith("cine_"):
                O["target"] = {"cinematic": scene}
            elif where == "other" and oid in had:        # talk, a puzzle, something to find: stays as it was
                O = {**had[oid], "title": title}
            else:
                O |= {"by_effect": True, "target": {"room": w[1] if len(w) > 1 else L["player"]["start_room"]}}
            Q["stages"].append({"id": f"s{k}", "title": title, "objectives": [O]})
            if w[0] == "fight":        # started by a place, never by the scene before it: after a knock-out it has to start again
                r = rooms[w[1]]
                r.setdefault("triggers", []).append({"id": oid, "area": {**whole(r), **({"x": n(w[3]), "w": n(w[4])} if len(w) > 4 else {})}, "once": False, "until_ready": True, "if": step_open(self.id, prev, oid), "effects": [*before, {"start_encounter": w[2]}]})
            if w[0] in ("use", "at"):
                if w[1] not in rooms:
                    raise Bad(f"{self.where}: {oid}: no room {w[1]}")
                r = rooms[w[1]]
                T = {"id": oid, "area": dict(zip("xywh", map(n, w[2:6]))) if len(w) > 5 else whole(r)}
                if w[0] == "use":
                    T |= {"on": "interact", "once": False, "label": w[6]}
                else:
                    T |= {"once": False, "until_ready": True}
                T["if"] = step_open(self.id, prev, oid)
                T["effects"] = [*before, {"cinematic": scene} if scene.startswith("cine_") else {"start_dialogue": scene}]
                r.setdefault("triggers", []).append(T)
            prev = oid
        out = {f: Q, lf: L}
        if self.flags:
            ff = ROOT / "content/flags.json"
            F = json.loads(ff.read_text(encoding="utf-8"))
            for i, what in self.flags:
                rec = {"id": i, "set_in": self.level, "meaning": what}
                old = next((k for k, q in enumerate(F["flags"]) if q["id"] == i), None)
                if old is not None:
                    F["flags"][old] = rec
                else:
                    F["flags"].insert(max([k for k, q in enumerate(F["flags"]) if q.get("set_in") == self.level], default=len(F["flags"]) - 1) + 1, rec)
            out[ff] = F
        return out

    def reports(self):
        """What a step's scene reports when it ends: its objective, and the next one as the goal on screen."""
        nxt = [q[1] for q in self.steps[1:]] + [None]
        return {q[3]: [{"quest": {"quest": self.id, "objective": q[0]}}, *([{"objective": t + "."}] if t else [])] for q, t in zip(self.steps, nxt) if q[3]}


DRAFT = "[P] Draft for the author, not from the manuscript."


class Talk:
    """=== level / talk dialogue_id: new words for the nodes of a conversation. Who may start it, what it does and where it goes on stay."""

    def __init__(self, head, where):
        p = [q.strip() for q in head.split("|")]
        self.where, self.level = where, p[0].split("/")[0].strip()
        self.id, self.nodes, self.voices, self.cast, self.draft = p[0].split("talk", 1)[1].strip(), {}, {}, {}, False

    speaker = Scene.speaker

    def files(self):
        f = ROOT / f"content/levels/{self.level}/dialogue/{self.id}.dialogue.json"
        if not f.exists():
            raise Bad(f"{self.where}: no conversation {self.id}")
        D = json.loads(f.read_text(encoding="utf-8"))
        for i, (lines, choices) in self.nodes.items():
            if i not in D["nodes"]:
                raise Bad(f"{self.where}: {self.id} has no node {i}")
            k, old = 1, D["nodes"][i]
            while f"{i}_{k}" in D["nodes"]:          # a node split across speakers before
                old = D["nodes"].pop(f"{i}_{k}")
                k += 1
            keep = {q: v for q, v in old.items() if q not in ("speaker", "lines")}
            if choices and len(choices) != len(keep.get("choices", [])):
                raise Bad(f"{self.where}: {self.id} {i} has {len(keep.get('choices', []))} choices, not {len(choices)}")
            for c, t in zip(keep.get("choices", []), choices):
                c["text"] = t
            for k, (who, boxes) in enumerate(lines):
                if who != "narrator":
                    D["speakers"][who] = self.speaker(who)
                D["nodes"][i if k == 0 else f"{i}_{k}"] = {"speaker": who, "lines": boxes, **(keep if k == len(lines) - 1 else {"next": f"{i}_{k + 1}"})}
        used = {q for N in D["nodes"].values() for q in [N["speaker"], *(x["speaker"] for x in N["lines"] if isinstance(x, dict))]}
        D["speakers"] = {q: v for q, v in D["speakers"].items() if q in used}
        if self.draft:
            D["notes"] = DRAFT
        return {f: D}


class Barks:
    """=== level / barks: `id: text` or `id (who): text`, for places, props, trails and minds that say one line when they are used."""

    def __init__(self, head, where):
        self.where, self.level, self.says = where, head.split("/")[0].strip(), {}

    def files(self):
        f = ROOT / f"content/levels/{self.level}/{self.level}.level.json"
        L, found = json.loads(f.read_text(encoding="utf-8")), set()

        def barks(o):
            if isinstance(o, dict):
                if isinstance(o.get("bark"), dict):
                    yield o["bark"]
                for v in o.values():
                    yield from barks(v)
            elif isinstance(o, list):
                for v in o:
                    yield from barks(v)
        for r in L["rooms"]:
            for v in r.values():
                for o in v if isinstance(v, list) else []:
                    if isinstance(o, dict) and o.get("id") in self.says:
                        for b in barks(o):
                            found.add(o["id"])
                            b["speaker"], b["text"] = self.says[o["id"]]
        if set(self.says) - found:
            raise Bad(f"{self.where}: nothing in {self.level} says a line called {', '.join(sorted(set(self.says) - found))}")
        return {f: L}


class Words:
    """=== level / words quest_id | title: a quest's title and journal, nothing else."""

    def __init__(self, head, where):
        p = [q.strip() for q in head.split("|")] + [""]
        self.where, self.id, self.title, self.journal = where, p[0].split("words", 1)[1].strip(), p[1], {}

    def files(self):
        f = ROOT / f"content/quests/{self.id}.quest.json"
        if not f.exists():
            raise Bad(f"{self.where}: no quest {self.id}")
        Q = json.loads(f.read_text(encoding="utf-8"))
        Q["title"] = typeset(self.title) or Q["title"]
        Q["journal"] = {**Q.get("journal", {}), **{k: typeset(v) for k, v in self.journal.items()}}
        return {f: Q}


def step_open(quest, prev, oid):
    return {"all": [{"quest": {"id": quest, "state": "active"}}, *([{"objective": {"quest": quest, "id": prev, "done": True}}] if prev else []), {"objective": {"quest": quest, "id": oid, "done": False}}]}


def shapes(v):
    """A drawing named in a step becomes its lines, however deep the step sits."""
    if isinstance(v, dict):
        if isinstance(v.get("strokes"), dict) and isinstance(v["strokes"].get("lines"), str):
            v["strokes"]["lines"] = POSES["shapes"][v["strokes"]["lines"]]
        for q in v.values():
            shapes(q)
    elif isinstance(v, list):
        for q in v:
            shapes(q)
    return v


def typeset(t):
    """Plain quotes, dashes and dots, as the game's dialogue writes them."""
    t = t.replace("...", "…").replace("--", "—").replace("'", "’")
    return re.sub(r'(^|[\s(*—])"', r"\1“", t).replace('"', "”")


class Restage(Scene):
    """=== level / restage cine_id: the same dialogue, staged again."""

    def __init__(self, head, where):
        super().__init__(re.sub(r"/\s*restage\s+", "/ ", head.split("|")[0]), where)
        f = ROOT / f"content/levels/{self.level}/cinematics/{self.id}.cinematic.json"
        if not f.exists():
            raise Bad(f"{where}: there is no {self.id} to stage again")
        self.old = json.loads(f.read_text(encoding="utf-8"))
        self.cast = dict(self.old["actors"])
        self.spoken, self.staged = [], False
        if self.old.get("dialogue"):
            D = json.loads((f.parent.parent / "dialogue" / f"{self.old['dialogue']}.dialogue.json").read_text(encoding="utf-8"))
            i, seen = D["entry"][0].get("node"), set()
            while i and i != "@end" and i not in seen:
                seen.add(i)
                self.spoken += [(i if j == 1 else f"{i}#{j}", q) for j, q in enumerate(D["nodes"][i].get("lines", []), 1)]
                i = D["nodes"][i].get("next")

    def mark(self, words):
        """the directions so far belong before this line; lines come in their order, those without directions are left out"""
        want = typeset(words).strip("*… ")
        while self.spoken:
            key, text = self.spoken.pop(0)
            if text.strip("*… ").startswith(want):
                break
        else:
            raise Bad(f"{self.where} {self.id}: no line (left) that starts with '{words}'")
        if self.staged:
            self.cues[key] = self.pending
        else:
            self.intro, self.staged = self.pending, True
        self.pending = []

    def files(self):
        if not self.staged:
            self.intro, self.pending = self.pending, []
        C = dict(self.old) | {"actors": self.cast, "poses": self.poses, "intro": self.intro, "cues": self.cues, "outro": self.pending}
        if self.release:
            C["release"] = self.release
        if self.notes:
            C["notes"] = self.notes
        return {ROOT / f"content/levels/{self.level}/cinematics/{self.id}.cinematic.json": C}


def whole(r):
    top = r["floor"].get("walk_top", r["floor"]["top"]) - 6
    return {"x": 0, "y": top, "w": r["size"]["w"], "h": r["floor"]["bottom"] - top}


def split(text, sep):
    """Split outside of { } ( ) and quotes."""
    out, depth, cur, q = [], 0, "", False
    for c in text:
        q = q != (c == '"')
        depth += 0 if q else (c in "{([") - (c in "})]")
        if c == sep and not depth and not q:
            out.append(cur)
            cur = ""
        else:
            cur += c
    return out + [cur]


def parse(text, name="scene"):
    scenes, S = [], None
    for no, raw in enumerate(text.splitlines(), 1):
        t = raw.strip()
        where = f"{name}:{no}"
        if not t or t.startswith("#"):
            continue
        if t.startswith("==="):
            kind = re.match(r"=+\s*\S+\s*/\s*(quest|talk|barks|words|restage)\b", t)
            S, at = {"quest": Quest, "talk": Talk, "barks": Barks, "words": Words, "restage": Restage}.get(kind and kind[1], Scene)(t.strip("= "), where), None
            scenes.append(S)
            continue
        if S is None:
            raise Bad(f"{where}: a scene starts with ===")
        S.where = where
        word, _, rest = t.partition(" ")
        if isinstance(S, Quest):
            if word == "step":
                S.step(rest)
            elif word == "flag":
                S.flags.append([q.strip() for q in rest.split("|", 1)])
            elif word in ("summary", "completed"):
                S.journal[word] = rest
            else:
                raise Bad(f"{where}: a quest has steps, a summary and a completed line")
        elif isinstance(S, Words):
            if word not in ("summary", "completed"):
                raise Bad(f"{where}: a quest's words are a summary and a completed line")
            S.journal[word] = rest
        elif isinstance(S, Barks):
            m = re.match(r"^([a-z_0-9]+)(?: \((\w+)\))?:\s*(.+)$", t)
            if not m:
                raise Bad(f"{where}: `id: text` or `id (who): text`")
            S.says[m[1]] = (m[2] or "narrator", typeset(m[3]))
        elif t == "draft":
            S.draft = True
        elif isinstance(S, Talk) and word != "voice":
            m = re.match(r"^([a-z_0-9]+):\s*(.+)$", t)
            if re.match(r"^\[\w+\]$", t):
                at = S.nodes[t[1:-1]] = ([], [])
            elif at is None:
                raise Bad(f"{where}: a conversation's lines stand under a node: [n0]")
            elif word == "?":
                at[1].append(typeset(rest))
            elif m:
                at[0].append((m[1], [typeset(q.strip()) for q in m[2].split("|")]))
            else:
                raise Bad(f"{where}: neither a line, a choice (?) nor a node: {t[:60]}")
        elif t.startswith("> ") and isinstance(S, Restage):
            S.mark(t[2:])
        elif t.startswith("- "):
            S.pending += S.directions(t[2:])
        elif word == "cast":
            S.add_cast(rest)
        elif word == "voice":
            S.voices |= dict(q.split("=", 1) for q in shlex.split(rest))
        elif word == "end":
            f = ROOT / f"content/levels/{S.level}/cinematics/{S.id}.cinematic.json"
            if rest == "KEEP" and not f.exists():
                raise Bad(f"{where}: there is no {S.id} whose end could be kept")
            S.end = json.loads(f.read_text(encoding="utf-8"))["end"] if rest == "KEEP" else json.loads(rest)
        elif word == "release":
            q = rest.split()
            S.release = {"x": n(q[0]), "y": n(q[1]), "face": q[2] if len(q) > 2 else "right"}
        elif word == "note":
            S.notes = (S.notes + " " + rest).strip()
        else:
            m = re.match(r"^([a-z_0-9]+)(~?):\s*(.+)$", t)
            if not m:
                raise Bad(f"{where}: neither a line, a direction (-) nor a heading: {t[:60]}")
            if m[1] != "narrator" and m[1] not in S.cast and m[1] not in S.voices:
                raise Bad(f"{where}: {m[1]} is neither in the cast nor a voice")
            S.line(m[1], bool(m[2]), m[3])
    return scenes


def write(path, force=False, dry=False):
    done, kept = [], []
    scenes = parse(Path(path).read_text(encoding="utf-8"), Path(path).name)
    says = {}
    for S in scenes:
        if isinstance(S, Quest):
            says |= S.reports()
    for S in scenes:
        if isinstance(S, Scene) and S.id in says and says[S.id][0] not in S.end:
            S.end = says[S.id] + S.end
        for f, doc in S.files().items():
            wide = f.exists() and f.read_text(encoding="utf-8")[:4] == "{\n  "          # each file keeps its own layout
            text = json.dumps(doc, indent=2 if wide else 1, ensure_ascii=False) + "\n"
            if f.exists() and f.read_text(encoding="utf-8") == text:
                continue
            if f.exists() and not force and isinstance(S, Scene) and not isinstance(S, Restage):
                kept.append(f)
                continue
            if not dry:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text, encoding="utf-8")
            done.append(f)
    return done, kept


def orphans(level):
    """Dialogues and cinematics of a level that nothing in content/ names any more."""
    own = sorted((ROOT / "content/levels" / level).glob("dialogue/*.json")) + sorted((ROOT / "content/levels" / level).glob("cinematics/*.json"))
    texts = {f: f.read_text(encoding="utf-8") for f in (ROOT / "content").rglob("*.json") if f.name != "generated_ledger.json"}
    gone = []
    for _ in range(3):                 # a dialogue is free once the only scene that named it is
        for f in own:
            i = f.name.split(".")[0]
            if f not in gone and not any(f'"{i}"' in t for g, t in texts.items() if g != f and g not in gone):
                gone.append(f)
    return gone


def brief(s):
    """One step as a direction where the text form has one, else as JSON."""
    k, v = next(iter(s.items()))
    if k == "hold":
        return f"hold {v}"
    if k == "shot" and v.get("zoom"):
        return f"cam {v['x']} {v['y']} {v.get('h', 0)} {v['zoom']}" + (f" t={v['move']}" if v.get("move") else "") + (f" fy={v['frame_y']}" if v.get("frame_y", .4) != .4 else "")
    if k == "face" and v.get("dir"):
        return f"face {v['actor']} {v['dir']}"
    if k in ("hide", "show"):
        return f"{k} {v['actor']}"
    if k == "shake":
        return f"shake {v['amp']} {v['t']}"
    if k == "fade" and isinstance(v, dict) and not v.get("wait"):
        return f"fade {v['to']} {v.get('duration', 0)}" + (f" {v['color']}" if v.get("color") else "")
    return json.dumps(s, ensure_ascii=False)


def show(cid):
    f = next(iter(ROOT.glob(f"content/levels/*/cinematics/{cid}.cinematic.json")), None)
    if f is None:
        raise Bad(f"no cinematic {cid}")
    C = json.loads(f.read_text(encoding="utf-8"))
    L = [f"=== {f.parts[-3]} / {cid} | {C.get('title', '')} | {C['room']} |"]
    L.append("cast " + " ".join(f"{a}={'hero' if q['ref'] == 'hero' else 'npc:' + str(q.get('npc'))}" for a, q in C.get("actors", {}).items()))
    L.append("- " + "; ".join(map(brief, C.get("intro", []))))
    if C.get("dialogue"):
        D = json.loads(next(ROOT.glob(f"content/levels/*/dialogue/{C['dialogue']}.dialogue.json")).read_text(encoding="utf-8"))
        i, seen = D["entry"][0].get("node"), set()
        while i and i != "@end" and i not in seen:
            seen.add(i)
            N = D["nodes"][i]
            for j, q in enumerate(N.get("lines", []), 1):
                cue = (C["cues"].get(i, []) if j == 1 else []) + C["cues"].get(f"{i}#{j}", [])
                if cue:
                    L.append("- " + "; ".join(map(brief, cue)))
                mind = D["speakers"].get(N["speaker"], {}).get("voice") == "mind"
                L.append(f"{N['speaker'].removesuffix('_mind')}{'~' if mind else ''}: {q}")
            i = N.get("next")
    L += ["- " + "; ".join(map(brief, C.get("outro", []))), "end " + json.dumps(C.get("end", []), ensure_ascii=False)]
    return "\n".join(q for q in L if q != "- ")


def drafts():
    """Every line marked as a draft, to read in one go. The masters stay the masters: change a line in the Studio (tab "Dialogue") or with `write`."""
    from act2.prelude import DRAFTED
    o = ["<!-- Generated by `./shadows scene drafts`. Change the lines in the Studio or with `./shadows scene write`, not here. -->", "", "# Draft lines for the author", "",
         "Written on 2026-12-30 at the author's request, from the hub outline, the character bible and the novel. **[P]: none of it is canon.** Lines already approved in the",
         "outline were kept. To change one: Studio, tab \"Dialogue\", by the id in brackets; or edit it in this page and send it back.", ""]
    for d in sorted((ROOT / "content/levels").glob("act2_*")):
        docs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(d.glob("dialogue/*.json"))]
        docs = [q for q in docs if str(q.get("notes", "")).startswith("[P] Draft")]
        if not docs and d.name not in DRAFTED:
            continue
        L = json.loads((d / f"{d.name}.level.json").read_text(encoding="utf-8"))
        who = {n["dialogue"]: n["name"].removesuffix(" (stand-in)") for r in L["rooms"] for n in r.get("npcs", []) if n.get("dialogue")}
        o += [f"## {L.get('title') or L.get('name') or d.name}", ""]
        for D in docs:
            o += [f"### {who.get(D['id']) or D.get('title') or D['id']} (`{D['id']}`)", ""]
            seen = set()
            for e in sorted(D["entry"], key=lambda e: ((e.get("if") or {}).get("quest") or {}).get("state") != "available"):
                i = e["node"]
                if i in seen:
                    continue
                if len(D["entry"]) > 1:
                    c = (e.get("if") or {})
                    quests = [q["quest"]["id"] for q in [c, *c.get("all", [])] if "quest" in q]
                    o += [f"*{'About ' + json.loads((ROOT / f'content/quests/{quests[0]}.quest.json').read_text(encoding='utf-8'))['title'] if quests else 'Otherwise'}{': the offer' if (c.get('quest') or {}).get('state') == 'available' else ''}*", ""]
                while i and i != "@end" and i not in seen:
                    seen.add(i)
                    N = D["nodes"][i]
                    for x in N["lines"]:
                        s, t = (N["speaker"], x) if isinstance(x, str) else (x["speaker"], x["text"])
                        o.append(f"- {t}" if s == "narrator" else f"- **{D['speakers'][s].get('name', s)}:** {t}")
                    o += [f"  - > {c['text']}" for c in N.get("choices", [])]
                    i = N.get("next")
                o.append("")
        if d.name in DRAFTED:
            says = []
            for r in L["rooms"]:
                for v in r.values():
                    for q in v if isinstance(v, list) else []:
                        if isinstance(q, dict) and q.get("id") and q["id"] not in [s[0] for s in says]:
                            t = re.findall(r'"bark": \{"speaker": "(\w+)", "text": "((?:[^"\\]|\\.)*)"', json.dumps(q, ensure_ascii=False))
                            says += [(q["id"], r.get("name", r["id"]), a, b) for a, b in t]
            o += ["### Found and noticed", ""] + [f"- {n}, `{i}`: {'' if a == 'narrator' else '**' + a.title() + ':** '}{t}" for i, n, a, t in says] + ["", "### Journal", ""]
            for f in sorted((ROOT / "content/quests").glob("*.quest.json")):
                Q = json.loads(f.read_text(encoding="utf-8"))
                if (Q.get("scope") or {}).get("level") == d.name:
                    o.append(f"- **{Q['title']}** (`{Q['id']}`): {Q['journal'].get('summary', '')} / {Q['journal'].get('completed', '')}")
            o.append("")
    f = ROOT / "design/levels/act2/DRAFT_LINES.md"
    f.write_text("\n".join(o).rstrip() + "\n", encoding="utf-8")
    return f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    w = s.add_parser("write")
    w.add_argument("file")
    w.add_argument("--force", action="store_true", help="replace scenes that exist")
    w.add_argument("--dry-run", action="store_true")
    o = s.add_parser("orphans")
    o.add_argument("level")
    o.add_argument("--delete", action="store_true")
    s.add_parser("show").add_argument("id")
    s.add_parser("drafts")
    s.add_parser("poses").add_argument("who")
    a = ap.parse_args()
    try:
        if a.cmd == "drafts":
            print("wrote", drafts().relative_to(ROOT))
            return 0
        if a.cmd == "write":
            done, kept = write(a.file, a.force, a.dry_run)
            for f in done:
                print("wrote", f.relative_to(ROOT))
            for f in kept:
                print("kept ", f.relative_to(ROOT), "(exists; --force replaces it)")
            return 1 if kept else 0
        if a.cmd == "orphans":
            for f in orphans(a.level):
                print("deleted" if a.delete else "unused ", f.relative_to(ROOT))
                if a.delete:
                    f.unlink()
        elif a.cmd == "show":
            print(show(a.id))
        else:
            for q in POSES["sheets"].get(a.who, [a.who]):
                print(f"{q}: " + " ".join(k + ("<" if k in POSES["left"].get(q, []) else "") for k in frames(q)))
            print("(< looks to the left as drawn; the tool turns it)")
    except Bad as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
