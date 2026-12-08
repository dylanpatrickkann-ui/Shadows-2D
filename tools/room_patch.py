#!/usr/bin/env python3
"""Structured room patches (format shadows2d.room_patch/1): small, reviewable edits to one room of a level.

ChatGPT (or anyone) proposes a change to a room exported with the editor's "Export room context" without the rest
of the repository. The room editor previews a patch, applies it as one undoable edit, and saves through the normal
validated save. From the command line:

    python tools/room_patch.py check <patch.json>              # dry run against the level on disk
    python tools/room_patch.py apply <patch.json>              # apply to the level on disk (validated, atomic)

Patch:
    {"format": "shadows2d.room_patch/1",
     "level": "level3_arkham_park", "room": "tim_apartment",
     "base": {"room_sha256": "<from the context export>", "file_sha256": "<optional>"},
     "ops": [
       {"op": "set",    "target": "props/tim_lamp", "path": "pos.x", "value": 120, "expect": 112},
       {"op": "merge",  "target": "npcs/tim_dealer", "value": {"facing": "left"}},
       {"op": "add",    "collection": "props", "value": {"id": "tim_crate_2", "sprite": "...", "atlas": "...", "pos": {...}}},
       {"op": "remove", "target": "colliders/old_box"},
       {"op": "set",    "target": "room", "path": "floor.top", "value": 196}
     ],
     "notes": "why"}

Targets: "room", "<collection>/<id>" for props, npcs, colliders, triggers, exits, interactions, lighting.sources
(written "lights/<id>"), encounters, background ("background/<index>" when a layer has no id) and "spawns/<name>".
`path` is dot-separated inside the target ("pos.x", "area.w", "effects.0"). Only the named values change; every other
field, including fields the editor does not know, is kept.

Conflicts: the room's canonical sha256 (sorted keys, compact separators, UTF-8) must equal base.room_sha256. If the room
changed since the export, the patch is still accepted when every op carries `expect` values that all match the current
room (the edited values are untouched); otherwise it is rejected and nothing changes.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMAT = "shadows2d.room_patch/1"
COLLECTIONS = {"props": ("props",), "npcs": ("npcs",), "colliders": ("colliders",), "triggers": ("triggers",),
               "exits": ("exits",), "interactions": ("interactions",), "encounters": ("encounters",),
               "lights": ("lighting", "sources"), "background": ("background",)}
MISSING = object()


class PatchError(ValueError):
    pass


def canon_sha(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _coll(room, name, create=False):
    keys = COLLECTIONS.get(name)
    if not keys:
        raise PatchError(f"unknown collection '{name}' (use {', '.join(COLLECTIONS)} or spawns)")
    o = room
    for k in keys[:-1]:
        if k not in o:
            if not create:
                return None
            o[k] = {}
        o = o[k]
    if keys[-1] not in o:
        if not create:
            return None
        o[keys[-1]] = []
    return o[keys[-1]]


def resolve(room, target):
    """(container, key) of the target object, or raise."""
    if target == "room":
        return None, None
    if "/" not in target:
        raise PatchError(f"target '{target}' must be 'room' or '<collection>/<id>'")
    coll, ident = target.split("/", 1)
    if coll == "spawns":
        sp = room.get("spawns") or {}
        if ident not in sp:
            raise PatchError(f"spawn '{ident}' not found")
        return sp, ident
    lst = _coll(room, coll)
    if lst is None:
        raise PatchError(f"room has no {coll}")
    for i, item in enumerate(lst):
        if isinstance(item, dict) and item.get("id") == ident:
            return lst, i
    if ident.isdigit() and int(ident) < len(lst):
        return lst, int(ident)
    raise PatchError(f"{coll} '{ident}' not found")


def _path(p):
    if p in (None, ""):
        return []
    return [int(x) if x.lstrip("-").isdigit() else x for x in str(p).split(".")]


def get_at(obj, path):
    for k in path:
        try:
            obj = obj[k]
        except (KeyError, IndexError, TypeError):
            return MISSING
    return obj


def set_at(obj, path, value):
    for k in path[:-1]:
        nxt = obj[k] if (isinstance(obj, list) and isinstance(k, int) and k < len(obj)) or (isinstance(obj, dict) and k in obj) else MISSING
        if nxt is MISSING:
            if isinstance(obj, list):
                raise PatchError(f"index {k} out of range")
            obj[k] = {}
            nxt = obj[k]
        obj = nxt
    k = path[-1]
    if isinstance(obj, list):
        if not isinstance(k, int) or not 0 <= k <= len(obj):
            raise PatchError(f"bad list index {k}")
        if k == len(obj):
            obj.append(value)
        else:
            obj[k] = value
    else:
        obj[k] = value


def delete_at(obj, path):
    parent = get_at(obj, path[:-1])
    if parent is MISSING:
        return
    if isinstance(parent, list):
        parent.pop(path[-1])
    else:
        parent.pop(path[-1], None)


def merge(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        elif v is None:
            dst.pop(k, None)
        else:
            dst[k] = copy.deepcopy(v)


def target_obj(room, target):
    c, k = resolve(room, target)
    return room if c is None else c[k]


def check_expect(room, op):
    """True if the op's expect matches the current room (or the op has none)."""
    if "expect" not in op:
        return None
    try:
        obj = target_obj(room, op["target"]) if op.get("target") else None
    except PatchError:
        return False
    cur = get_at(obj, _path(op.get("path"))) if obj is not None else MISSING
    exp = op["expect"]
    return (cur is MISSING and exp is None) or cur == exp


