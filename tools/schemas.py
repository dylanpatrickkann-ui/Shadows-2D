"""JSON Schemas for the data formats owned by this repo (mechanics spec v4).

Used by validate.py and written to build/schemas/ by build_registry.py (for the gpt-pack).
The base level, dialogue and artreq v1 schemas live in the existing gpt-pack.
Optional level extensions are validated here as fragments (camera, lighting, utilities, etc.).

Status vocabulary (spec v4 §0): locked | draft | open | candidate | partial.
"open_values" lists keys whose current value is a prototype placeholder for an OPEN question.
"""

STATUS = {"enum": ["locked", "draft", "open", "candidate", "partial"]}
ID = {"type": "string", "pattern": "^[a-z][a-z0-9_]*$"}
IDS = {"type": "array", "items": ID, "uniqueItems": True}
NUM = {"type": "number"}
OPEN_VALUES = {"type": "array", "items": {"type": "string"}}
GRADE = {"enum": ["S", "A", "B", "C", "D"]}
STAT = {"type": "object", "required": ["base", "grade"], "properties": {"base": NUM, "grade": GRADE}}
ATTRS = ["strength", "agility", "vigor", "dexterity", "resilience"]


def obj(required, props, extra=True):
    return {"type": "object", "required": required, "properties": props, "additionalProperties": extra}


CHARACTER = obj(
    ["id", "name", "class", "base", "stats", "melee_multiplier", "trees", "utilities", "sprites"],
    {
        "id": ID, "name": {"type": "string"}, "speaker_id": ID,
        "class": {"enum": ["warlock", "wizard", "engineer", "chainer"]},
        "resource": {"type": "string"},
        "base": obj(["hp", "attack", "armor"], {"hp": NUM, "attack": NUM, "armor": NUM}),
        "stats": obj(ATTRS, {a: STAT for a in ATTRS}, extra=False),
        "melee_multiplier": NUM, "dash_multiplier": NUM, "max_sanity": NUM, "max_mana": NUM,
        "trees": {**IDS, "minItems": 3, "maxItems": 3},
        "utilities": {**IDS, "minItems": 1, "maxItems": 2},
        "spares": {"type": "array", "items": {"enum": ["human"]}},   # kinds of enemy this character does not kill (Godot: combat.gd spares)
        "spares_unless": IDS,   # his Arts that do kill while they are on
        "art_requires_flag": ID, "story_grants": {"type": "array"},
        "utility_requires": {"type": "object", "additionalProperties": ID},   # innate utility -> story flag that opens it (GDD §6, G1)
        "abilities": {"type": "array"},
    },
)

ABILITY = obj(
    ["id", "name", "owner", "tier", "cost", "kind", "tree_family", "status"],
    {
        "id": ID, "name": {"type": "string"},
        "owner": {"anyOf": [ID, IDS]},
        "tier": {"type": "integer", "minimum": 0, "maximum": 4},
        "kind": {"enum": ["active", "passive", "toggle", "modifier", "utility", "basic", "foundation"]},
        "tree_family": ID, "status": STATUS,
        "cost": {"type": "object"},
        "cooldown_s": NUM, "cast_s": NUM, "active_s": NUM, "recovery_s": NUM,
        "modifies": ID, "modifiers": IDS, "prerequisites": IDS,
        "hit": {"type": "object"}, "changes": {"type": "object"},
        "on_kill": {"type": "object"}, "periodic": {"type": "object"}, "predict": {"type": "object"},
        "unlock": {"type": "object"}, "open_values": OPEN_VALUES,
        # Book One reviewed combat (design/rules/combat.md "Arts"): shared primitives the engine runner reads.
        "acquisition": {"enum": ["grant", "art_choice"]},
        "delivery": {"enum": ["strike", "projectile", "beam", "channel", "zone", "lunge", "pull", "parry", "teleport",
                              "time_stop", "barrier", "restrain", "field", "shield", "reflect", "decoy", "dispel", "prism"]},
        "exclusive": ID, "tags": IDS, "cooldown_starts": {"enum": ["on_cast", "on_thaw"]}, "interval_s": NUM,
        "passive": {"type": "object"}, "art": {"type": "object"},
    },
)

TREE = obj(
    ["id", "name", "owner", "family", "status", "nodes"],
    {"id": ID, "name": {"type": "string"}, "owner": ID, "family": ID, "variant": ID, "status": STATUS,
     "nodes_status": STATUS, "nodes": IDS, "intent": {"type": "string"}},
)

UTILITY = obj(["id", "name", "owners", "status", "intent"],
              {"id": ID, "name": {"type": "string"}, "owners": IDS, "status": STATUS, "intent": {"type": "string"},
               "handler_status": STATUS, "tuning": {"type": "object"},
               "glyphs": {"type": "array", "items": obj(["id", "name", "meaning"],
                   {"id": ID, "name": {"type": "string"}, "meaning": {"type": "string"}}, extra=False)}})

# Optional authored utility fragments on level props/NPCs. Tuning stays in utility masters.
PROP_TELEKINESIS = obj([], {"target": ID, "placement": {"type": "boolean"}, "effects": {"type": "array"},
                            "activate": {"type": "boolean"}, "repeat": {"type": "boolean"}, "stagger_s": {"type": "number", "minimum": 0}}, extra=False)
PROP_SKETCH = obj(["construct"], {"construct": {"enum": ["platform", "bridge", "steps", "tool", "key", "weight", "part"]},
    "requires": ID, "required": {"type": "boolean"}, "effects": {"type": "array"}}, extra=False)
PROP_STRENGTH = obj(["mode"], {"mode": {"enum": ["push", "mash"]},
    "mash_presses": {"type": "integer", "minimum": 1}, "effects": {"type": "array"}}, extra=False)
NPC_TELEPATHY = obj(["dialogue"], {"dialogue": ID,
    "window_fraction": {"type": "number", "exclusiveMinimum": 0, "maximum": 1},
    "memory": ID, "effects": {"type": "array"}}, extra=False)
NPC_CHARM = obj(["dialogue", "difficulty"], {"dialogue": ID,
    "difficulty": {"type": "integer", "minimum": 2, "maximum": 6},
    "label": {"type": "string"}, "effects": {"type": "array"}}, extra=False)

STEAL_TARGET = obj(["item"], {"item": ID, "effects": {"type": "array"}}, extra=False)
CIRCUIT_CELL = obj(["mask"], {"mask": {"type": "integer", "minimum": 1, "maximum": 15},
    "rotation": {"type": "integer", "minimum": 0, "maximum": 3}, "fixed": {"type": "boolean"}}, extra=False)
