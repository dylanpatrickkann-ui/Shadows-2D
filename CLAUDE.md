# Shadows 2D — notes for Claude

2.5D RPG based on the novel *City of Shadows*. This repo is the master copy of all game content.

**Start every task here:** `./shadows task context --type <t> --id <id>` (types: `./shadows task types`; table and
routine commands in `ai_context/ASSISTANT_PROTOCOL.md` section 0). The briefing names the files, rules, commands,
tests, dependencies and open author decisions for the task in 4–9 KB; read only what it names, then
`ai_context/INDEX.md` for anything it does not cover. Do not walk or grep the tree first, and do not fetch artwork
until the briefing or a pack points at it.

Read `README.md` for the layout and the four rules. Short version:

- One master file per thing; `build/` is generated, never hand-edited.
- Ids are snake_case and unique; files are `<id>.<type>.json`.
- Formulas live in `design/rules/`, numbers in `content/`. Never duplicate a number.
- Raw ChatGPT output (`inbox/`, `art/source/`) is never edited; move it to its home and process copies.

## Engine
- `engine/prototype/index.html` is the playable page (code + injected data, ~1 MB; generated). Artwork is NOT embedded:
  the engine's asset manager loads every `@asset:<repo path>` at run time (`design/rules/asset-loading.md`). Play it over
  HTTP from the repo root: `python -m http.server 8000` → `http://localhost:8000/engine/prototype/index.html`.
  `python tools/build_prototype.py --dist build/dist` makes a self-contained folder (page + only the artwork it uses).
- Read and edit `engine/prototype/index.code.html` instead: the same code before the masters are injected. Name images
  through the asset manager (`AM.img('@asset:…')`), never `data:` URLs. Levels, sheets, casts and kits are never registered in code:
  `art/registry.json`, `content/level_registry.json`, `tools/registry.py` (`design/rules/art-registry.md`).
- Level, dialogue and atlas data are NOT edited inside the engine: their masters are the files listed in
  `tools/proto_map.py` (`content/levels/...`, `art/atlases/prototype/*.json`), and the build injects them.
- After editing code or masters, run `python tools/build_prototype.py` to rebuild the playable `index.html`.
- Performance (`design/rules/asset-loading.md`, `render-scale.md` "Static stage"): rooms and cinematics stream their art; budgets
  are in `engine/shared/asset_policy.json`. Sprite canvases are trimmed: use `frameW()` / `frameFull()`, not `canvas.width`. Anything
  new that draws behind the characters must be part of `stageKey()`. After changing loading, caching or drawing run
  `python tests/perf/check_performance.py` and `python tests/perf/pixel_ab.py <old page> <new page>`. Overlay: F7.
- Mechanics v4 data (`CHARS`, `CLASSES`, `ABILITIES`, `ARTTREES`, `UTILITIES`, `ENEMIES`, `RULES`, `CAMPAIGN`) is
  injected from `content/` too; in the code copy they are `{}` placeholders. Spec: `design/rules/spec/`; open items and
  placeholders: `design/rules/open-questions.md`. Never promote a DRAFT/placeholder to locked without the user.
- Render scale (`design/rules/render-scale.md`): the canvas is 1920×1088 by default but everything is drawn in the
  960×544 logical space. Never use `cv.width`/`cv.height` as logical sizes: use `LW()`/`LH()` and `setCanvasLogical(w,h)`.
- After any engine change: `python tests/regression/harness.py run` must print OK (it serves the page with the repo's
  artwork via `tools/proto_serve.py`, pins every asset for the probes, then runs the unpinned asset-loading test). A baseline value may only change if
  it is added to `tests/regression/expected_changes.json` with a reason.
- Whole campaign: `python tests/e2e/campaign.py` plays New Game to the end of Act I through the keyboard (`tests/e2e/README.md`). Run it after
  any change to hand-overs, checkpoints, leads, cinematics' ends or player input; give a new campaign level its route in `tests/e2e/routes.js`
  and its place in `content/campaigns/book_one.campaign.json` (the list is the play order; `./shadows campaign check` fails on a gap).
- The prologue's room master and dialogue, including the rooftop scene, live in
  `content/levels/prologue_party/`. The prototype build injects both through `tools/proto_map.py`.
- Character appearance, animation and actions (`design/rules/character-appearance.md`): costumes in `content/costumes/`,
  semantic actions in `content/actions/`, paired actions in `content/paired_actions/`, attachments in
  `content/attachments/`. Runtime `engine/shared/charfx.js` (inlined at `/*@include ...*/` by the build; edit that file,
  not the built page); `tools/charfx.py` mirrors its rules (validation, `./shadows characters report`). Appearance never
  changes gameplay identity; never inherit an animation from another costume unless it is listed and visually verified.
