#!/usr/bin/env python3
"""Check that all content is consistent.

Usage:  python tools/validate.py [--strict]

Checks
  * every json file parses and has an "id" matching its file name
  * ids are unique across the whole game
  * required fields per type are present
  * references resolve: flags, items, enemies, dialogues, speakers, npcs, levels
  * leftover "TODO" values are listed (warnings)
  * v4 data (characters, abilities, trees, utilities, classes, campaigns, rules, items) matches
    tools/schemas.py, and the v4 rules hold: exactly three trees per character, tree/ability
    ownership agrees, modifiers point at base abilities, warlocks have two utilities and an
    Art unlock flag, the campaign cap is within the design ceiling, open_values name real keys
  * animated background layers and perception (design/rules/animated-backgrounds-and-perception.md): schema
    fragments, finite speeds/factors, positive tile sizes, mask/sprite ids that resolve, perception profiles keyed by
    real Sanity states, cue/intrusion references in effects that resolve, bounded intensities and durations
  * --status prints the LOCKED/DRAFT/OPEN summary of the v4 data

Missing references are warnings by default (the game is still being built);
--strict turns them into errors. Files starting with "_" are templates and skipped.
Keys starting with "_" (e.g. "_notes") are comments and ignored.
"""
import json
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from schemas import SCHEMAS  # noqa: E402
from ai_checks import ai_checks  # noqa: E402
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "content"

TYPES = {  # suffix -> (type name, required fields)
    "char": ("character", ["id", "name", "class", "base", "stats", "sprites"]),
    "npc": ("npc", ["id", "name", "sprites"]),
    "enemy": ("enemy", ["id", "name", "stats", "behaviour", "sprites"]),
    "ai": ("ai_module", ["id", "format"]),
    "item": ("item", ["id", "name", "kind", "description"]),
    "ability": ("ability", ["id", "name", "owner", "tier", "cost"]),
    "tree": ("tree", ["id", "name", "owner", "family", "nodes"]),
    "utility": ("utility", ["id", "name", "owners"]),
    "class": ("class", ["id", "resource"]),
    "campaign": ("campaign", ["id", "level_cap", "levels"]),
    "rules": ("rules", ["id", "format"]),
    # Act II gameplay foundations (design/rules/act2-systems.md; cross-file rules in tools/act2fx.py)
    "statuses": ("statuses", ["id", "format", "statuses"]),
    "factions": ("factions", ["id", "format", "factions", "relations"]),
    "systems": ("systems", ["id", "format"]),
    "ally": ("ally_action", ["id", "format", "actor", "trigger", "effect"]),
    "memory": ("memory", ["id", "format", "fragments"]),
    "sound": ("sound", ["id", "format", "kind", "status", "files"]),      # design/rules/audio.md; cross-file rules in tools/audiofx.py
    "audio": ("audio", ["id", "format", "events", "mix", "volumes"]),
    "level_audio": ("level_audio", ["id", "format", "level"]),
    "level": ("level", ["id", "title", "rooms", "player"]),
    "dialogue": ("dialogue", ["id", "entry", "nodes"]),
    "artreq": ("artreq", ["id", "kind", "grid", "prompt"]),
    "presentation": ("presentation", ["id", "format", "profiles", "cues"]),
    "cinematic": ("cinematic", ["id", "format", "room", "actors"]),
    "event": ("event", ["id", "format", "on"]),   # Phase 5 (tools/cinefx.py)
    "cine_template": ("cine_template", ["id", "format", "params", "body"]),
    "staging": ("staging", ["id", "format", "roles"]),
    "prefab": ("prefab", ["id", "format", "title", "objects"]),
    "quest": ("quest", ["id", "format", "title"]),   # Phase 6B (tools/questfx.py; design/rules/narrative.md)   # content/prefabs/ (room editor prefabs)
    # character & animation framework (design/rules/character-appearance.md; cross-file rules in tools/charfx.py)
    "costume": ("costume", ["id", "format", "character", "role", "sheet"]),
    "action": ("semantic_action", ["id", "format", "kind"]),
    "paired": ("paired_action", ["id", "format", "mode", "participants"]),
    "attachment": ("attachment", ["id", "format", "anchor"]),
}
SYSTEM_SPEAKERS = {"narrator"}
SPECIAL_NODES = {"@end"}

REF_KEYS = {
    "flag": "flag", "not_flag": "flag", "set_flag": "flag", "clear_flag": "flag",
    "has_item": "item", "not_item": "item", "give_item": "item", "take_item": "item",
    "enemy_type": "enemy",
    "start_dialogue": "dialogue", "intro_dialogue": "dialogue", "dialogue": "dialogue",
    "speaker": "speaker", "character": "person", "in_party": "character",
    "end_level": "level",
    "art_requires_flag": "flag", "story_flag": "flag", "modifies": "ability",
    "cinematic": "cinematic",
}


def cast_actors():
    """NPC `character` ids the engine draws from atlas sheets: NPC sheets with named animations (NSH) and cast-atlas
    actors (`chars`), as content-format.md documents. They are valid people without a content/npcs record."""
    p = ROOT / "art" / "atlases" / "prototype" / "atlas_meta.json"
    try:
        meta = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    out = set()
    for k, v in meta.items():
        if not isinstance(v, dict):
            continue
        if v.get("anims"):
            out.add(k)
        ch = v.get("chars")
        out |= set(ch) if isinstance(ch, (dict, list)) else set()
    return out


