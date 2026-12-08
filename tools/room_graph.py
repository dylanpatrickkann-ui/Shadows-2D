#!/usr/bin/env python3
"""Room connectivity derived from a level document (never stored separately).

    python tools/room_graph.py <level id | path to .level.json>     # prints the graph and the problems found

Edges come from exits (`to_room`/`to_spawn`), script `go` steps (triggers, interactions, dialogue, cinematics) and
cinematic rooms (a cinematic whose id is referenced from the level or its dialogue makes its room reachable).
Problems: exits to a missing room or spawn, exits without a target, rooms without spawns, a missing start room/spawn,
duplicate room ids, and rooms that no edge from the start reaches ("potentially unreachable": conditions are ignored,
and anything entered from code or another level is not visible here).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


def level_extras(level_path):
    """Dialogue and cinematic documents that live next to a level file."""
    d = Path(level_path).parent
    dlg = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((d / "dialogue").glob("*.json"))] if (d / "dialogue").is_dir() else []
    cin = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((d / "cinematics").glob("*.json"))] if (d / "cinematics").is_dir() else []
    return dlg, cin


def graph(level, dialogues=(), cinematics=()):
    rooms = level.get("rooms", [])
    ids = [r.get("id") for r in rooms]
    by = {r.get("id"): r for r in rooms}
    nodes, edges, issues = [], [], []
    for r in rooms:
        nodes.append({"id": r.get("id"), "name": r.get("name"), "spawns": sorted((r.get("spawns") or {}).keys()),
                      "cinematic": bool(r.get("hide_hero")), "size": r.get("size")})
    dup = sorted({i for i in ids if ids.count(i) > 1})
    for i in dup:
        issues.append({"severity": "error", "room": i, "message": f"room id '{i}' is used more than once"})
    for r in rooms:
        rid = r.get("id")
        if not (r.get("spawns") or {}):
            issues.append({"severity": "warning", "room": rid, "message": "room has no spawn points"})
        for e in r.get("exits", []) or []:
            to, sp = e.get("to_room") or e.get("to"), e.get("to_spawn") or e.get("spawn")
            edge = {"from": rid, "to": to, "spawn": sp, "via": "exit", "id": e.get("id"), "kind": e.get("kind"),
                    "conditional": "locked_if" in e}
            edges.append(edge)
            if not to:
                issues.append({"severity": "error", "room": rid, "message": f"exit '{e.get('id')}' has no destination room"})
            elif to not in by:
                issues.append({"severity": "error", "room": rid, "message": f"exit '{e.get('id')}' leads to missing room '{to}'"})
            elif sp and sp not in (by[to].get("spawns") or {}):
                issues.append({"severity": "error", "room": rid,
                               "message": f"exit '{e.get('id')}' leads to missing spawn '{sp}' in room '{to}'"})
            elif not sp:
                issues.append({"severity": "warning", "room": rid, "message": f"exit '{e.get('id')}' has no destination spawn"})
    # scripted room changes (triggers, interactions, dialogue effects, cinematic steps)
    def scripted(source, owner_room, via):
        for d in _walk(source):
            g = d.get("go")
            if isinstance(g, dict) and g.get("room"):
                edges.append({"from": owner_room, "to": g["room"], "spawn": g.get("spawn"), "via": via, "conditional": True})
                if g["room"] not in by:
                    issues.append({"severity": "error", "room": owner_room, "message": f"{via} 'go' leads to missing room '{g['room']}'"})
                elif g.get("spawn") and g["spawn"] not in (by[g["room"]].get("spawns") or {}):
                    issues.append({"severity": "error", "room": owner_room,
                                   "message": f"{via} 'go' leads to missing spawn '{g['spawn']}' in room '{g['room']}'"})
    for r in rooms:
        scripted({k: v for k, v in r.items() if k != "exits"}, r.get("id"), "script")
    for d in dialogues:
        scripted(d, None, f"dialogue {d.get('id')}")
    # legacy grid rooms ("x,y" ids, the prologue): walking off an edge enters the neighbouring cell
    import re
    cells = {tuple(map(int, i.split(","))): i for i in by if isinstance(i, str) and re.fullmatch(r"-?\d+,-?\d+", i)}
    for (x, y), i in cells.items():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) in cells:
                edges.append({"from": i, "to": cells[(x + dx, y + dy)], "via": "grid edge", "conditional": False})
    base_refs = set(_strings(level)) | {s for d in dialogues for s in _strings(d)}
    for c in cinematics:
        scripted(c, c.get("room"), f"cinematic {c.get('id')}")
        others = base_refs | {s for o in cinematics if o is not c for s in _strings(o)}
        if c.get("room") in by and c.get("id") in others:
            edges.append({"from": None, "to": c["room"], "via": f"cinematic {c.get('id')}", "conditional": True})
        if c.get("room") and c["room"] not in by:
            issues.append({"severity": "warning", "room": c["room"], "message": f"cinematic '{c.get('id')}' names a missing room"})
    pl = level.get("player") or {}
    start, sspawn = pl.get("start_room"), pl.get("start_spawn")
    if start not in by:
        issues.append({"severity": "error", "room": start, "message": "player.start_room is not a room of this level"})
    elif sspawn and sspawn not in (by[start].get("spawns") or {}):
        issues.append({"severity": "error", "room": start, "message": f"player.start_spawn '{sspawn}' is not a spawn of the start room"})
    seen, todo = set(), [start] if start in by else []
    for e in edges:   # edges with no source room (dialogue/cinematic starts) count as reachable once anything is
        if e["from"] is None and e["to"] in by:
            todo.append(e["to"])
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        todo += [e["to"] for e in edges if e["from"] == n and e["to"] in by]
    for r in rooms:
        if r.get("id") not in seen:
            issues.append({"severity": "warning", "room": r.get("id"),
                           "message": "potentially unreachable: no exit or scripted move from the start room leads here"})
    return {"format": "shadows2d.room_graph/1", "level": level.get("id"), "start": {"room": start, "spawn": sspawn},
            "nodes": nodes, "edges": edges, "issues": issues, "reachable": sorted(seen)}


def load(arg):
    p = Path(arg)
    if not p.is_file():
        p = next((ROOT / "content/levels").glob(f"*/{arg}.level.json"), None)
        if p is None:
            raise SystemExit(f"Unknown level {arg}")
    return p, json.loads(p.read_text(encoding="utf-8"))


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    p, level = load(sys.argv[1])
    g = graph(level, *level_extras(p))
    for e in g["edges"]:
        print(f"{e['from'] or '(start)'} -> {e['to']}{'#' + e['spawn'] if e.get('spawn') else ''}  [{e['via']}"
              f"{', conditional' if e.get('conditional') else ''}]")
    for i in g["issues"]:
        print(f"{i['severity'].upper():7} {i['room']}: {i['message']}")
    sys.exit(1 if any(i["severity"] == "error" for i in g["issues"]) else 0)


if __name__ == "__main__":
    main()
