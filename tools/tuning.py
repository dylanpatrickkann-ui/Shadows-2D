#!/usr/bin/env python3
"""The numbers that decide how a fight plays, as one flat list per file, for the Studio's "Tuning" tab and the command line.

    python tools/tuning.py list                          # the files, by group
    python tools/tuning.py show enemy/bandit [text]      # its values, where each comes from, which other enemies share it
    python tools/tuning.py set enemy/bandit stats.hp=130 ai.attacks.jab.cooldown=[0.4,0.9]

Only values that exist can change, and only to the same kind of value; nothing here adds states, attacks or statuses. An enemy also
has its faction here, and lists what it inherits from its AI modules (content/ai): changing such a value writes an override into the enemy's own file, so other
enemies keep theirs. To change it for everyone, open the module. A save that content validation rejects is undone.
"""
import copy
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUPS = {"enemy": ("Enemies", "content/enemies/*.enemy.json"), "ai": ("AI modules", "content/ai/*.ai.json"),
          "status": ("Statuses", "content/rules/status_effects.statuses.json"), "faction": ("Factions", "content/rules/factions.factions.json"),
          "system": ("Encounter systems", "content/rules/act2_systems.systems.json"),
          "ally": ("Ally actions", "content/ally_actions/*.ally.json"), "utility": ("Utilities", "content/utilities/*.utility.json"),
          "look": ("Combat drawings", "content/presentation/alex_combat_art.json"),
          "audio": ("Sound: mixing", "content/rules/audio.audio.json"),
          "room": ("Rooms: wards, traps, watchers, drills, fog", "content/levels/*/*.level.json")}
NAMED = ("enemy", "ai", "ally", "utility", "room")          # one file each; the other groups are a single file
ROOM = ("wards", "mist", "hazards", "plates", "stealth", "minds", "trails", "drills", "fog")
ON_PROP, ON_NPC = ("breakable", "scry", "strength", "telekinesis"), ("telepathy", "charm", "restrain")
TOP = {"enemy": ("stats", "damage_types", "resist", "rewards", "ai"), "ai": None, "status": None, "faction": ("relations", "default_relation", "warlock_kin"), "system": None, "ally": ("trigger", "effect"), "utility": ("tuning",), "look": ("combo", "states", "abilities", "impact", "sanity"), "audio": ("volumes", "mix"), "room": ()}
SKIP = {"id", "format", "status", "open_values", "render", "sprites", "todo", "items"}
FACTIONS = "content/rules/factions.factions.json"
RELATIONS = ["hostile", "neutral", "friendly", "afraid"]


class Conflict(Exception):
    pass


class Bad(ValueError):
    pass


def _files():
    for g, (_, pat) in GROUPS.items():
        for p in sorted(ROOT.glob(pat)):
            if not p.name.startswith("_") and (g != "room" or re.search(r'"(%s)": *[\[{]' % "|".join(ROOM + ON_PROP + ON_NPC), p.read_text(encoding="utf-8")) and leaves(_load(p), g)):
                yield g, p.name.split(".")[0] if g in NAMED else g, p


def path_of(ref):
    g, _, name = ref.partition("/")
    for a, b, p in _files():
        if a == g and (b == name or not name):
            return g, p
    raise Bad(f"no such tuning file: {ref}")


def _load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def kind_of(v, group, path):
    if isinstance(v, bool):
        return "switch"
    if _num(v):
        return "number"
    if isinstance(v, list) and v and all(map(_num, v)):
        return "numbers"
    if group == "faction" and isinstance(v, str) and v in RELATIONS:
        return "relation"
    return None


def leaves(doc, group, prefix=(), in_list=False):
    """[(path, value, kind, passes through a list)]"""
    out = []
    if group == "room" and not prefix:
        for i, r in enumerate(doc["rooms"]):
            for k in ROOM:
                if r.get(k):
                    out += leaves(r[k], group, ("rooms", i, k), True)
            for part, keys in (("props", ON_PROP), ("npcs", ON_NPC)):
                for j, q in enumerate(r.get(part) or []):
                    for k in keys:
                        if isinstance(q.get(k), dict):
                            out += leaves(q[k], group, ("rooms", i, part, j, k), True)
        return out
    items = doc.items() if isinstance(doc, dict) else enumerate(doc)
    for k, v in items:
        if isinstance(k, str) and (k.startswith("_") or k in SKIP) or (not prefix and TOP[group] and k not in TOP[group]):
            continue
        at, kind = (*prefix, k), kind_of(v, group, prefix)
        if kind:
            out.append((at, v, kind, in_list))
        elif isinstance(v, (dict, list)):
            out += leaves(v, group, at, in_list or isinstance(v, list))
    return out


