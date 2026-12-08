# Infrastructure Phase 6A: narrative authoring (2026-12-08)

Audit: [phase6_audit.md](phase6_audit.md). Rules and formats: `design/rules/narrative.md`. Tracker: track `narrative`.

## Summary

The Studio gained a **Dialogue** tab that edits the existing `shadows2d.dialogue/1` files as a graph or as structured text,
validates through one Python module (`tools/dialoguefx.py`), and previews with the **engine's own** dialogue, condition
and effect runtime on a throw-away state. A derived **flag and reference index** (`tools/flagindex.py`) answers who sets,
clears and checks every flag, reports inconsistencies and performs safe renames. No dialogue file was migrated: all 107
round-trip through the text form byte for byte, and opening + saving without edits leaves files untouched.

## Delivered

| Brief item | Where | Status |
|---|---|---|
| 1 Visual dialogue graph editor | `tools/room_editor/modules/dialogue.js`, `server.py /api/dlg/*`, `tools/dialoguefx.py` | done |
| 1 Structured text mode | `dialoguefx.to_text / from_text` (lossless), Studio "Text mode", `./shadows dialogue text/import` | done |
| 1 Templates | `tools/dialogue_templates.json` (6 structural templates, TODO placeholders only) | done |
| 1 Compatibility adapters | none needed: one format in use; `scene.txt` converter added (`./shadows dialogue scene`) | done |
| 2 Preview and simulation | `bridge.js dlg*` (engine runtime), `S.preview.sandbox` in `runEffects`, `saveGame` guard; headless `./shadows dialogue preview` | done |
| 2 Configurable preview state | hero, party, flags, inventory, marks, Sanity, abilities, quest states (quests: Phase 6B) | done (reputation: not approved) |
| 2 Cinematic Director integration | expressions, portraits, `anim` / `npc_anim` / closeups play in the stage; `cinematic` references open the Director; cinematics/scripts/events are listed, not run, in a dialogue preview | done |
| 3 Global flag and reference index | `tools/flagindex.py`, Studio "Flags and references", `./shadows flags` | done |
| 3 Safe rename with preview | `flagindex.rename` (all-or-nothing, revision-checked, generator-owned units blocked) | done |
| 4 Dialogue consequences / reputation | mapping to existing approved mechanics + `scope` extension point | partial: reputation deferred ([P]) |
| AI registry | `ai_context/registry/narrative.json` (`tools/narrative_context.py`) | done |
| CLI, build, tests | `./shadows dialogue|flags`, build target `narrative_reports`, suites "narrative" (quick) and "dialogue editor e2e" (full), validator integration | done |

## Engineering notes

- **Engine change (small):** `runEffects` honours `S.preview.sandbox` (apply state effects to the preview copy, list world
  effects); `saveGame()` returns false while `S.preview` is set. Normal play never sets `S.preview`; the Phase 5 Director
  preview path is unchanged (its `S.preview` has no `sandbox`).
- **Preview isolation:** the bridge reloads the room before and after a preview, restores the original dialogue tree, and
  events cannot fire (`evHook` ignores previews). The e2e test compares flags, marks, inventory and `localStorage` before
  and after a preview that pays marks and sets flags.
- **Engine semantics found while testing:** a node with both `next` and `choices` shows the choices only; the validator's
  reachability and "no way out" analysis now follows that.
- **Flag index:** a door's `lockpick.flag` counts as a setter (the utility sets it). Engine code literals are indexed (role
  `engine`), so flags only the engine sets are not reported as "never set".
- **Layout:** automatic layered layout (deterministic); dragged positions go to `_layout`, stripped by the build.

## Findings on existing content (not changed)

- Dialogue: 0 errors, 5 warnings (`ichor` used as an item id in two prologue dialogues but not registered; Kit's `logo`
  node repeats a choice text and has only conditional choices).
- Flags: 0 errors, 5 warnings: the story power flags whose scenes are unbuilt are checked but never set (expected until
  those scenes exist). 21 info (declared but unused, set but never checked).

## Tests

| Suite | Result |
|---|---|
| `tests/narrative/test_narrative.py` (new: conformance, compatibility, validation, text mode, preview, flag index, renames, saves) | 22/22 |
| `tests/narrative/narrative_node.cjs` (engine `cond()` vectors) | 25/25 |
| `tools/room_editor/test_dialogue_e2e.py` (new; acceptance 1–4) | 30/30 |
| `./shadows test` quick suites | all pass except `validator rules` (pre-existing, identical on `main`) |
| `python tools/validate.py` | OK |
| Engine regression harness | see below |

Acceptance (brief): **1** existing dialogue files compatible (byte-identical round trip; untouched saves) · **2** graphs
edited and saved safely (add/connect/rename/delete, undo/redo, text mode as one undo step, invalid saves refused,
revision conflicts refused) · **3** conditional preview without modifying saves (engine runtime; state and
`localStorage` identical after the preview) · **4** flag references discoverable and validated (index, findings, rename).

## Incomplete or deferred

- Local reputation groups / derived reactions: deferred ([P] design).
- Graph editing of events (`shadows2d.event/1`) stays JSON (the Director lists their findings).
- Dialogue preview of a conversation that a cinematic stages (`attach: true`): preview the cinematic in the Director.

## Blockers and author decisions

None introduced by 6A. Content findings above are listed for the author; nothing was rewritten.
