# Level 2: Breakfast with Dad (`level2_breakfast`)

Sunday breakfast with Chuck at the diner.

- Level: `level2_breakfast.level.json` (master; injected into the engine by `tools/build_prototype.py`)
- Dialogue: `dialogue/diner_sunday_breakfast.dialogue.json` (main scene), `dialogue/l2_server.dialogue.json`
- Authored scene source and converter (`scene_diner.py`, `check_scene.py`) still to be moved in from
  `diner_scene_integration.zip` → `scenes/` and `tools/`
- Open: TRANSITION `afternoon_with_chuck` is a todo on the last node

TODO: write the full brief using `content/levels/_template_level/brief.md` as the shape.

## Plate beat cinematic (2026-12-02)

Node `breakfast` attaches `cinematics/diner_booth_plate.cinematic.json`: a closer booth two-shot, then Chuck's plate slide
as a silent beat. Hand/plate art is still missing (see `design/rules/cinematics.md`). The cinematic hands back to
the normal booth framing at `breakfast_finish`.
