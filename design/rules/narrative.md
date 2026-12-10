# Narrative, quest and campaign framework (Infrastructure Phase 6)

One state system: the engine's (`S.flags`, inventory, marks, party, per-character Sanity), saved by the existing save and
checkpoint code. Every tool here reads or writes that state's shapes; nothing keeps a second narrative database.
`content/flags.json` stays the one declaration of story flags. Tags: [A] approved, [P] proposal, [C] canon.

## Dialogue (Phase 6A)

**Format.** `shadows2d.dialogue/1` (`content-format.md` "Dialogue") is unchanged; no file was migrated. Two optional
additions, both ignored by the game:
- `_layout`: `{node: {x, y}}` node positions written by the Studio when a node is dragged (editor only; the build strips it
  from the page; `extract_prototype.py` keeps it).
- `scope` on a flag declaration in `content/flags.json` (see "Flags").

**Studio "Dialogue" tab** (`tools/room_editor/modules/dialogue.js`): open any dialogue (filter by level), create one from
a template, edit the graph (add / duplicate / delete / rename nodes, drag nodes, drag from a node's port to another node to
connect; Shift = as a choice), the inspector (speaker, portrait expression from the speaker's portrait set, lines, line
objects for other speakers, node effects, choices with conditions and effects), entry rules (first match wins),
search and highlight, automatic layout, undo / redo (Ctrl+Z / Ctrl+Shift+Z), validated save (Ctrl+S). Cinematic and
dialogue references open their editors. A "wide panel" option widens the side panel for large graphs.

**Text mode** (long conversations; same data, lossless: all 107 existing files round-trip byte for byte):

```
@entry -> repeat [if flag:x_spoken]          entry rules, in order (first match wins)
@entry -> first
== first == arkham_kit                       node header: id, then the node's speaker
arkham_kit: A line by the node's speaker.
@evan {"expression": "smirk"}: A line object (another speaker, an expression).
narrator: *A stage direction.*
! set_flag:x_spoken                          node effect (key:value, "key value" or JSON)
> A spoken choice -> reply [if has_item:arkham_sealed_parcel]
  ! add_marks:6                              effect of the choice above (indented)
> *An action choice* -> @end
-> next_node                                 continue without a choice
```
CLI: `./shadows dialogue text ID` prints it; `./shadows dialogue import ID FILE [--apply]` validates and saves it
(revision-checked). `./shadows dialogue scene FILE.scene.txt` converts an authored scene (CAPS speaker ids accepted).

**Validation** (`tools/dialoguefx.py`; errors block a save and fail `validate.py`): unknown next / choice / entry targets,
loops with no way out (the conversation can never close), missing speakers in line objects, unknown effect or condition
keys, unresolved `start_dialogue` / `cinematic` / `event` / quest references. Warnings: undeclared flags, unknown items,
unknown speakers, missing portrait expressions, unreachable nodes and entry rules, duplicate choice texts, nodes whose
every choice is conditional, nodes with both `next` and `choices` (the engine shows the choices). A node with choices
ignores `next`, as the engine does.

**Templates** (`tools/dialogue_templates.json`): linear, branching, first-then-repeat, offer / accept, inspect object,
multi-speaker. They hold structure only: every line is a TODO placeholder (no invented dialogue).

**Preview** (Studio): the ENGINE runs the draft: `regDialogue`, `talkTree`, `dlgInput`, `cond`, `runEffects`. Before it
starts, the room reloads and the configured state is applied (hero, party, flags, inventory, marks, Sanity, learned
abilities, quest states). `S.preview = {sandbox: true}` makes `runEffects` apply state effects (`set_flag`, `clear_flag`,
`give_item`, `take_item`, `add_marks`, `transfer_marks`, `sanity`, `objective`, `quest`, `expression`) to that private copy
so later branches see them, and list (never run) everything that would act outside the conversation (`script`,
`cinematic`, `event`, `start_encounter`, `end_level`, `checkpoint` and other persistent effects). `saveGame()` refuses
while any preview runs; events do not fire; stopping reloads the room. Every entry rule and every choice (shown or
hidden) is explained leaf by leaf with the engine's own `cond()`. Presentation effects (expressions, portraits,
`anim`, `npc_anim`, closeups) play in the stage as in the game. Headless equivalent for CI / ChatGPT:
`./shadows dialogue preview ID --state cfg.json --choose 0,1` (Python mirror, see "Conformance").

