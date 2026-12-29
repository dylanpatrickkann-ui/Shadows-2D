#!/usr/bin/env python3
"""What the content of each Act I level uses, against what the Godot runtime implements (engine/godot/runtime/support.gd).

    python tools/godot/coverage.py            # table; writes design/godot/COVERAGE.md
    python tools/godot/coverage.py --all      # every level of the bundle (Act II and tests too), table only

Static, so it also sees branches no recorded playthrough takes. Reads the exported bundle (tools/godot/build_content.py).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / "engine/godot/data/content.json").read_text(encoding="utf-8"))
SUP = {m[0]: set(re.findall(r'"(\w+)"', m[1])) for m in re.findall(r"const (\w+) := \[(.*?)\]", (ROOT / "engine/godot/runtime/support.gd").read_text(), re.S)}
VOC = json.loads((ROOT / "engine/shared/cine_vocabulary.json").read_text(encoding="utf-8"))
ACT1 = D["CAMPAIGN"]["levels"]
SCRIPT, CINE = SUP["SCRIPT_STEPS"] | SUP["EFFECTS"] | SUP["SILENT"], SUP["CINE_STEPS"] | SUP["SILENT"]
ROOM_SYSTEMS = ("wards", "mist", "hazards", "plates", "stealth", "minds", "trails", "drills")
LOOK = {"zones": "light zones"}


def enemy_ai(k, patch):
    def merge(a, b):
        if not isinstance(a, dict) or not isinstance(b, dict):
            return b
        o = dict(a)
        for q, v in b.items():
            o[q] = merge(o.get(q), v)
        return o

    def layer(base, src):
        for m in src.get("use", []):
            base = layer(base, D["AIMOD"].get(m, {}))
        o = merge(base, {q: v for q, v in src.items() if q not in ("use", "add_reactions")})
        o["reactions"] = (o.get("reactions") or []) + src.get("add_reactions", [])
        return o
    e = D["ENEMIES"].get(k, {})
    return layer(layer({}, e["ai"]), patch or {}) if e.get("ai") else None


class Level:
    def __init__(self, lid):
        self.used, self.gap = Counter(), defaultdict(Counter)
        self.dialogues, self.cines = set(), set()
        J = D["levels"][lid]
        for r in J["rooms"]:
            self.room(r)
        for q in ("appearance",):
            for a in (J.get("player") or {}).get(q) or []:
                self.cond(a.get("if"))
        ids = {r["id"] for r in J["rooms"]}
        for cid, c in D["CINE"].items():
            if c.get("level") == lid or (c.get("room") in ids and not c.get("level") and cid in self.cines):
                self.cinematic(cid)
        for ev in D["EVENTS"].values():
            if ev.get("level") == lid:
                self.steps(ev.get("steps"), "script")

    def hit(self, kind, name, table):
        self.used[kind] += 1
        if name not in table:
            self.gap[kind][name] += 1

    def cond(self, c):
        if isinstance(c, dict):
            for k, v in c.items():
                self.hit("condition", k, SUP["CONDITIONS"])
                if k in ("all", "any"):
                    [self.cond(x) for x in v]
                elif k == "not":
                    self.cond(v)

    def effects(self, L):
        for ef in L or []:
            for k, v in ef.items():
                if k == "script":
                    self.used["effect"] += 1
                    self.steps(v, "script")
                    continue
                self.hit("effect", k, SUP["EFFECTS"])
                if k == "start_dialogue":
                    self.dialogue(v)
                elif k == "cinematic":
                    self.cinematic(v)

    def dialogue(self, i):
        J = D["dialogue"].get(i)
        if not J or i in self.dialogues:
            return
        self.dialogues.add(i)
        for e in J["entry"]:
            self.cond(e.get("if"))
        for n in J["nodes"].values():
            self.effects(n.get("effects"))
            for c in n.get("choices") or []:
                self.cond(c.get("if"))
                self.effects(c.get("effects"))

    def steps(self, L, kind):
        for st in L or []:
            for k, v in st.items():
                if k == "effects":
                    self.effects(v)
                    continue
                if kind == "script" and k in SUP["EFFECTS"]:
                    self.effects([st])
                    continue
                self.hit(kind + " step", k, SCRIPT if kind == "script" else CINE)
                if k == "branch":
                    self.cond(v.get("if"))
                    self.steps(v.get("then"), kind)
                    self.steps(v.get("else"), kind)
                elif k == "sequence":
                    self.steps(v, kind)
                elif k == "parallel":
                    [self.steps(x, kind) for x in v]
                elif k == "wait_until":
                    self.cond(v.get("if"))
                elif k == "say":
                    self.dialogue(v)
                elif k == "play":
                    self.cinematic(v["cinematic"] if isinstance(v, dict) else v)
                elif k == "transition" and v.get("cinematic"):
                    self.cinematic(v["cinematic"])

    def cinematic(self, i):
        J = D["CINE"].get(i)
        if not J or i in self.cines:
            return
        self.cines.add(i)
        for part in ("intro", "outro"):
            self.steps(J.get(part), "cinematic")
        for c in (J.get("cues") or {}).values():
            self.steps(c, "cinematic")
        self.effects(J.get("end"))
        self.effects(J.get("skip_end"))
        if J.get("dialogue"):
            self.dialogue(J["dialogue"])

    def ai(self, d):
        for s in filter(None, (d.get("states") or {}).values()):
            if (s.get("move") or {}).get("type"):
                self.hit("AI move", s["move"]["type"], SUP["AI_MOVES"])
            self.aido(s.get("on_enter"))
            self.aido(s.get("on_exit"))
            [self.aicond(t.get("if")) for t in s.get("exit_if") or []]
        for a in filter(None, (d.get("attacks") or {}).values()):
            self.aicond(a.get("if"))
            for p in ("tell", "active", "recover"):
                P = a.get(p) or {}
                if (P.get("move") or {}).get("type"):
                    self.hit("AI move", P["move"]["type"], SUP["AI_MOVES"])
                self.aido(P.get("on_start"))
                self.aido(P.get("on_end"))
                [self.aido(e.get("do")) for e in P.get("events") or []]
        for r in d.get("reactions") or []:
            self.aicond(r.get("if"))
            self.aido(r.get("do"))
        for p in d.get("phases") or []:
            self.aicond(p.get("when"))
            self.aido(p.get("on_enter"))
        for k in ("disposition", "guard", "targeting"):
            if d.get(k):
                self.hit("AI system", k, SUP["AI_SYSTEMS"])
        for r in ((d.get("disposition") or {}).get("rules") or {}).values():
            self.aicond((r or {}).get("if"))

    def aicond(self, c):
        if not isinstance(c, (dict, list)):
            return None
        if isinstance(c, list):
            return [self.aicond(x) for x in c]
        for k, v in (c or {}).items():
            self.hit("AI condition", k, SUP["AI_CONDITIONS"] | SUP["CONDITIONS"])
            if k in ("all", "any"):
                [self.aicond(x) for x in v]
            elif k == "not":
                self.aicond(v)

    def aido(self, L):
        for a in L if isinstance(L, list) else [L] if L else []:
            for k in a:
                if k != "if":
                    self.hit("AI action", k, SUP["AI_ACTIONS"] | SUP["EFFECTS"])

    def room(self, r):
        for e in r.get("exits") or []:
            self.cond(e.get("locked_if"))
        for t in r.get("triggers") or []:
            self.cond(t.get("if"))
            self.effects(t.get("effects"))
        for n in r.get("npcs") or []:
            for k in ("telepathy", "charm", "steal"):
                if n.get(k):
                    self.hit("utility", k, SUP["UTILITY"])
            self.cond(n.get("if"))
            if n.get("dialogue"):
                self.dialogue(n["dialogue"])
            if n.get("cinematic"):
                self.cinematic(n["cinematic"])
            for k in ("telepathy", "charm", "steal"):
                if n.get(k):
                    self.gap["utility"][k] += 1
        for p in r.get("props") or []:
            self.cond(p.get("if"))
            for k in ("examine", "telekinesis", "repair", "arcane", "steal", "sketch", "strength", "scry"):
                if p.get(k):
                    self.hit("utility", k, SUP["UTILITY"])
        for k in ROOM_SYSTEMS:
            if r.get(k):
                self.hit("room system", k, SUP["ROOM_FULL"])
        if r.get("intro_dialogue"):
            self.dialogue(r["intro_dialogue"])
        for en in r.get("encounters") or []:
            for part in ("on_clear", "reset_effects", "rewards"):
                self.effects(en.get(part))
            for x in en.get("reactions") or []:
                self.effects([a for a in x.get("do") or [] if "spawn_wave" not in a])
            R = en.get("resolution") or {}
            if R.get("type"):
                self.hit("objective", R["type"], SUP["RESOLUTIONS"])
                self.effects(R.get("on_resolve"))
                self.effects(R.get("on_fail"))
            for w in en["waves"]:
                for s in w["spawns"]:
                    a = enemy_ai(s["enemy_type"], s.get("ai"))
                    if a:
                        self.ai(a)
        L = r.get("lighting")
        if isinstance(L, dict):
            for k, why in LOOK.items():
                a, _, b = k.partition(".")
                if (L.get(a) or {}).get(b) if b else L.get(a):
                    self.gap["look"][why] += 1
        for k, why in (("fog", "room fog"), ("hero_seating", "seated hero")):
            if r.get(k):
                self.gap["look"][why] += 1


def survey(ids):
    lines, total, missing = [], 0, 0
    for lid in ids:
        L = Level(lid)
        used = sum(L.used.values())
        logic = sum(sum(c.values()) for k, c in L.gap.items() if k not in ("look",))
        total += used
        missing += logic
        what = "; ".join(f"{k}: " + ", ".join(f"{n} ×{v}" if v > 1 else n for n, v in c.most_common()) for k, c in sorted(L.gap.items())) or "none"
        lines.append((lid, used, logic, what))
    return lines, total, missing


def main():
    every = "--all" in sys.argv
    act2 = [i for i in sorted(D["levels"]) if i.startswith("act2_")]
    md = ["# Content coverage of the Godot runtime", "", "Generated by `python tools/godot/coverage.py`; do not edit. Static count over the exported masters: every effect, condition, script step,",
          "cinematic step, objective, room system and enemy behaviour a level names, including branches no recorded playthrough takes. A step without an",
          "implementation is skipped and reported at run time (`World.gaps`), never silent. \"look\" entries are presentation only."]
    for title, ids in (("Every level", sorted(D["levels"])),) if every else (("Act I", ACT1), ("Act II (drafts)", act2)):
        lines, total, missing = survey(ids)
        for lid, used, logic, what in lines:
            print(f"{lid:26} {used:5} uses, {logic:3} without an implementation   {what}")
        print(f"\n{title}: {total} uses, {total - missing} implemented ({100 * (total - missing) / total:.1f}%)\n")
        md += ["", f"## {title}", "", f"**{total - missing} of {total} uses implemented ({100 * (total - missing) / total:.1f}%).**", "",
               "| Level | Uses | Not implemented | What is missing |", "|---|---:|---:|---|"] + [f"| `{a}` | {b} | {c} | {d} |" for a, b, c, d in lines]
    if not every:
        (ROOT / "design/godot/COVERAGE.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
