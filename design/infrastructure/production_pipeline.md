# Production pipeline (infrastructure phase 3)

One command line for the whole project, an incremental build that knows what depends on what, manifest-driven art
ingestion with staged review and explicit approval, visual QC, standard AI handoffs, a storage audit and a
consolidated development report. Nothing here changes the engine, gameplay, narrative or art: the tools call the same
builders as before, and every standalone script still works on its own.

Related: [art packages and QC](art_packages.md) · [AI handoffs](handoffs.md) · [phase 3 report](phase3_report.md) ·
tracker `studio_tracker.json`.

## The `shadows` command

`./shadows <command>` (macOS/Linux), `shadows.bat <command>` (Windows) or `python tools/shadows.py <command>`.
Every command takes `--json` (machine-readable output on stdout) and prints its run time to stderr
(`[shadows build: 0.1s]`). Commands that change files have `--dry-run`.

| command | does |
|---|---|
| `doctor` | Python, Pillow, numpy, scipy, Playwright, Chrome, Node, git; repo layout; ledger; stale outputs |
| `status` | short development report: build state, validation, missing art, QC, tests, open tasks |
| `build [targets] [--full] [--explain] [--dry-run] [--list] [--deps T] [--downstream] [--no-art]` | incremental build (below) |
| `test [--full] [--only NAME]` | quick suites by default; `--full` adds the room renderer, fog, studio e2e and the engine regression harness; writes `build/reports/test_report.json` |
| `validate` | `tools/validate.py` |
| `art import PKG [--approve --yes] [--dry-run] [--force]` | stage an art package; `--approve` promotes it after review ([art packages](art_packages.md)) |
| `art approve ID --yes` · `art propose BOARD` · `art audit` · `art review [ids] [--anim]` | promote a staged package · frame proposals for one board · art inventory · visual QC |
| `room render LEVEL [ROOM]` · `room graph LEVEL` · `room patch check|apply PATCH` | PNG render (`tools/render_room.py`) · connectivity · AI room patches |
| `context [--check]` | regenerate `ai_context/` (incremental previews) |
| `gallery [render|index|status]` | phone-friendly screenshots by level and room, newest first ([visual review](visual_review.md)) |
| `handoff new|validate|complete|list` | AI handoff and completion manifests ([handoffs](handoffs.md)) |
| `review [--tests]` | full development report `build/reports/dev_report.{md,json}` |
| `audit storage` | read-only storage audit `build/reports/storage_audit.{md,json}` |
| `clean [--apply]` | dry run by default: untracked reproducible artifacts only |
| `studio [--port N]` | the room editor (Shadows 2D Studio) |

## Incremental build (`tools/build_graph.py`)

Targets, in dependency order:

| target | inputs | outputs |
|---|---|---|
| `atlas:<id>` (one per `art/requests/*.board_atlas.json`) | the manifest + every source image it names | its atlases, kit JSON, library `art/sheets/<id>/`, its entries in `atlas_meta.json` (shared) |
| `portraits` | `art/sheets/*/portraits/*` | `portraits_atlas.png`, `portraits.json` |
| `manual:<id>` (legacy builders: cut_library_pieces, cut_character_sheet, …) | manifest + sources | — staleness only: these builders are not byte-reproducible, so they are reported (`manual-stale`), never run automatically |
| `registry` | `content/**` | `build/registry.json`, `build/schemas/` |
| `validate` | content, atlas metadata, art registries | — (must print OK) |
| `prototype` | engine code, content, atlas metadata, every engine-loaded asset | `engine/prototype/index.html`, `build/prototype_assets.json` |
| `ai_context` | content, art, engine code, tracker, handoffs, infrastructure docs | `ai_context/` |
| `visual_review` (needs a browser; runs in CI, or by name) | content, engine code, engine-loaded assets | `ai_context/gallery/` |

A target's fingerprint is the SHA-256 of its command, configuration, every input file's content hash and every tool's
content hash (plus the graph version). File hashes are cached by size and modification time in
`build/.build/file_hashes.json`, so a no-op build reads no image twice. State (fingerprints, input and output hashes,
timings) is in `build/.build/state.json`, written atomically after each finished target, so an interrupted build keeps
what it finished.

- **fresh** — fingerprint unchanged and outputs as recorded: skipped.
- **stale** — inputs, tools or config changed (`--explain` lists which): rebuilt.
- **missing** — an output was deleted: rebuilt.
- **drifted** — an output was edited by hand since the build recorded it: reported, never overwritten silently. Name
  the target (`shadows build prototype`) to rebuild it, or port the edit into its master.
- **never** — no build recorded.

`--full` rebuilds every selected target. `--downstream T` rebuilds T and everything after it. `--deps T` prints the
resolved inputs. `--no-art` skips the atlas targets (seconds instead of minutes).

**Determinism.** A full and an incremental build give the same bytes: the board-atlas builder orders sources by name
(set iteration order varied between runs before), writes atlases and JSON atomically (readers never see a partial
file), and keeps an explicit `lazy_levels: []`. `tests/pipeline/test_build_graph.py` rebuilds a committed cast in a
scratch root and compares bytes.

**Ownership ledger.** The build never runs the layout generators; `content/generated_ledger.json` and
`tools/generated_guard.py` are untouched. Generated rooms keep their protection.

## Storage audit and cleanup (`tools/repo_audit.py`)

`shadows audit storage` classifies every tracked file (canonical source art, source art without an approval record,
engine-loaded runtime files, builder outputs, handoff masters pending integration, approved references, previews,
superseded art, content, code, docs), reports size per category, the largest files, byte-identical duplicates (with the
space deduplication would free), the sources needed to regenerate runtime art and the unreferenced art that could be
archived. It changes nothing: archiving, deduplication, history rewrites and Git LFS are author decisions.

`shadows clean` lists only **untracked, reproducible** paths: `build/dist`, `build/room_renders`, `build/editor_cache`,
`build/qc`, extraction scratch, staged art packages that were **already approved**, `__pycache__`, and temporary files
left by interrupted writes. Tracked files, anything under `art/`, and staged packages still awaiting review are never
candidates. `--apply` removes exactly the listed paths.

## Development report (`tools/dev_report.py`)

`shadows review` writes `build/reports/dev_report.{md,json}`: git state, build freshness (stale, drifted, manual
builders with changed inputs), validation, AI context freshness, missing runtime files and characters without art, art
awaiting integration (handoff masters, approved sources not cut, staged packages, open art handoffs), QC counts, the
last test run, repository size, open engineering tasks (`studio_tracker.json`), handoffs and recent content commits.
`shadows status` prints the short form. The JSON is the data a Studio dashboard panel would read; the AI context reads
the same handoff and tracker files (`ai_context/registry/handoffs.json`).

## Studio hot reload

The studio polls `GET /api/changes?path=<level>` every two seconds (local only; nothing is written). When the open
level changes on disk and there are no unsaved edits, it reloads in place and keeps the room and selection; with unsaved
edits it warns and keeps them (a save would be refused as a revision conflict). Changes to the level's dialogue or
cinematics, to runtime atlases and metadata, or to the engine code reload the preview iframe in the same room. A
changed prefab library refreshes the Prefabs tab.