PROP_REPAIR = obj(["cols", "source", "sink", "cells"], {
    "cols": {"type": "integer", "minimum": 1, "maximum": 4},
    "source": {"type": "integer", "minimum": 0}, "sink": {"type": "integer", "minimum": 0},
    "cells": {"type": "array", "minItems": 1, "maxItems": 16, "items": CIRCUIT_CELL},
    "description": {"type": "string", "maxLength": 240}, "effects": {"type": "array"}}, extra=False)
PROP_ARCANE = obj(["interpretation"], {
    "interpretation": {"type": "string", "minLength": 1, "maxLength": 300},
    "clues": {"type": "array", "maxItems": 3, "items": {"type": "string", "maxLength": 160}},
    "slots": {"type": "array", "minItems": 1, "maxItems": 4, "items": {"anyOf": [ID, {"type": "null"}]}},
    "solution": {"type": "array", "minItems": 1, "maxItems": 4, "items": ID},
    "effects": {"type": "array"}}, extra=False)

CLASS = obj(["id", "resource", "status", "mind_choice"],
            {"id": ID, "resource": {"enum": ["sanity", "mana", "ammo", "cooldowns"]}, "status": STATUS,
             "in_game_name": {"type": "null"},
             "mind_choice": {"type": "object", "propertyNames": {"enum": ATTRS}, "additionalProperties": NUM},
             "resilience": {"type": "object"}, "art_requires_unlock": {"type": "boolean"}})

CAMPAIGN = obj(["format", "id", "name", "level_cap", "design_ceiling", "save_version", "levels"],
               {"format": {"const": "shadows2d.campaign/1"}, "id": ID, "name": {"type": "string"},
                "order": {"type": "integer"}, "status": STATUS,
                "level_cap": {"type": "integer", "minimum": 1}, "design_ceiling": {"type": "integer"},
                "save_version": {"type": "integer", "minimum": 1}, "levels": IDS})

SECTION = {"type": "object", "required": ["status"], "properties": {"status": STATUS, "open_values": OPEN_VALUES}}
RULES = obj(["format", "id", "party", "combat_state", "hp_regen", "progression", "loadout", "basic_combo", "sanity", "stagger"],
            {"format": {"const": "shadows2d.rules/1"}, "id": ID,
             **{k: SECTION for k in ["party", "combat_state", "hp_regen", "progression", "respec", "loadout",
                                     "basic_combo", "sanity", "stagger", "equipment"]},
             "loadout": {**SECTION, "properties": {**SECTION["properties"], "active_slots": {"const": 6}}}})

AMMO = obj(["magazine", "reserve", "reload_s"],
           {"magazine": {"type": ["integer", "null"], "minimum": 1},
            "reserve": {"type": ["integer", "null"], "minimum": 0},
            "reload_s": NUM}, extra=False)
ITEM = {**obj(["id", "name", "kind", "description"],
              {"id": ID, "name": {"type": "string"}, "kind": {"enum": ["consumable", "key", "weapon", "gear", "material"]},
               "ammo": AMMO, "damage": NUM, "scaling": {"enum": ["strength", "dexterity"]},
               # menu Equipment tab: slot id from rules.equipment.slots; stats = attribute keys, "attack", "armor"
               "equip": obj(["slot"], {"slot": ID, "who": IDS, "stats": {"type": "object", "additionalProperties": NUM}}, extra=False)}),
        "allOf": [{"if": {"properties": {"kind": {"const": "weapon"}}},
                   "then": {"required": ["ammo", "scaling"]}}]}

# rooms[].camera in level files when it is an object (design/rules/camera-and-interior-scale.md). The legacy
# strings "follow"/"fixed" stay valid and change nothing. Coordinates are room-local JSON px like everything else.
RECT = obj(["x", "y", "w", "h"], {"x": NUM, "y": NUM, "w": {"type": "number", "exclusiveMinimum": 0},
                                   "h": {"type": "number", "exclusiveMinimum": 0}}, extra=False)