## Flags and references (Phase 6A)

`./shadows flags check|show|search|rename|report` (`tools/flagindex.py`; Studio: Dialogue tab, "Flags and references").
The index is derived on every run from `content/` and the engine code (literal `S.flags.x` uses): for each flag its
declaration, setters (`set_flag`, a door's `lockpick.flag`), clearers, checkers (`flag` / `not_flag` anywhere, story
grants, `art_requires_flag`), event triggers, engine uses, dependency classes (dialogue, event, quest, exit, trigger, NPC,
prop, light, encounter, cinematic, story grant) and levels.

Findings: undeclared flags (error-free warning), checked flags nobody declares or sets, flags checked but never set
(those conditions cannot pass), contradictory requirements inside one `all` (flag X and not_flag X, has / not item, two
values of one exclusive group, an empty marks window), conditions that require a never-set flag, duplicate and
near-duplicate ids, flags used outside their declared `scope`.

**Scope (optional, new):** a declaration may carry `"scope": {"levels": [...], "lead": "evan", "route": "evan"}`. A
reference from a level outside `levels` is a warning. This is the extension point for the local-reputation proposal (see
below); nothing requires it.

**Rename:** preview lists every file, JSON path and revision; apply re-checks every revision (all or nothing), rewrites
each file atomically in its own formatting and renames the declaration. Blocked: values of exclusive groups (rename the
group), engine code uses (edit by hand), files not in canonical JSON form, generator-owned units
(`content/generated_ledger.json`: port the rename into the generator or adopt the unit).

## Dialogue consequences and local reputation

`design/rules/book-one-dialogue-consequences.md` is **[P]** in full. What the brief lists maps onto existing approved
mechanics today, with no new system:

| Need | Existing mechanism |
|---|---|
| Alternative dialogue based on previous actions | entry rules / choice `if` on outcome flags |
| NPC-specific reactions, persistent knowledge of actions | outcome flags (one per cause), exclusive flag groups (`<group>_<value>`) |
| Conditional merchant or service availability | conditions on the NPC (`if`), its dialogue entry rules, or the service's choice |
| Quest consequences | quest `on_complete` / `on_fail` effects (Phase 6B) setting outcome flags |
| Localized friendliness | NPC `anim_states` / entry rules per outcome flag; flag `scope` restricts where a flag may be read |

Deferred (proposal, not implemented): reputation groups, derived group states (ordinary / trusted / suspicious /
hostile), thresholds, any numeric or global meter, automatic cross-region or cross-lead broadcast. The extension point is
flag `scope` plus exclusive flag groups; a future approved design would add a derived view over them, not a new store.

## Conformance

The Python mirror (`tools/narrcore.py`: `cond`, `explain`, effect application for the headless preview and the progression
simulator) and the engine's own `cond()` must agree on `tests/narrative/vectors.json`;
`tests/narrative/narrative_node.cjs` extracts `cond` from `engine/prototype/index.code.html` and runs the vectors in node.
Unknown condition keys pass in both (the validator reports them).

## Quests (Phase 6B)

Approved framework: `book-one-quest-items.md` [A rules]. Masters: `content/quests/<id>.quest.json`
(`shadows2d.quest/1`, schema in `tools/schemas.py`). Runtime: `engine/shared/questfx.js` (inlined by the build, served to
the Studio, required by node tests); Python mirror `tools/questfx.py` (validation, CLI, journal preview, progression
simulator) held to the same results by `tests/questfx/vectors.json`.