- Cinematics live in `content/levels/<level>/cinematics/*.cinematic.json` and dialogue portraits in
  `art/sheets/<character>/portraits/` (packed by `python tools/build_portrait_atlas.py`); see `design/rules/cinematics.md`.
- Cinematic director and events (`design/rules/cinematics.md` "Event scripting and timelines"): one vocabulary
  `engine/shared/cine_vocabulary.json` (inlined by the build). Timelines, templates (`content/cinematic_templates/`),
  staging (`content/staging/`), markers and macro steps are compiled by `tools/cinefx.py` at build time; the engine runs
  them on its existing cinematic and script runners. Events: `content/levels/<level>/events/*.event.json`. Never put
  persistent effects in staging (outcomes go in `end` / `on_complete`). Check: `python tools/cinefx.py check` (in
  validate.py); runtime probe `tests/regression/cinefx.js`; Studio tab "Director".
- Act II systems (`design/rules/act2-systems.md`): statuses, factions, followers, wards, Mist, hazards, stealth, drills, scrying,
  objectives and routes are data on rooms, encounters and `content/rules/`; engine glue `engine/shared/act2_systems.js`. Test arenas:
  Testing → Act II systems. Reuse these before scripting a one-off.
- Lighting (LightFX, `design/rules/room-lighting.md`): runtime `engine/shared/lightfx.js` (inlined; edit that file). Rooms with
  `lighting.influence` use the layered model (background multiply + per-entity tint); rooms without it keep the screen
  model. Lighting changes are the `lighting` effect / cinematic step (presentation only). Probe `tests/regression/lightfx.js`,
  profile `tests/perf/lighting_perf.js`, test level `content/levels/test_lighting/`. Values in dressed rooms are DRAFT.
- Narrative framework (Phase 6; `design/rules/narrative.md`): Studio tab "Dialogue" (graph + text editing of the existing
  dialogue format, engine-runtime preview on a throw-away state), `./shadows dialogue ...` (`tools/dialoguefx.py`) and
  `./shadows flags ...` (`tools/flagindex.py`: derived flag/reference index, safe renames). `content/flags.json` stays the
  one flag declaration; never add a second narrative state store. Quests (Phase 6B): `content/quests/*.quest.json`,
  runtime `engine/shared/questfx.js` (state only in `quest:<id>:...` flags), mirror `tools/questfx.py` (`./shadows quest`),
  encounters / interactions / templates `tools/worldfx.py` (`./shadows world`); Studio tabs "Quests" and "Encounters".
  Campaign (Phase 6C): `./shadows campaign check|progress|simulate` (`tools/campaignfx.py`: derived model, continuity,
  bounded progression search; never resolves `design/gdd/production/open_decisions.json`), Studio tabs "Campaign" and
  "Playtest". Narrative replies are `shadows2d.narrative_patch/1` (`./shadows narrative patch`). Cross-system tests:
  `tests/integration/test_phase6_integration.py` (engine scenarios, campaign, Studio round trip; noncanonical `zz_it_`
  fixtures only). Authoring guide: `design/AUTHORING_GUIDE.md`; status: `design/infrastructure/studio_tracker.json`.
- If a newer `index.html` arrives (e.g. a build artifact), run
  `python tools/extract_prototype.py engine/prototype/index.html --apply` to regenerate the code copy,
  the images and the extracted constants (see `build/prototype_extract/REPORT.md`).

## Godot transition (on `main` since 2026-12-26)
- Author's decisions 2026-12-26: desktop only, Steam-compatible. The transition is done; Act II production resumed 2026-12-29.
  Start at `design/godot/README.md`; runtime `engine/godot/`, exporter and reference recorder `tools/godot/`.
- Phase 5 (Act II systems) goes in four groups, one branch each: `design/godot/ROADMAP.md`. Modules, extension points and open decisions:
  `design/godot/ARCHITECTURE.md`. A new word for enemies goes into `runtime/ai_more.gd` and `runtime/support.gd`; a new archetype is data only.
