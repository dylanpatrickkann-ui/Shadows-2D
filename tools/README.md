# Tools

| Script | Does |
|---|---|
| `shadows.py` | The unified CLI (`./shadows`, `shadows.bat`): doctor, status, build, test, validate, art, room, context, handoff, review, audit, clean, studio; `--json` everywhere (`design/infrastructure/production_pipeline.md`) |
| `build_graph.py` | Incremental build graph: targets, inputs, tools, outputs; fingerprints by content hash; fresh/stale/missing/drifted; `build/.build/state.json` |
| `art_ingest.py` | Art packages (`shadows2d.art_package/1`): validate, stage, 14-step processing in `build/art_staging/<id>/`, explicit approval (`design/infrastructure/art_packages.md`) |
| `art_qc.py` | Visual QC of atlases, kits and portraits: structural errors vs heuristic warnings, annotated contact sheets, animated previews (`build/qc/`) |
| `handoff.py` | AI handoff/completion manifests (`shadows2d.handoff/1`, `shadows2d.completion/1`): new, validate, complete, list (`design/infrastructure/handoffs.md`) |
| `dev_report.py` | Consolidated development report (`build/reports/dev_report.{md,json}`) |
| `repo_audit.py` | Read-only storage audit and the dry-run-by-default `clean` (untracked reproducible artifacts only) |
| `new.py` | Creates a new character/npc/enemy/item/ability/tree/utility/level/dialogue/scene/artreq from its template |
| `validate.py` | Checks ids, required fields, references, TODOs, v4 schemas and rules (`--status` lists LOCKED/DRAFT/OPEN) |
| `schemas.py` | JSON Schemas for the repo-owned v4 formats (used by validate/build_registry) |
| `build_registry.py` | Writes `build/registry.json` and `build/schemas/*.schema.json` for the gpt-pack (`build_registry()` is reused by `build_ai_context.py`) |
| `generated_guard.py` | Ownership guard for the layout generators: never overwrite hand-edited rooms/files/flags (`content/generated_ledger.json`; `status`, `adopt`) |
| `room_graph.py` | Room connectivity derived from a level (exits, scripted moves, cinematics): broken exits, missing spawns, unreachable rooms |
| `room_patch.py` | Structured room patches (`shadows2d.room_patch/1`) for ChatGPT round trips: `check` / `apply` with conflict detection |
| `room_editor/` | The room editor / studio (`server.py`): see `room_editor/README.md` |
| `build_ai_context.py` | Writes `ai_context/` for ChatGPT/Claude retrieval: `INDEX.md`, registries (characters, assets, animations, levels, dialogue, engine capabilities, art status), character and scene packs, incremental WebP previews, `DRIFT.md`. Settings: `ai_context_config.json` (regions beyond Haven). See `ai_context/ASSISTANT_PROTOCOL.md` |
| `extract_prototype.py` | Splits a built prototype page into engine code and level/dialogue JSON (also unpacks images from older single-file builds) |
| `build_prototype.py` | Rebuilds the playable page from `index.code.html` and the masters; artwork stays external (`--dist DIR`: self-contained folder, `--report`: asset groups and sizes) |
| `proto_serve.py` | Local HTTP server for the page + repo artwork, used by the harness and the screenshot/preview tools |
| `proto_map.py` | Which engine constant comes from which master file |
| `cut_library_pieces.py` | Cuts a handoff board set into a library + engine atlas from a crop manifest (`art/requests/*_extraction.json`) |
| `cut_character_sheet.py` | Normalises a character animation board into a 112 px atlas + `atlas_meta.json` entry (e.g. `art/requests/rose_sheet.json`; Darcy moved to `tools/build_board_atlas.py`) |
| `detect_board_frames.py` | Proposes frame rects on illustrated boards (row or 2D mode) + debug overlay; review aid, never writes manifests |
| `crop_portraits.py` | Crops portrait cells from an approved portrait board into a library |
| `build_evan_master.py` | Verify and slice the approved Evan master, then rebuild his runtime atlases and portrait library. Run before `build_prototype.py` after changes to `art/requests/evan_master.json`. |
| `build_portrait_atlas.py` | Packs every `art/sheets/*/portraits/` library into the prototype portrait atlas (`PORT`) |
| `layout_level6.py` | Interlude I + Level 6 opening; imports the Level 5 station/plaza so the geometry has one source |
| `assess_alex_candidates.py` | Frame-by-frame assessment of the Level 4 Alex candidate boards; review-only candidate atlas (never touches `alex_atlas.png`) |
| `layout_alex_bedroom.py` / `layout_level4.py` | Level 4 room layouts in engine px -> merged into the level JSON (bedroom / every other room) |
| `screenshot_level.py` | Headless review screenshots from a shots JSON (not a test) |
| `render_room.py` | Whole-room PNG for art/layout review from the level JSON and artwork; Pillow only, no browser (`RENDER_ROOM.md`) |
| `render_room_parity.py` | Dev only (Playwright): compares `render_room.py` with the real engine, per room or `--all` |
| `render_room_browser.py` | The previous Chromium renderer: one camera frame with HUD, for gameplay framing checks |
| `fog.py` | Fog banks/ribbons/sheets of any thickness and opacity, sprite merge with transparency, room preview, the engine `fog_atlas` (`atlas`), moving GIF/WebP previews (`animate`) (`FOG.md`) |
| `fog_presets/` | Room `"fog"` presets (light_mist, ground_fog, rolling_banks, whiteout) for `--fog` and for pasting into levels (`design/rules/room-fog.md`) |

Python 3.9+. `jsonschema` is used if installed (schema checks are skipped otherwise).
Tests (`tests/`) also need Playwright for Python and Chrome.

## To move in from existing packages
- `scene_diner.py`, `check_scene.py` (diner_scene_integration.zip)
- `scene_rooftop.py`, `check_rooftop.py` (rooftop_scene_integration.zip)
- `build_library.py`, `comps.py`, `build_kit.py`, `recipes.py` (Haven environment)
- gpt-pack's `validate.py` and schema generator → rename to `validate_schema.py`

Later: one generic `scene_to_dialogue.py` for all scenes, an atlas builder, and `build_bundle.py` for the engine.
