# Character appearance, animation and action framework

Status: implemented 2026-12-08 (Infrastructure Phase 4). Report: `design/infrastructure/phase4_report.md`.
Runtime: `engine/shared/charfx.js` (inlined into the engine by `tools/build_prototype.py`, served to the Studio).
Validation and reports: `tools/charfx.py` (mirrors the runtime's resolution rules; `tests/charfx/vectors.json` is the
conformance suite both implementations pass). Effects: `design/rules/content-format.md` "Character framework".

## 1. Identity vs appearance

A **character** (`content/characters/*.char.json`, or an NPC id such as `chuck`) is the gameplay identity: stats,
abilities, progression, inventory, narrative identity. A **costume** is one appearance of that character. Switching
costume changes the sheet, animations, portraits, anchors and held objects, never `CHARS`, `S.chars`, `HERO`, the party,
the inventory or combat data. Alex in his hoodie, tank top, hospital clothes or the Study seated poses is one character.

Legacy NPC actor ids that only exist to show another look (`alex_hospital`, `alex_study`, `alex_scene_b`,
`alex_companion`, `rose_escape`, ...) stay valid ids; costumes bind them in `legacy.actors`, so
`identityOf('alex_hospital') === 'alex'` while the levels keep their ids.

## 2. Costume format (`shadows2d.costume/1`, `content/costumes/<id>.costume.json`)

| key | meaning |
|---|---|
| `id`, `character`, `name` | ids are global (`validate.py`): prefer `<character>_<look>` |
| `default` | one per character: the costume worn when nothing else applies |
| `role` | `playable` (a hero can be controlled in it), `npc`, `scene` (staged poses), `combined` (one sprite of several characters) |
| `represents` | combined costumes: the characters drawn in the sprite |
| `sheet` | `{kind: hero\|npc\|cast, atlas: <atlas_meta key>, actor?: <cast actor>, merge?: [atlas_meta keys]}` |
| `legacy` | old ways of selecting this look: `outfit` (level appearance rule), `actors`, `lazy_sheet`, `hero_sprite`, `hero_scene`, `hero_outfit`, `hero_seating` |
| `dimensions` | recorded logical height/width (engine px) when known; the workbench measures the frames |
| `anchors` | named points, logical px from the feet anchor, right-facing (+x forward, -y up): `feet`, `hand_r`, `hand_l`, `head`, `back`, `waist`, custom contact points |
| `held_objects` | attachments this costume can hold (`content/attachments/`) |
| `poses` | supported poses (descriptive: standing, seated, lying ...) |
| `animations` | overrides / additions in the unified format (§3); an override of a legacy animation keeps its legacy playback unless it says otherwise |
| `substitute` | approved substitutions inside the costume (`{"talk": "idle"}`) |
| `inherits` | `[{from, animations: [ids], reason, scale_verified?}]` explicit, same character only |
| `fallback.missing_animation` | `idle` (own idle + diagnostic, default), `hold` (keep the current frame), `none`, `error` |
| `portraits` | `{set, prefix, map, fallback: character_default \| costume_neutral \| none}` |
| `actions` | semantic action -> animation (`"drink": "vial_drink"` or `{anim, prop, fx, expression}`) |
| `action_fx` | character-specific presentation of an action (`evan cast: pencil_sketch`, `alex cast: shadow_manifestation`) |
| `availability` | `levels`, `flags`, `narrative`: where the look appears (reports, memory, prefetch) |
| `art` | `status`, `request`, `source`, `atlas_meta`, `visual_debt`, `lifecycle` (character-art-lifecycle.md) |

### Resolution (never crosses costumes by accident)
1. The costume's own sheet (merged sheets + authored overrides).
2. `substitute` (inside the same costume).
3. `inherits` entries that list the animation explicitly. The source must be the same character. The validator
   rejects `"*"`, other characters, missing animations and inheritance across a different sheet kind or logical cell
   unless `scale_verified` records a visual check.
4. Otherwise a `missing_animation` diagnostic and the costume's own fallback policy. A captivity costume asked to
   cast plays its own idle (or holds, or nothing). It never switches to the hoodie.

The hero's costume each frame: explicit `appearance` > room `hero_sprite` / `hero_outfit` > level `player.appearance`
outfit > default. Without an explicit appearance the engine draws exactly the legacy sheet (regression-tested for
every room of seven levels).

