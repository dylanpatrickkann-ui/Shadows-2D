"""Which prototype constants live where in the repo (shared by extract/build scripts).

Each entry: constant name in engine/prototype/index.code.html -> master file in the repo.
  ("file", path)  the constant is that JSON file
  ("dir",  path)  the constant is a dict {id: dialogue} built from every *.dialogue.json in path
  ("dir",  path, suffix)  same, from every *.<suffix>.json in path (e.g. "char")
build_prototype.py injects these masters into the engine; extract_prototype.py --apply writes them.
"""
MAP = {
    "L1": ("file", "content/levels/level1_errand/level1_errand.level.json"),
    "L1DLG": ("dir", "content/levels/level1_errand/dialogue"),
    "L2": ("file", "content/levels/level2_breakfast/level2_breakfast.level.json"),
    "L2DLG": ("dir", "content/levels/level2_breakfast/dialogue"),
    "L3": ("file", "content/levels/level3_arkham_park/level3_arkham_park.level.json"),
    "L3DLG": ("dir", "content/levels/level3_arkham_park/dialogue"),
    "LCT": ("file", "content/levels/test_camera_bedroom/test_camera_bedroom.level.json"),  # camera test level
    "META": ("file", "art/atlases/prototype/atlas_meta.json"),
    "HENV": ("file", "art/atlases/prototype/haven_env.json"),
    "HKIT": ("file", "art/atlases/prototype/haven_kit.json"),
    "PROPMAP": ("file", "content/props.json"),
    # mechanics v4
    "CHARS": ("dir", "content/characters", "char"),
    "CLASSES": ("dir", "content/classes", "class"),
    "ABILITIES": ("dir", "content/abilities", "ability"),
    "ARTTREES": ("dir", "content/trees", "tree"),
    "UTILITIES": ("dir", "content/utilities", "utility"),
    "ENEMIES": ("dir", "content/enemies", "enemy"),
    "RULES": ("file", "content/rules/mechanics.rules.json"),
    "CAMPAIGN": ("file", "content/campaigns/book_one.campaign.json"),
    "ITEMS": ("dir", "content/items", "item"),  # item names/descriptions for give_item
}

# Data-only masters (v4): the build strips "_" comment keys from them, and extract_prototype.py
# never writes them back (the engine copy has no comments, so the repo file stays the master).
DATA_ONLY = {"CHARS", "CLASSES", "ABILITIES", "ARTTREES", "UTILITIES", "ENEMIES", "RULES", "CAMPAIGN", "ITEMS"}
