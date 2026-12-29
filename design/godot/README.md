# Godot transition

The game moves from the JavaScript page to Godot 4 (GDScript). The author had it merged into `main` on 2026-12-26; the page stays the reference and the Studio's
preview engine until the transition is finished ([ROADMAP.md](ROADMAP.md)).

- What is still missing, and defects found: [COMPATIBILITY.md](COMPATIBILITY.md) · content coverage (generated): [COVERAGE.md](COVERAGE.md)
- Measurements: [PERFORMANCE.md](PERFORMANCE.md) · phases: [ROADMAP.md](ROADMAP.md) · modules and open decisions: [ARCHITECTURE.md](ARCHITECTURE.md) · builds and Steam: [STEAM.md](STEAM.md)
- How to run it: [engine/godot/README.md](../../engine/godot/README.md) · tests: [tests/godot/README.md](../../tests/godot/README.md)

## Decisions (author, 2026-12-26)

1. The game ships on **desktop**, and must be compatible with **Steam**. Desktop builds only from now on: no web or mobile build.
2. The engine transition is finished **before anything else**. Act II work on the page is paused.
3. The defects found during the audit are fixed.

## State

**Act I is playable from New Game to the end card in Godot, from a desktop build, with the same masters as the page.** No level was made by
hand and no schema changed. What the author has not done yet: play it on real hardware and approve the look.

| Question | Evidence |
|---|---|
| Same behaviour? | 71 recordings of the page are replayed and compared after every step: the 15 levels, the whole act in one run (27,653 steps), six random fights with every Art, a level-up and menu session, and (phase 5) all 84 enemy archetypes with AI, all 84 Act II encounters, every Act II room with traps, watchers or Mist, and scenes for statuses, factions, objectives, wards, breakables, restraint, followers, routes, every utility and puzzle, scrying, memories, Devour, mind sweep and drills. All equal. |
| Same quests? | Every one of the 92 quests is walked three ways through the page's own module and through ours: 6,371 steps, 0 differ. |
| Same space? | 88 rooms, 12,081 checks of depth, elevation, colliders, props, spawns and camera: 0 differ. |
| Same look? | A full frame of every 150th step of all recordings (171 frames, HUD included): median difference 0.2% of the picture; 4 frames over 2%, each explained. |
| Saves? | 47 saves the page wrote at its checkpoints load to the same place, flags, party and inventory. |
| A real build? | The Linux build draws all 15 levels; the whole act plays with only the files a build carries. Windows and macOS builds are made but have not been started on those systems. |

The recordings cover one route through the story and random fights. They do not cover every branch.

## Native Godot or our own code

| System | Choice | Why |
|---|---|---|
| Drawing, tint, particles, light map, colour effects | Native canvas items and shaders | Direct match, and the graphics card does the work. |
| Threaded image loading, fonts, input, windows, export | Native | No reason to own these. |
| Audio | Native buses and players; what is heard is decided by `runtime/audio.gd` | [audio.md](../rules/audio.md). Only this engine has sound. |
| Depth order | Ours, on native draw order | Godot's Y-sort has no second key; rooms rely on `floor depth + sort offset`, then list order. |
| Movement, floor depth, elevation, collision, hits | Ours | Boxes in x/z with a height. Godot's 2D physics has no floor depth. |
| Enemy AI, encounters, Arts, quests | Ours | They run existing data. |
| Scripts, cinematics, dialogue, saves, camera | Ours | They run the output of `cinefx.py`; a Godot timeline or scene per level would be a second master. |
| Menus | Drawn by us, same layout as the page | Control nodes would be a redesign. |

## Studio, Cinematic Director, Animation Workbench

They stay the authoring tools and are unchanged: they write `content/`, and Godot reads the same files.

- Preview in Godot: the Studio's "Play in Godot" button, or `python tools/godot/preview.py <level> [--room r | --cinematic c]`. Unsaved Studio edits are
  included; the window stays open and follows.
- Tuning without code: the Studio tab "Tuning" (or `python tools/tuning.py`) edits the numbers of enemies, AI modules, statuses, faction relations,
  encounter systems, ally actions, utilities, Alex's combat drawings and what rooms do (wards, Mist, traps, watchers, breakables, drills, readings, fog); the tab "Encounters" edits objectives, persistence and rewards. Both engines read the result.
- Their built-in previews still embed the page, so the page stays in the repository as the preview engine for now (roadmap phase 6).

## Rules (author, 2026-12-29: Godot is the game, the page previews; [DIVERGENCES.md](DIVERGENCES.md))

- Masters stay in `content/` and `art/`. Nothing under `engine/godot/data/` is edited.
- New gameplay is written in Godot only, with a test of its own in `engine/godot/tests/`. The page changes only when a preview would fail or mislead.
- The page's recordings stay as a guard. One that no longer applies is named in `tests/godot/retired.json` with a reason.
