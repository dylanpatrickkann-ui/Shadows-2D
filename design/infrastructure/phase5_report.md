# Infrastructure Phase 5: cinematic director and event scripting (2026-12-08)

## Summary

The engine's existing cinematic runner and script runner were extended rather than replaced: one runtime, one finite
vocabulary (`engine/shared/cine_vocabulary.json`, inlined into the engine, read by the validator and served to the
Studio). Authoring formats (timelines, templates, staging arrangements, staging markers, macro steps) are compiled into
ordinary engine steps by `tools/cinefx.py` at build time, so the game, the Studio preview and the validator read
identical data, and every legacy cinematic passes through untouched. Events (`shadows2d.event/1`) run on the script
runner. The Studio gained a "Director" tab that previews through the engine runtime. Rules and formats:
`design/rules/cinematics.md` "Event scripting and timelines".

## 1. Audit and the diner seating CI failure

Existing capabilities found and kept: `startCine` / `cineRun` (intro, dialogue with per-line cues, outro, shots, walks,
moves, poses, letterbox, skip with once-only effects), `updScript` (walk_to, move_to, go, say, bark, action,
paired_action, camera_reveal, prop moves), conditions (`cond`), effects (`runEffects`), room triggers, CharFX semantic,
paired and attachment actions, perception cues and intrusions, the asset manager. No competing runtime was added.

**Diner seating CI** (`test-diner-seating.yml`, failing since 2026-12-04): not a game regression.
1. The workflow never installed `scipy`, which `tools/cut_library_pieces.py` (imported by `cut_evan_diner.py` via
   `build_evan_master.py`) needs: every run stopped at the import.
2. Behind it, the step compared the regenerated atlas by bytes (`git diff --exit-code`). Regenerating locally gives
   **identical pixels** but different PNG bytes (Pillow/zlib build), so it would have failed even with scipy.
Fixed: scipy installed; `tools/check_art_unchanged.py` compares decoded RGBA pixels (other files byte for byte). The
diner probes pass (Chuck booth 90/90). The workflow's final regression step still meets the two pre-existing Level 3
probe failures below, which wait for an author decision (phase 3 report), so it will stay red until those are decided.

## 2. Delivered

| Deliverable | Where | Status |
|---|---|---|
| Unified event scripting | `ev*`, `scriptStep` in `engine/prototype/index.code.html`; `content/levels/<level>/events/` | done |
| Expanded action library | `cineExt` (actor, camera, environment, dialogue, flow, audio interface) | done (audio: logged, no bus) |
| Timeline and event formats | `tools/cinefx.py` (compile, validate), `tools/schemas.py` | done |
| Studio Cinematic Director | `tools/room_editor/modules/cinematics.js`, `bridge.js` (cine*), `server.py` `/api/cine/*` | done |
| Visual staging and blocking | staging markers + overlay (drag, paths, camera framing, draw order), `content/staging/` (9) | done |
| Dialogue and animation sync | `dialogue` step (`until`), `speaker_shots`, cues, `action` waits, paired actions | done |
| Templates | `content/cinematic_templates/` (14) | done |
| State ownership / interruption | `cineRelease`, `PRES`, `cineSaveView`, error capture, watchdog | done |
| Context exports / patch imports | `cinefx.py context|patch|handoff`, Studio export / import, `tools/handoff.py` | done |
| Coverage and validation reports | `build/reports/cinematic_coverage.{json,md}`, `ai_context/registry/cinematics.json`, `validate.py` | done |
| Representative scenes | rooftop, Steamworks Skyrail, Steamworks station | done (3 migrated, rest compatible) |
| Documentation and tests | `design/rules/cinematics.md`, `content-format.md`, READMEs; 3 new suites | done |
| Tracker | `design/infrastructure/studio_tracker.json` (track `cinematics`) | done |

### Representative scenes (migrated; everything else untouched)
- **Prologue rooftop** (`prologue_rooftop_sit`): intro rewritten as a timeline with a named staging marker
  (`alex_seat`) and a sync barrier after the variable-length walk. The approved seat contact, framing, cues, dialogue,
  release and end are identical: the existing rooftop probes pass (71/71) and a test asserts the exact seat values.
- **Steamworks Skyrail**: the fixed-duration sequence as camera / pair / environment / world tracks; a test checks
  every beat time (0, 2.4, 5.8, 8.4, 10.6, 13.0, 15.2, 16.8 s).
- **Steamworks station**: an instance of the `approach_and_hold` template; it compiles to exactly the original seven
  steps.
- Both Steamworks files are generator-owned: the migration was ported into `tools/steamworks_staging.py` (the
  generator now writes these forms byte for byte; ledger updated by the generator, nothing adopted).
- Breakfast with Chuck, the Steamworks entrance/hallway/balcony, the opening reel, the diner booth, the study, the
  hospital escape and the Rose / Blue Rose scenes were audited and left in their current format (backward compatible).
- No new narrative content: test cinematics and events exist only inside the probes.

## 3. Engineering notes

- **Timelines**: tracks compile to parallel lanes with waits; dialogue clips are sync points (the clock stops until the
  player advances); `sync` clips are barriers; variable-length steps push later clips on their own track; `until` /
  `revert` generate restore steps; `if` makes a branch. Overlaps, clips inside a dialogue window and dependency cycles
  are errors.
- **Dialogue**: `{"dialogue": {"node", "until"}}` stops *before* entering `until`, so that node's effects run exactly
  once, when a later step enters it. A speaking pose held `until` the dialogue clip stays on screen however long the
  player reads.