def apply_ops(room, ops, existing_ids=()):
    """Apply ops to a copy of the room. Returns (new room, change list)."""
    room = copy.deepcopy(room)
    changes = []
    used = set(existing_ids)
    for n, op in enumerate(ops):
        kind = op.get("op")
        where = f"op {n + 1} ({kind} {op.get('target') or op.get('collection') or ''})"
        try:
            if kind == "set":
                obj = target_obj(room, op["target"])
                path = _path(op.get("path"))
                if not path:
                    raise PatchError("set needs a path (use merge to change several fields)")
                before = get_at(obj, path)
                set_at(obj, path, copy.deepcopy(op["value"]))
                changes.append({"op": "set", "target": op["target"], "path": op.get("path"),
                                "before": None if before is MISSING else before, "after": op["value"]})
            elif kind == "unset":
                obj = target_obj(room, op["target"])
                path = _path(op.get("path"))
                before = get_at(obj, path)
                delete_at(obj, path)
                changes.append({"op": "unset", "target": op["target"], "path": op.get("path"),
                                "before": None if before is MISSING else before})
            elif kind == "merge":
                obj = target_obj(room, op["target"])
                if not isinstance(op.get("value"), dict):
                    raise PatchError("merge needs an object value")
                before = copy.deepcopy(obj)
                merge(obj, op["value"])
                changes.append({"op": "merge", "target": op["target"], "keys": sorted(op["value"]), "before": before})
            elif kind == "add":
                coll = op.get("collection")
                v = copy.deepcopy(op.get("value"))
                if coll == "spawns":
                    name = op.get("name")
                    if not name or not isinstance(v, dict):
                        raise PatchError("adding a spawn needs name and value {x, y}")
                    if name in (room.get("spawns") or {}):
                        raise PatchError(f"spawn '{name}' already exists")
                    room.setdefault("spawns", {})[name] = v
                    changes.append({"op": "add", "target": f"spawns/{name}", "after": v})
                    continue
                if not isinstance(v, dict):
                    raise PatchError("add needs an object value")
                lst = _coll(room, coll, create=True)
                if v.get("id") is not None:
                    if v["id"] in used or any(isinstance(x, dict) and x.get("id") == v["id"] for x in lst):
                        raise PatchError(f"id '{v['id']}' is already used in this level")
                    used.add(v["id"])
                at = op.get("index")
                if isinstance(at, int) and 0 <= at <= len(lst):
                    lst.insert(at, v)
                else:
                    lst.append(v)
                changes.append({"op": "add", "target": f"{coll}/{v.get('id', len(lst) - 1)}", "after": v})
            elif kind == "remove":
                c, k = resolve(room, op["target"])
                if c is None:
                    raise PatchError("the room itself can't be removed by a room patch")
                before = c[k]
                if isinstance(c, list):
                    c.pop(k)
                else:
                    c.pop(k)
                changes.append({"op": "remove", "target": op["target"], "before": before})
            else:
                raise PatchError(f"unknown op '{kind}' (set, unset, merge, add, remove)")
        except PatchError as e:
            raise PatchError(f"{where}: {e}") from None
        except (KeyError, TypeError) as e:
            raise PatchError(f"{where}: malformed op ({e})") from None
    return room, changes