## 3. Unified animation metadata

Canonical record (built from legacy `atlas_meta.json` entries or authored in a costume):
`frames [{f, ms, anchors?, events?}]`, `fps` / `durations` / `hold_frames` (variable timing), `loop`, `once`,
`hold_last`, `speed`, `mirror` (`auto` | `never`), `interruptible`, `priority`, `on_complete`, `markers {name: frame}`,
`anchors`, `attachments {hide, override}`, `logical_scale` (1 / atlas density). Legacy `anims`, `fps`, `hold_last`,
`no_mirror`, `no_shadow` convert without change. Hero sheets without `anims` derive them from frame runs
(`idle0..6`, `jab1_0..3`). `tests/charfx/test_charfx.py` checks that every legacy frame list and fps is unchanged.

Visual timing is not gameplay timing: attack windows, cooldowns and damage stay in abilities / rules and the combat
code. Nothing in this framework changes them (the regression suite keeps the Book One combat probes at 189/189, and the
framework probe checks that a jab lasts exactly as long with an explicit costume).

## 4. Controller (small state machine)

One controller per actor that plays semantic actions. Priorities: idle/locomotion 0 < interaction 10 < emote 15 <
combat/cast 20 < reaction 30 < cinematic 40 < incapacitated 50 < death 60 (terminal until reset). A lower priority never
interrupts a higher one; a non-interruptible state only yields to `force`. One-shots complete and restore. Holds stay
on their last frame until their owner releases them (`script`, `cine:*`, `pair:*`). A watchdog ends any timed state that
overruns (animation length + 6 s; holds 600 s). Room changes, reloads and level resets interrupt everything, so no actor
stays locked. A locking action owns control only while it plays.

Gameplay locomotion, combat, skating and legacy scripted `pose` steps keep their existing selection code in
`drawHeroUnscaled` (compatibility). The controller adds a layer above it for semantic, paired and cinematic actions.
Folding the legacy states into the controller is deferred. It would move the regression baselines, so it waits for its
own phase.

## 5. Semantic actions (`shadows2d.action/1`, `content/actions/`)

`{id, kind: one_shot|loop|hold, priority, candidates: [anim ids], interruptible, lock_control, duration, fallback,
params, participants, paired}`. A scene asks for `{"action": {"actor": "hero", "action": "drink", "prop":
"ichor_vial_held"}}` and the engine resolves it through character -> costume -> `costume.actions` -> candidates ->
animation library. No atlas frame ids appear in scenes. Unresolved actions are refused (`fallback: skip`), reported
in the coverage report and never replaced by another costume's art. The shipped names are vocabulary, not art
requests. `embrace`, `smoke` and `open_door` have no art yet and say so in the report.

## 6. Paired and group actions (`shadows2d.paired_action/1`, `content/paired_actions/`)

`participants {role: {character, costume?}}`, `mode`:
- `combined`: one sprite (`combined.costume`, role `combined`, `represents` the characters) is drawn once at the
  `anchor_role`. Every represented participant is hidden. A combined walk follows the anchor's movement.