```json
{"format": "shadows2d.quest/1", "id": "…", "title": "…", "status": "implemented" | "planning", "design": "A" | "C" | "P",
 "lead": "evan", "scope": {"campaign": "book_one", "level": "…", "hub": "E1", "unit": "E1.q2"},
 "category": "main" | "side" | "hidden" | "companion" | "bounty", "mandatory": false, "notify": true,
 "available_if": COND, "start": {"when": COND}, "givers": [{"npc", "dialogue"}],
 "stages": [{"id", "title", "objectives": [OBJECTIVE, …]}, …],
 "turn_in": {"npc", "dialogue"} | null, "complete_if": COND, "can_fail": false, "fail_if": COND,
 "items": ["item_id" | {"id", "evidence": true, "transfer_to": "quest_id"}],
 "rewards": [EFFECT], "on_start": [EFFECT], "on_complete": [EFFECT], "on_fail": [EFFECT],
 "repeatable": false | {"max": n}, "journal": {"summary", "completed", "failed"},
 "refs": {"dialogues", "events", "cinematics", "encounters": [{"level", "room", "id"}], "rooms": [{"level", "room"}]}}
OBJECTIVE = {"id", "type", "title", "target": {…}, "complete_if": COND, "on": [trigger, params], "requires": [ids],
             "optional": false, "group": "alternatives", "by_effect": false, "on_complete": [EFFECT], "on_skip": [EFFECT]}
```

**State is flags only.** `quest:<id>:active`, `quest:<id>:obj:<objective>`, `:done`, `:failed`, `:paid`, `:archived`,
`:ev:<item>`, `:run:<n>` live in `S.flags`, so the existing save, checkpoint, roster and hand-over code carries them; a
checkpoint reload rolls quest state back together with inventory and marks. Derived states: unavailable, available,
active, ready (to turn in), completed, failed, archived.

**Lifecycle.** A quest starts on `start.when` (polled) or a `{"quest": {"start": id}}` effect. Stages are sequential;
objectives inside a stage are parallel; `requires` orders objectives; objectives sharing a `group` are alternative
solutions (one completes the group; the others close and run their `on_skip`). Optional objectives never block. An
objective completes when its `complete_if` holds (latched: losing the item later does not undo it), when its trigger
fires (`on`, or the one its type derives from its target: `room_enter`, `npc`, `dialogue_node`, `flag`, `item`,
`encounter_clear`, `utility`, `cinematic_end`, `event_end`), or by a `{"quest": {"quest", "objective"}}` effect. Objectives
of later stages wait for their stage, then complete at once if already satisfied (out-of-order progress; items picked up
before acceptance). Without a `turn_in`, the quest completes when every stage is satisfied (and `complete_if`, if any);
with one it becomes **ready** and completes on `{"quest": {"complete": id}}`.

**Completion is one idempotent transaction:** `done` set; quest items removed (`evidence` items leave a journal record;
`transfer_to` keeps an item while its successor quest is open); rewards run once per run (`paid`); `on_complete`; the run
recorded. Repeating the turn-in dialogue, replaying a cinematic, re-ticking or reloading cannot pay twice. Failure exists
only with `can_fail: true` (`fail_if` or `{"quest": {"fail": id}}`) and cleans up the same way. Repeatable quests return to
available with `{"quest": {"reset": id}}` (`max` runs).

**Leads.** A quest with `lead` progresses only while that lead is in the story party (`S.party`): switching route pauses
it, nothing leaks across routes.

**Rewards** are authored effects only (`give_item`, `add_marks`, `transfer_marks`, `set_flag`, `objective`, `quest`,
`bark`); the editor proposes no values. Personal items, collectibles and normal loot are not quest `items`.

**Planning records** (`status: "planning"`) hold design data for unbuilt units; they may reference ids that do not exist
yet (warnings), are never injected into the game (`tools/build_prototype.py`), and no content may start or complete one.

**Objective types** (`./shadows quest types`): talk, reach, inspect, discover, acquire, deliver, use_utility, defeat,
clear_encounter, survive, activate, repair (Book Two utility), complete_dialogue, complete_cinematic, complete_quest,
condition, and (Phase 7A, 2026-12-10) **escort** and **protect** through the follower framework
(`design/rules/followers.md`; protect needs no NPC health: it completes on the clear only while the follower is with
the leader). Objective fields added in 7A: `while` (guard: a trigger completes the objective only while it holds),
`hidden` (journal shows it only once done), `fail_if` + `on_fail` + `retry` (objective failure: with retry the
objective stays open and on_fail runs once per failure; without it the quest fails, which needs `can_fail`). The
player-facing journal: `design/rules/quest-journal.md`.