def level_ids(level, skip_room=None):
    ids = set()

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("id"), str):
                ids.add(o["id"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for r in level.get("rooms", []):
        if r.get("id") != skip_room:
            walk(r)
    return ids


def check(level, patch):
    """Validate a patch against a level document. Returns a report; never modifies `level`.

    report = {ok, conflict, rebased, room_sha256, changes, room (patched), errors, warnings}"""
    rep = {"ok": False, "conflict": False, "rebased": False, "errors": [], "warnings": [], "changes": []}
    if not isinstance(patch, dict) or patch.get("format") != FORMAT:
        rep["errors"].append(f"not a {FORMAT} patch")
        return rep
    if patch.get("level") != level.get("id"):
        rep["errors"].append(f"patch is for level '{patch.get('level')}', this is '{level.get('id')}'")
        return rep
    room = next((r for r in level.get("rooms", []) if r.get("id") == patch.get("room")), None)
    if room is None:
        rep["errors"].append(f"room '{patch.get('room')}' not found in {level.get('id')}")
        return rep
    ops = patch.get("ops")
    if not isinstance(ops, list) or not ops:
        rep["errors"].append("patch has no ops")
        return rep
    cur_sha = canon_sha(room)
    rep["room_sha256"] = cur_sha
    base = (patch.get("base") or {}).get("room_sha256")
    if not base:
        rep["errors"].append("patch has no base.room_sha256 (export the room context first)")
        return rep
    if base != cur_sha:
        exp = [check_expect(room, op) for op in ops]
        if all(e is True for e in exp):
            rep["rebased"] = True
            rep["warnings"].append("the room changed since the export, but every value this patch expects is unchanged: "
                                   "applied on top of the current room")
        else:
            rep["conflict"] = True
            bad = [n + 1 for n, e in enumerate(exp) if e is not True]
            rep["errors"].append(f"conflict: the room changed since the export (sha256 {base[:12]}... -> {cur_sha[:12]}...) "
                                 f"and op(s) {bad} have no matching expect values. Export the room again and redo the patch.")
            return rep
    else:
        for n, op in enumerate(ops):
            if check_expect(room, op) is False:
                rep["errors"].append(f"op {n + 1}: expect does not match the current value")
        if rep["errors"]:
            rep["conflict"] = True
            return rep
    try:
        new_room, changes = apply_ops(room, ops, level_ids(level, skip_room=room.get("id")))
    except PatchError as e:
        rep["errors"].append(str(e))
        return rep
    if new_room.get("id") != room.get("id"):
        rep["errors"].append("a room patch can't change the room id")
        return rep
    rep.update(ok=True, changes=changes, room=new_room, new_room_sha256=canon_sha(new_room))
    return rep


def apply_to_level(level, patch):
    rep = check(level, patch)
    if not rep["ok"]:
        return None, rep
    out = copy.deepcopy(level)
    out["rooms"] = [rep["room"] if r.get("id") == patch["room"] else r for r in out["rooms"]]
    return out, rep


def _level_file(level_id):
    p = next((ROOT / "content/levels").glob(f"*/{level_id}.level.json"), None)
    if not p:
        raise SystemExit(f"level {level_id} not found")
    return p


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "apply"):
        raise SystemExit(__doc__)
    patch = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    path = _level_file(patch.get("level"))
    raw = path.read_bytes()
    level = json.loads(raw)
    new, rep = apply_to_level(level, patch)
    for w in rep["warnings"]:
        print("warning:", w)
    for e in rep["errors"]:
        print("error:", e)
    if not rep["ok"]:
        sys.exit(1)
    for c in rep["changes"]:
        print(f"{c['op']:6} {c['target']} {c.get('path') or ''}")
    if sys.argv[1] == "apply":
        sys.path.insert(0, str(ROOT / "tools/room_editor"))
        import server as S   # the room editor's lossless, validated, atomic save
        S.save_level(path.relative_to(ROOT).as_posix(), S.digest(raw), new)
        print(f"applied to {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
