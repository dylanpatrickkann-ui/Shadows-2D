# Shadows 2D — project files

The master copy of everything in the game. If it isn't in this folder, it doesn't exist yet.

## Four rules
1. **One master file per thing.** Every character, enemy, item, level, dialogue and sprite sheet has one file.
   `build/` (registry, gpt-pack, engine bundle) is generated from these files — never edit it by hand.
2. **Everything has an id** (`snake_case`, unique across the game) and is referenced only by id.
   Files are named `<id>.<type>.json`, e.g. `construct_drone.enemy.json`.
3. **Words in markdown, numbers in data.** `design/` explains rules for humans; `content/` holds the numbers
   the engine reads. A number lives in one place only.
4. **Raw input is never edited.** ChatGPT output goes into `inbox/` or `art/source/` untouched; cleaned versions
   are made from it.

## Where things go
| Folder | What | Who edits |
|---|---|---|
| `design/` | Rules, story, characters, world (markdown) | You + ChatGPT propose, you decide |
| `content/` | Engine data: characters, npcs, enemies, items, abilities, trees, utilities, classes, rules, campaigns, levels, flags | Claude integrates |
| `content/levels/<level_id>/` | One level: level JSON, brief, dialogue, scenes, art requests | ChatGPT writes, Claude integrates |
| `art/requests/` | Art requests shared by several levels (characters, enemies) | ChatGPT / Claude |
| `art/source/` | Raw generated images, untouched | ChatGPT output |
| `art/sheets/` | Normalised sheets (grid, baseline, alpha fixed) | Claude (tools) |
| `art/atlases/` | Packed atlases + meta the engine loads | Claude (tools) |
| `audio/` | Sound files; `audio/placeholder/` is synthesized stand-ins, not final (`design/rules/audio.md`) | Made and approved separately |
| `tools/` | Scripts | Claude |
| `tests/` | Regression + acceptance tests for the prototype, validator tests | Claude |
| `build/` | Generated: registry.json, gpt-pack, engine bundle | Nobody (generated) |
| `ai_context/` | Generated, committed: AI retrieval index, packs and previews (start at `ai_context/INDEX.md`) | Nobody (generated; `ASSISTANT_PROTOCOL.md` by hand) |
| `engine/` | Game / prototype code | Claude |
| `inbox/` | New ChatGPT output waiting to be filed | You drop files here |
| `TRACKER.csv` | Status of every piece of content | Everyone |

## The loop for anything new
1. **Brief** — decide what it is and create it: `python tools/new.py enemy rust_hound --name "Rust Hound"`
2. **Author** — give ChatGPT the template + current gpt-pack; it fills it in.
3. **Drop** — save ChatGPT's output into `inbox/` (or attach it to Claude).
4. **Integrate** — Claude files it, sets stats from the rules, cuts art, updates flags + tracker.
5. **Check** — `python tools/validate.py`, then playtest.
6. **Sync** — `python tools/build_registry.py`, rebuild the gpt-pack, re-upload it to ChatGPT.

## Commands
One entry point: `./shadows <command>` (Windows: `shadows.bat`, or `python tools/shadows.py`). `./shadows --help` lists
them; every one takes `--json`. Details: `design/infrastructure/production_pipeline.md`.
```
./shadows doctor                    # dependencies and repository health
./shadows status                    # build state, validation, missing art, QC, tests, open tasks
./shadows build                     # incremental: rebuilds only what changed (--full, --explain, --dry-run, --list)
./shadows test [--full]             # quick suites (validation, pipeline, editor, AI context); --full adds browser + regression
./shadows art import PKG.zip        # stage an art package for review; --approve --yes promotes it (design/infrastructure/art_packages.md)
./shadows art review                # visual QC report with contact sheets (build/qc/)
./shadows handoff validate FILE     # AI handoff / completion manifests (design/infrastructure/handoffs.md)
./shadows review                    # consolidated development report (build/reports/dev_report.md)
./shadows audit storage             # read-only storage audit;  ./shadows clean  lists reproducible artifacts (dry run)
./shadows studio                    # room editor (Animation Workbench and Cinematic Director tabs)
./shadows characters report         # costume / animation / portrait coverage and art still needed (build/reports/character_coverage.md)
./shadows cinematics report         # cinematic / event findings, assets, memory (build/reports/cinematic_coverage.md)
./shadows cinematics context ID     # AI context package for one cinematic;  cinematics patch check|apply FILE;  cinematics handoff ID TASK
```
The standalone scripts still work:
```
python tools/new.py <character|npc|enemy|item|ability|tree|utility|level|dialogue|scene|artreq> <id> [--name ..] [--level ..]
python tools/validate.py            # consistency check (add --strict, --todos)
python tools/build_registry.py      # regenerate build/registry.json + build/schemas/
python tools/build_ai_context.py    # refresh ai_context/ (index, packs, previews; CI does this on main)
python tests/regression/harness.py run   # rebuild prototype, regression + acceptance + asset-loading tests
python -m http.server 8000                # then play http://localhost:8000/engine/prototype/index.html
```

## Conventions
- Ids: `snake_case`. Levels `levelN_name`. Flags `<topic>_<value>`. Sprite frames `todo_*` until art exists.
- Templates start with `_` and are skipped by the tools. Keys starting with `_` (like `_notes`) are comments.
- `"TODO"` in a value marks something unfinished; `validate.py --todos` lists them.
- Coordinates, conditions, effects and dialogue rules: see `design/rules/content-format.md`.

## Desktop room editor

Run `python tools/room_editor/server.py`, then open `http://127.0.0.1:8765`.
On Windows, double-click `start-room-editor.bat`. Edit JSON-backed rooms with the live game renderer, drag placement, scale controls, guides, undo/redo, and validated saves to the checked-out branch. See [editor instructions](tools/room_editor/README.md). No automatic commits or merges.