def load_flags():
    p = C / "flags.json"
    if not p.exists():
        return set()
    data = json.loads(p.read_text(encoding="utf-8"))
    flags = {f["id"] for f in data.get("flags", [])}
    for g in data.get("groups", []):
        for v in g["values"]:
            flags.add(f'{g["id"]}_{v}')
    return flags


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.startswith("_"):
                continue
            yield path + "/" + k, k, v
            yield from walk(v, path + "/" + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")


def schema_errors(rel, suffix, data):
    if suffix not in SCHEMAS:
        return []
    try:
        import jsonschema
    except ImportError:
        return []
    v = jsonschema.Draft202012Validator(SCHEMAS[suffix][1])
    return [f"{rel}: schema {SCHEMAS[suffix][0]}: {'/'.join(map(str, e.path)) or '<root>'}: {e.message}"
            for e in sorted(v.iter_errors(data), key=lambda e: list(map(str, e.path)))]


def v4_checks(docs, by_type, flags):
    """Cross-file rules from mechanics spec v4."""
    err = []
    get = lambda t: {d["id"]: (rel, d) for rel, tn, d in docs if tn == t}
    chars, trees, abil, utils = get("character"), get("tree"), get("ability"), get("utility")
    classes, camps, levels = get("class"), get("campaign"), by_type["level"]
    owners = lambda a: a["owner"] if isinstance(a["owner"], list) else [a["owner"]]
    for cid, (rel, c) in chars.items():
        if c.get("class") not in classes:
            err.append(f"{rel}: class '{c.get('class')}' has no content/classes file")
        ts = c.get("trees", [])
        if len(ts) != 3:
            err.append(f"{rel}: must have exactly 3 trees (has {len(ts)})")
        for t in ts:
            if t not in trees:
                err.append(f"{rel}: unknown tree '{t}'")
            elif trees[t][1]["owner"] != cid:
                err.append(f"{rel}: tree '{t}' is owned by '{trees[t][1]['owner']}'")
        for u in c.get("utilities", []):
            if u not in utils:
                err.append(f"{rel}: unknown utility '{u}'")
            elif cid not in utils[u][1]["owners"]:
                err.append(f"{rel}: utility '{u}' doesn't list '{cid}' as an owner")
        want = 2 if c.get("class") == "warlock" else 1
        if len(c.get("utilities", [])) != want:
            err.append(f"{rel}: {c.get('class')} must have {want} innate utilit{'ies' if want > 1 else 'y'}")
        if c.get("class") == "warlock" and not c.get("art_requires_flag"):
            err.append(f"{rel}: warlocks need art_requires_flag (powers start locked)")
    for tid, (rel, t) in trees.items():
        if t["owner"] not in chars:
            err.append(f"{rel}: unknown owner '{t['owner']}'")
        elif tid not in chars[t["owner"]][1].get("trees", []):
            err.append(f"{rel}: owner '{t['owner']}' doesn't list this tree")
        for n in t.get("nodes", []):
            if n not in abil:
                err.append(f"{rel}: unknown ability node '{n}'")
            elif t["owner"] not in owners(abil[n][1]):
                err.append(f"{rel}: node '{n}' isn't usable by '{t['owner']}'")
            elif abil[n][1].get("tree_family") != t["family"]:
                err.append(f"{rel}: node '{n}' belongs to family '{abil[n][1].get('tree_family')}'")
    for aid, (rel, a) in abil.items():
        for o in owners(a):
            if o not in chars and o not in classes:
                err.append(f"{rel}: unknown owner '{o}'")
        if a.get("kind") == "modifier":
            base = abil.get(a.get("modifies"))
            if not base:
                err.append(f"{rel}: modifier must name an existing base ability in 'modifies'")
            elif base[1].get("kind") == "modifier":
                err.append(f"{rel}: modifies another modifier")
            elif aid not in base[1].get("modifiers", []):
                err.append(f"{rel}: base '{a['modifies']}' doesn't list this modifier")
        for pr in a.get("prerequisites", []):
            if pr not in abil:
                err.append(f"{rel}: unknown prerequisite '{pr}'")
        for m in a.get("modifiers", []):
            if m not in abil:
                err.append(f"{rel}: unknown modifier '{m}'")
        homes = [t for t, (_, td) in trees.items() if aid in td.get("nodes", [])]
        if not homes:
            err.append(f"{rel}: not placed in any tree")
        # Book One reviewed combat: modifiers never leak across owners; grants never cost an Art choice
        if a.get("kind") == "modifier" and a.get("modifies") in abil:
            leak = set(owners(a)) - set(owners(abil[a["modifies"]][1]))
            if leak:
                err.append(f"{rel}: modifier owner(s) {sorted(leak)} can't use base '{a['modifies']}'")
            for t in homes:
                if trees[t][1]["owner"] not in owners(a):
                    err.append(f"{rel}: modifier placed in another owner's tree '{t}'")
        acq = a.get("acquisition")
        if acq == "grant" and (a.get("unlock") or {}).get("art") is not False:
            err.append(f"{rel}: a grant must not be offered as an Art choice (unlock.art false)")
        if acq == "art_choice" and (a.get("unlock") or {}).get("art") is False:
            err.append(f"{rel}: an optional node must be purchasable (unlock.art true) or marked as a grant")
        if a.get("kind") in ("basic", "foundation", "utility") and acq == "art_choice":
            err.append(f"{rel}: kind '{a['kind']}' can't be bought with an Art choice")
    # the talent trees are drawn from the prerequisites: each must be in one of the owner's own trees, and never lead back to itself
    for cid, (rel, c) in chars.items():
        mine = {n for t in c.get("trees", []) if t in trees for n in trees[t][1].get("nodes", []) if n in abil}
        for n in sorted(mine):
            for pr in abil[n][1].get("prerequisites", []):
                if pr in abil and pr not in mine:
                    err.append(f"{abil[n][0]}: prerequisite '{pr}' is in none of {cid}'s trees")
            seen, todo = set(), list(abil[n][1].get("prerequisites", []))
            while todo:
                pr = todo.pop()
                if pr not in seen and pr in abil:
                    seen.add(pr)
                    todo += abil[pr][1].get("prerequisites", [])
            if n in seen:
                err.append(f"{abil[n][0]}: its prerequisites lead back to itself")
    granted = {}
    for cid, (rel, c) in chars.items():
        for g in c.get("story_grants", []):
            if g.get("flag") is not None and g["flag"] not in flags:
                err.append(f"{rel}: story grant flag '{g['flag']}' is not in content/flags.json")
            for x in g.get("abilities", []):
                if x not in abil:
                    err.append(f"{rel}: story grant names unknown ability '{x}'")
                elif cid not in owners(abil[x][1]):
                    err.append(f"{rel}: story grant '{x}' isn't usable by '{cid}'")
                elif abil[x][1].get("acquisition") == "art_choice":
                    err.append(f"{rel}: story grant '{x}' is an optional (Art choice) node")
                granted.setdefault(cid, set()).add(x)
    for aid, (rel, a) in abil.items():
        if a.get("acquisition") == "grant":
            for o in owners(a):
                if o in chars and chars[o][1].get("trees") and any(aid in trees[t][1].get("nodes", []) for t in chars[o][1]["trees"] if t in trees) and aid not in granted.get(o, set()):
                    err.append(f"{rel}: grant has no story_grants entry for '{o}'")
    for cid, (rel, c) in camps.items():
        if c["level_cap"] > c["design_ceiling"]:
            err.append(f"{rel}: level_cap above design_ceiling")
        for lv in c.get("levels", []):
            if lv not in levels:
                err.append(f"{rel}: unknown level '{lv}'")
    if len(camps) and sorted(c[1].get("order", 0) for c in camps.values()) != list(range(1, len(camps) + 1)):
        err.append("campaigns: 'order' must run 1..N")
    for rel, tn, d in docs:
        for path, k, v in walk(d):
            if k == "open_values":
                parent = d
                for part in path.strip("/").split("/")[:-1]:
                    parent = parent.get(part, {}) if isinstance(parent, dict) else {}
                for key in v:
                    if key not in parent:
                        err.append(f"{rel}{path}: '{key}' is not a key here")
    return err


def visual_scale_checks(docs):
    """Optional rendering scales do not modify collision geometry."""
    errors = []
    for rel, kind, data in docs:
        if kind != "level":
            continue
        for room in data.get("rooms", []):
            objects = [(room, "hero_scale")] + [(o, "scale") for key in ("props", "npcs") for o in room.get(key, [])]
            for obj, key in objects:
                if key not in obj:
                    continue
                value = obj[key]
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not .05 <= value <= 10:
                    errors.append(f"{rel}: room {room.get('id')}: {key} must be a finite number from 0.05 to 10")
    return errors


def camera_checks(docs):
    """rooms[].camera objects: schema fragment + geometry (bounds inside the room, centre and floor inside bounds)."""
    errors, warnings = [], []
    for rel, tname, data in docs:
        if tname != "level":
            continue
        for r in data.get("rooms", []):
            cam, where = r.get("camera"), f"{rel}: room {r.get('id')}: camera"
            if cam is None or isinstance(cam, str):
                if isinstance(cam, str) and cam not in ("follow", "fixed"):
                    errors.append(f"{where}: unknown legacy value '{cam}'")
                continue
            errors += schema_errors(where, "room_camera", cam)
            size, fl = r.get("size", {}), r.get("floor", {})
            b = cam.get("bounds") or {"x": 0, "y": 0, "w": size.get("w", 0), "h": size.get("h", 0)}
            try:
                # Tall painted scenery can extend above the walkable room for cinematic reveals.
                painting = r.get("painted") or {}
                y_min = min(0, painting.get("top", 0))
                if b["x"] < 0 or b["y"] < y_min - 1e-6 or b["x"] + b["w"] > size["w"] or b["y"] + b["h"] > size["h"] + 1e-6:
                    errors.append(f"{where}: bounds {b} outside room size {size}")
                c = cam.get("center")
                if c and not (b["x"] <= c["x"] <= b["x"] + b["w"] and b["y"] <= c["y"] <= b["y"] + b["h"]):
                    errors.append(f"{where}: center {c} outside bounds")
                if fl and not (b["y"] <= fl.get("top", 190) and fl.get("bottom", 340) <= b["y"] + b["h"]):
                    errors.append(f"{where}: floor band {fl.get('top')}-{fl.get('bottom')} not inside bounds")
            except (KeyError, TypeError):
                pass  # shape errors are reported by the schema
            z = cam.get("zoom")
            if isinstance(z, (int, float)) and z != int(z):
                warnings.append(f"{where}: zoom {z} is fractional; check pixel art for shimmer (integer preferred)")
    return errors, warnings


def infiltration_checks(docs, flags):
    errors = []
    for rel, kind, data in docs:
        if kind != "level":
            continue
        for room in data.get("rooms", []):
            where = f"{rel}: room {room.get('id')}"
            if "observer" in room:
                observer = room["observer"]
                shape_errors = schema_errors(where, "room_observer", observer)
                errors += shape_errors
                if not shape_errors:
                    if observer["npc"] not in {npc["id"] for npc in room.get("npcs", [])}:
                        errors.append(f"{where}: observer NPC is missing")
                    patrol = observer.get("patrol")
                    if patrol and not 0 <= patrol["west"] < patrol["east"] <= room["size"]["w"]:
                        errors.append(f"{where}: patrol endpoints must be ordered within the room")
            for exit_ in room.get("exits", []):
                if "lockpick" not in exit_:
                    continue
                name = f"{where}: exit {exit_.get('id')}"
                lock = exit_["lockpick"]
                shape_errors = schema_errors(name, "lockpick", lock)
                errors += shape_errors
                if not shape_errors and (exit_.get("kind") != "door" or lock["flag"] not in flags
                                         or exit_.get("locked_if") != {"not_flag": lock["flag"]}):
                    errors.append(f"{name}: Lockpick requires a door gated solely by its declared unlock flag")
    return errors


def scene_content_checks(docs):
    """Cross-check optional authored interactions, per-line speakers and control hints."""
    errors = []
    for rel, kind, data in docs:
        if kind == "dialogue":
            for node_id, node in data.get("nodes", {}).items():
                for line in node.get("lines", []):
                    where = f"{rel}: node {node_id}"
                    errors += schema_errors(where, "dialogue_line", line)
                    if isinstance(line, dict) and line.get("speaker") not in data.get("speakers", {}) and line.get("speaker") not in SYSTEM_SPEAKERS:
                        errors.append(f"{where}: line speaker {line.get('speaker')!r} is missing from speakers")
        if kind != "level":
            continue
        player = data.get("player", {})
        for hint in player.get("control_hints", []):
            where = f"{rel}: control hint"
            invalid = schema_errors(where, "control_hint", hint)
            errors += invalid
            if not invalid and not set(hint["actions"]) <= set(player.get("disabled", [])):
                errors.append(f"{where}: each action must be disabled")
        rooms = {room.get("id"): room for room in data.get("rooms", [])}
        for room in rooms.values():
            for entry in room.get("interactions", []):
                where = f"{rel}: room {room.get('id')}: interaction"
                invalid = schema_errors(where, "room_interaction", entry)
                errors += invalid
                if invalid or entry["kind"] == "note":
                    continue
                for destination in entry.get("destinations", [entry]):
                    target = rooms.get(destination["to_room"], {})
                    if destination["to_spawn"] not in target.get("spawns", {}):
                        errors.append(f"{where}: unknown destination {destination['to_room']}/{destination['to_spawn']}")
    return errors


def hero_seating_checks(docs):
    """A dialogue seat must resolve to real furniture, frames and a dialogue node."""
    errors = []
    dialogues = {data["id"]: data for _, kind, data in docs if kind == "dialogue"}
    atlas_meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    for rel, kind, data in docs:
        if kind != "level":
            continue
        for room in data.get("rooms", []):
            seat = room.get("hero_seating")
            if seat is None:
                continue
            where = f"{rel}: room {room.get('id')}: hero_seating"
            invalid = schema_errors(where, "room_hero_seating", seat)
            errors += invalid
            if invalid:
                continue
            if seat["character"] not in data.get("player", {}).get("party", []):
                errors.append(f"{where}: character must belong to the level party")
            if seat["start_node"] not in dialogues.get(seat["dialogue"], {}).get("nodes", {}):
                errors.append(f"{where}: unknown dialogue/start_node")
            if not any(p.get("id") == seat["booth"] for p in room.get("props", [])):
                errors.append(f"{where}: unknown booth prop")
            atlas = atlas_meta.get(seat["atlas"], {})
            if not atlas.get("seating") or not atlas.get("anims", {}).get("idle"):
                errors.append(f"{where}: atlas needs seating metadata and idle frames")
    return errors


def cinematic_checks(docs):
    """Cinematics (design/rules/cinematics.md) and dialogue portrait expressions: every reference must resolve.

    Errors: unknown room/dialogue/node/actor/pose/atlas frame, cue keys that name no line, steps naming unknown actors or
    poses. Warnings: zoomed shots in rooms without a camera object, an attached cinematic no dialogue starts, poses that
    are temporary gameplay-frame fallbacks (art_needed), and dialogue expressions the speaker's portraits lack.
    """
    errors, warnings = [], []
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    frames = {k: set(v.get("names", [])) for k, v in meta.items()}
    for v in meta.values():
        for c in v.get("chars", {}):
            frames[c] = set(v.get("names", []))
    port_p = ROOT / "art/atlases/prototype/portraits.json"
    portraits = json.loads(port_p.read_text(encoding="utf-8")).get("chars", {}) if port_p.exists() else {}
    dialogues = {d["id"]: d for _, k, d in docs if k == "dialogue"}
    levels = {Path(rel).parent: d for rel, k, d in docs if k == "level"}
    starters = {}
    for rel, kind, data in docs:
        for path, k, v in walk(data):
            if k == "cinematic" and isinstance(v, str):
                starters.setdefault(v, []).append(str(rel))
        if kind == "dialogue":
            spk = data.get("speakers", {})
            for nid, node in data.get("nodes", {}).items():
                for line in node.get("lines", []):
                    s_id = line.get("speaker") if isinstance(line, dict) else node.get("speaker")
                    expr = (line.get("expression") if isinstance(line, dict) else None) or node.get("expression")
                    char = (spk.get(s_id) or {}).get("character", s_id)
                    if expr and expr not in portraits.get(char, {}):
                        warnings.append(f"{rel}: node {nid}: expression {expr!r} has no {char} portrait (shows neutral or none)")
    for rel, kind, J in docs:
        if kind != "cinematic":
            continue
        where = f"{rel}"
        level = levels.get(Path(rel).parent.parent)
        room = next((r for r in (level or {}).get("rooms", []) if r.get("id") == J.get("room")), None)
        if room is None:
            errors.append(f"{where}: room {J.get('room')!r} is not a room of this level")
            continue
        dlg = dialogues.get(J.get("dialogue")) if J.get("dialogue") else None
        if J.get("dialogue") and dlg is None:
            errors.append(f"{where}: unknown dialogue {J['dialogue']!r}")
        nodes = (dlg or {}).get("nodes", {})
        if J.get("start_node") and J["start_node"] not in nodes:
            errors.append(f"{where}: start_node {J['start_node']!r} is not a node")
        if J.get("id") not in starters:
            warnings.append(f"{where}: nothing starts this cinematic (npc 'cinematic' or effect {{'cinematic': id}})")
        if J.get("attach") and not J.get("dialogue"):
            errors.append(f"{where}: attach needs the dialogue it attaches to")
        npcs = {n.get("id") for n in room.get("npcs", [])} | travellers(ROOT / Path(where).parts[0] / Path(where).parts[1] / Path(where).parts[2])
        actors = J.get("actors", {})
        for aid, a in actors.items():
            if a.get("ref") == "npc" and a.get("npc") not in npcs:
                errors.append(f"{where}: actor {aid}: npc {a.get('npc')!r} is not in room {room['id']}")
        poses = J.get("poses", {})
        for pid, P in poses.items():
            missing = [f for f in P.get("frames", []) if f not in frames.get(P.get("atlas"), set())]
            if P.get("atlas") not in frames:
                errors.append(f"{where}: pose {pid}: unknown atlas {P.get('atlas')!r}")
            elif len(meta.get(P["atlas"], {}).get("chars") or {}) and P["atlas"] not in {c for m in meta.values() for c in (m.get("chars") or {})}:
                errors.append(f"{where}: pose {pid}: {P['atlas']!r} is a cast's file; name the character on it ({(P.get('frames') or ['?'])[0].split('__')[0]!r}), or the pose is never drawn")
            elif missing:
                errors.append(f"{where}: pose {pid}: atlas {P['atlas']} has no frame(s) {', '.join(missing)}")
            if P.get("art_needed"):
                warnings.append(f"{where}: pose {pid} is a gameplay-frame fallback; art needed: {P['art_needed']}")
        room_zoom = (room.get("camera") or {}).get("zoom") if isinstance(room.get("camera"), dict) else None
        lists = [("intro", J.get("intro", [])), ("outro", J.get("outro", []))] + [(f"cue {k}", v) for k, v in J.get("cues", {}).items()]
        for label, steps in lists:
            for st in steps:
                if not isinstance(st, dict) or len(st) != 1:
                    continue
                (k, v), = st.items()
                if isinstance(v, dict):   # unknown actors/poses (also in nested flow steps): tools/cinefx.py
                    if k == "walk" and actors.get(v.get("actor"), {}).get("ref") != "hero":
                        errors.append(f"{where}: {label}: walk is for the hero actor; use move for others")
                    if k == "shot" and v.get("zoom") and room_zoom is None:
                        warnings.append(f"{where}: {label}: zoomed shot in a room without a camera object")
        for key in J.get("cues", {}):
            nid, _, li = key.partition("#")
            if nid not in nodes:
                errors.append(f"{where}: cue {key!r}: no node {nid!r} in {J.get('dialogue')}")
            elif li and not (li.isdigit() and 1 <= int(li) <= len(nodes[nid].get("lines", []))):
                errors.append(f"{where}: cue {key!r}: node {nid} has {len(nodes[nid].get('lines', []))} line(s)")
    return errors, warnings


def painting_checks(docs):
    errors = []
    for rel, kind, data in docs:
        if kind != "level":
            continue
        for room in data.get("rooms", []):
            where = f"{rel}: room {room.get('id')}"
            painting = room.get("painted")
            if painting is not None:
                invalid = schema_errors(f"{where}: painted", "room_painting", painting)
                errors += invalid
                if not invalid:
                    for layer in [painting, *painting.get("layers", [])]:
                        if not (ROOT / layer["image"]).is_file():
                            errors.append(f"{where}: painted image missing: {layer['image']}")
            for npc in room.get("npcs", []):
                if "clip_below" in npc:
                    clip_where = f"{where}: NPC {npc.get('id')}: clip_below"
                    errors += schema_errors(clip_where, "painted_npc_clip", npc["clip_below"])
                    if painting is None:
                        errors.append(f"{clip_where} requires a painted room")
    return errors


def finished_scene_checks(docs):
    """Nothing waits for a quest step that no longer exists, and no level listed as finished still says "[Placeholder"."""
    from act2.prelude import DRAFTED, FINISHED
    errors, steps = [], {}
    for _, tname, d in docs:
        if tname == "quest":
            steps[d["id"]] = {o["id"] for s in d.get("stages") or [{}] for o in s.get("objectives") or []} | {o["id"] for o in d.get("objectives") or []}
    for f, _, d in docs:
        rel = Path(f).as_posix()
        for path, key, c in walk(d):
            if key == "objective" and isinstance(c, dict) and c.get("quest") in steps and c.get("id") not in steps[c["quest"]]:
                errors.append(f"{rel}:{path}: waits for {c['quest']}/{c.get('id')}, which that quest does not have")
        if any(f"levels/{lv}/" in rel for lv in FINISHED + DRAFTED) and "[Placeholder" in json.dumps(d, ensure_ascii=False):
            errors.append(f"{rel}: placeholder text in a level whose words are written (tools/act2/prelude.py FINISHED, DRAFTED)")
    return errors


def story_flow_checks(docs, by_type, flags):
    """Followers, leads that change inside a level, completion cards that continue, and utilities opened by the story."""
    errors = []
    for rel, tname, data in docs:
        if tname == "character":
            for uid, flag in (data.get("utility_requires") or {}).items():
                if uid not in data.get("utilities", []):
                    errors.append(f"{rel}: utility_requires names {uid!r}, which is not one of the character's utilities")
                if flag not in flags:
                    errors.append(f"{rel}: utility_requires.{uid}: unknown flag {flag!r}")
        if tname != "level" or str(data.get("id", "")).startswith("__"):
            continue
        player, end = data.get("player") or {}, data.get("end") or {}
        for c in player.get("lead_rosters") or {}:
            if c not in by_type["character"]:
                errors.append(f"{rel}: player.lead_rosters: unknown character {c!r}")
        if player.get("lead_rosters") and player.get("roster"):
            errors.append(f"{rel}: a level with player.lead_rosters must not set player.roster (a save made with another lead would come back as the first one)")
        if end.get("next") and end["next"] not in by_type["level"]:
            errors.append(f"{rel}: end.next: unknown level {end['next']!r}")
        if end.get("completes") and end["completes"] not in flags:
            errors.append(f"{rel}: end.completes: unknown flag {end['completes']!r}")
        for room in data.get("rooms", []):
            for npc in room.get("npcs", []):
                if "follow" in npc:
                    where = f"{rel}: room {room.get('id')}: NPC {npc.get('id')}: follow"
                    errors += schema_errors(where, "npc_follow", npc["follow"])
                    if npc.get("dialogue") or npc.get("wander") or npc.get("cinematic"):
                        errors.append(f"{where}: a follower cannot be talked to and cannot wander")
    return errors


def lighting_checks(docs):
    """rooms[].lighting objects: schema fragment + unique source ids + prop bindings that resolve."""
    errors = []
    # "lighting" effects in dialogue / cinematic / event files of a level folder: schema + names in that level's rooms
    by_level = {}
    for rel, tname, data in docs:
        if tname == "level":
            lr = [r["lighting"] for r in data.get("rooms", []) if isinstance(r.get("lighting"), dict)]
            by_level[str(rel).split("/")[2] if str(rel).startswith("content/levels/") else rel] = (
                {k for L in lr for k in (L.get("presets") or {})},
                {q.get("id") for L in lr for key in ("sources", "zones", "emissive") for q in L.get(key, [])})
    for rel, tname, data in docs:
        if tname == "level" or not str(rel).startswith("content/levels/"):
            continue
        pre, ids = by_level.get(str(rel).split("/")[2], (set(), set()))
        for st in effect_steps(data):
            if "lighting" in st and isinstance(st["lighting"], dict):
                v, w = st["lighting"], f"{rel}: lighting"
                errors += schema_errors(w, "lighting_change", v)
                if v.get("preset") and v["preset"] not in pre:
                    errors.append(f"{w}: unknown preset '{v['preset']}' (no room in this level defines it)")
                for k in ("light", "zone", "emissive"):
                    if v.get(k) and v[k] not in ids:
                        errors.append(f"{w}: unknown {k} '{v[k]}'")
    for rel, tname, data in docs:
        if tname != "level":
            continue
        for r in data.get("rooms", []):
            lit, where = r.get("lighting"), f"{rel}: room {r.get('id')}: lighting"
            if lit is None or isinstance(lit, str):
                continue
            errors += schema_errors(where, "room_lighting", lit)
            props = {p.get("id") for p in r.get("props", []) if p.get("id")}
            seen = set()
            for src in lit.get("sources", []) if isinstance(lit, dict) else []:
                sid = src.get("id")
                if sid in seen:
                    errors.append(f"{where}: duplicate source id '{sid}'")
                seen.add(sid)
                if src.get("prop") and src["prop"] not in props:
                    errors.append(f"{where}: source '{sid}' -> unknown prop id '{src['prop']}' (give the prop an \"id\")")
            # LightFX (2026-12-16): attachments, emissives, zones, emitters, presets, dialogue presets
            npcs = {n.get("id") for n in r.get("npcs", []) if n.get("id")}
            enemies = {e.get("id") for e in r.get("enemies", []) if isinstance(e, dict) and e.get("id")}
            def ref_ok(o, what):
                errs = []
                if o.get("prop") and o["prop"] not in props:
                    errs.append(f"{where}: {what} -> unknown prop id '{o['prop']}'")
                a = o.get("attach")
                if isinstance(a, str) and ":" in a:
                    k, i = a.split(":", 1)
                    pool = {"npc": npcs, "prop": props, "enemy": enemies}.get(k, set())
                    if i not in pool and not (k == "enemy" and not enemies):
                        errs.append(f"{where}: {what} -> attach '{a}' names no {k} in this room")
                return errs
            if not isinstance(lit, dict):
                continue
            for src in lit.get("sources", []):
                errors += ref_ok(src, f"source '{src.get('id')}'") if src.get("attach") else []
            ids = {"lights": {q.get("id") for q in lit.get("sources", [])}, "zones": set(), "emissives": set()}
            for key, what in (("emissive", "emissives"), ("zones", "zones")):
                seen = set()
                for o in lit.get(key, []):
                    if o.get("id") in seen:
                        errors.append(f"{where}: duplicate {key} id '{o.get('id')}'")
                    seen.add(o.get("id"))
                    errors += ref_ok(o, f"{key} '{o.get('id')}'")
                    if key == "zones" and not o.get("global") and not (o.get("at") or o.get("prop") or o.get("attach")):
                        errors.append(f"{where}: zone '{o.get('id')}' needs at, prop, attach or global")
                ids[what] = seen
            for e in (lit.get("atmosphere") or {}).get("embers", []):
                errors += ref_ok(e, "ember emitter")
            presets = lit.get("presets") or {}
            for pid, pr in presets.items():
                for key in ("lights", "zones", "emissives"):
                    for i in (pr.get(key) or {}):
                        if i not in ids[key]:
                            errors.append(f"{where}: preset '{pid}' -> unknown {key[:-1]} '{i}'")
            for tree, want in (lit.get("during_dialogue") or {}).items():
                if tree == "release_t":
                    continue
                pid = want if isinstance(want, str) else (want or {}).get("preset")
                if pid not in presets:
                    errors.append(f"{where}: during_dialogue '{tree}' -> unknown preset '{pid}'")
            sh = lit.get("shadows") or {}
            for q in sh.get("props", []):
                if q.get("prop") not in props:
                    errors.append(f"{where}: shadows.props -> unknown prop id '{q.get('prop')}'")
        lit_rooms = [r["lighting"] for r in data.get("rooms", []) if isinstance(r.get("lighting"), dict)]
        all_presets = {k for L in lit_rooms for k in (L.get("presets") or {})}
        all_ids = {q.get("id") for L in lit_rooms for key in ("sources", "zones", "emissive") for q in L.get(key, [])}
        for st in effect_steps(data):
            if "lighting" in st and isinstance(st["lighting"], dict):
                v, w = st["lighting"], f"{rel}: lighting effect"
                errors += schema_errors(w, "lighting_change", v)
                if v.get("preset") and v["preset"] not in all_presets:
                    errors.append(f"{w}: unknown preset '{v['preset']}' (no room in this level defines it)")
                for k in ("light", "zone", "emissive"):
                    if v.get(k) and v[k] not in all_ids:
                        errors.append(f"{w}: unknown {k} '{v[k]}'")
        ids = [p.get("id") for r in data.get("rooms", []) for p in r.get("props", []) if p.get("id")]
        for d in {i for i in ids if ids.count(i) > 1}:
            errors.append(f"{rel}: prop id '{d}' used more than once")
    return errors


FX_PERCEPTION = ("perception", "perception_clear", "intrusion", "fade", "background_speed")


def effect_steps(obj):
    """Every single-key effect/script step dict anywhere inside obj (rooms, triggers, dialogue nodes, scripts)."""
    if isinstance(obj, dict):
        if len(obj) == 1:
            yield obj
        for k, v in obj.items():
            if not k.startswith("_"):
                yield from effect_steps(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from effect_steps(v)


def motion_perception_checks(docs):
    """Animated background layers (rooms[].background_motion, background entries with "motion" or "placeholder"),
    perception presentation data, level "perception" and the perception/scenery effects."""
    errors, warnings = [], []
    frames = set()
    for name in ("interior_kit", "level4_kit", "level5_kit", "level5_fx", "haven_kit", "haven_env", "haven_dock_kit", "level6_records", "hospital_escape_kit", "machine_room_kit", "fog_atlas"):
        f = ROOT / "art" / "atlases" / "prototype" / f"{name}.json"
        if f.exists():
            frames |= set(json.loads(f.read_text(encoding="utf-8")).get("frames", {}))
    for f in sorted((ROOT / "art" / "atlases" / "prototype").glob("*.json")):   # kits from tools/build_board_atlas.py
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("format") == "shadows2d.kit_atlas/1":
            frames |= set(d.get("frames", {}))
    pres = [d for _, t, d in docs if t == "presentation"]
    lib = pres[0] if pres else {}
    rules = next((d for _, t, d in docs if t == "rules"), {})
    states = {st.get("id") for st in (rules.get("sanity") or {}).get("states", [])}
    for rel, tname, data in docs:
        if tname != "presentation":
            continue
        for k in (data.get("profiles") or {}):
            if states and k not in states:
                errors.append(f"{rel}: profile '{k}' is not a Sanity state in mechanics.rules.json ({', '.join(sorted(states))})")
    if len(pres) > 1:
        errors.append("more than one perception presentation file (one master: content/rules/perception.presentation.json)")
    for rel, tname, data in docs:
        if tname != "level":
            continue
        lp = data.get("perception")
        if lp is not None:
            errors += schema_errors(f"{rel}: perception", "level_perception", lp)
        cues = set((lib.get("cues") or {})) | set(((lp or {}).get("cues") or {}))
        npcs = {n.get("id") for r in data.get("rooms", []) for n in r.get("npcs", [])}
        for r in data.get("rooms", []):
            where = f"{rel}: room {r.get('id')}"
            bm = r.get("background_motion")
            if bm is not None:
                errors += schema_errors(f"{where}: background_motion", "room_background_motion", bm)
            masks = set((bm or {}).get("masks") or {})
            moving = False
            for i, e in enumerate(r.get("background", [])):
                w2 = f"{where}: background[{i}]"
                ph = e.get("placeholder")
                if ph is not None:
                    errors += schema_errors(f"{w2}: placeholder", "placeholder", ph)
                    if isinstance(ph, dict) and ph.get("kind") == "frames" and ph.get("mask") not in masks:
                        errors.append(f"{w2}: frames placeholder -> unknown mask '{ph.get('mask')}'")
                m = e.get("motion")
                if m is None:
                    continue
                moving = True
                errors += schema_errors(f"{w2}: motion", "background_layer_motion", m)
                if not isinstance(m, dict):
                    continue
                if m.get("mask") is not None and m["mask"] not in masks:
                    errors.append(f"{w2}: motion mask '{m['mask']}' not in background_motion.masks")
                size = e.get("size")
                if ph is not None:
                    if not (isinstance(size, dict) and all(isinstance(size.get(k), (int, float)) and size[k] > 0 for k in ("w", "h"))):
                        errors.append(f"{w2}: animated placeholder needs a positive size {{w, h}}")
                elif not e.get("sprite"):
                    errors.append(f"{w2}: animated layer needs a sprite or a placeholder")
                elif frames and e["sprite"] not in frames:
                    errors.append(f"{w2}: sprite '{e['sprite']}' not in any prototype atlas")
            fog = r.get("fog")
            if fog is not None:
                errors += schema_errors(f"{where}: fog", "room_fog", fog)
                for j, L in enumerate((fog or {}).get("layers", []) if isinstance(fog, dict) else []):
                    if isinstance(L, dict) and frames and L.get("sprite") not in frames:
                        errors.append(f"{where}: fog.layers[{j}]: sprite '{L.get('sprite')}' not in any prototype atlas")
            if bm is not None and not moving:
                warnings.append(f"{where}: background_motion without any animated layer (no effect)")
            if moving and (r.get("style") or {}).get("d") != "kit":
                warnings.append(f"{where}: animated layers are drawn by kit rooms only (set style.d = \"kit\")")
        for st in effect_steps(data):
            (k, v), = st.items()
            if k not in FX_PERCEPTION:
                continue
            where = f"{rel}: effect {k}"
            o = {"cue": v} if isinstance(v, str) else v if isinstance(v, dict) else {}
            if k == "perception":
                if o.get("cue") not in cues:
                    errors.append(f"{where}: unknown cue '{o.get('cue')}'")
                if not 0 <= o.get("intensity", 1) <= 1:
                    errors.append(f"{where}: intensity must be 0..1")
                if o.get("duration", 0) < 0:
                    errors.append(f"{where}: duration must be >= 0")
                if o.get("scope", "script") not in ("script", "room", "scene"):
                    errors.append(f"{where}: scope must be script, room or scene")
            elif k == "perception_clear":
                if isinstance(v, str) and v != "all" and v not in cues:
                    errors.append(f"{where}: unknown cue '{v}'")
                if isinstance(v, dict) and v.get("cue") and v["cue"] not in cues:
                    errors.append(f"{where}: unknown cue '{v['cue']}'")
            elif k == "intrusion":
                errors += schema_errors(where, "intrusion", o)
                if o.get("npc") and o["npc"] not in npcs:
                    errors.append(f"{where}: unknown npc '{o['npc']}' in this level")
            elif k == "fade":
                to, d = (v, 0) if isinstance(v, (int, float)) else (o.get("to", 1), o.get("duration", 0))
                if not (isinstance(to, (int, float)) and 0 <= to <= 1) or not (isinstance(d, (int, float)) and d >= 0):
                    errors.append(f"{where}: needs to 0..1 and duration >= 0")
            elif k == "background_speed":
                tg = v if isinstance(v, (int, float)) else o.get("target")
                d = o.get("duration", 0)
                if not (isinstance(tg, (int, float)) and abs(tg) <= 100000) or not (isinstance(d, (int, float)) and 0 <= d <= 600):
                    errors.append(f"{where}: needs a finite target (JSON px/s) and duration 0..600 s")
                if not any(any(e.get("motion") for e in r.get("background", [])) for r in data.get("rooms", [])):
                    warnings.append(f"{where}: no room in this level has animated layers (no effect)")
    return errors, warnings


def charfx_checks():
    """Costumes, semantic actions, paired actions, attachments (tools/charfx.py check)."""
    try:
        import charfx
    except ImportError as e:   # pragma: no cover
        return [f"tools/charfx.py: {e}"], []
    if not (C / "costumes").exists():
        return [], []
    return charfx.check()


def kit_checks(docs):
    """Interior kit rooms: sprites must exist in their atlas, on_top parents and state sprites must resolve."""
    errors = []
    frames = {}
    for name in ("interior_kit", "level4_kit", "level5_kit", "level5_fx", "haven_kit", "haven_env", "haven_dock_kit", "level6_records", "hospital_escape_kit", "machine_room_kit", "fog_atlas"):
        f = ROOT / "art" / "atlases" / "prototype" / f"{name}.json"
        if f.exists():
            frames[name + "_atlas"] = set(json.loads(f.read_text(encoding="utf-8")).get("frames", {}))
    # kits built by tools/build_board_atlas.py (format shadows2d.kit_atlas/1). The engine merges every kit into one frame
    # table by id, so a later kit can take over an older kit's frame id (alex_bedroom_hd over interior_kit).
    any_kit = set()
    for f in sorted((ROOT / "art" / "atlases" / "prototype").glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("format") == "shadows2d.kit_atlas/1":
            frames[f.stem + "_atlas"] = set(d.get("frames", {}))
            any_kit |= frames[f.stem + "_atlas"]
    for rel, tname, data in docs:
        if tname != "level":
            continue
        for r in data.get("rooms", []):
            where = f"{rel}: room {r.get('id')}"
            ids = {p.get("id") for p in r.get("props", []) if p.get("id")}
            for e in r.get("background", []) + r.get("props", []):
                atl = e.get("atlas")
                if atl in frames and (atl in ("interior_kit_atlas", "level4_kit_atlas", "level5_kit_atlas", "haven_dock_kit_atlas", "level6_records_atlas") or atl[:-6] + ".json" in {p.name for p in (ROOT / "art/atlases/prototype").glob("*.json")} and atl[:-6] not in ("haven_kit", "haven_env")):  # atlas absent (e.g. a content-only copy): nothing to check against
                    for spr in [e.get("sprite")] + [st.get("sprite") for st in e.get("states", [])]:
                        if spr and spr not in frames.get(atl, set()) and spr not in any_kit:
                            errors.append(f"{where}: sprite '{spr}' not in {atl}")
                top = e.get("on_top")
                if top and top.get("of") not in ids:
                    errors.append(f"{where}: prop '{e.get('id')}' on_top unknown prop '{top.get('of')}'")
    return errors


def status_report(docs):
    rows = defaultdict(list)
    for rel, tn, d in docs:
        if "status" in d:
            rows[d["status"]].append(d["id"])
        for path, k, v in walk(d):
            if k == "status" and path.count("/") > 1 and isinstance(v, str):
                rows[v].append(f"{d['id']}{path.rsplit('/', 1)[0]}")
            if k == "open_values":
                for key in v:
                    rows["placeholder (open)"].append(f"{d['id']}{path.rsplit('/', 1)[0]}.{key}")
    print("Status of v4 data:")
    for k in ["locked", "draft", "partial", "candidate", "open", "placeholder (open)"]:
        if rows.get(k):
            print(f"  {k:<19} {len(rows[k]):>3}  " + ", ".join(sorted(rows[k])[:60]))


def utility_checks(docs, dialogues):
    errors = []
    items = {d["id"] for _, kind, d in docs if kind == "item"}
    arcane = next((d for _, kind, d in docs if kind == "utility" and d["id"] == "arcane"), {})
    glyphs = {g["id"] for g in arcane.get("glyphs", [])}
    for rel, kind, data in docs:
        if kind != "level":
            continue
        for room in data.get("rooms", []):
            targets = {s.get("id") for en in room.get("encounters", [])
                       for wave in en.get("waves", []) for s in wave.get("spawns", [])}
            for group, fields in (("props", ("telekinesis", "strength", "repair", "arcane", "steal", "sketch")), ("npcs", ("telepathy", "charm", "steal"))):
                for entry in room.get(group, []):
                    if group == "props" and "examine" in entry and not isinstance(entry["examine"], str):
                        errors.append(f"{rel}: {room.get('id')}/{entry.get('id')}: examine must be text")
                    for field in fields:
                        if field not in entry:
                            continue
                        where = f"{rel}: {room.get('id')}/{entry.get('id')}/{field}"
                        prefix = "prop" if group == "props" else "npc"
                        shape = schema_errors(where, prefix + "_" + field, entry[field])
                        errors += shape
                        if shape:
                            continue
                        if not entry.get("id"):
                            errors.append(f"{where}: utility targets require stable ids")
                        if field == "telekinesis":
                            if "telekinesis" not in entry.get("tags", []):
                                errors.append(f"{where}: missing telekinesis tag")
                            target = entry[field].get("target")
                            if entry[field].get("placement"):
                                anchors = {p.get("id") for p in room.get("props", []) if p.get("id") != entry.get("id") and p.get("id") and not p.get("solid")}
                                if not target or target not in anchors:
                                    errors.append(f"{where}: placement requires a distinct non-solid room prop target")
                                if entry.get("solid"):
                                    errors.append(f"{where}: placement source must be non-solid")
                            elif target and target not in targets:
                                errors.append(f"{where}: unknown encounter target '{target}'")
                        if field in ("telepathy", "charm") and entry[field]["dialogue"] not in dialogues:
                            errors.append(f"{where}: unknown utility dialogue")
                        cfg = entry[field]
                        if field == "steal" and cfg["item"] not in items:
                            errors.append(f"{where}: unknown steal item")
                        if field == "repair":
                            count, cols = len(cfg["cells"]), cfg["cols"]
                            if count % cols or count // cols > 4:
                                errors.append(f"{where}: circuit must be a rectangular grid of at most four rows")
                            if cfg["source"] >= count or cfg["sink"] >= count:
                                errors.append(f"{where}: circuit endpoint out of range")
                            elif cfg["source"] % cols != 0 or cfg["sink"] % cols != cols - 1:
                                errors.append(f"{where}: source must be on left edge and sink on right edge")
                        if field == "arcane":
                            slots, solution = cfg.get("slots"), cfg.get("solution")
                            if (slots is None) != (solution is None):
                                errors.append(f"{where}: glyph slots and solution must be supplied together")
                            elif slots is not None:
                                if len(slots) != len(solution):
                                    errors.append(f"{where}: glyph solution length must match slots")
                                if any(g is not None and g not in glyphs for g in slots) or any(g not in glyphs for g in solution):
                                    errors.append(f"{where}: unknown glyph symbol")
                                if any(g is not None and g != v for g, v in zip(slots, solution)):
                                    errors.append(f"{where}: solution changes a fixed glyph")
    return errors


_TRAVEL = {}


def travellers(level_dir):
    """People of a level who follow the hero from room to room (effect follower add, transitions): a scene may use them in any room."""
    if level_dir not in _TRAVEL:
        found = set()

        def look(v):
            if isinstance(v, dict):
                F = v.get("follower")
                if isinstance(F, dict) and F.get("add") and F.get("transitions"):
                    found.add(F["add"])
                for q in v.values():
                    look(q)
            elif isinstance(v, list):
                for q in v:
                    look(q)
        for f in level_dir.rglob("*.json"):
            try:
                look(json.loads(f.read_text(encoding="utf-8")))
            except ValueError:
                pass
        _TRAVEL[level_dir] = found
    return _TRAVEL[level_dir]


def main():
    strict = "--strict" in sys.argv
    errors, warnings = [], []
    ids = {}
    by_type = defaultdict(set)
    docs = []

    for p in sorted(C.rglob("*.json")):
        rel = p.relative_to(ROOT)
        if p.name.startswith("_") or p.name in ("flags.json", "props.json", "generated_ledger.json"):
            continue
        parts = p.name.split(".")
        if len(parts) < 3 or parts[-2] not in TYPES:
            warnings.append(f"{rel}: name should be <id>.<type>.json (types: {', '.join(TYPES)})")
            continue
        tname, required = TYPES[parts[-2]]
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: invalid JSON ({e})")
            continue
        fid = data.get("id")
        if fid != parts[0]:
            errors.append(f"{rel}: id '{fid}' doesn't match file name '{parts[0]}'")
        if fid in ids:
            errors.append(f"{rel}: id '{fid}' already used by {ids[fid]}")
        ids[fid] = rel
        by_type[tname].add(fid)
        for f in required:
            if f not in data:
                errors.append(f"{rel}: missing required field '{f}'")
        errors += schema_errors(rel, parts[-2], data)
        docs.append((rel, tname, data))
        for alias in data.get("speaker_aliases", []):
            by_type["speaker_alias"].add(alias)

    for p in sorted(C.rglob("*.scene.txt")):
        if not p.name.startswith("_"):
            by_type["scene"].add(p.name.split(".")[0])

    flags = load_flags()
    speakers = by_type["character"] | by_type["npc"] | by_type.pop("speaker_alias", set()) | SYSTEM_SPEAKERS
    known = {"flag": flags, "item": by_type["item"], "enemy": by_type["enemy"],
             "dialogue": by_type["dialogue"], "speaker": speakers, "ability": by_type["ability"],
             "character": by_type["character"], "level": by_type["level"],
             "person": by_type["character"] | by_type["npc"] | SYSTEM_SPEAKERS | cast_actors(), "cinematic": by_type["cinematic"]}

    errors += v4_checks(docs, by_type, flags)
    errors += utility_checks(docs, by_type["dialogue"])
    ce, cw = camera_checks(docs)
    ce += visual_scale_checks(docs)
    ce += lighting_checks(docs)
    ce += painting_checks(docs)
    ce += finished_scene_checks(docs)
    ce += story_flow_checks(docs, by_type, flags)
    ce += scene_content_checks(docs)
    ce += hero_seating_checks(docs)
    ce += infiltration_checks(docs, flags)
    ce += kit_checks(docs)
    fe, fw = charfx_checks()
    ce += fe
    cw += fw
    ce += ai_checks(docs)
    import act2fx
    ce += act2fx.check_all(docs)
    import audiofx
    ae, aw = audiofx.check()
    ce += ae
    cw += aw
    # authoring cinematics (timelines, templates, staging, markers) are checked as the engine receives them
    try:
        import cinefx
        cctx = cinefx.Ctx()
        cdocs = [(rel, kind, cinefx.compile_cinematic(d, cctx, str(rel), [])[0] if kind == "cinematic" else d) for rel, kind, d in docs]
    except Exception as e:   # pragma: no cover
        cctx, cdocs = None, docs
        errors.append(f"tools/cinefx.py: {e}")
    ke, kw = cinematic_checks(cdocs)
    if cctx is not None:
        for f in cinefx.check_all(cctx):
            line = f"{f['where']}: [{f['code']}] {f['msg']}" + (" (heuristic)" if f.get("heuristic") else "")
            (ke if f["severity"] == "error" else kw).append(line)
    ce += ke
    cw += kw
    # narrative (Phase 6A; design/rules/narrative.md): dialogue graph rules beyond the reference check (loops with no
    # exit, unknown effect/condition keys, unresolved cinematic/event/dialogue/quest references) and the flag index
    try:
        import narrcore
        import dialoguefx
        import flagindex
        nctx = narrcore.Ctx()
        for f in dialoguefx.check_all(nctx):
            if f["severity"] == "error":
                ce.append(f"{f['where']}: [{f['code']}] {f['msg']}")
        import questfx
        for f in questfx.check_all(nctx):
            if f["severity"] == "error":
                ce.append(f"{f['where']}: [{f['code']}] {f['msg']}")
        import worldfx
        for f in worldfx.check_all(nctx):
            if f["severity"] == "error":
                ce.append(f"{f['where']}: [{f['code']}] {f['msg']}")
        for f in flagindex.Index(nctx).findings():
            if f["severity"] == "error":
                ce.append(f"flags: {f['where']}: [{f['code']}] {f['msg']}")
    except Exception as e:   # pragma: no cover
        errors.append(f"tools/dialoguefx.py / questfx.py / flagindex.py: {e}")
    me, mw = motion_perception_checks(docs)
    errors += ce + me
    warnings += cw + mw
    if "--status" in sys.argv:
        status_report(docs)

    missing = defaultdict(set)
    todos = []
    for rel, tname, data in docs:
        local_speakers = set(data.get("speakers", {}).keys()) if isinstance(data.get("speakers"), dict) else set()
        node_ids = set(data.get("nodes", {}).keys()) if tname == "dialogue" and isinstance(data.get("nodes"), dict) else set()
        for path, k, v in walk(data):
            if isinstance(v, str) and "TODO" in v:
                todos.append(f"{rel}{path}")
            if k in REF_KEYS and isinstance(v, str):
                kind = REF_KEYS[k]
                if v.startswith("todo") or v in known[kind] or (kind == "speaker" and v in local_speakers):
                    continue
                missing[(kind, v)].add(str(rel))
            if tname == "dialogue" and k == "next" and isinstance(v, str):
                if v not in node_ids and v not in SPECIAL_NODES:
                    errors.append(f"{rel}{path}: next -> unknown node '{v}'")

    for (kind, v), where in sorted(missing.items()):
        msg = f"unknown {kind} '{v}' (used in {', '.join(sorted(where))})"
        (errors if strict else warnings).append(msg)

    print(f"Checked {len(docs)} files: " + ", ".join(f"{len(v)} {k}" for k, v in sorted(by_type.items())))
    print(f"Flags declared: {len(flags)}")
    for w in warnings:
        print("  warn :", w)
    if todos:
        print(f"  todo : {len(todos)} TODO values left (run with --todos to list)")
        if "--todos" in sys.argv:
            for t in todos:
                print("         ", t)
    for e in errors:
        print("  ERROR:", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

