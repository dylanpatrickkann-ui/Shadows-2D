"""JSON Schemas for the data formats owned by this repo (mechanics spec v4).

Used by validate.py and written to build/schemas/ by build_registry.py (for the gpt-pack).
The level, dialogue and artreq v1 schemas live in the existing gpt-pack and are unchanged:
mechanics v4 adds no fields to those manifests.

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
        "art_requires_flag": ID, "story_grants": {"type": "array"},
        "abilities": {"type": "array"},
    },
)

ABILITY = obj(
    ["id", "name", "owner", "tier", "cost", "kind", "tree_family", "status"],
    {
        "id": ID, "name": {"type": "string"},
        "owner": {"anyOf": [ID, IDS]},
        "tier": {"type": "integer", "minimum": 0, "maximum": 4},
        "kind": {"enum": ["active", "passive", "toggle", "modifier", "utility"]},
        "tree_family": ID, "status": STATUS,
        "cost": {"type": "object"},
        "cooldown_s": NUM, "cast_s": NUM, "active_s": NUM, "recovery_s": NUM,
        "modifies": ID, "modifiers": IDS, "prerequisites": IDS,
        "hit": {"type": "object"}, "changes": {"type": "object"},
        "on_kill": {"type": "object"}, "periodic": {"type": "object"}, "predict": {"type": "object"},
        "unlock": {"type": "object"}, "open_values": OPEN_VALUES,
    },
)

TREE = obj(
    ["id", "name", "owner", "family", "status", "nodes"],
    {"id": ID, "name": {"type": "string"}, "owner": ID, "family": ID, "variant": ID, "status": STATUS,
     "nodes_status": STATUS, "nodes": IDS, "intent": {"type": "string"}},
)

UTILITY = obj(["id", "name", "owners", "status", "intent"],
              {"id": ID, "name": {"type": "string"}, "owners": IDS, "status": STATUS, "intent": {"type": "string"},
               "handler_status": STATUS})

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
                                     "basic_combo", "sanity", "stagger"]},
             "loadout": {**SECTION, "properties": {**SECTION["properties"], "active_slots": {"const": 6}}}})

AMMO = obj(["magazine", "reserve", "reload_s"],
           {"magazine": {"type": ["integer", "null"], "minimum": 1},
            "reserve": {"type": ["integer", "null"], "minimum": 0},
            "reload_s": NUM}, extra=False)
ITEM = {**obj(["id", "name", "kind", "description"],
              {"id": ID, "name": {"type": "string"}, "kind": {"enum": ["consumable", "key", "weapon", "gear", "material"]},
               "ammo": AMMO, "damage": NUM, "scaling": {"enum": ["strength", "dexterity"]}}),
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
    "bounds": RECT,
    "outside_fill": {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"},
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}

# rooms[].lighting in level files when it is an object (design/rules/room-lighting.md). A string stays a description.
COLOR = {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"}
LIGHT = {**obj(["id", "radius"], {
    "id": ID,
    "prop": ID,                                   # a prop id in the same room; "at" is then an offset from its anchor
    "at": obj([], {"x": NUM, "y": NUM, "h": {"type": "number", "minimum": 0}}, extra=False),
    "radius": {"type": "number", "exclusiveMinimum": 0, "maximum": 2000},
    "color": COLOR,
    "intensity": {"type": "number", "minimum": 0, "maximum": 4},
    "falloff": {"enum": ["smooth", "linear"]},
    "aspect": {"type": "number", "exclusiveMinimum": 0, "maximum": 4},
    "glow": {"type": "number", "minimum": 0, "maximum": 1},
    "on_if": {"type": "object"},                  # an engine condition (flag, not_flag, all, ...)
    "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}
ROOM_LIGHTING = {**obj(["ambient"], {"ambient": COLOR, "sources": {"type": "array", "items": LIGHT},
                                     "notes": {"type": "string"}}, extra=False), "patternProperties": {"^_": {}}}

SCHEMAS = {  # file suffix -> (schema id, schema)
    "char": ("shadows2d.character/2", CHARACTER),
    "ability": ("shadows2d.ability/1", ABILITY),
    "tree": ("shadows2d.tree/1", TREE),
    "utility": ("shadows2d.utility/1", UTILITY),
    "class": ("shadows2d.class/1", CLASS),
    "campaign": ("shadows2d.campaign/1", CAMPAIGN),
    "rules": ("shadows2d.rules/1", RULES),
    "item": ("shadows2d.item/2", ITEM),
    "room_camera": ("shadows2d.room_camera/1", ROOM_CAMERA),  # fragment, checked per room by validate.py
    "room_lighting": ("shadows2d.room_lighting/1", ROOM_LIGHTING),  # fragment, checked per room by validate.py
}


def as_document(suffix):
    sid, sch = SCHEMAS[suffix]
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": sid, "title": sid, **sch}