ROOM_CAMERA = {**obj(["mode", "zoom"], {
    "mode": {"enum": ["fixed", "follow"]},
    "zoom": {"type": "number", "exclusiveMinimum": 0, "maximum": 8},
    "center": obj(["x", "y"], {"x": NUM, "y": NUM}, extra=False),
    "follow_height": {"type": "boolean"},
    "bounds": RECT,
    "outside_fill": {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"},
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}

# rooms[].lighting in level files when it is an object (design/rules/room-lighting.md). A string stays a description.
COLOR = {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"}
UNIT = {"type": "number", "minimum": 0, "maximum": 1}
POS = obj([], {"x": NUM, "y": NUM, "h": {"type": "number", "minimum": 0}}, extra=False)
ATTACH = {"type": "string", "pattern": r"^(hero|(npc|enemy|prop):[a-z][a-z0-9_]*)$"}   # an entity a light, glow or zone follows
PULSE = obj([], {"period": {"type": "number", "exclusiveMinimum": 0, "maximum": 60}, "amount": UNIT, "phase": NUM,
                 "wave": {"enum": ["sine", "square"]}}, extra=False)
FLICKER = obj([], {"amount": UNIT, "speed": {"type": "number", "exclusiveMinimum": 0, "maximum": 20}, "seed": NUM}, extra=False)
AFFECTS = obj([], {"background": {"type": "number", "minimum": 0, "maximum": 2}, "characters": {"type": "number", "minimum": 0, "maximum": 2},
                   "props": {"type": "number", "minimum": 0, "maximum": 2}}, extra=False)
_C = {"patternProperties": {"^_": {}}}
LIGHT = {**obj(["id", "radius"], {
    "id": ID,
    "prop": ID,                                   # a prop id in the same room; "at" is then an offset from its anchor
    "attach": ATTACH,                             # follow an entity; "at" is then an offset (x, h) from its feet
    "at": POS,
    "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 2000},
    "color": COLOR,
    "intensity": {"type": "number", "minimum": 0, "maximum": 4},
    "falloff": {"enum": ["smooth", "linear"]},
    "aspect": {"type": "number", "exclusiveMinimum": 0, "maximum": 4},
    "shape": {"enum": ["radial", "cone"]},
    "direction": {"type": "number", "minimum": -360, "maximum": 360},   # cone axis, degrees (0 = right, 90 = down)
    "angle": {"type": "number", "exclusiveMinimum": 0, "maximum": 360},
    "glow": UNIT,
    "flicker": FLICKER,
    "pulse": PULSE,
    "negative": {"type": "boolean"},             # suppresses light instead of adding it
    "enabled": {"type": "boolean"},              # false: off until an effect switches it on
    "affects": AFFECTS,
    "on_if": {"type": "object"},                  # an engine condition (flag, not_flag, all, ...)
    "notes": {"type": "string"}}, extra=False), **_C}
EMISSIVE = {**obj(["id"], {"id": ID, "prop": ID, "attach": ATTACH, "at": POS, "color": COLOR,
    "intensity": {"type": "number", "minimum": 0, "maximum": 4}, "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 400},
    "core": UNIT, "pulse": PULSE, "flicker": FLICKER, "enabled": {"type": "boolean"}, "on_if": {"type": "object"},
    "depth": {"enum": ["front"]}, "notes": {"type": "string"}}, extra=False), **_C}
ZONE = {**obj(["id"], {"id": ID, "prop": ID, "attach": ATTACH, "at": POS, "global": {"type": "boolean"},
    "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 3000}, "aspect": {"type": "number", "exclusiveMinimum": 0, "maximum": 4},
    "desaturate": UNIT, "darken": UNIT, "tint": COLOR, "tint_amount": UNIT, "mode": {"enum": ["color", "hue"]}, "wash": UNIT, "wash_color": COLOR,
    "pulse": PULSE, "enabled": {"type": "boolean"}, "on_if": {"type": "object"}, "notes": {"type": "string"}}, extra=False), **_C}
EMITTER = {**obj([], {"prop": ID, "attach": ATTACH, "at": POS, "kind": {"enum": ["ember", "spark"]},
    "rate": {"type": "number", "minimum": 0, "maximum": 60}, "color": COLOR, "rise": {"type": "number", "minimum": 0, "maximum": 400},
    "spread": {"type": "number", "minimum": 0, "maximum": 400}, "life": {"type": "number", "exclusiveMinimum": 0, "maximum": 10},
    "size": {"type": "number", "exclusiveMinimum": 0, "maximum": 10}, "on_if": {"type": "object"}, "notes": {"type": "string"}}, extra=False), **_C}
ATMOSPHERE = {**obj([], {
    "haze": obj([], {"color": COLOR, "far": UNIT, "near": UNIT, "top": UNIT}, extra=False),
    "dust": obj([], {"count": {"type": "integer", "minimum": 0, "maximum": 300}, "color": COLOR, "size": {"type": "number", "exclusiveMinimum": 0, "maximum": 8},
                     "speed": {"type": "number", "minimum": 0, "maximum": 100}, "alpha": UNIT, "lit": {"type": "boolean"},
                     "area": obj(["x", "w"], {"x": NUM, "w": {"type": "number", "exclusiveMinimum": 0}, "y": NUM, "h0": NUM, "h1": NUM}, extra=False)}, extra=False),
    "embers": {"type": "array", "items": EMITTER},
    "shafts": {"type": "array", "items": obj(["at"], {"at": POS, "prop": ID, "width": {"type": "number", "exclusiveMinimum": 0},
        "length": {"type": "number", "exclusiveMinimum": 0}, "angle": {"type": "number", "minimum": -80, "maximum": 80}, "color": COLOR,
        "alpha": UNIT, "sway": UNIT, "on_if": {"type": "object"}}, extra=False)},
    "bloom": obj([], {"amount": {"type": "number", "minimum": 0, "maximum": 2}}, extra=False),
    "gradient": obj([], {"top": COLOR, "top_alpha": UNIT, "bottom": COLOR, "bottom_alpha": UNIT}, extra=False),
    "notes": {"type": "string"}}, extra=False), **_C}
SHADOWS = {**obj([], {"opacity": UNIT, "width": {"type": "number", "exclusiveMinimum": 0, "maximum": 3}, "depth": {"type": "number", "exclusiveMinimum": 0, "maximum": 1},
    "softness": UNIT, "color": COLOR, "direction": {"enum": ["none", "lights"]}, "length": {"type": "number", "minimum": 0, "maximum": 2},
    "props": {"type": "array", "items": obj(["prop"], {"prop": ID, "w": {"type": "number", "exclusiveMinimum": 0}, "d": {"type": "number", "exclusiveMinimum": 0},
                                                       "opacity": UNIT}, extra=False)},
    "notes": {"type": "string"}}, extra=False), **_C}
GRADIENT = obj([], {"top": COLOR, "bottom": COLOR, "from": UNIT, "to": UNIT}, extra=False)
# a lighting change: preset, ambient, one light / zone / emissive, or maps of them; "t" seconds, "ease"; "reset" returns
_SET = obj([], {"on": {"type": "boolean"}, "intensity": {"type": "number", "minimum": 0, "maximum": 4}, "color": COLOR,
                "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 3000}, "desaturate": UNIT, "darken": UNIT, "tint_amount": UNIT, "wash": UNIT}, extra=False)
LIGHTING_CHANGE = {**obj([], {"influence": obj([], {"background": UNIT, "characters": UNIT, "props": UNIT, "foreground": UNIT}, extra=False), "preset": ID, "reset": {"anyOf": [{"type": "boolean"}, {"enum": ["room", "dialogue", "cinematic"]}]},
    "t": {"type": "number", "minimum": 0, "maximum": 60}, "duration": {"type": "number", "minimum": 0, "maximum": 60},
    "ease": {"enum": ["smooth", "linear", "in", "out"]},
    "ambient": COLOR, "ambient_intensity": {"type": "number", "minimum": 0, "maximum": 1}, "gradient": obj([], {"top": COLOR, "bottom": COLOR}, extra=False),
    "light": ID, "zone": ID, "emissive": ID, "on": {"type": "boolean"}, "intensity": {"type": "number", "minimum": 0, "maximum": 4}, "color": COLOR,
    "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 3000}, "desaturate": UNIT, "darken": UNIT, "tint_amount": UNIT, "wash": UNIT,
    "lights": {"type": "object", "additionalProperties": _SET}, "zones": {"type": "object", "additionalProperties": _SET},
    "emissives": {"type": "object", "additionalProperties": _SET}, "notes": {"type": "string"}}, extra=False), **_C}
PRESET = {**obj([], {"influence": obj([], {"background": UNIT, "characters": UNIT, "props": UNIT, "foreground": UNIT}, extra=False), "ambient": COLOR, "ambient_intensity": {"type": "number", "minimum": 0, "maximum": 1}, "gradient": obj([], {"top": COLOR, "bottom": COLOR}, extra=False),
    "lights": {"type": "object", "additionalProperties": _SET}, "zones": {"type": "object", "additionalProperties": _SET},
    "emissives": {"type": "object", "additionalProperties": _SET}, "notes": {"type": "string"}}, extra=False), **_C}
ROOM_LIGHTING = {**obj(["ambient"], {"ambient": COLOR, "sources": {"type": "array", "items": LIGHT},
    "ambient_intensity": {"type": "number", "minimum": 0, "maximum": 1}, "gradient": GRADIENT,
    "soft_edges": {"type": "boolean"},  # layered rooms: clean tinting of soft edges and smoke
    "influence": obj([], {"background": UNIT, "characters": UNIT, "props": UNIT, "foreground": UNIT}, extra=False),
    "shadows": SHADOWS, "emissive": {"type": "array", "items": EMISSIVE}, "zones": {"type": "array", "items": ZONE},
    "atmosphere": ATMOSPHERE, "presets": {"type": "object", "propertyNames": ID, "additionalProperties": PRESET},
    "during_dialogue": {"type": "object", "additionalProperties": {"anyOf": [ID, obj(["preset"], {"preset": ID, "t": {"type": "number", "minimum": 0, "maximum": 60},
        "ease": {"enum": ["smooth", "linear", "in", "out"]}}, extra=False), {"type": "number"}]}},
    "notes": {"type": "string"}}, extra=False), **_C}

# Painted room images use content units for placement and source pixels for aligned state patches.
ROOM_IMAGE = {"type": "string", "pattern": r"^art/(?:rooms|source)/[a-z0-9_/-]+\.(png|webp)$"}
ROOM_PAINTING = obj(["image", "top", "height"], {
    "image": ROOM_IMAGE,
    "top": NUM,
    "lighting": {"type": "boolean"},
    "smooth": {"type": "boolean"},   # filter a finely detailed plate even in nearest-neighbour camera rooms
    "height": {"type": "number", "exclusiveMinimum": 0},
    "layers": {"type": "array", "items": obj(["image", "x", "y"], {
        "image": ROOM_IMAGE,
        "x": {"type": "integer", "minimum": 0},
        "y": {"type": "integer", "minimum": 0},
        "if": {"type": "object"},
    }, extra=False)},
}, extra=False)
PAINTED_NPC_CLIP = NUM
# NPC "follow": a story companion who keeps close to the controlled hero (design/rules/content-format.md "Followers"). JSON px, px/s.
NPC_FOLLOW = obj([], {"gap": {"type": "number", "minimum": 12, "maximum": 160}, "dy": {"type": "number", "minimum": -60, "maximum": 60},
                      "speed": {"type": "number", "exclusiveMinimum": 0, "maximum": 400}, "leash": {"type": "number", "minimum": 40},
                      "hold": obj(["x", "y"], {"x": NUM, "y": NUM, "face": {"enum": ["left", "right"]}}, extra=False)}, extra=False)

# Anchored interactions share the runtime's near-object checks and named room spawns.
POINT = obj(["x", "y"], {"x": NUM, "y": NUM}, extra=False)
TEXT = {"type": "string", "minLength": 1}
DESTINATION = {"to_room": TEXT, "to_spawn": ID, "arrival_text": TEXT}
ROOM_INTERACTION = obj(["id", "kind", "pos"], {
    "id": ID, "pos": POINT, "kind": {"enum": ["door", "stairs", "note"]},
    "label": TEXT, "text": {"type": "array", "items": TEXT, "minItems": 1},
    **DESTINATION, "prompt": TEXT,
    "destinations": {"type": "array", "minItems": 1, "items":
        obj(["label", "to_room", "to_spawn"], {"label": TEXT, **DESTINATION}, extra=False)},
}, extra=False)
ROOM_INTERACTION["allOf"] = [
    {"if": {"properties": {"kind": {"const": "note"}}},
     "then": {"required": ["text"]},
     "else": {"oneOf": [{"required": ["to_room", "to_spawn"]}, {"required": ["prompt", "destinations"]}]}},
]
DIALOGUE_LINE = {"anyOf": [{"type": "string"}, obj(["speaker", "text"], {"speaker": ID, "text": TEXT, "expression": ID}, extra=False)]}

# Cinematics (design/rules/cinematics.md). Steps are one-key objects; validate.py checks the references.
_POINT = {"x": NUM, "y": NUM, "h": NUM}
CINE_SHOT = obj(["x", "y"], {**_POINT, "zoom": {"type": "number", "exclusiveMinimum": 0}, "frame_y": {"type": "number", "minimum": 0, "maximum": 1},
                             "move": {"type": "number", "minimum": 0}, "ease": {"enum": ["smooth", "linear"]}, "wait": {"type": "boolean"}}, extra=False)
CINE_STEP = {"type": "object", "minProperties": 1, "maxProperties": 1, "properties": {
    "wait": {"type": "number", "minimum": 0}, "hold": {"type": "number", "minimum": 0}, "shot": CINE_SHOT,
    "walk": obj(["actor", "x"], {"actor": ID, "x": NUM, "y": NUM, "speed": {"type": "number", "exclusiveMinimum": 0}, "face": {"enum": ["left", "right"]}, "max": NUM}, extra=False),
    "move": obj(["actor"], {"actor": ID, **_POINT, "t": {"type": "number", "minimum": 0}, "arc": NUM, "ease": {"enum": ["smooth", "linear"]}, "pose": ID, "face": {"enum": ["left", "right"]}}, extra=False),
    "place": obj(["actor"], {"actor": ID, **_POINT, "pose": ID, "face": {"enum": ["left", "right"]}}, extra=False),
    "pose": obj(["actor", "pose"], {"actor": ID, "pose": {"anyOf": [ID, {"type": "null"}]}}, extra=False),
    "face": obj(["actor", "dir"], {"actor": ID, "dir": {"enum": ["left", "right"]}}, extra=False),
    "prop_frame": obj(["id", "index"], {"id": ID, "index": {"type": "integer", "minimum": 0},
                                        "includes_hero": {"type": "boolean"}}, extra=False),
    "letterbox": {"type": "boolean"}, "portraits": {"type": "boolean"}, "effects": {"type": "array"}, "end": {"const": True},
}, "additionalProperties": True}   # other steps: the vocabulary (engine/shared/cine_vocabulary.json), checked by tools/cinefx.py
CINE_STEPS = {"type": "array", "items": CINE_STEP}
CINEMATIC = obj(["id", "format", "room", "actors"], {
    "id": ID, "format": {"const": "shadows2d.cinematic/1"}, "title": TEXT, "room": {"type": "string"}, "dialogue": ID,
    "start_node": ID, "attach": {"type": "boolean"}, "skippable": {"type": "boolean"}, "letterbox": {"type": "boolean"},
    "portraits": {"type": "boolean"},
    "actors": {"type": "object", "additionalProperties": {"anyOf": [
        obj(["ref"], {"ref": {"const": "hero"}, "scale": {"type": "number", "exclusiveMinimum": 0}}, extra=False),
        obj(["ref", "npc"], {"ref": {"const": "npc"}, "npc": ID, "scale": {"type": "number", "exclusiveMinimum": 0}}, extra=False)]}},
    "poses": {"type": "object", "additionalProperties": obj(["atlas", "frames"], {
        "atlas": ID, "frames": {**IDS, "minItems": 1}, "fps": {"type": "number", "minimum": 0}, "once": {"type": "boolean"},
        "anchor": {"type": "array", "items": NUM, "minItems": 2, "maxItems": 2}, "offset": {"type": "array", "items": NUM, "minItems": 2, "maxItems": 2},
        "density": {"type": "number", "exclusiveMinimum": 0}, "mirror": {"type": "boolean"}, "booth": {"type": "boolean"},
        "shadow": {"type": "boolean"}, "art_needed": TEXT,
        "motion": ID}, extra=False)},     # a modular figure (content/rigs/): the game plays this motion, the page shows the frame
    "release": obj(["x", "y"], {"x": NUM, "y": NUM, "face": {"enum": ["left", "right"]}}, extra=False),
    "intro": CINE_STEPS, "outro": CINE_STEPS, "cues": {"type": "object", "additionalProperties": CINE_STEPS}, "end": {"type": "array"},
})
# Phase 5: events, cinematic templates and staging arrangements (cross-file rules: tools/cinefx.py)
EVENT = obj(["id", "format", "on"], {
    "id": ID, "format": {"const": "shadows2d.event/1"}, "title": TEXT,
    "on": {"anyOf": [{"type": "object", "minProperties": 1}, {"type": "array", "items": {"type": "object", "minProperties": 1}}]},
    "if": {"type": "object"}, "once": {"type": "boolean"},
    "repeat": obj([], {"cooldown_s": {"type": "number", "minimum": 0}, "max": {"type": "integer", "minimum": 1}}, extra=False),
    "consume": {"type": "boolean"}, "steps": {"type": "array"}, "on_complete": {"type": "array"}, "on_cancel": {"type": "array"},
    "checkpoint": {"enum": ["before", "after"]}, "interrupt": {"type": "array", "items": {"enum": ["room_change"]}},
    "owns": obj([], {"actors": {"type": "array"}, "camera": {"type": "boolean"}}, extra=False),
})
CINE_TEMPLATE = obj(["id", "format", "title", "params", "body"], {
    "id": ID, "format": {"const": "shadows2d.cine_template/1"}, "title": TEXT,
    "params": {"type": "object", "additionalProperties": obj(["type"], {
        "type": {"enum": ["actor", "npc", "marker", "dialogue", "node", "costume", "action", "room", "spawn", "number", "pose", "expression", "string", "point", "bool"]},
        "req": {"type": "boolean"}, "default": {}, "doc": TEXT}, extra=False)},
    "body": {"type": "object"},
})
STAGING = obj(["id", "format", "title", "roles"], {
    "id": ID, "format": {"const": "shadows2d.staging/1"}, "title": TEXT,
    "roles": {"type": "object", "minProperties": 1, "additionalProperties": obj([], {
        "dx": NUM, "dy": NUM, "h": NUM, "face": {"enum": ["left", "right"]}, "pose_hint": TEXT, "doc": TEXT}, extra=False)},
    "camera": obj([], {"dx": NUM, "dy": NUM, "h": NUM, "zoom": {"type": "number", "exclusiveMinimum": 0},
                       "frame_y": {"type": "number", "minimum": 0, "maximum": 1}}, extra=False),
})
CONTROL_HINT = obj(["actions", "text", "duration"], {
    "actions": {**IDS, "minItems": 1}, "text": TEXT, "once": {"type": "boolean"},
    "duration": {"type": "number", "exclusiveMinimum": 0},
}, extra=False)

# Animated background layers (design/rules/animated-backgrounds-and-perception.md §A). All optional: rooms without them
# are unchanged. rooms[].background_motion holds the room's scenery speed and clip masks; a background entry becomes
# an animated layer by carrying a "motion" object (its place in "background" is its draw order).
FRAC = {"type": "number", "minimum": 0, "maximum": 1}
FINITE = {"type": "number", "minimum": -100000, "maximum": 100000}
ROOM_BACKGROUND_MOTION = {**obj([], {
    "speed": FINITE,                                   # JSON px/s; negative runs the scenery the other way
    "in_dialogue": {"enum": ["move", "pause"]},       # default move: ordinary dialogue is not a pause
    "camera_anchor_x": NUM, "camera_anchor_y": NUM,   # camera displacement is measured from here (default: room centre x)
    "masks": {"type": "object", "propertyNames": ID, "additionalProperties": {"type": "array", "minItems": 1, "items": RECT}},
    # night wash for layers with "tint": "night" (Skyrail): colour, strength, keep emissive pixels (Aether, lamps)
    "night": obj([], {"color": COLOR, "amount": FRAC, "keep_emissive": {"type": "boolean"}}, extra=False),
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
BACKGROUND_LAYER_MOTION = {**obj([], {
    "id": ID, "mask": ID,
    "travel_factor": {"type": "number", "minimum": -4, "maximum": 4},   # share of the room scenery speed (sky 0 .. trackside 1)
    "camera_factor": {"type": "number", "minimum": -2, "maximum": 2},   # share of camera movement followed (0 room-fixed, 1 screen-fixed)
    "camera_factor_y": {"type": "number", "minimum": -2, "maximum": 2},
    "velocity": obj([], {"x": FINITE, "y": FINITE}, extra=False),     # own drift, JSON px/s (clouds, Mist)
    "repeat_x": {"type": "boolean"}, "repeat_y": {"type": "boolean"},
    "gap": {"type": "number", "minimum": 0, "maximum": 10000}, "initial_phase": FINITE, "alpha": FRAC,
    "tint": {"anyOf": [{"enum": ["night"]}, obj([], {"color": COLOR, "amount": FRAC, "keep_emissive": {"type": "boolean"}}, extra=False)]},
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
# Room fog (design/rules/room-fog.md). Optional: rooms without "fog" are unchanged. Positions are room JSON px,
# speeds JSON px/s. Layers tile one fog frame (fog_atlas or any atlas frame) across the whole visible view.
FOG_LAYER = {**obj(["sprite"], {
    "id": ID, "sprite": ID,
    "depth": {"enum": ["back", "front"]},             # back: behind characters/props; front: over them
    "y": NUM,                                         # bottom edge (default: floor bottom)
    "x": FINITE,                                      # phase offset
    "speed": FINITE,                                  # drift, JSON px/s (negative = leftward)
    "parallax": {"type": "number", "minimum": -4, "maximum": 4},   # 1 = moves with the world, <1 farther, >1 nearer
    "alpha": FRAC,
    "repeat_y": {"type": "boolean"},                  # also tile vertically over the whole view
    "bob": {"type": "number", "minimum": 0, "maximum": 200},        # vertical breathing, JSON px
    "bob_period": {"type": "number", "exclusiveMinimum": 0, "maximum": 600},
    "if": {"type": "object"},                         # engine condition
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
ROOM_FOG = {**obj([], {
    "layers": {"type": "array", "items": FOG_LAYER},
    "veil": obj([], {"color": COLOR, "alpha": FRAC, "depth": {"enum": ["back", "front"]}}, extra=False),
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
PLACEHOLDER = obj(["kind"], {"kind": {"enum": ["panel", "frames", "floor", "sky", "hills", "buildings", "trees", "poles", "clouds", "mist"]},
                             "color": COLOR, "color2": COLOR, "lit": COLOR, "stripe": COLOR, "trunk": COLOR, "line": {"type": "string"},
                             "stripe_h": NUM, "thickness": NUM, "mask": ID, "seed": {"type": "integer"}, "alpha": FRAC}, extra=False)

# Perception (§B): presentation only. Channels are 0..1. Profiles are keyed by the existing Sanity state ids.
CHANNELS = ["vignette", "tint", "desaturate", "haze", "distortion", "whispers_gain", "muffle", "intrusion_alpha"]
CHANNEL_SET = {"type": "object", "propertyNames": {"enum": CHANNELS}, "additionalProperties": FRAC}
INTRUSION = {**obj([], {
    "id": ID, "kind": {"enum": ["silhouette", "tendril", "vista", "eye_glow"]},
    "npc": ID,                                         # actor-local (eye glow): follows that NPC in the current room
    "x": NUM, "y": NUM, "h": NUM, "dy": NUM,           # world-anchored (room JSON px); absent = screen edge
    "edge": {"enum": ["left", "right"]}, "at": FRAC, "alpha": FRAC, "scale": {"type": "number", "exclusiveMinimum": 0, "maximum": 4},
    "life_s": {"type": "number", "exclusiveMinimum": 0}, "attack_s": {"type": "number", "minimum": 0}, "release_s": {"type": "number", "minimum": 0},
    "drift": FINITE, "color": {"type": "string"}, "scope": {"enum": ["script", "room", "scene"]},
    # Level 5: art intrusions from the Beyond libraries (level5_fx atlas). sprite = frame id; or pool (+ role) for a
    # seeded pick: viewpoint = shared + the controlled hero's own pool (design/general_design_notes.md)
    "sprite": ID, "pool": {"enum": ["shared", "evan", "alex", "viewpoint"]},
    "role": {"enum": ["eye", "figure", "tendril", "creature", "mark", "geometry", "vista"]},
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
CUE = {**obj(["channels"], {
    "channels": CHANNEL_SET, "tint_color": COLOR,
    "attack_s": {"type": "number", "minimum": 0, "maximum": 120}, "hold_s": {"type": ["number", "null"], "minimum": 0},
    "release_s": {"type": "number", "minimum": 0, "maximum": 120}, "priority": NUM, "override": {"type": "boolean"},
    "scope": {"enum": ["script", "room", "scene"]}, "cooldown_s": {"type": "number", "minimum": 0},
    "intrusions": {"type": "array", "items": INTRUSION}, "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
PROFILE = {**obj([], {"channels": CHANNEL_SET, "tint_color": COLOR,
                      "events": obj(["every_s"], {"kind": {"enum": ["silhouette", "tendril"]},
                                                  "every_s": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number", "exclusiveMinimum": 0}},
                                                  "min_hold_s": {"type": "number", "minimum": 0}, "life_s": {"type": "number", "exclusiveMinimum": 0},
                                                  "alpha": FRAC}, extra=False)}, extra=False), "patternProperties": {"^_": {}}}
PERCEPTION = {**obj(["format", "id", "profiles", "cues"], {
    "format": {"const": "shadows2d.perception/1"}, "id": ID, "status": STATUS,
    "smoothing_s": {"type": "number", "exclusiveMinimum": 0, "maximum": 10},
    "channels": {"type": "array", "items": {"enum": CHANNELS}},
    "profiles": {"type": "object", "propertyNames": ID, "additionalProperties": PROFILE},
    "cues": {"type": "object", "propertyNames": ID, "additionalProperties": CUE}}, extra=False), "patternProperties": {"^_": {}}}
LEVEL_PERCEPTION = {**obj([], {"ambient": {"type": "boolean"}, "smoothing_s": {"type": "number", "exclusiveMinimum": 0, "maximum": 10},
                               "cues": {"type": "object", "propertyNames": ID, "additionalProperties": CUE},
                               "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}

POSITIVE = {"type": "number", "exclusiveMinimum": 0}
LOCKPICK = obj(["flag", "seconds"], {
    "flag": ID, "seconds": POSITIVE, "checkpoint": {"type": "boolean"},
}, extra=False)
ROOM_OBSERVER = {
    **obj(["npc", "range", "suspicion_s", "recovery_s"], {
        "npc": ID, "range": POSITIVE, "suspicion_s": POSITIVE, "recovery_s": POSITIVE,
        "patrol": obj(["west", "east", "travel_s", "pause_s"], {
            "west": NUM, "east": NUM, "travel_s": POSITIVE, "pause_s": POSITIVE,
        }, extra=False),
        "workstation": obj(["work_s", "watch_s"], {
            "work_s": POSITIVE, "watch_s": POSITIVE,
        }, extra=False),
    }, extra=False),
    "oneOf": [{"required": ["patrol"]}, {"required": ["workstation"]}],
}
ROOM_HERO_SEATING = obj(["character", "dialogue", "start_node", "booth", "atlas"], {
    "character": ID, "dialogue": ID, "start_node": ID, "booth": ID, "atlas": ID,
}, extra=False)

# Character & animation framework (design/rules/character-appearance.md; resolution rules in tools/charfx.py).
_ANIM_FRAME = {"anyOf": [{"type": "string"}, obj(["f"], {"f": {"type": "string"}, "ms": NUM, "anchors": {"type": "object"},
                                                         "events": {"type": "array"}})]}
_ANIM = {"anyOf": [{"type": "array", "items": _ANIM_FRAME}, obj([], {
    "frames": {"type": "array", "items": _ANIM_FRAME}, "fps": NUM, "durations": {"type": "array", "items": NUM},
    "hold_frames": {"type": "object"}, "loop": {"type": "boolean"}, "once": {"type": "boolean"}, "hold_last": {"type": "boolean"},
    "speed": NUM, "mirror": {"enum": ["auto", "never"]}, "interruptible": {"type": "boolean"},
    "priority": {"anyOf": [NUM, {"enum": ["idle", "locomotion", "interaction", "emote", "combat", "cast", "reaction", "cinematic", "incapacitated", "death"]}]},
    "on_complete": {"type": "string"}, "markers": {"type": "object"}, "anchors": {"type": "object"},
    "attachments": obj([], {"hide": {"type": "array", "items": {"type": "string"}}, "override": {"type": "object"}}),
    "switch_to": ID, "switch_frame": {"type": "integer"}, "gameplay_timing": {"type": "string"}})]}
COSTUME = obj(["id", "format", "character", "role", "sheet"], {
    "id": ID, "format": {"const": "shadows2d.costume/1"}, "character": ID, "name": {"type": "string"}, "default": {"type": "boolean"},
    "role": {"enum": ["playable", "npc", "scene", "combined"]}, "represents": IDS,
    "sheet": obj(["kind", "atlas"], {"kind": {"enum": ["hero", "npc", "cast"]}, "atlas": ID, "actor": ID, "merge": IDS}),
    "legacy": obj([], {"outfit": ID, "actors": IDS, "lazy_sheet": ID, "hero_sprite": ID, "hero_scene": ID, "hero_outfit": ID, "hero_seating": ID}),
    "dimensions": obj([], {"height": NUM, "width": NUM}),
    "anchors": {"type": "object", "additionalProperties": {"type": "array", "items": NUM, "minItems": 2, "maxItems": 2}},
    "held_objects": IDS, "poses": {"type": "array", "items": {"type": "string"}},
    "animations": {"type": "object", "additionalProperties": _ANIM},
    "inherits": {"type": "array", "items": obj(["from", "animations"], {"from": ID, "animations": {"type": "array", "items": {"type": "string"}},
                                                                       "reason": {"type": "string"}, "scale_verified": {"type": "string"}})},
    "substitute": {"type": "object", "additionalProperties": {"type": "string"}},
    "fallback": obj([], {"missing_animation": {"enum": ["idle", "hold", "none", "error"]}}),
    "portraits": obj([], {"set": ID, "prefix": {"type": "string"}, "map": {"type": "object"}, "from_npc": {"type": "boolean"},
                          "fallback": {"enum": ["character_default", "costume_neutral", "none"]}}),
    "actions": {"type": "object", "additionalProperties": {"anyOf": [{"type": "string"}, obj(["anim"], {"anim": {"type": "string"}, "prop": ID, "fx": {"type": "string"}, "expression": {"type": "string"}})]}},
    "action_fx": {"type": "object"}, "deprecated": {"type": "object"},
    "availability": obj([], {"levels": IDS, "flags": {"type": "object"}, "narrative": {"type": "string"}}),
    "art": {"type": "object"},
})
ACTION = obj(["id", "format", "kind"], {
    "id": ID, "format": {"const": "shadows2d.action/1"}, "name": {"type": "string"}, "kind": {"enum": ["one_shot", "loop", "hold"]},
    "priority": {"anyOf": [NUM, {"type": "string"}]}, "candidates": {"type": "array", "items": {"type": "string"}},
    "interruptible": {"type": "boolean"}, "lock_control": {"type": "boolean"}, "duration": NUM, "on_complete": {"type": "string"},
    "fallback": {"enum": ["skip", "idle", "hold"]}, "params": {"type": "array", "items": {"type": "string"}},
    "participants": {"type": "integer"}, "paired": ID, "expression": {"type": "string"}, "description": {"type": "string"},
})
PAIRED = obj(["id", "format", "mode", "participants"], {
    "id": ID, "format": {"const": "shadows2d.paired_action/1"}, "name": {"type": "string"}, "mode": {"enum": ["combined", "tracks"]},
    "participants": {"type": "object", "minProperties": 2, "additionalProperties": obj(["character"], {"character": ID, "costume": ID})},
    "combined": obj(["costume"], {"costume": ID, "animations": {"type": "object"}, "represents": IDS, "anchor_role": ID}),
    "tracks": {"type": "object"}, "restore": {"type": "object"}, "contacts": {"type": "object"}, "props": {"type": "array"},
    "loop": {"type": "boolean"}, "interruptible": {"type": "boolean"}, "duration": NUM, "availability": {"type": "object"},
})
ATTACHMENT = obj(["id", "format", "anchor"], {
    "id": ID, "format": {"const": "shadows2d.attachment/1"}, "name": {"type": "string"}, "owner": ID, "anchor": {"type": "string"},
    "mode": {"enum": ["overlay", "baked"]}, "any_costume": {"type": "boolean"},
    "sprite": {"anyOf": [{"type": "null"}, obj(["kit", "frame"], {"kit": {"type": "string"}, "frame": {"type": "string"}})]},
    "offset": {"type": "array", "items": NUM}, "rotate": NUM, "scale": NUM, "draw": {"enum": ["front", "behind"]},
})


# Phase 6B: quests (design/rules/narrative.md "Quests"); cross-file rules live in tools/questfx.py
_COND = {"type": "object", "minProperties": 1, "maxProperties": 1}
_EFFECTS = {"type": "array", "items": {"type": "object", "minProperties": 1, "maxProperties": 1}}
QUEST_OBJECTIVE = {
    "type": "object", "required": ["id", "type"],
    "properties": {"id": {"type": "string", "pattern": "^[a-z][a-z0-9_]*$"}, "type": {"type": "string"}, "title": {"type": "string"},
                   "target": {"type": "object"}, "complete_if": _COND, "on": {"type": "array", "minItems": 1, "maxItems": 2},
                   "requires": {"type": "array", "items": {"type": "string"}}, "optional": {"type": "boolean"}, "group": {"type": "string"},
                   "by_effect": {"type": "boolean"}, "on_complete": _EFFECTS, "on_skip": _EFFECTS},
}
QUEST = {
    "type": "object", "required": ["format", "id", "title"],
    "properties": {
        "format": {"const": "shadows2d.quest/1"}, "id": {"type": "string"}, "title": {"type": "string"},
        "status": {"enum": ["implemented", "planning"]}, "design": {"enum": ["A", "C", "P"]}, "lead": {"type": "string"},
        "scope": {"type": "object", "properties": {"campaign": {"type": "string"}, "level": {"type": "string"}, "hub": {"type": ["string", "null"]}, "unit": {"type": "string"}}},
        "category": {"enum": ["main", "side", "hidden", "companion", "bounty"]}, "mandatory": {"type": "boolean"}, "notify": {"type": "boolean"},
        "available_if": _COND, "start": {"type": "object", "properties": {"when": _COND}}, "givers": {"type": "array", "items": {"type": "object"}},
        "stages": {"type": "array", "items": {"type": "object", "required": ["id", "objectives"], "properties": {"id": {"type": "string"}, "title": {"type": "string"},
                                                                                                         "objectives": {"type": "array", "items": QUEST_OBJECTIVE}}}},
        "objectives": {"type": "array", "items": QUEST_OBJECTIVE},
        "turn_in": {"type": ["object", "null"]}, "complete_if": _COND, "fail_if": _COND, "can_fail": {"type": "boolean"},
        "items": {"type": "array", "items": {"anyOf": [{"type": "string"}, {"type": "object", "required": ["id"]}]}},
        "rewards": _EFFECTS, "on_start": _EFFECTS, "on_complete": _EFFECTS, "on_fail": _EFFECTS,
        "repeatable": {"anyOf": [{"type": "boolean"}, {"type": "object", "properties": {"max": {"type": "integer", "minimum": 1}}}]},
        "journal": {"type": "object"}, "refs": {"type": "object"}, "notes": {"type": "string"},
    },
}

SCHEMAS = {  # file suffix -> (schema id, schema)
    "quest": ("shadows2d.quest/1", QUEST),  # content/quests/*.quest.json
    "prop_repair": ("shadows2d.prop_repair/1", PROP_REPAIR),
    "prop_arcane": ("shadows2d.prop_arcane/1", PROP_ARCANE),
    "prop_steal": ("shadows2d.prop_steal/1", STEAL_TARGET),
    "npc_steal": ("shadows2d.npc_steal/1", STEAL_TARGET),
    "prop_telekinesis": ("shadows2d.prop_telekinesis/1", PROP_TELEKINESIS),
    "prop_strength": ("shadows2d.prop_strength/1", PROP_STRENGTH),
    "prop_sketch": ("shadows2d.prop_sketch/1", PROP_SKETCH),
    "npc_telepathy": ("shadows2d.npc_telepathy/1", NPC_TELEPATHY),
    "npc_charm": ("shadows2d.npc_charm/1", NPC_CHARM),
    "char": ("shadows2d.character/2", CHARACTER),
    "ability": ("shadows2d.ability/1", ABILITY),
    "tree": ("shadows2d.tree/1", TREE),
    "utility": ("shadows2d.utility/1", UTILITY),
    "class": ("shadows2d.class/1", CLASS),
    "campaign": ("shadows2d.campaign/1", CAMPAIGN),
    "rules": ("shadows2d.rules/1", RULES),
    "item": ("shadows2d.item/2", ITEM),
    "lockpick": ("shadows2d.lockpick/1", LOCKPICK),
    "room_observer": ("shadows2d.room_observer/1", ROOM_OBSERVER),
    "room_hero_seating": ("shadows2d.room_hero_seating/1", ROOM_HERO_SEATING),
    "room_camera": ("shadows2d.room_camera/1", ROOM_CAMERA),  # fragment, checked per room by validate.py
    "room_interaction": ("shadows2d.room_interaction/1", ROOM_INTERACTION),
    "dialogue_line": ("shadows2d.dialogue_line/1", DIALOGUE_LINE),
    "cinematic": ("shadows2d.cinematic/1", CINEMATIC),
    "event": ("shadows2d.event/1", EVENT),  # content/levels/<level>/events/*.event.json
    "cine_template": ("shadows2d.cine_template/1", CINE_TEMPLATE),  # content/cinematic_templates/
    "staging": ("shadows2d.staging/1", STAGING),  # content/staging/  # content/levels/<level>/cinematics/*.cinematic.json
    "control_hint": ("shadows2d.control_hint/1", CONTROL_HINT),
    "room_painting": ("shadows2d.room_painting/1", ROOM_PAINTING),
    "painted_npc_clip": ("shadows2d.painted_npc_clip/1", PAINTED_NPC_CLIP),
    "npc_follow": ("shadows2d.npc_follow/1", NPC_FOLLOW),
    "room_lighting": ("shadows2d.room_lighting/1", ROOM_LIGHTING),  # fragment, checked per room by validate.py
    "lighting_change": ("shadows2d.lighting_change/1", LIGHTING_CHANGE),  # the "lighting" effect / script / cinematic step
    "presentation": ("shadows2d.perception/1", PERCEPTION),  # content/rules/perception.presentation.json
    "room_background_motion": ("shadows2d.room_background_motion/1", ROOM_BACKGROUND_MOTION),  # fragment, per room
    "background_layer_motion": ("shadows2d.background_layer_motion/1", BACKGROUND_LAYER_MOTION),  # fragment, per background entry
    "placeholder": ("shadows2d.placeholder/1", PLACEHOLDER),
    "room_fog": ("shadows2d.room_fog/1", ROOM_FOG),  # fragment, checked per room by validate.py  # fragment, per background entry (test art)
    "level_perception": ("shadows2d.level_perception/1", LEVEL_PERCEPTION),  # fragment, level root
    "intrusion": ("shadows2d.intrusion/1", INTRUSION),
    "costume": ("shadows2d.costume/1", COSTUME),  # content/costumes/ (design/rules/character-appearance.md)
    "action": ("shadows2d.action/1", ACTION),  # content/actions/ semantic actions
    "paired": ("shadows2d.paired_action/1", PAIRED),  # content/paired_actions/
    "attachment": ("shadows2d.attachment/1", ATTACHMENT),  # content/attachments/  # fragment, the "intrusion" effect
}


def as_document(suffix):
    sid, sch = SCHEMAS[suffix]
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": sid, "title": sid, **sch}

