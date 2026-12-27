# Authoring guide: content through data, templates and the Studio

Phase 6D. One page per routine job: where the master lives, how to make it (Studio tab or CLI), how to check it. The
detailed formats stay in their reference documents (linked); this guide only puts them in working order. For an AI
task, start with `./shadows task context --type <t> --id <id>` (`ai_context/ASSISTANT_PROTOCOL.md` section 0).

Ground rules for every step: one master file per thing, snake_case ids, `<id>.<type>.json`; no combat numbers,
rewards or economy values without the author; tag story beats [C]/[A]/[P]; never edit generated files (`build/`,
`ai_context/` except the protocol, `engine/prototype/index.html`); after any content change `python tools/validate.py`
must print OK. Launch the Studio with `./shadows studio` (usage: `tools/room_editor/README.md`).

## 1. Create a room

- Master: the level file `content/levels/<level>/<level>.level.json`, `rooms[]`. New level: `python tools/new.py level
  <id> --name "..."` (a small street you can play at once; both engines find it by its folder, `design/rules/art-registry.md`; fill `brief.md` first).
- Try it in the game: Studio button **Play in Godot** (your unsaved edits included).
- Studio **Rooms** tab: new room from a template, exits and spawns in both directions; **Assets** tab for kit frames;
  **Prefabs** for reusable groups. Rooms owned by a layout generator show their owner: port edits into the generator
  or adopt the room (`python tools/generated_guard.py adopt <file>#room:<id>`).
- Coordinates, floors, colliders: `design/rules/content-format.md`; camera and scale: `design/rules/camera-and-interior-scale.md`,
  `design/rules/render-scale.md`; lighting and fog: `design/rules/room-lighting.md`, `design/rules/room-fog.md`.
- Check: `./shadows room graph <level>` (connectivity, broken exits), `./shadows room render <level> <room>`.

## 2. Add an NPC

- In the room's `npcs[]`: `{"id", "character", "name", "pos": {"x", "y"}, "dialogue", "facing"}`. `character` must be a
  registered character, NPC (`python tools/new.py npc <id> --name "..."`) or cast-atlas actor; art comes from the
  character's sheet or cast (`./shadows characters report` lists what is missing; never borrow another costume's
  animation unless it is listed and verified, `design/rules/character-appearance.md`).
- Utility reactions on the NPC (`telepathy`, `charm`, `steal`) follow `design/rules/utilities-alpha.md`; Book Two
  utilities never sit on a Book One route (`design/rules/book-one-environmental-interactions.md`).

## 3. Create dialogue

- Master: `content/levels/<level>/dialogue/<id>.dialogue.json` (`shadows2d.dialogue/1`): `speakers`, `entry` rules
  (first matching condition wins), `nodes` with `lines`, `choices` (`text`, `next`, `if`, `effects`), `next`, `effects`.
  Format: `design/rules/content-format.md`; editor and text form: `design/rules/narrative.md` "Dialogue".
- Studio **Dialogue** tab: graph or text editing, validation, engine-runtime preview on a throw-away state. CLI:
  `./shadows dialogue new <id> --template <t>`, `./shadows dialogue check`, `./shadows dialogue preview <id>`.
- Flags: declare new ones in `content/flags.json`; find setters and readers with `./shadows flags show <flag>`; rename
  only with `./shadows flags rename` (all-or-nothing). There is no second narrative state store.

## 4. Assign expressions and gestures

- Expressions: a line object `{"speaker", "text", "expression"}` or a node `expression`, from the speaker's portrait set
  (`art/sheets/<character>/portraits/`, packed by `python tools/build_portrait_atlas.py`). Missing portraits are reported
  by the dialogue check.
- Gestures: node effects `anim` / `npc_anim` (and `expression`) from the character's semantic actions
  (`content/actions/`, `design/rules/character-appearance.md`). They are presentation only and never change state.

## 5. Create a quest

- Master: `content/quests/<id>.quest.json` (`shadows2d.quest/1`, `design/rules/narrative.md` "Quests"). State lives only
  in `quest:<id>:...` flags, so saves, checkpoints and hand-overs carry it.
- Start from a template: Studio **Quests** tab "New from template", or
  `./shadows world template quest <template> --id <id> --param key=value ... > content/quests/<id>.quest.json`
  (`./shadows world template` lists templates and required params). Templates write `status: planning`, TODO text and
  no rewards: planning records are never injected into the game until set to `implemented`.
- Objective types: `./shadows quest types` (protect / escort are not available). Alternatives share a `group`;
  `requires` orders objectives; a `turn_in` makes the quest wait for `{"quest": {"complete": id}}`. Rewards run once.
- Check: `./shadows quest check <id>`, `./shadows quest journal <id>`, `./shadows quest graph <id>`.

## 6. Add an encounter

- In the room's `encounters[]` (`design/rules/enemy-ai.md`): waves of registered enemy types, `auto_start` or a
  `start_encounter` effect, `on_clear` effects, reactions. Studio **Encounters** tab authors them in the live preview and
  refuses unregistered enemy types; templates: `./shadows world template encounter <template> ...`.
- Enemy stats come from the author and `design/rules/stats.md`, never from content authors.
- Check: `./shadows world check <level>` (an encounter nothing starts is reported).

## 7. Create a utility interaction

- On a prop: the utility's key (`telekinesis`, `arcane`, ...) plus the tags its handler needs; on an exit: `locked_if`
  plus the utility block. Catalog with owners: `./shadows world catalog`; Studio **Encounters** tab "Interactions" and the
  exploration overlay (`./shadows world explore <level> [room]`).