- **Ownership**: everything a cinematic changes for presentation is restored on completion, skip, abort, error and
  watchdog. A step that throws aborts with a diagnostic instead of stranding the player. Mid-cinematic saves store the
  pre-cinematic place and committed appearance. Held animations: an `action` wait ends when the animation reaches its
  hold (found while testing: `gesture` and `pick_up` hold on Alex's sheet, so a naive wait would never end); `max`
  bounds every action wait.
- **Preview**: persistent effects and outcomes are listed, never applied; no events fire; once-only state is not
  recorded. Scrubbing restarts from the room's first spawn and simulates fixed 1/60 s frames: same input, same result.
- **Studio**: no editor-only interpretation; the server compiles drafts with the build's compiler, and playback is the
  engine. A pre-existing hot-reload race in `editor.js` (loading a stale room id after a level switch) surfaced through
  the Director and was fixed. The context screenshot is a 960-px JPEG reference image; no game art is resampled.
- **Fixes found along the way**: `compile_cinematic` mutated its input (deep copy now); a template id collided with a
  semantic action id (renamed `examine_object_scene`); the AI-context drift extractor now reads script steps from
  `scriptStep`; `tests/validator/test_v4_rules.py` stages `engine/shared` (the validator reads the vocabulary).

## 4. Limitations and deferred work

- **Audio**: the engine has no audio bus. `music` / `ambience` / `sfx` / `volume` are validated, logged in `S.audio`,
  reported (`audio_no_backend`, validator warning) and never pretended to play.
- **Events**: one event runs at a time (the script runner is single); others queue. `dialogue_choice` and `interact`
  fire through the `{"event": id}` effect rather than a dedicated trigger. Combat ability use is not a trigger
  (exploration utilities are). No content events were authored (no new narrative).
- **Parallel script lanes** pause together while a conversation is open (the game pauses scripts during dialogue).
- **Studio**: dragging actor start positions is done through staging markers and `place` (not by dragging NPCs
  directly); paired and attachment placement are previewed by playing the scene. The full dialogue graph editor is
  a later phase (the Director has a read-only node inspector). Track visibility and locking are editor state (not saved).
- **Asset preload**: the report lists each cinematic's pose and costume atlases and decoded memory, and warns where a
  costume changes mid-scene without `prefetch_appearance`. Automatic preloading was not added because it would change
  asset-loading baselines. Poses drawn from NPC sheets count under the character coverage report (they show 0.0 here).
- **Eldritch presentation**: cinematic controls for perception cues, intrusions, fog, ambient light, lights, fades and
  sanity branches. Evan's pencil-sketch casting and Alex's shadows / teeth / red eyes stay character art reached
  through their own semantic actions: nothing was homogenized. A sanity environment editor is still planned.
- Pre-existing, unchanged, author decision pending: Level 3 probes "every room composes from a Haven recipe" and
  "existing rooms: no lighting pass" (`tower_lobby`, `tim_apartment`); `tests/validator` "untouched content validates"
  (fails identically on `main`); the room renderer workflow.

## 5. Performance (headless Chromium, `tests/regression/cinefx.js`)

| Measure | Result |
|---|---|
| Cinematic simulation step (rooftop intro) | 0.008 ms / frame (gameplay step 0.02 ms) |
| Cinematic draw | 0.94 ms / frame |
| Deterministic scrub, rooftop to `two_shot` | 89 frames in 0.4 ms |
| Room transition (enter + release) | 0.01 ms |
| Playable page | 1,445,922 bytes (vocabulary inlined, ~12 KB) |
| Decoded pose atlas memory | rooftop 0.4 MB, diner booth 4.8 MB (unchanged; no art added or resampled) |

## 6. Tests

| Suite | Result |
|---|---|
| `tests/regression/cinefx.js` (new, inside the engine; render scale 1 and 2) | 54/54 |
| `tests/cinefx/test_cinefx.py` (new: compiler, templates, staging, findings, events, patches, saves, context, handoffs, build) | 34/34 |
| `tools/room_editor/test_director_e2e.py` (new; 3 consecutive runs) | 38/38 |
| Engine regression harness | 94 baseline values, **0 unexpected differences**, 0 page errors; every suite passes except the 2 pre-existing Level 3 probes |
| Cinematics + dialogue portraits / Character framework / Chuck booth / combat | 71/71, 49/49, 90/90, 189/189 |
| Studio e2e / editor e2e | 59/59, 32/32 |
| `./shadows test` quick suites | all pass except `validator rules` (pre-existing, identical on `main`) |
| `python tools/validate.py` | OK |

Acceptance criteria (brief §17): 1 existing cinematics compatible (harness, probes); 2 timeline saves valid data
(Director e2e); 3 runtime and editor playback agree (same compiler output; e2e compares it to the build); 4 sequential
and parallel; 5 semantic actions; 6 paired actions; 7 dialogue waits; 8 camera and logical coordinates; 9 appearance
keeps identity; 10 temporary state restored; 11 interruption releases ownership; 12 checkpoints and reload; 13 missing
asset diagnostics; 14 persistent effects once; 15 preview does not mutate state (all in `cinefx.js`); 16 patch revision
conflicts (unit and e2e); 17 combat unchanged (189/189); 18 artwork fidelity (no art changed; harness pixel probes
unchanged); 19 incremental builds (`prototype` depends on `tools/cinefx.py` and `engine/shared/*.json`; new
`cinematic_coverage` target; unit test); 20 representative scenes in the playable engine (rooftop and Steamworks chain
probes, rooftop scrub).
