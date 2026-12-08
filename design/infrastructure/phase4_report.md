# Infrastructure Phase 4: character and animation framework — implementation report

Date: 2026-12-08. Rules and formats: `design/rules/character-appearance.md`. Tracker: `design/infrastructure/studio_tracker.json`
(track `characters`). Branch `infra/phase4-character-framework`.

## 1. Audit (before implementation)

`main` at `840e6e6`. All 46 remote branches were listed. The phase builds only on systems already on `main` (AI context
pipeline, Studio phase 2, production pipeline phase 3). Nothing unmerged was required.

| capability | found on main | result |
|---|---|---|
| Character definitions | `content/characters/*.char.json` (gameplay only) | kept; identity stays there |
| Appearance variants | **separate NPC records per look** (`alex_hospital`, `alex_study`, `alex_scene_b`, `alex_companion`, `rose_escape`); level `player.appearance` outfit/carry rules; room `hero_sprite`, `hero_scene`, `hero_outfit`, `hero_seating` | partial, scattered → costumes bind all of them (`legacy` block), ids unchanged |
| Hero/NPC renderers | `drawHeroUnscaled` (one long priority chain), `npcSheetFrame`, `drawNpcUnscaled`, cinematic `drawCineActor`, booth seating | extended with adapters; legacy paths untouched |
| Atlases / animation metadata | `atlas_meta.json` `anims`/`fps`/`hold_last`/`no_mirror`/`no_shadow`; hero sheets without `anims` (frame-name runs); cast actors in `chars` | partial → canonical record built from it losslessly |
| Costume implementation | `heroLook()` + `<hero>_<outfit>` sheet naming; `LAZY_SHEETS` (`into`, `merge`, `replaces`) | partial → costume format + resolver |
| Portrait resolution | `portraitFor` with an Alex-only outfit prefix rule, explicit-only entries | reproduced exactly through costume `portraits` |
| Animation playback | per-path fps defaults (hero 7, NPC 4), `p.pose` / `once` / `hold` / `live` | kept; semantic actions use the unified timing |
| Cinematic actions | `CINE` poses `{atlas, frames, fps, anchor, density}` | unchanged; framework exposes interfaces for the timeline |
| Combat animation | Evan `evan_attacks` jab/cross/hurt, Alex stagger, `artPose` | untouched (timing lives in abilities/rules) |
| Asset manager | `AM` scopes shared/cached/level, `ensureSheet`, `ensureCast`, `castsFor` | reused; no new loading path |
| AI context registries | `animations.json`, `art_status.json`, `engine_capabilities.json` | + `character_coverage.json` |
| Studio asset browser | costume/animation sets as thumbnails strips | + Animation Workbench tab |
| Production / art tools | art packages, QC, handoffs, CLI | + `./shadows characters`, build target `character_coverage` |
| Infrastructure tracker | `animation_gesture_library`, `cinematic_timeline_editor` planned | updated |

Gaps found: no single resolver for appearance; no inheritance rules (silent fallback was "frame missing → own idle0"
in some paths and "fall back to Evan's sheet" in one); no portrait policy beyond Alex; no attachments; paired sprites
existed only as room-level hero sprite swaps or cinematic composites; no coverage reporting.

## 2. What was built

- **Runtime** `engine/shared/charfx.js`: unified animation metadata, library, identity/costume/appearance resolution,
  animation resolution (own → substitute → explicit inheritance → diagnostic + policy), semantic actions, portraits,
  attachments, controller state machine, paired plans and positions. Inlined by `tools/build_prototype.py`
  (`/*@include …*/`, folded back by `extract_prototype.py`), served to the Studio, `require`d by tests.
- **Engine adapters** (`index.code.html`): `heroCostume`, `cfxSheet`, pending-swap hero sheet (no placeholder flash),
  NPC appearance override, `cfxAct` / `cfxStop` / `cfxBusy`, unified-timing action drawing, attachments (on both the
  action path and the legacy hero path), paired actions (combined + tracks), costume-aware portraits, effects
  (`appearance`, `prefetch_appearance`, `expression`, `action`, `stop_action`, `attach`, `detach`, `paired_action`,
  `end_paired_action`), script steps (`action`, `paired_action` with `wait`), interruption on `enter()` / reload, owner
  release at script end, saves (`appearance`, `expressions` only when set), level hand-over carry.