- Every utility puzzle on a mandatory route needs an ordinary alternative or an owner who is certainly present; quest
  objectives use `use_utility` with an alternative in the same `group`.

## 8. Author a cinematic

- Master: `content/levels/<level>/cinematics/<id>.cinematic.json`: `actors`, `poses`, `intro` steps or a `timeline`,
  `end` effects (applied on completion or skip, never on abort), `once`. Events (triggers that run steps, play
  cinematics and change state): `content/levels/<level>/events/<id>.event.json`. Format: `design/rules/cinematics.md`.
- Studio **Director** tab (timeline, staging markers, scrubbing on the engine runtime); templates in
  `content/cinematic_templates/`, staging in `content/staging/`. Persistent outcomes go in `end` / `on_complete`,
  never in staging.
- Check: `./shadows cinematics check`, `./shadows cinematics report`.

## 9. Connect progression requirements

- Inside a level: exits with `locked_if`, triggers with `if` and effects, quests whose `on_complete` sets the flag an
  exit reads. Across levels: `end_level` hand-overs and the campaign file `content/campaigns/book_one.campaign.json`.
- Story powers are granted only by `story_grants` flags in their canon scene (`design/gdd/README.md` §6).
- Production status lives in the register (`design/gdd/production/units.csv`; `python tools/production_report.py`).
  Open author decisions (`design/gdd/production/open_decisions.json`) are never resolved by tools or assistants.
- Check: `./shadows campaign check`, `./shadows campaign simulate <level id>` (proves an end reachable, finds softlocks
  and repeatable rewards), Studio **Campaign** and **Playtest** tabs.

## 10. Validate content

`python tools/validate.py` (must print OK; `--strict` for warnings as errors, `--todos` lists TODO values), then
`python tools/build_registry.py`, then `./shadows build` (incremental: only targets whose inputs changed rebuild; a
dialogue, quest or encounter never rebuilds artwork; `--explain` says why).

## 11. Run targeted tests

| Changed | Run |
|---|---|
| dialogue, flags | `python tests/narrative/test_narrative.py` |
| quest, encounter, interaction | `python tests/questfx/test_questfx.py` |
| campaign, register, router | `python tests/campaign/test_campaign.py` |
| cinematic, event | `python tests/cinefx/test_cinefx.py` |
| anything that crosses systems | `python tests/integration/test_phase6_integration.py` |
| engine code | `python tests/regression/harness.py run` (baselines change only through `tests/regression/expected_changes.json`) |
| everything | `./shadows test --full` |

## 12. Export and import AI context packages

- Out: `./shadows task context --type <t> --id <id>` (briefing), `./shadows narrative context <kind> <id>` (dialogue /
  quest / encounter package with its revision), Studio AI tab "Export room context" (room zip with patch template),
  Studio "Export AI context" in the Dialogue / Quests / Director tabs.
- In: `./shadows narrative patch <file>` then `--apply` (`shadows2d.narrative_patch/1`), `./shadows room patch check|apply`
  (`shadows2d.room_patch/1`), `./shadows cinematics patch` (`shadows2d.cinematic_patch/1`), Studio "Import patch". A
  patch made against another revision is rejected; export a fresh package.

## End-to-end example (noncanonical fixture)

A practice quest on the noncanonical level `test_utilities` (room `utility_yard`, NPC `practice_reader`). The same flow
runs as executable checks in `tests/integration/phase6_scenarios.js` (scenarios A and B) with in-memory `zz_it_` ids; do
not commit these files.

1. **Dialogue** `content/levels/test_utilities/dialogue/zz_example_giver.dialogue.json`:

   ```json
   {"format": "shadows2d.dialogue/1", "id": "zz_example_giver", "speakers": {"reader": {"name": "Practice volunteer"}},
    "entry": [{"if": {"quest": {"id": "zz_example", "state": "ready"}}, "node": "turnin"},
              {"if": {"quest": {"id": "zz_example", "state": "active"}}, "node": "waiting"}, {"node": "offer"}],
    "nodes": {"offer": {"speaker": "reader", "lines": ["TODO offer"],
                        "choices": [{"text": "TODO accept", "next": "@end", "effects": [{"quest": {"start": "zz_example"}}]},
                                    {"text": "TODO not now", "next": "@end"}]},
              "waiting": {"speaker": "reader", "lines": ["TODO waiting"], "next": "@end"},
              "turnin": {"speaker": "reader", "lines": ["TODO thanks"], "next": "@end",
                         "effects": [{"quest": {"complete": "zz_example"}}]}}}
   ```
   Point the NPC at it (`"dialogue": "zz_example_giver"`), then `./shadows dialogue check`.
2. **Quest**: `./shadows world template quest utility_challenge --id zz_example --param ...` (or the Quests tab), give
   it a talk route and a `use_utility` telekinesis route in one `group`, a `turn_in` on `practice_reader`, and leave
   `rewards` empty for the author. `./shadows quest check zz_example`.
3. **Utility**: the room's `practice_crate` already carries `telekinesis` with a target; Evan or Alex completes the
   utility route, anyone completes the talk route.
4. **Encounter and cinematic** (optional): an encounter in `test_enemy_ai/ai_yard` whose clear fires an event that plays
   a short cinematic; a `complete_cinematic` objective then completes the quest and its `on_complete` flag unlocks an
   exit (`locked_if: {"not_flag": ...}`), as in scenario C.
5. **Check and build**: `python tools/validate.py`, `./shadows build`, `./shadows campaign check`, then
   `python tests/integration/test_phase6_integration.py`. Preview in the Studio (Dialogue preview, Playtest tab) or in
   the game page over HTTP.
6. **Remove the fixture** before committing; canonical quests come only from approved outlines.
