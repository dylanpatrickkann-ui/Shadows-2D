# Test: Level 5 scenery and perception (`test_level5_systems`) — scene context

Region: new_innsmouth · order: test · engine key: `l5test` · master: `content/levels/test_level5_systems/test_level5_systems.level.json` · TEST LEVEL

Party: evan · start: train_cabin_test · tracker: type=level, written=yes, art_requested=no, art_in=no, integrated=yes, tested=yes

**Summary:** Engine test environment for design/rules/animated-backgrounds-and-perception.md. Not campaign content: a placeholder train cabin (animated scenery behind four windows) and a placeholder New Innsmouth study (scripted perception cues, independent of Sanity and Awakening). F8 opens the debug panel.

**Goal:** Ride the train (E at the levers changes speed), then sit down in the study (E at the chair).

Design docs: —

Preview: `ai_context/previews/scenes/test_level5_systems.webp` (all rooms); per room `ai_context/previews/rooms/test_level5_systems__<room>.webp`

## Rooms

| room | name | size | npcs | exits | props/triggers |  | painted plate |
|---|---|---|---|---|---|---|---|
| `train_cabin_test` | Train cabin (scenery test) | 420×360 | white_cap_guy | innsmouth_study_test | 0/3 |  |  |
| `innsmouth_study_test` | New Innsmouth study (perception test) | 300×360 | phone_girl, white_hoodie_girl, white_jacket_guy, red_cap_guy | train_cabin_test | 0/1 |  |  |


## Runtime art loaded for this level (0.0 MB on disk, plus shared boot art)

_none_


## Dialogue

_none_


## Characters (packs in `ai_context/characters/`)

`evan`, `phone_girl`, `red_cap_guy`, `white_cap_guy`, `white_hoodie_girl`, `white_jacket_guy`

## Retrieval

- Edit the master JSON above (and dialogue under its folder), never `engine/prototype/index.html`.
- Room render at game scale: `python tools/render_room.py test_level5_systems <room> -o out.png`.
- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.
