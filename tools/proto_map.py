"""Which prototype constants live where in the repo (shared by extract/build scripts).

Each entry: constant name in engine/prototype/index.code.html -> master file in the repo.
  ("file", path)  the constant is that JSON file
  ("dir",  path)  the constant is a dict {id: dialogue} built from every *.dialogue.json in path
build_prototype.py injects these masters into the engine; extract_prototype.py --apply writes them.
"""
MAP = {
    "L1": ("file", "content/levels/level1_errand/level1_errand.level.json"),
    "L1DLG": ("dir", "content/levels/level1_errand/dialogue"),
    "L2": ("file", "content/levels/level2_breakfast/level2_breakfast.level.json"),
    "L2DLG": ("dir", "content/levels/level2_breakfast/dialogue"),
    "META": ("file", "art/atlases/prototype/atlas_meta.json"),
    "HENV": ("file", "art/atlases/prototype/haven_env.json"),
    "HKIT": ("file", "art/atlases/prototype/haven_kit.json"),
    "PROPMAP": ("file", "content/props.json"),
}