- Combat numbers: Studio tab "Tuning" or `python tools/tuning.py show|set enemy/<id>` (validated; keeps the file's layout). Numbers are the author's.
- **Godot is the game and the only engine that ships; the page only previews for the Studio, Director and Workbench** (author, 2026-12-29;
  `design/godot/DIVERGENCES.md`). New gameplay goes into Godot alone, with a test in `engine/godot/tests/`; `python tests/godot/test_godot.py` must print OK.
  Change the page only when a preview would fail or mislead, and keep the data formats engine-independent.
- Sound (Godot only): `design/rules/audio.md`, `python tools/audiofx.py check|needs`. All audio is placeholder until the author approves files; never mark it approved.
- People and rooms of Act II (Yarth, Gretta, Rainoc, the debrief, the chamber, Alainne): sheets and kits by name in `design/levels/act2/APPROVED_ART_INTEGRATION.md`; Mays, Tulio's combat sheet, Imperial soldiers,
  the Kindred creature, the spider, pilgrims and painted Couronne: `design/levels/act2/PRELUDE_ART_INTEGRATION.md`; Case, his drones and field gear: `design/levels/act2/CASE_DRONES_ART_INTEGRATION.md`;
  bandits, brigand, highwayman, poacher: `design/levels/act2/IRREGULARS_ART_INTEGRATION.md`. Caves and mines: `tools/cave_look.py`, `design/levels/subterranean_edk/INTEGRATION.md`. New art for a finished scene: a
  `restage` block of `./shadows scene write` rewrites its directions and cannot touch its words.
- Write Act scenes as text: `./shadows scene write FILE` (dialogue, staging, quest steps, triggers in one page) and `./shadows dress` (a room's look from
  approved kits); `design/rules/screenplay.md`. Whole places (interiors, settlements, camps, wilderness, linked levels, new scenery for greybox
  rooms): `./shadows generate`, `design/rules/world-generation.md`, agent `.claude/agents/world-builder.md`. The files they write are ordinary masters. State of Act II: `design/levels/act2/FINISHED.md`.
- See a change in Godot: `python tools/godot/preview.py <level> [--room r | --cinematic c]`, or the Studio's "Play in Godot" button.
- Never hand-make a scene, level or resource in Godot: everything comes from `content/` and `art/` through `tools/godot/build_content.py`.

## Workflow
- One CLI: `./shadows <command>` (`python tools/shadows.py`; `design/infrastructure/production_pipeline.md`). `./shadows
  build` is incremental (hashes of inputs, tools and config; `--explain` says why); `./shadows test` runs the quick
  suites, `--full` adds the browser and regression suites; `./shadows status` / `review` report the state.
- Art packages: `./shadows art import <zip>` stages, validates and QCs; promotion needs `art approve <id> --yes` and every
  file marked approved in its `art_package.json` (`design/infrastructure/art_packages.md`). Never infer approval.
- AI handoffs: `design/handoffs/<task_id>.handoff.json` / `.completion.json` (`design/infrastructure/handoffs.md`).
- `./shadows clean` is a dry run by default and only ever lists untracked reproducible artifacts.
- New content: `python tools/new.py <type> <id> --name "..."`.
- After any content change: `python tools/validate.py` (must print OK), then `python tools/build_registry.py`.
- Visual review: `ai_context/gallery/` (screenshots by level and room, newest first) is generated by `./shadows gallery` and by CI;
  `design/infrastructure/visual_review.md`.
- AI context: `ai_context/` is generated by `python tools/build_ai_context.py` (CI keeps it current on `main`); after the
  task briefing, read `ai_context/INDEX.md` instead of walking the tree. Never edit it by hand except `ai_context/ASSISTANT_PROTOCOL.md`.
- Layout generators (`tools/layout_*.py`) write through `tools/generated_guard.py`: they refuse to overwrite rooms/files
  edited by hand since they were generated (`content/generated_ledger.json`). Port the edit into the generator or adopt
  the unit (`python tools/generated_guard.py adopt <file>#room:<id>`); never delete the ledger to get past a conflict.
- Room editor / studio: `python tools/room_editor/server.py` (usage `tools/room_editor/README.md`; prefabs in
  `content/prefabs/`; room patches `tools/room_patch.py`). Infrastructure status: `design/infrastructure/studio_tracker.json`.
- New files in `inbox/`: file each one into its home folder, update `content/flags.json` and `TRACKER.csv`,
  then remove it from `inbox/`.
- ChatGPT authors text and art; it never sets combat numbers. Stats come from `design/rules/stats.md`.

## Conventions
Coordinates, conditions, effects and dialogue rules: `design/rules/content-format.md`.
Art sheet rules and sizes: `art/README.md`.
Art fidelity: every art asset runs at maximum resolution. When adding assets, evaluate the engine and the existing files
for anything that lowers visual fidelity (atlas density below the zoom of the rooms that use it, downscaling on import,
lossy encoding, unsmoothed plate scaling) and report the memory cost per level with the result.

## Book One design
- Game design document: `design/gdd/README.md` (pillars, structure, leads, story power schedule, progression), with the
  full play-order map in `design/gdd/campaign_map.md`, the three-lead Act II in `design/gdd/act2_three_routes.md`,
  open decisions in `design/gdd/decisions.md` and level briefs in `design/gdd/briefs/`.
- Production register: `design/gdd/production/units.csv` lists every Book One unit (Act I, the fifteen Act II hubs and
  their quests, K01–K19, P01–P14, G01–G19) with brief, level id, status and blockers. Update its row when a unit is
  briefed, registered or built, then run `python tools/production_report.py` (must print OK).
- Canon and adaptation reference: `design/adaptation/README.md` (bible, chapter plans, reveal and power gates).
  Tag every beat [C] canon / [A] approved adaptation / [P] proposal; never promote [P] to canon without the author.