**Engine hooks.** `evHook` forwards every trigger to the quest runtime; `evNpc` forwards NPC talks; the step loop polls
at 5 Hz; `encounter_clear` now also reports the encounter id. A quest state change fires the event trigger
`["quest", {"quest", "state"}]`. Toasts ("New quest", "Quest complete") show unless `notify: false` or `hidden`.

**Studio "Quests" tab** (`modules/quests.js`): open / create from a template, edit metadata, stages and objectives
(type, target, complete_if, trigger, requires, group, optional), conditions, items, rewards, journal text and references
(open the dialogue, cinematic or room in its editor); a dependency graph; validation; undo / redo; revision-checked
saves; a journal preview for a configured state; a badge that separates implemented quests from planning records.

**Representative content:** the three integrated Level 3 side quests (Technical Difficulties, Last Mile, The Forgotten
Towers) are described as quest masters over their existing flags. Their dialogues still pay; the masters grant no reward
and show no toast, so play is unchanged. They are tagged [P] (provisional game content) and need the author's approval.

## Encounters, interactions and exploration (Phase 6B)

`./shadows world check|catalog|explore|template` (`tools/worldfx.py`); Studio tab "Encounters" (`modules/world.js`).

- **Encounter designer:** add encounters, waves (`when`, `manual`, `stagger`) and spawns of **registered** enemy types
  (`content/enemies`, with bestiary names from `design/bestiary/enemy_catalog.json`) to the open room; spawns are room
  objects, drawn and dragged in the live preview. Lock, auto start, reactions, on-clear and reset effects, anchors. Saved
  with the level. Findings: unknown enemy types, duplicate spawn ids, spawns off the room or floor, bad wave conditions,
  unused manual waves, encounters nothing starts; per-spawn `stats` are flagged as balancing values (never authored by
  ChatGPT). The editor proposes no stats, damage, health or reward.
- **Interactions:** the engine's existing utility blocks (`telekinesis`, `strength`, `repair`, `arcane`, `steal`, `sketch`
  on props; `telepathy`, `charm`, `steal` on NPCs; `lockpick` on exits) authored on the selection, with their owners from
  `content/utilities`. Findings: no character in the level's party can use it; a Book Two utility on a Book One route
  (`book-one-environmental-interactions.md`): reported for an author decision (today: Rose's two lockpick doors in
  `level6_infiltration`); missing stable ids. No new powers.
- **Exploration overlay:** every interaction point of the room drawn in the preview: ◆ mandatory (its flag gates an exit),
  ● gives an item, ○ optional; with who can use it, its condition and what it sets. No reward values are invented.

## Templates (Phase 6B)

`tools/world_templates.json`: quest templates fetch-and-return, delivery, investigation, rescue, defense, ambush,
exploration, hidden discovery, utility challenge (with an optional non-utility alternative), multi-stage conversation,
optional combat, boss introduction and conclusion; escort is listed unavailable. Encounter templates: one wave,
wave + reinforcements, boss with an intro reaction. Every id, flag and target is a parameter; text is TODO; rewards are
empty; instances are planning records until their references exist. Objective ids stay unique and `requires` follow any
rename; an optional parameter left empty drops the objective that needed it.

## Campaign (Phase 6C)

`./shadows campaign check|progress|simulate|graph|report|overview` (`tools/campaignfx.py`); Studio tabs "Campaign" and
"Playtest" (`modules/campaign.js`).