- **Masters**: 20 costumes, 20 semantic actions, 5 paired actions, 6 attachments, templates for costumes and actions.
  Schemas in `tools/schemas.py`, validator types in `validate.py`, injection in `proto_map.py`, gpt-pack registry
  entries in `build_registry.py`.
- **Validation and reports**: `tools/charfx.py` (`check`, `report`, `resolve`), `./shadows characters`, build target
  `character_coverage`, AI context `registry/character_coverage.json` with `art_needed`.
- **Studio**: Animation Workbench (`modules/animation.js`, `/shared/charfx.js`, `/api/charfx/library`,
  `/api/charfx/coverage`; localhost-only like every route).
- **Docs**: `design/rules/character-appearance.md`, `content-format.md` (effects), `CLAUDE.md`, `README.md`, tracker,
  `TRACKER.csv`.

## 3. Representative migrations (existing art only)

| look | costume | how it was selected before |
|---|---|---|
| Alex hoodie (default) + scene actions | `alex_hoodie` (sheet `alex` + merge `alex_scenes`) | default hero sheet |
| Alex tank top (Level 4) | `alex_tank_top` (portrait prefix `tank_top_`, `dress` → `switch_to` hoodie) | level appearance rule `outfit: tank_top` |
| Alex hospital clothing | `alex_hospital_gown` (portraits `none`) | NPC id `alex_hospital` + lazy illustrated sheet |
| Alex Study seated / vitals | `alex_study_seated`, `alex_vitals` | NPC ids `alex_study`, `alex_scene_b` |
| Evan street / diner / Study / vitals / hospital | `evan_default` (+ `evan_attacks`), `evan_diner`, `evan_study`, `evan_vitals`, `evan_hospital` | hero sheet, `hero_seating`, `hero_scene` |
| Evan supporting Alex | `evan_alex_hospital_pair` (combined) → paired `evan_supports_alex` | room `hero_sprite` |
| Evan/Alex corridor poses | `evan_alex_hospital_scene_pair` → `evan_alex_corridor_scene` | room `hero_scene` |
| Chuck and Evan / Alex and Evan on the train | `evan_chuck_train_pair`, `evan_alex_train_pair` → paired train rides | NPC actor composites |
| Chuck default / diner | `chuck_default`, `chuck_diner` | NPC sheets |
| Rose field / staff disguise / escape | `rose_field`, `rose_hospital`, `rose_escape_encounter` | hero sheet, room `hero_outfit`, NPC id |
| Emera | `emera_default` | hero sheet |

No level file was rewritten: compatibility adapters map every legacy selector to its costume. No artwork, portrait,
costume design or narrative scene was created or changed. Costume ids that collided with NPC ids got a suffix
(`alex_hospital_gown`, `alex_study_seated`, `rose_escape_encounter`, `*_held` attachments).

## 4. Acceptance tests

| # | test | where | result |
|---|---|---|---|
| 1 | appearance switch keeps gameplay identity | `tests/regression/charfx.js` | pass |
| 2 | existing levels render through the compatibility layer | same (every room of 7 levels = legacy sheet) + 94 baseline values, 0 diffs | pass |
| 3 | costume-specific animations and portraits | same + vectors | pass |
| 4 | missing animations produce explicit diagnostics | same (Rose disguise `talk`) + node suite | pass |
| 5 | incompatible visual fallbacks prevented | same (tank top pickup, hospital cast) + vectors | pass |
| 6 | priorities and transitions predictable | same + controller suite | pass |
| 7 | one-shot actions complete and restore control | same | pass |
| 8 | paired actions stay synchronized | same (one clock, offsets) | pass |
| 9 | combined sprites never duplicate participants | same (draw counting) | pass |
| 10 | attachments follow their anchors | same (mirrored, test anchor) + node suite | pass |
| 11 | appearance survives save, checkpoint, hand-over | same | pass |
| 12 | scene interruptions never leave actors locked | same (script end, room change, reload) + watchdog | pass |
| 13 | Studio workbench previews actual runtime behaviour | `tools/room_editor/test_workbench_e2e.py` (byte-identical runtime, parity for all 20 costumes) | 18/18 |
| 14 | coverage reports identify deliberately missing test animations | `tests/charfx/test_charfx.py Coverage` | pass |
| 15 | combat timing and balance unchanged | jab duration with/without costume; Book One combat 189/189; abilities/rules untouched | pass |
| 16 | artwork resolution preserved | costume frames are the runtime atlas canvases at full density | pass |

