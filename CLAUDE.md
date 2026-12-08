# Shadows 2D — notes for Claude

2.5D RPG based on the novel *City of Shadows*. This repo is the master copy of all game content.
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
  through the asset manager (`loadAtlas(META.x,'@asset:…')`, `LAZY_CASTS`, `AM.img('@asset:…')`), never `data:` URLs.
- Level, dialogue and atlas data are NOT edited inside the engine: their masters are the files listed in
  `tools/proto_map.py` (`content/levels/...`, `art/atlases/prototype/*.json`), and the build injects them.
- After editing code or masters, run `python tools/build_prototype.py` to rebuild the playable `index.html`.
- Mechanics v4 data (`CHARS`, `CLASSES`, `ABILITIES`, `ARTTREES`, `UTILITIES`, `ENEMIES`, `RULES`, `CAMPAIGN`) is
  injected from `content/` too; in the code copy they are `{}` placeholders. Spec: `design/rules/spec/`; open items and
  placeholders: `design/rules/open-questions.md`. Never promote a DRAFT/placeholder to locked without the user.
- Render scale (`design/rules/render-scale.md`): the canvas is 1920×1088 by default but everything is drawn in the
  960×544 logical space. Never use `cv.width`/`cv.height` as logical sizes: use `LW()`/`LH()` and `setCanvasLogical(w,h)`.
- After any engine change: `python tests/regression/harness.py run` must print OK (it serves the page with the repo's
  artwork via `tools/proto_serve.py`, pins every asset for the probes, then runs the unpinned asset-loading test). A baseline value may only change if
  it is added to `tests/regression/expected_changes.json` with a reason.
- The prologue's room master and dialogue, including the rooftop scene, live in
  `content/levels/prologue_party/`. The prototype build injects both through `tools/proto_map.py`.
- Cinematics live in `content/levels/<level>/cinematics/*.cinematic.json` and dialogue portraits in
  `art/sheets/<character>/portraits/` (packed by `python tools/build_portrait_atlas.py`); see `design/rules/cinematics.md`.
- If a newer `index.html` arrives (e.g. a build artifact), run
  `python tools/extract_prototype.py engine/prototype/index.html --apply` to regenerate the code copy,
  the images and the extracted constants (see `build/prototype_extract/REPORT.md`).

## Workflow
- New content: `python tools/new.py <type> <id> --name "..."`.
- After any content change: `python tools/validate.py` (must print OK), then `python tools/build_registry.py`.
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
