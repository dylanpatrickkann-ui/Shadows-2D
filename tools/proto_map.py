"""Which prototype constants live where in the repo (shared by extract/build scripts).

Each entry: constant name in engine/prototype/index.code.html -> master file in the repo.
  ("file", path)  the constant is that JSON file
  ("dir",  path)  the constant is a dict {id: dialogue} built from every *.dialogue.json in path
  ("dir",  path, suffix)  same, from every *.<suffix>.json in path (e.g. "char")
  ("call", path, function)  what tools/registry.py makes of that master (generated: never written back)
  ("glob", pattern, suffix)  same, from every *.<suffix>.json in every directory matching pattern
build_prototype.py injects these masters into the engine; extract_prototype.py --apply writes them.
"""
MAP = {
    "REG": ("call", "art/registry.json", "page_art"),   # sheets, casts, kits (design/rules/art-registry.md)
    "KITS": ("call", "art/registry.json", "page_kits"),  # {kit: frames, ...} of every registered kit
    "LEVELREG": ("call", "content/level_registry.json", "page_levels"),
    "XLV": ("call", "content/level_registry.json", "page_unlisted"),   # levels picked up from their folder
    "XLVDLG": ("call", "content/level_registry.json", "page_unlisted_dialogue"),
    "KEYNAME": ("file", "engine/shared/key_names.json"),
    "PROLOGUE": ("file", "content/levels/prologue_party/prologue_party.level.json"),
    "PROLOGUEDLG": ("dir", "content/levels/prologue_party/dialogue"),
    "LUT": ("file", "content/levels/test_utilities/test_utilities.level.json"),
    "LUTDLG": ("dir", "content/levels/test_utilities/dialogue"),
    "L1": ("file", "content/levels/level1_errand/level1_errand.level.json"),
    "L1DLG": ("dir", "content/levels/level1_errand/dialogue"),
    "L2": ("file", "content/levels/level2_breakfast/level2_breakfast.level.json"),
    "L2DLG": ("dir", "content/levels/level2_breakfast/dialogue"),
    "L3": ("file", "content/levels/level3_arkham_park/level3_arkham_park.level.json"),
    "L3DLG": ("dir", "content/levels/level3_arkham_park/dialogue"),
    "L4": ("file", "content/levels/level4_sneaking_out/level4_sneaking_out.level.json"),
    "L4DLG": ("dir", "content/levels/level4_sneaking_out/dialogue"),
    "LCT": ("file", "content/levels/test_camera_bedroom/test_camera_bedroom.level.json"),  # camera test level
    "LT5": ("file", "content/levels/test_level5_systems/test_level5_systems.level.json"),  # Level 5 scenery/perception test level
    "LAI": ("file", "content/levels/test_enemy_ai/test_enemy_ai.level.json"),  # enemy AI + boss test level (design/rules/enemy-ai.md)
    "LSKY": ("file", "content/levels/test_skyrail/test_skyrail.level.json"),  # Skyrail carriage day/night test level (tools/layout_steamworks_cinematic.py)
    "LWLD": ("file", "content/levels/test_wilderness/test_wilderness.level.json"),  # Wilderness EDK demonstration room (tools/layout_wilderness.py)
    "LIMP": ("file", "content/levels/test_imperial/test_imperial.level.json"),
    "LSET": ("file", "content/levels/test_settlement/test_settlement.level.json"),  # settlement kit / Veraken / civilians (tools/layout_settlement.py)
    "LLIT": ("file", "content/levels/test_lighting/test_lighting.level.json"),  # LightFX demonstration rooms (design/rules/room-lighting.md)  # Imperial EDK validation rooms (tools/layout_imperial.py)
    "LFPT": ("file", "content/levels/fangs_point/fangs_point.level.json"),  # Fang's Point wrench beat, blocking (design/levels/fangs_point/INTEGRATION.md)
    "LFPTDLG": ("dir", "content/levels/fangs_point/dialogue"),
    "ASSET_POLICY": ("file", "engine/shared/asset_policy.json"),  # memory budgets, cache policy, resident set (design/rules/asset-loading.md)
    "AMBP": ("file", "engine/shared/ambient_presets.json"),  # ambient emitter presets (engine/shared/ambientfx.js)
    "L5": ("file", "content/levels/level5_the_study/level5_the_study.level.json"),
    "L5DLG": ("dir", "content/levels/level5_the_study/dialogue"),
    "INT1": ("file", "content/levels/interlude_01_blue_rose/interlude_01_blue_rose.level.json"),  # cinematic (tools/layout_level6.py)
    "INT1DLG": ("dir", "content/levels/interlude_01_blue_rose/dialogue"),
    "OPEN": ("file", "content/levels/opening/opening.level.json"),  # opening reel (tools/layout_opening.py)
    "OPENDLG": ("dir", "content/levels/opening/dialogue"),
    "HMRN": ("file", "content/levels/haven_morning/haven_morning.level.json"),  # playable Evan section of the opening (tools/layout_haven_morning.py)
    "HMRNDLG": ("dir", "content/levels/haven_morning/dialogue"),
    "AWAKE": ("file", "content/levels/hospital_awakening/hospital_awakening.level.json"),
    "AWAKEDLG": ("dir", "content/levels/hospital_awakening/dialogue"),
    "MAINT": ("file", "content/levels/maintenance_room/maintenance_room.level.json"),
    "MAINTDLG": ("dir", "content/levels/maintenance_room/dialogue"),
    "BAY": ("file", "content/levels/emera_drone_bay/emera_drone_bay.level.json"),  # Emera's drone repair (tools/layout_hospital_escape.py)
    "BAYDLG": ("dir", "content/levels/emera_drone_bay/dialogue"),
    "ELIFT": ("file", "content/levels/emera_lift_restaurant/emera_lift_restaurant.level.json"),  # lift ride + Uncle Pai's (tools/layout_emera_lift_restaurant.py)
    "SKYBAR": ("file", "content/levels/skyway_bar/skyway_bar.level.json"),
    "SKYBARDLG": ("dir", "content/levels/skyway_bar/dialogue"),
    "L6": ("file", "content/levels/level6_infiltration/level6_infiltration.level.json"),  # opening slice (tools/layout_level6.py)
    "L6DLG": ("dir", "content/levels/level6_infiltration/dialogue"),
    "META": ("file", "art/atlases/prototype/atlas_meta.json"),
    "HENV": ("file", "art/atlases/prototype/haven_env.json"),
    "GFX": ("file", "art/atlases/prototype/guardian_fx_hd.json"),  # Guardian boss FX pieces (drawn by drawAIVfx, not the kit/prop path)
    # Wilderness EDK (2026-12-12): package kits (art/requests/wilderness_edk_v1.board_atlas.json) + derived kits (tools/derive_wilderness.py)
    # Imperial EDK (2026-12-12): shared Imperial library kits im 37-52 (art/requests/imperial_edk_v1.board_atlas.json)
    # Imperial Settlement Kit v1 im 53-60 + Veraken Chain FX im 61 (2026-12-19)
    "PROPMAP": ("file", "content/props.json"),
    # mechanics v4
    "CHARS": ("dir", "content/characters", "char"),
    "CLASSES": ("dir", "content/classes", "class"),
    "ABILITIES": ("dir", "content/abilities", "ability"),
    "ARTTREES": ("dir", "content/trees", "tree"),
    "UTILITIES": ("dir", "content/utilities", "utility"),
    "ENEMIES": ("dir", "content/enemies", "enemy"),
    "AIMOD": ("dir", "content/ai", "ai"),  # enemy AI behaviour modules (design/rules/enemy-ai.md)
    "RULES": ("file", "content/rules/mechanics.rules.json"),
    # Act II gameplay foundations (design/rules/act2-systems.md)
    "STATUSES": ("file", "content/rules/status_effects.statuses.json"),
    "FACTIONS": ("file", "content/rules/factions.factions.json"),
    "ACT2R": ("file", "content/rules/act2_systems.systems.json"),
    "ALLYACT": ("dir", "content/ally_actions", "ally"),
    "MEMORIES": ("dir", "content/memories", "memory"),
    "LA2": ("file", "content/levels/test_act2_systems/test_act2_systems.level.json"),  # test arenas (tools/layout_act2_tests.py)
    "LA2DLG": ("dir", "content/levels/test_act2_systems/dialogue"),
    "A2LV": ("glob", "content/levels/act2_*", "level"),   # Act II campaign levels {id: level} (tools/layout_act2_campaign.py): registered as a group
    "A2LVDLG": ("glob", "content/levels/act2_*/dialogue", "dialogue"),
    "CAMPAIGN": ("file", "content/campaigns/book_one.campaign.json"),
    "ITEMS": ("dir", "content/items", "item"),  # item names/descriptions for give_item
    "PERC": ("file", "content/rules/perception.presentation.json"),  # perception profiles + cue library (presentation only)
    "CINE": ("glob", "content/levels/*/cinematics", "cinematic"),  # cinematics (design/rules/cinematics.md); authoring formats compiled by tools/cinefx.py
    "EVENTS": ("glob", "content/levels/*/events", "event"),
    "QUESTS": ("dir", "content/quests", "quest"),  # shadows2d.quest/1 (design/rules/narrative.md); planning records filtered by tools/questfx.py  # shadows2d.event/1 (design/rules/cinematics.md "Event scripting"); normalised by tools/cinefx.py
    "PORT": ("file", "art/atlases/prototype/portraits.json"),
    "ACX": ("file", "art/atlases/prototype/alex_combat.json"),  # tools/build_alex_combat.py (art/requests/alex_combat.json)
    "ACFX": ("file", "art/atlases/prototype/alex_combat_fx.json"),
    "ACP": ("file", "content/presentation/alex_combat_art.json"),  # Alex combat art presentation (presentation only)  # generated by tools/build_portrait_atlas.py
    # character & animation framework (design/rules/character-appearance.md; runtime engine/shared/charfx.js)
    "COSTUMES": ("dir", "content/costumes", "costume"),
    "SACTIONS": ("dir", "content/actions", "action"),  # semantic actions
    "PAIRED": ("dir", "content/paired_actions", "paired"),
    "ATTACH": ("dir", "content/attachments", "attachment"),
}

# Data-only masters (v4): the build strips "_" comment keys from them, and extract_prototype.py
# never writes them back (the engine copy has no comments, so the repo file stays the master).
DATA_ONLY = {"KEYNAME", "STATUSES", "FACTIONS", "ACT2R", "ALLYACT", "MEMORIES", "COSTUMES", "SACTIONS", "PAIRED", "ATTACH", "CHARS", "CLASSES", "ABILITIES", "ARTTREES", "UTILITIES", "ENEMIES", "AIMOD", "RULES", "CAMPAIGN", "ITEMS", "PERC", "CINE", "EVENTS", "PORT", "QUESTS", "ACX", "ACFX", "ACP", "ASSET_POLICY"}