**Model.** Derived on every run, never stored: campaigns (`content/campaigns/*.campaign.json`, locked), levels with
their party, roster, appearance rules, quests, bosses and their own hand-overs (`end_level` targets), the story power
grants (`story_grants` and the levels that set each grant flag), the production register
`design/gdd/production/units.csv` (books / acts / routes / hubs / quests / bosses; PR #16) when it exists, and the open
decisions in `design/gdd/production/open_decisions.json`. The roadmap and approved adaptation documents stay the
authority for order; the tools never resolve an open decision (hub interleaving, first-hub mandatory quests, the
blindfold trial, Rose's lockpick doors) and never turn a planning record into playable content.

**Production status** uses the register's status mapped to planned · briefed · implemented · playable · tested ·
approved · blocked · deferred, corrected by implementation evidence: a unit cannot be implemented without its level in
`content/levels`, nor tested without a regression probe that exercises the level; a level that exists lifts a stale
"planned" row. A unit with blockers is blocked. Units touched by an open decision carry it.

**Continuity** (`design/adaptation/continuity_rules.json`): only constraints stated by a [C] or [A] source, each with its
source: Book One playable leads (D1) and vignette characters (G2), vignettes without combat, Gretta not before Act II (D5),
no "Precursor" in player text (D24), Pomni Park (D3), Ted on screen (dealer), dollars in Haven (D2), story powers at their
scene (abilities needed before any earlier level sets their grant flag), Book Two utilities dormant in Book One. Plus
mechanical checks: dialogue rewards that record nothing or record a flag no condition reads, events that do not exist,
quest items given again, cinematic actors. Every finding is a warning for the author; nothing is rewritten.

**Progression testing** (deterministic, bounded): a breadth-first search per level over an abstraction of the engine's
state (room, flags, inventory, marks, party). Actions: exits and door / stairs interactions (`locked_if`), triggers
(`if`, `once`), NPC conversations (every choice path, conditions by the engine's semantics), NPC cinematics (their
dialogue and end effects), intro dialogues, utility interactions, encounter wins (`on_clear`), scripts' state steps and
`go`; quest hooks and ticks after every action. Flags that no condition reads are left out of the search key, and
"seen this line" flags local to one dialogue are merged only when they hide no state change, so equivalent states merge.
Verdicts: **proven reachable** (shortest path listed), **proven impossible** (exhaustive within the abstraction),
**heuristic** (search truncated) and **manual playtest** items (minigames, combat outcomes, staging, timing). Also
reported: softlocks (reachable states from which the end can no longer be reached, with an example path), mandatory
quests that cannot complete or can be skipped, rewards that repeat, quest ticks that are not idempotent (a reload would
differ), exits that never open. `--chain` carries the shortest end state into the next level (representative route
transitions). Subjective quality and combat balance are out of scope.

**Advanced playtest** (Studio "Playtest"): starting character, party, room and spawn, inventory, equipped items, marks,
HP, Sanity, flags, quest states, learned abilities, an encounter to start, debug invulnerability, unlimited Sanity / mana,
collision and reach overlays, event and condition logs. The session is marked `S.debug`: `saveGame()` refuses, nothing is
serialized, the engine's `cond` / `evHook` are wrapped only while it runs and restored on stop, which reloads the room.
Named configurations are saved in `design/playtest/<name>.playtest.json` (developer data; never content, never injected).

## AI context, patches and the task router (Phase 6C)

- `./shadows narrative context <dialogue|quest|encounter|hub|campaign> <id>` writes a task package to `build/ai_packages/`:
  source revision and file hashes, the masters, ids, schemas, the condition / effect vocabulary, only the flags the task
  touches (who sets and reads them), related rooms and cinematics, approved constraints, open decisions, findings, missing
  requirements and a patch template. `./shadows narrative handoff <kind> <id>` writes a `shadows2d.handoff/1` for it.
- `shadows2d.narrative_patch/1`: `{"target": {"kind": "dialogue"|"quest", "id", "revision"}, "ops": [{"op":
  "set"|"add"|"remove", "path", "value"}]}`, or `"text"` (dialogue text form) or `"document"`. Rejected when the master's
  revision changed; validated by the same checks as a save; previewed (changed paths, findings) and applied in the Studio
  as one undoable edit ("Import patch" in the Dialogue and Quests tabs) or with `./shadows narrative patch <file> --apply`.
  Rooms keep `shadows2d.room_patch/1`.
- `./shadows task context --type <type> --id <id> [--json]` (`tools/task_router.py`, table `tools/task_routes.json`):
  a deterministic briefing (no LLM, API, vector database or service). `./shadows task measure` compares its size with the
  manual workflow (documents + masters an assistant would otherwise read): about 5% for the representative tasks.