- `tracks`: each role plays its own costume's animation or action (`tracks {role: {action|anim, offset [dx, dz], face
  same|opposite, draw}}`) on one clock. Positions follow the anchor each frame.

`restore {role: {offset, face}}` places independent actors when the action ends. Interruption (room change, reload)
restores the saved positions. Identities, inventories and progression are untouched. Paired actions are scene state
and are not saved. Shipped: `evan_supports_alex`, `evan_alex_corridor_scene`, `evan_alex_train_ride`,
`evan_chuck_train_ride`, `sit_together`. The hospital rooms keep drawing the support sprite through their legacy
`hero_sprite`.

## 7. Attachments (`shadows2d.attachment/1`, `content/attachments/`)

`{anchor, sprite {kit, frame}, offset, rotate, scale, draw front|behind, any_costume, mode overlay|baked}`. Drawn at
frame anchors -> animation anchors -> costume anchors, mirrored with facing. Animations hide (`["*"]` or ids) or
override them. A missing anchor is a diagnostic and the object is not drawn: anchors are measured data, never guessed.
No skeletal animation and no body-part reconstruction: illustrated sprites stay whole. The skateboard is `baked` (part
of Alex's frames). No approved hand anchors are recorded yet. The report lists them as data to measure.

## 8. Portraits and expressions

`resolvePortrait(character, costume, expression)`: `map`, then `prefix + expression`, then the fallback policy
(`character_default`: the character's expression, then a non-explicit neutral; `costume_neutral`; `none`).
Explicit-use-only portraits appear only when named. The `expression` effect sets a default expression per character
(saved). Dialogue authors keep writing `speaker` + `expression`. The legacy outfit-prefix rule (Alex `tank_top_*`)
is now the `alex_tank_top` costume's `prefix`, with the same results. No portraits were added or changed.

## 9. Memory and loading

Costume art loads through the existing asset manager scopes: `LAZY_SHEETS` (cached) and `LAZY_CASTS` (level scope,
released with the level). `prefetch_appearance` and `appearance` request the art. Until it is decoded the previous
sheet stays on screen, so there is no placeholder flash. Atlases shared by several costumes (cast sheets, merged hero
sheets) are decoded once. Nothing is downsampled: costume frames are the runtime atlas canvases at full density. Per
level decoded sizes: `build/reports/character_coverage.json` → `memory`. Automatic per-level costume prefetch is not
enabled (it would change the asset-loading baselines). Levels keep their current preload lists.

## 10. Coverage reports

`./shadows characters report` (`tools/charfx.py report`) → `build/reports/character_coverage.{json,md}`. The same data
goes to the AI context as `ai_context/registry/character_coverage.json`. Costumes per character, animations per
costume (with how they resolve), required animations split into **engine** (hero states the engine plays),
**content** (levels, scripts, NPC states, cinematics) and **speculative** (nothing uses it yet). It also lists
unresolved semantic actions, missing portraits, missing anchors, cinematic frames missing from their atlas, `art_needed`
fallbacks still in use, invalid atlas references, pending art (provisional / visual debt), runtime fallbacks,
deprecated ids and memory. `art_needed` lists exactly what to generate, with the costume's sheet, logical cell and
reference, so nobody has to download sheets to find it.

## 11. Animation Workbench (Studio)

Studio tab **Animation** (`tools/room_editor/modules/animation.js`): character / costume / animation / expression,
play-pause, frame step, loop, speed, per-frame timing, anchors and bounds, onion skin, facing/mirroring, background and
ground line, side-by-side scale comparison, measured logical height against the recorded one, attachment preview with
diagnostics, paired-action preview (combined and tracks), coverage warnings, art provenance and lifecycle. It runs
the engine's own `charfx.js`, served byte for byte, on the real masters. Frames are cut from the runtime atlases the way
`loadAtlas` cuts them and drawn at logical size × zoom. Read-only. `tools/room_editor/test_workbench_e2e.py` checks
that it agrees with the engine rules for every costume.

## 12. Interfaces for the cinematic timeline editor (built in Phase 5: design/rules/cinematics.md "Event scripting and timelines")

Engine functions a timeline can drive (all exist now; the timeline editor itself is deferred):
- play / stop a semantic action: `cfxAct(actor, action, params, owner)`, `cfxStop(actor, owner?)`, `cfxBusy(actor)`
  (wait for completion), owners release holds with `cfxReleaseOwner(owner)`;
- appearance and expression: effects `appearance`, `prefetch_appearance`, `expression`;
- move / face: existing cinematic `walk`, `move`, `place`, `face` steps;
- attach / detach: effects `attach`, `detach`;
- synchronize participants: `cfxPair({id, actors, anim})`, `cfxEndPair(reason)`;
- interruptions and restoring gameplay: `cfxInterruptAll(reason)`, run by `enter()` and on reload;
- pure resolution (editor side): `CharFX.resolveAppearance`, `resolveAction`, `pairedPlan`, `pairedPositions`,
  `attachmentPose`, `controller`.

## 13. Validation

`tools/charfx.py check` (part of `validate.py`): costume character known; one default per character; sheet atlas /
actor / merge exist; legacy actors bound once; substitutions resolve in the own sheet; inheritance explicit, same
character, no `*`, animations exist, compatible sheet kind and logical cell (or `scale_verified`), no cycles; costume
actions resolve; portrait prefix has a neutral; held objects exist; availability levels exist; paired participants,
combined costumes (role `combined`, `represents` covers the roles) and tracks resolve; attachment sprites exist in
their kit.