def modules():
    return {p.name.split(".")[0]: _load(p) for g, _, p in _files() if g == "ai"}


def users(mods=None):
    """{module: [enemies that use it, directly or through another module]}"""
    mods = mods or modules()

    def all_of(L, seen):
        for m in L or []:
            if m not in seen:
                seen.append(m)
                all_of((mods.get(m) or {}).get("use"), seen)
        return seen
    out = {m: [] for m in mods}
    for g, name, p in _files():
        if g == "enemy":
            for m in all_of((_load(p).get("ai") or {}).get("use"), []):
                out.setdefault(m, []).append(name)
    return out


def inherited(doc, mods):
    """{path: (value, kind, module)}: what an enemy gets from its modules and does not set itself; later modules win, as in the engine"""
    out = {}

    def take(names):
        for m in names or []:
            M = mods.get(m) or {}
            take(M.get("use"))
            for at, v, kind, in_list in leaves(M, "ai"):
                if not in_list:              # a list of reactions is replaced as a whole, never one value of it
                    out[("ai", *at)] = (v, kind, m)
    take((doc.get("ai") or {}).get("use"))
    for at in list(out):
        d = doc
        for i, k in enumerate(at):
            if not isinstance(d, dict) or k not in d:
                break
            d = d[k]
            if d is None or not isinstance(d, dict) or i == len(at) - 1:     # set, or taken away, by the enemy itself
                del out[at]
                break
    return out


def label(doc, at):
    """a room value by the names people gave: rooms.3.hazards.0.cycle.warn_s -> e2_stair · hazards · stone_0 · cycle.warn_s"""
    out, d = [], doc
    for k in at:
        d = d[k]
        out.append(str(d.get("id") or d.get("ref") or k) if isinstance(k, int) and isinstance(d, dict) else str(k))
    return " · ".join([*out[1:4], ".".join(out[4:])]) if len(out) > 4 else " · ".join(out[1:])


def listing():
    U = users()
    return {"groups": [{"id": g, "title": t} for g, (t, _) in GROUPS.items()], "relations": RELATIONS, "factions": _load(ROOT / FACTIONS)["factions"],
            "files": [{"ref": f"{g}/{n}" if g in NAMED else g, "group": g, "name": n, "path": str(p.relative_to(ROOT)), "used_by": U.get(n, []) if g == "ai" else None} for g, n, p in _files()]}


def show(ref):
    g, p = path_of(ref)
    doc = _load(p)
    rows = [{"path": list(at), "value": v, "kind": k, "from": None} for at, v, k, _ in leaves(doc, g)]
    if g == "room":
        for r in rows:
            r["label"] = label(doc, r["path"])
    if g == "enemy" and not isinstance(doc.get("faction"), dict):       # {default, rules} depends on conditions: edited in the file
        rows.insert(0, {"path": ["faction"], "value": doc.get("faction"), "kind": "faction", "from": None if doc.get("faction") else "not set"})
    if g == "enemy" and doc.get("ai"):
        rows += [{"path": list(at), "value": v, "kind": k, "from": m} for at, (v, k, m) in inherited(doc, modules()).items()]
    return {"ref": ref, "path": str(p.relative_to(ROOT)), "revision": digest(p), "name": doc.get("name") or doc.get("title") or doc.get("id"), "draft": doc.get("status") == "draft", "summary": doc.get("summary") or (doc.get("behaviour") or {}).get("summary"),
            "uses": (doc.get("ai") or {}).get("use") if g == "enemy" else doc.get("use"), "used_by": users().get(doc.get("id"), []) if g == "ai" else None, "rows": rows}


def spans(text):
    """{path: (start, end)} of every value in a JSON text, so that one number can change without reformatting the file"""
    ws, dec, out = re.compile(r"\s*"), json.JSONDecoder(), {}

    def value(i, at):
        i = ws.match(text, i).end()
        start = i
        if text[i] in "{[":
            close, obj, n = {"{": "}", "[": "]"}[text[i]], text[i] == "{", 0
            i = ws.match(text, i + 1).end()
            while text[i] != close:
                if obj:
                    k, i = dec.raw_decode(text, i)
                    i = text.index(":", i) + 1
                else:
                    k = n
                i = ws.match(text, value(i, (*at, k))).end()
                n += 1
                if text[i] == ",":
                    i = ws.match(text, i + 1).end()
            i += 1
        else:
            _, i = dec.raw_decode(text, i)
        out[at] = (start, i)
        return i
    value(0, ())
    return out