Suites run on this branch:
- Engine regression harness: 94 baseline values, **0 unexpected differences**, 0 page errors. Every probe suite passes
  except 2 **pre-existing** content failures that fail identically on `main` (Level 3 "every room composes from a Haven
  recipe" and Room lighting "existing rooms: no lighting pass": `tower_lobby`, `tim_apartment`). New probe "Character &
  animation framework" 49/49, also at render scale 2.
- `./shadows test`: 7/8. The failing suite, `validator rules` ("untouched content validates", strict unknown persons
  such as `ambient_phone`, `barista`), fails identically on `main`. New suite `character framework` passes.
- Studio e2e 59/59, editor e2e 32/32 (staging now copies `engine/shared`), workbench e2e 18/18, node logic harness
  35/35, AI context tests pass. `ai_context` regenerated: no new drift.
- No baseline was changed.

## 5. Coverage findings (real content)

- `rose_hospital` has no `talk` or `hurt` frames. The engine has been drawing her idle frame for both. Now reported as
  engine-required art (`art_needed`).
- `diner_booth_plate` still uses its `art_needed` fallback (`chuck_diner plate_slide`).
- `alex_hospital_gown` shows no portrait (no hospital-clothes portraits exist; speculative art).
- No approved hand/back anchors exist, so held objects can't be shown over the art yet. That needs measured anchor
  data, not new art.
- `embrace`, `smoke` and `open_door` have no art (speculative). `support_ally` is played by the paired action.
- `test_level5_systems` uses the engine's placeholder `collapsed` pose (reported as a runtime fallback).
- Pending art: Alex/Evan Study poses (Alpha visual debt), `rose_escape` approved-source status.

## 6. Performance and memory

- The framework adds **no atlas** and no automatic loading. Costume art keeps its existing scopes (`LAZY_SHEETS` cached,
  `LAZY_CASTS` released with the level). Page size 1,329,090 → 1,393,560 bytes (+64 KB: runtime + masters).
  Asset-loading suite 20/20 with the same budgets.
- Costume atlases, decoded at full resolution (`build/reports/character_coverage.json` → `memory`). These are what
  the costumes of each level reference, shared atlases counted once, and already loaded by those levels today:
  Level 5 195.3 MB (alex, alex_scenes, alex_study_illustrated, level5_cast, study_hero_scene_cast), Level 4 183.7 MB
  (alex, alex_scenes, alex_tank_top), Prologue 163.8 MB, Level 1 104.9 MB, Hospital 91.0 MB, Level 6 11.5 MB.
  The heaviest single costume sheets are `alex_tank_top` 73.5 MB, `alex` / `alex_scenes` 55.1 MB each, `evan` 42.9 MB.
- No placeholder flash: an `appearance` whose art is not decoded keeps the previous sheet until it is. Use
  `prefetch_appearance` before a scripted change.

## 7. Deferred, and why

- **Legacy state selection inside the controller** (`animation_controller` partial). Locomotion, combat, skating and
  legacy `pose` steps still choose frames in `drawHeroUnscaled`. Moving them would change regression baselines and
  combat feel. The controller drives semantic, paired and cinematic actions and is ready to absorb the rest in its own
  change.
- **Hand/back anchors** (`attachments` partial). The system works and is tested. The approved frames have no measured
  anchors, and guessing them would misplace props.
- **Rewriting levels to explicit costumes/actions** (`character_content_migration` partial). Compatibility adapters
  cover every existing selector. New scenes should use the effects; existing ones need no conversion.
- **Automatic per-level costume prefetch**. It would alter asset-loading baselines.
- **Cinematic timeline editor**. Out of scope by design. Its interfaces are documented (§12 of the rules).
- **NPC appearance persistence for actors bound to a character** is supported at draw time (explicit appearance), but
  NPCs are still placed by their legacy actor ids. Per-NPC costume fields in level files are not added yet.

## 8. Compatibility limitations

- Combined costumes are owned by one character (`character: evan`) and list `represents`. Their portraits are the
  owner's.
- A costume of kind `npc`/`cast` cannot be the controlled hero's sheet (hero states need hero-format frames). The
  engine reports `costume_not_playable` and keeps the legacy sheet.
- `tools/charfx.py` reads the repository it lives in. Tests that copy content elsewhere still validate costumes
  against the original repository.
