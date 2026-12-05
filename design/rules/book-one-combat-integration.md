# Book One reviewed combat: integration record

Handoff: `Book_One_Reviewed_Combat_Claude_Handoff.zip`, revision 2 (2026-12-05). All nine trees author-approved; numbers
are initial playtest targets. Supersedes the preliminary Part One combat handoff (its roster was not imported).
Base commit: `4a9c1cc` (main, 2026-12-05). Nothing in the handoff had been engine-tested; everything below was.

## What changed
| Area | Files |
|---|---|
| Abilities | 64 new masters in `content/abilities/` (scaffolded with `tools/new.py`); `shadow_strike`, `shadow_blade`, `shadow_claw`, `devour`, `precognition` updated in place (ids kept). `shadow_bolt` is one shared file. |
| Trees | all nine `content/trees/{evan,alex,sophetia}_*.tree.json` filled (71 entries, 69 ids). Other characters' trees untouched. |
| Characters | `story_grants` for Evan, Alex, Sophetia (proposed schedule, see open questions). Stats, growth, Sanity/Mana, art untouched. |
| Flags | `power_sketch_evan`, `power_chronokinesis_alex`, `power_time_stop_alex` (registered, set by no content yet). |
| Rules | `content/rules/mechanics.rules.json`: `units`, `spell_attack` (OPEN), `arts`, `control`, `teleport`, `time_freeze`; the 75 signature cost marked superseded for Time Stop. |
| Engine | `engine/prototype/index.code.html` (+ rebuilt `index.html`): shared Arts primitives replacing the single strike runner, Time Stop freeze clock, Light Bolt basic, Mana HUD bar, provisional-hero drawing (no silent Evan fallback), authored Sketch sites, stacking upgrades vs exclusive forms, save migration, menu sections. Basic combo, dash, Sanity bands, Breakdown, regen and AI untouched except for the hooks listed in `combat.md`. |
| Schema / validator | `tools/schemas.py` (new kinds `basic`/`foundation`, `delivery`, `acquisition`, `prop_sketch`), `tools/validate.py` (grant vs Art-choice rules, modifier-owner leakage, story grant flags), `tools/ai_checks.py` (`buff` action, `magical`/`dispellable` attack flags). |
| Tests | `tests/regression/book_one_combat.js` (188 checks, in the harness); `v4_acceptance.js` fixtures moved to the reviewed model (grants are no longer bought); `tests/validator/test_v4_rules.py` (+6 negative cases; copy step fixed); `utilities_node.cjs` (mock fixes so the Node fallback runs again). |
| Art | `art/requests/book_one_combat_art.json` (descriptions), `tools/combat_art_inventory.py`, generated `art/requests/book_one_combat_art_inventory.{md,csv}`. No art generated or changed. |
| Docs | `design/rules/combat.md` (Arts), `stats.md` (Spell Attack, costs), `open-questions.md` ("Book One reviewed combat"), `TRACKER.csv`, `INTEGRATION_QUEUE.md`, `tests/README.md`. |

## Results
- `python tools/validate.py`: OK. `python tools/combat_art_inventory.py --check`: every ability art key described.
- `python tests/regression/harness.py run`: regression baseline 94 values, **0 unexpected differences**; page errors 0;
  v4 acceptance 92/92; **Book One reviewed combat 188/188**; every other probe as on main. Three failures are
  pre-existing on main and unrelated (Level 3 Haven recipe grades, room lighting pass list, fog drift speed).
- `python tests/validator/test_v4_rules.py`: 60 pass; the one failure ("untouched content validates" under `--strict`)
  is pre-existing on main (unknown-person warnings). On main the suite could not run at all (missing atlas JSON in its
  temp copy); fixed.
- Node fallback: utilities 35/35, utilities batch 2 39/39.
- `tests/render_room` and `tests/fog`: same 2 + 2 failures as main.
- Rebuilding untouched main reproduces its `index.html` byte for byte, so the `index.html` diff is this change only.

## Migration and saves
`save_version` unchanged. `migrate()` now calls `migrateArts`: unknown ability ids are dropped from learned / story /
mods / loadout / toggles; a node bought with an Art choice that is now a grant (Shadow Strike, Blade, Claw, Precognition,
Devour under the old model) moves to `story` and its choice is refunded once. Idempotent (tested twice in a row).
The freeze, constructs, fields, decoys and buffs are transient and never serialized.

## Playtest notes
Hits to kill the construct drone at level 1 (`build/book_one_combat_report.json`): Evan combo 4 (unchanged reference),
Shadow Strike 3, Bolt 4, Lance 3, Cleave 2, Falling Weight 2; Alex combo 6 (unchanged), Strike 5, Gnashing Maw 4,
Savage Rush 4; Sophetia Light Bolt 7, Light Lance 3. The Spell Attack candidate makes five Mind choices more than double
Sophetia's Light Bolt by level 6 (20 → 48 damage); warlock damage does not change between Body and Mind builds.
Time Stop sustained: base casts at 0/21/42/63 s at 30, 60 and 120 FPS; all three upgrades 0/17.25/34.5 s.

## Unresolved
Open values, the proposed grant schedule, missing tiers and every behaviour chosen where the design was silent:
`open-questions.md` → "Book One reviewed combat". Art: 102 of 104 keys missing (`art/requests/book_one_combat_art_inventory.md`);
visible effects are provisional procedural drawings; Sophetia draws a labelled provisional figure until her sheet exists.