def _same_kind(old, new, kind):
    if kind == "switch":
        return isinstance(new, bool)
    if kind == "faction":
        return new in _load(ROOT / FACTIONS)["factions"]
    if kind == "relation":
        return new in RELATIONS
    if kind == "numbers":
        return isinstance(new, list) and len(new) == len(old) and all(_num(x) and abs(x) < 1e7 for x in new) and (len(new) != 2 or new[0] <= new[1])
    return _num(new) and abs(new) < 1e7 and (new >= 0 or old < 0)


def _write(p, text):
    tmp = p.with_name("." + p.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(p)


def validate():
    r = subprocess.run([sys.executable, str(ROOT / "tools/validate.py")], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        return "\n".join(q for q in (r.stdout + r.stderr).splitlines() if "ERR" in q.upper() or "fail" in q.lower())[:1500] or r.stdout[-1500:]


def save(ref, revision, changes, check=validate):
    """changes: [{path: [...], value}]. Returns the new state, or raises Bad / Conflict and leaves the file as it was."""
    g, p = path_of(ref)
    if revision and digest(p) != revision:
        raise Conflict(f"{p.name} changed on disk. Reload it before saving.")
    text = before = p.read_text(encoding="utf-8")
    doc = json.loads(text)
    rows = {tuple(r["path"]): r for r in show(ref)["rows"]}
    own, over = [], []
    for c in changes:
        at = tuple(c["path"])
        r = rows.get(at)
        if r is None:
            raise Bad(f"{'.'.join(map(str, at))} is not a value of {ref}")
        if not _same_kind(r["value"], c["value"], r["kind"]):
            raise Bad(f"{'.'.join(map(str, at))}: {json.dumps(c['value'])} does not fit (now {json.dumps(r['value'])})")
        (over if r["from"] else own).append((at, c["value"]))
    where = spans(text)
    for at, v in sorted(own, key=lambda q: -where[q[0]][0]):
        a, b = where[at]
        text = text[:a] + json.dumps(v) + text[b:]
    if over:
        old = json.loads(before)
        indent = next((i for i in (1, 2) if json.dumps(old, indent=i, ensure_ascii=False).strip() == before.strip()), 2)
        doc = json.loads(text)
        for at, v in over:
            d = doc
            for k in at[:-1]:
                d = d.setdefault(k, {})
            if at == ("faction",):              # next to the name, where the other files have it
                doc = {q: w for k, x in doc.items() for q, w in ([(k, x), ("faction", v)] if k == "name" else [] if k == "faction" else [(k, x)])}
            else:
                d[at[-1]] = copy.deepcopy(v)
        text = json.dumps(doc, indent=indent, ensure_ascii=False) + ("\n" if before.endswith("\n") else "")
    if text != before:
        _write(p, text)
        why = check() if check else None
        if why:
            _write(p, before)
            raise Bad("Content validation refused it, nothing was saved:\n" + why)
    return show(ref) | {"overrides": sum(at != ("faction",) for at, _ in over), "changed": text != before}


def main():
    a = sys.argv[1:]
    if not a or a[0] == "list":
        for f in listing()["files"]:
            print(f"{f['ref']:34} {f['path']}" + (f"   used by {len(f['used_by'])}" if f["used_by"] else ""))
        return
    if a[0] == "show":
        S = show(a[1])
        print(S["path"], "·", S["summary"] or "")
        for r in S["rows"]:
            at = ".".join(map(str, r["path"]))
            if len(a) < 3 or a[2] in at or a[2] in r.get("label", ""):
                at += "   " + r["label"] if r.get("label") else ""
                print(f"  {at:58} {json.dumps(r['value']):>16}" + (f"   from {r['from']}" if r["from"] else ""))
        return
    if a[0] == "set":
        rows = {".".join(map(str, r["path"])): r["path"] for r in show(a[1])["rows"]}
        ch = []
        for q in a[2:]:
            k, _, v = q.partition("=")
            if k not in rows:
                raise SystemExit(f"{k} is not a value of {a[1]} (python tools/tuning.py show {a[1]})")
            ch.append({"path": rows[k], "value": v if v.isidentifier() and v not in ("true", "false", "null") else json.loads(v)})
        try:
            r = save(a[1], None, ch)
        except (Bad, Conflict) as e:
            raise SystemExit(str(e))
        print(f"{r['path']}: {len(ch)} value(s) saved" + (f", {r['overrides']} as this enemy's own override" if r["overrides"] else ""))
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
