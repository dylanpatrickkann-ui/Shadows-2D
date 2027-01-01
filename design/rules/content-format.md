# Content format (summary)

Full schemas live in the gpt-pack (`shadows2d.level/1`, `shadows2d.dialogue/1`, `shadows2d.artreq/1`).
This page is the short version to keep beside you.

## Coordinates
Room-local pixels, origin top-left. x horizontal, y floor depth (bigger = nearer camera), z height.
Positions are feet. 1 unit = 32 px. Floor band in JSON: y 190–340.
Engine px = JSON px × 1.4667 (the 150 px floor band becomes 220 engine px). Sprites are drawn in engine px:
Alex stands 66 engine px = 45 JSON px.

## Room camera (optional)
`"camera": "follow"` / `"fixed"` (strings) are the legacy values and change nothing: 1x, horizontal follow.
An object turns on the Alpha camera (rules: `design/rules/camera-and-interior-scale.md`, schema `shadows2d.room_camera/1`):
`{"mode": "fixed"|"follow", "zoom": 3, "bounds": {x,y,w,h}, "center": {x,y}, "outside_fill": "#0b0910"}`.
`bounds` (default: whole room) is the visible room, ceiling to floor front; the camera centres on an axis where
the room is smaller than the view and clamps where it is larger. `center` (fixed only, default bounds centre).
A non-default `floor.top`/`floor.bottom` now sets the walkable depth band. Prefer integer zoom (fractional
zoom gives uneven pixel widths; the validator warns). F9 in game toggles the camera/collision debug overlay.

## Authored scene placement

- `painted` embeds an image with its authored `top` and `height`. The background uses the source aspect ratio.
  `painted.lighting: true` applies the room lighting pass over the plate and actors. Omit it for plates with baked
  lighting that need actor-only light correction. `floor.walk_padding` sets a symmetric movement inset in JSON px.
- `interactions` places close-range `door`, `stairs` and `note` hotspots. Each has an `id` and `pos`. A transition
  names `to_room` and `to_spawn`, with optional `label` and `arrival_text`. A shared entrance can use `prompt` and
  a `destinations` list of labeled room/spawn pairs. A note opens its `text` lines in order.
- NPCs can specify legacy atlas `sprite` and `idle_anim` keys, cycling `idle_lines`, `dance` or `shade` flags, and
  a `seated_pose` with `atlas` and `frame`. `elevation` raises their feet above the authored depth.
  `ambient_smoke` enables the existing smoke particles for that actor.
  A prop can override its depth anchor with `depth_offset`. `depth_offset` moves the art too; `sort_offset` (props and NPCs,
  level units, default 0) changes only the paint order. The room editor's *Bring forward / Send back* writes `sort_offset`.
- `intro_dialogue` opens a dialogue graph on first room entry. A dialogue node can mix ordinary strings with
  `{"speaker": "...", "text": "..."}` lines. End screens can append `extra` text under ordinary conditions,
  including `inventory_empty`, and substitute `{inventory}` with the item names.
- `transfer_marks` changes the balance for a payment or purchase. It keeps the earnings counter and toast state.
  A player can author `control_hints` for disabled actions with text, duration and an optional once-only display.
  `drunk_barks` supplies the lurch messages, and `hud_marks_suffix` adds a hint beside the marks balance.

## Room lighting (optional)
`"lighting": "<text>"` (existing levels) is a description and changes nothing. An object turns on the lighting pass
(rules: `design/rules/room-lighting.md`, schema `shadows2d.room_lighting/1`):
`{"ambient": "#455064", "sources": [{"id", "radius", "color", "intensity", "at": {x, y, h}, "prop", "falloff", "aspect", "glow", "on_if"}]}`.
`ambient` multiplies the whole room (`#ffffff` = unchanged). `radius`, `at` and `h` (height above the floor) are JSON px.
`prop` binds the source to a prop `id` in the room: `at` is then an offset from the prop's `pos`, and the prop's painter
draws the fixture at the light's position in the light's state. `on_if` is an ordinary condition (switch lights with
`set_flag`/`clear_flag` from an interact trigger). `falloff` smooth|linear; `aspect` squashes the pool vertically;
`glow` 0–1 adds a small emitter halo. Light never brightens art past its source colour and never touches the HUD.

## Room fog (optional)
`"fog": {"layers": [...], "veil": {...}}` draws drifting fog over the room. Rules: `design/rules/room-fog.md`; schema
`shadows2d.room_fog/1`. A layer is `{"sprite", "depth": "back"|"front", "y", "x", "speed", "parallax", "alpha",
"repeat_y", "bob", "bob_period", "if"}`. The sprite is a `fog_atlas` frame or any atlas frame. `y` is the bottom edge
in JSON y (default: floor bottom). `speed` is in JSON px/s. `parallax` 1 moves with the world, below 1 it is farther
away, above 1 nearer. The frame tiles across the whole view. `back` layers sit behind characters and props; `front`
layers sit over them. The `veil` (`color`, `alpha`, `depth`) is a flat wash over the view. Presets:
`tools/fog_presets/*.json`. Cosmetic only, never saved.

## Interior kit rooms (room style `kit`)
`background` entries are drawn in order into the cached backdrop (JSON px): `{"sprite", "pos": {x, y}}` = left edge and
bottom; `"repeat_x": true` tiles to `"to_x"` (default room width); `{"sprite", "floor": true}` tiles the floor band;
`{"exterior": "day"|"dusk", "pos", "size"}` paints the view behind a window opening.
Props may also have: `id` (needed for lights, `on_top` and tests), `"layer": "wall"` (drawn just after the backdrop,
never depth-sorted, `pos.y` = bottom on the wall), `"states": [{"if": condition | "light": source id, "sprite"}]` (first
match wins; paired sprites share a canvas so swaps never move), `"on_top": {"of": prop id, "x", "inset"}` (sits on the
furniture's sprite top, sorts right after it), and `"height"` (collision height, JSON px).

## Level 4 additions (2026-11-29; all optional, absent = old behaviour)
Rooms: `"style": {"d": "kit", "grid": [x, y]}` (room style/minimap cell from data), `"disabled": [...]` (replaces the
level's disabled controls while in the room; board is put away where it is disabled), `"colliders": [{id, x, y, w, d, h,
art}]` (invisible collision boxes, JSON px: `y` = back edge depth, `d` = depth, `h` = height; authored apart from art and
independent of camera zoom; `art` names the prop that depicts it), `"skate": {push_accel, push_period, push_kick,
max_speed, coast_drag, drag_k, brake, turn_speed, steer_min, steer_ratio, steer_max, steer_resp, air_steer, air_drag,
ollie_v, bump_speed, wipe_speed, stumble_s, wipe_s, bail_barks}` (skateboard model, JSON px and seconds; rules and
measured values: design/rules/skateboard-movement.md, design/levels/level4_handoff/INTEGRATION.md). Exits:
`"keep_motion": true` carries speed, depth and board into the next room. Triggers: `"grounded": true` waits until the
player has landed.
Background entries: `"rows": n` stacks a sprite upward (masonry); `{"exterior": "night", "sprite", "sprite_x",
"sprite_drop", "pos", "size"}` paints a night sky and an optional skyline sprite (a separate layer, never baked into walls).
Background entries (2026-12-05): `"skyline": true` with a kit frame (`hvw_fog_skyline`), optional `scale`, `dy`: drawn on
the sky's horizon, tiled, with the sky's parallax, grade and fog (Haven recipe rooms).
Items (2026-12-05): an item's `"icon"` naming a kit frame (`item_*`, `haven_items_kit`) is drawn in the inventory detail pane.
Wall decals in Haven facade recipes draw their illustrated frame (`ark_<kind>` or the decal's `"f"`) when it exists.
Props: `"if": condition` (present only while true; use for non-solid props), `"elev"` (draw lifted by JSON px, e.g. a
fire-escape deck). NPCs: `"if"` (present only while true), `"name"`, and for sheets with named animations
(`atlas_meta.json` entries with `anims`, e.g. `darcy`) `"anim"` and `"anim_states": [{"if", "anim"}]`; a talking NPC
plays `<anim>_talk` or `talk` when it exists. Level: `"end": {"title", "text"}` (end screen), `player.goal_room`.

## Wilderness kit and ambient emitters (2026-12-12; all optional, absent = old behaviour)
Kits `wld_*_kit` (im 25–36; record `design/levels/wilderness_edk/INTEGRATION.md`): frames carry their own density
(`res`); `collision`/`pivot` in kit JSON are placement guidance only: a prop collides only with `"solid": true` and its
`footprint` (trees: trunk only). Parallax strips are motion layers with `travel_factor: 0` and
`camera_factor = 1 − parallax`. Room `"ambient": {"wind", "emitters": [{"preset", "area", "if", ...overrides}], "seed"}`:
cosmetic emitters (falling leaves, pollen, seeds, fireflies); rules and preset keys in `design/rules/ambient-effects.md`,
numbers in `engine/shared/ambient_presets.json`. Never collides, never saved, resets on room entry.

## Imperial EDK library (2026-12-12; all optional, absent = old behaviour)
Kits `imp_*_kit` (im 37–52; record and placement fields `design/levels/imperial_edk/INTEGRATION.md`, discovery index
`design/levels/imperial_edk/asset_index.json`). Kit `anchors`/`sockets`/`collision` are logical px guidance; rooms still
author `solid`/`footprint`/`colliders`. Props: `"anim"` may name a shared kit animation (`imp_fx_*`, no `"anims"` block
needed; `"sprite"` = its first frame); `"anim_phase": "random"` = stable per-instance phase offset; `"haze": {"color",
"amount"}` tints distant decor (atmospheric depth). Kit frames with a numeric `pivot` [x, y] are drawn with that point on
the prop's base (flame emitters, flag mounts). Colliders: `"if": condition` (present only while true; gate states).
Ambient emitters: kind `plume` presets `imp_smoke`, `imp_steam`, `imp_embers` with a small `area` on the fixture's `fx_*`
anchor (`design/rules/ambient-effects.md`).

## Animated background layers (optional; Level 5 systems, 2026-11-29)
Rules and reasoning: `design/rules/animated-backgrounds-and-perception.md` §A. Schemas `shadows2d.room_background_motion/1`,
`shadows2d.background_layer_motion/1`, `shadows2d.placeholder/1`. Kit rooms only (`"style": {"d": "kit"}`); absent = unchanged.
Room: `"background_motion": {"speed": 260, "in_dialogue": "move"|"pause", "camera_anchor_x", "camera_anchor_y",
"masks": {"windows": [{x, y, w, h}, ...]}}`. `speed` is the room's one scenery speed in JSON px/s (negative = the other
way); masks are clip rects in the same convention as `exterior` entries (`y` = bottom edge, `h` upward).
A background entry becomes an animated layer by carrying `"motion": {"id", "mask", "travel_factor", "camera_factor",
"camera_factor_y", "velocity": {x, y}, "repeat_x", "repeat_y", "gap", "initial_phase", "alpha"}` (with `sprite`, or
`placeholder` + `size`). Its position in `background` is its draw order: static entries before/after it stay cached.
`travel_factor` = share of the scenery speed (outline: sky 0, far .09, mid .30, near .65, trackside 1.0); `camera_factor`
= share of camera movement the layer follows (0 fixed to the room, 1 fixed to the screen); `velocity` = own drift
(clouds, Mist). All windows using one mask show one continuous view. Never collides, never saved, resets on room entry.
Test placeholders (`"placeholder": {"kind", "color", ...}`): animated `sky|hills|buildings|trees|poles|clouds|mist`;
static `panel` (pos/size rect, optional `stripe`), `frames` (frames round a mask's rects), `floor` (fills the floor band).
Effect `background_speed`: `{"target": px/s, "duration": s, "ease": "smooth"|"linear"}` (or a number = instant); the
tween integrates exactly, so arrival distance is the same at any frame rate, and the phase is never reset.

## Perception (optional; presentation only)
Rules: same document §B. Library: `content/rules/perception.presentation.json` (`shadows2d.perception/1`): `profiles`
keyed by the existing Sanity state ids (never new thresholds) and named `cues`. Channels (0–1): `vignette`, `tint`
(+ `tint_color`), `desaturate`, `haze`, `distortion`, `whispers_gain`, `muffle`, `intrusion_alpha` (the two audio channels
are heard in Godot, see design/rules/audio.md). Visual channels are capped at 0.85 for readability.
Level: `"perception": {"ambient": true, "smoothing_s", "cues": {...}}` opts the level in: after the controlled
warlock's Awakening flag (their `art_requires_flag`), their current Sanity state (Breakdown while it runs) drives the
matching profile and replaces the legacy Sanity overlay. Levels without it keep the legacy overlay exactly.
Cue: `{"channels": {...}, "attack_s", "hold_s" (null = until cleared), "release_s", "priority", "override", "scope":
"script"|"room"|"scene", "cooldown_s", "intrusions": [...]}`. Scope `script` (default inside a script) releases when
that script ends or is interrupted; `room` clears on room change; `scene` lasts until the level ends or reloads.
Effects (any trigger, dialogue node or script step; none of them blocks, locks input or touches Sanity):
- `perception`: cue id or `{"cue", "intensity": 0–1, "duration": s, "scope"}` (retriggering continues from the current level).
- `perception_clear`: cue id, `"all"`, or `{"cue"|"scope"|"intrusion"}` (released over each cue's `release_s`).
- `intrusion`: `{"kind": "silhouette"|"tendril"|"vista"|"eye_glow", "npc"` (actor-local, e.g. eye glow) `| "x","y"`
  (world) `| "edge": "left"|"right", "at"` (screen edge)`, "alpha", "life_s"` (absent = until cleared/scope end)`, ...}`.
- `fade`: `{"to": 0–1, "duration": s, "color"}`: cinematic fade over everything; stays until the transition owns it.
Placeholder collapse poses: script step `{"pose": "collapsed"}` lays the hero down while the script runs;
`npc_anim` with `"anim": "collapsed"` lays down an NPC without an animation sheet.
F8 in game opens the scenery/perception debug panel: `[` `]` speed -/+40, `\` stop over 3 s, `R` reverse, `,` `.`
preview a Sanity band (presentation only), `-` `=` Sanity -/+10 (real resource), `9` `0` scripted cue intensity, `P`
preview cue, `O` clear all, `M` reduce distortion (accessibility, remembered). Test level: `test_level5_systems`.

## Level 5 additions (2026-11-29; all optional)
- Intrusion art: `intrusion` (and cue `intrusions`) may name `"sprite"` (a frame of `level5_fx_atlas`) or `"pool"`
  (`shared` | `evan` | `alex` | `viewpoint` = shared + the controlled hero's pool) with optional `"role"` (`eye`, `figure`,
  `tendril`, `creature`, `mark`, `geometry`, `vista`); the frame is picked with the seeded perception RNG. Frames carry
  their blend (`screen` for Evan's graphite pool, `lighter` for Alex's black/red pool). Absent = the code-drawn placeholders.
- Cast atlas actors (`atlas_meta.json` entries with `"chars"`, written by `tools/cut_cast_sheet.py`): an NPC whose
  `character` is a cast actor uses its anims (`npc_anim`, `anim`, `anim_states`), its own anchor, `hold_last` (anims that
  stop on their last frame, e.g. collapses) and `no_mirror` (never flipped, e.g. Xeras).
- Hero scene poses: script `{"pose": "<anim>"}` uses `<hero>_scene` cast anims when they exist (Level 5: `study_seat`,
  `study_hold`, `study_drink`, `study_weak`, `study_fall`, `study_floor`); the hero atlases are untouched.
- Name prompts over NPCs are hidden while a script runs.

## Encounters with AI enemies (2026-12-02; all optional, absent = old behaviour)
Spawn keys `id`, `ai` (patch), `render` (look patch), `boss`, `stats` {hp_mult, attack_mult}, `start_state`, `delay`; wave keys `when`, `manual`,
`stagger`; encounter keys `anchors`, `reactions`, `reset_effects`. Full reference: `design/rules/enemy-ai.md`.

## Conditions (single key)
`flag`, `not_flag`, `has_item`, `not_item`, `inventory_empty`, `marks_gte`, `marks_lt`, `sanity_lte`, `in_party`, `quest`,
`objective`, `follower`, `encounter`, `status`, `suppressed`, `in_mist`, `relation`, `clues_gte`, `route`, `hero`, `all`, `any`, `not`

- `follower`: `followers.md`. `encounter`: `encounter-persistence.md`. The seven after them: `act2-systems.md`.

- `quest`: `{"id", "state"}` (state or list of states: unavailable, available, active, ready, completed, failed, archived;
  default completed). `objective`: `{"quest", "id", "done"}`. Quests: `design/rules/narrative.md`.

- The condition and effect lists are checked against the engine (`cond`, `runEffects`, `updScript` in
`engine/prototype/index.code.html`) by `python tools/build_ai_context.py`; mismatches appear in `ai_context/DRIFT.md`.

- `in_party`: the character is in the level's story party (`player.party`), not merely the one being controlled.
- `sanity_lte`: the controlled character is a warlock with Sanity ≤ value (false for everyone else).

## Effects (single key)
`set_flag`, `clear_flag`, `give_item`, `take_item`, `add_marks`, `sanity`, `bark`, `anim`, `unlock_exit`,
`start_dialogue`, `start_encounter`, `end_level`, `checkpoint`, `todo` (request for a new effect),
`script`, `npc_anim`, `enemy_anim`, `objective`, `board`, `perception`, `perception_clear`, `intrusion`, `fade`, `background_speed`,
`transfer_marks`, `cinematic`, `closeup`, `hero_place`, `lead`, `phone`, `prop_anim`, `sparks`, `lighting`,
`appearance`, `prefetch_appearance`, `expression`, `action`, `stop_action`, `attach`, `detach`, `paired_action`,
`end_paired_action`, `event`, `cancel_event`, `quest`

- `lighting` (2026-12-16): a lighting change in the current room: `{"preset": id}`, `{"ambient": "#rrggbb"}`, one light /
  zone / emissive (`{"light": id, "on", "intensity", "color", "radius"}`), maps `lights` / `zones` / `emissives`,
  `influence`, `reset`; `t` seconds and `ease`. Presentation only, cleared on leaving the room. Format and examples:
  design/rules/room-lighting.md "Scripting and transitions".

- `quest` (2026-12-08, Phase 6B): `{"start"|"complete"|"fail"|"archive"|"reset": quest id}` or `{"quest", "objective"}`;
  idempotent, rewards once per run, quest items cleaned up on completion. Format and rules: `design/rules/narrative.md` "Quests".

- `event` / `cancel_event` (2026-12-08): queue an event (`shadows2d.event/1`) / cancel the running one. Events, timelines,
  flow steps (`sequence`, `parallel`, `branch`, `wait_until`, `marker`, `play`) and the audio interface (`music`, `ambience`,
  `sfx`, `volume`; design/rules/audio.md): design/rules/cinematics.md "Event scripting and timelines". The whole
  vocabulary is `engine/shared/cine_vocabulary.json`.

- Character framework effects (`appearance` ... `end_paired_action`) and the script steps `action` / `paired_action`:
  see "Character framework (2026-12-08)" below and `design/rules/character-appearance.md`.

- `unlock_exit` is part of the v1 format but the prototype does not run it yet (no handler in `runEffects`); gate exits
  with `locked_if` instead.
- `prop_anim`: `{"id", "anim"}` switches a prop's named animation (props with `anims`), like `npc_anim` for NPCs.
- `cinematic`, `sparks` and `transfer_marks`: see "Cinematics and dialogue portraits", "Hospital escape" and the
  inventory notes above.

- `script`: an ordered list of steps; player input is off until the last step, then always returned (scripts are never
  saved, so a reload cannot leave input locked). Steps: any effect above (instant), `{"wait": s}`, `{"walk_to": {x, y}}`,
  `{"move_to": {x, y, h, t, ease: "fall"|"out", arc, pose}}` (kinematic: ladders, drops), `{"pose": frame|anim}`,
  `{"face": "left"|"right"}`, `{"go": {room, spawn, h}}`, `{"say": dialogue id}` and `{"bark": {speaker, text}}` (wait
  until finished), `{"hide_below": {prop, h}}` / `null` (masks the hero below a prop's rim), `{"coast_stop": {brake}}`.
  Gate a script's trigger with flags it sets at the end, so it can't replay.
- `npc_anim`: `{"id", "anim"}` switches an NPC sheet animation (also from dialogue node effects).
- `enemy_anim`: `{"id", "anim", "frame"}` poses an encounter enemy (by its spawn `id`) while a cinematic or script runs; presentation only.
- `closeup` (2026-12-05): `{"sprite": kit frame, "hold": "dialogue"?}` shows readable inspection art (e.g.
  `ark_study_flyer_closeup`) centred over the scene while the dialogue node that set it shows (or the whole conversation
  with `"hold": "dialogue"`). Never blocks input.
- `lead` (2026-12-20): `"<character id>"` hands control to another lead at a story cut (under a fade, usually followed by a script
  `go`). The party becomes that character, so switching back is not offered; hp, level and gear stay with each character.
- `hero_place` (2026-12-05): `{"x", "y", "face", "pose"}` places the hero instantly inside a conversation (scripts wait for
  dialogue to close, so they can't stage a node); `"pose"` sets a scene pose or `null` clears it. Used by the vitals station.
- `anim` on the hero inside a dialogue node keeps a script's held pose; hero scene poses resolve from `<hero>_scene`, then
  `<hero>_scene_b` (Study cinematics cast, 2026-12-05). Script step `{"pose": null}` returns to the gameplay pose.
- `phone`: see design/rules/cinematics.md (reels).
- `objective`: shows "Goal: ..." (text only). `board`: `"on"`/`"off"` puts Alex on/off his board.
- `end_level`: a level id hands over to that level; `true` ends with the level's `end` text.
- Every hand-over between campaign levels saves where the next level starts. The next level's own lead takes control with their own HP (2026-12-25).
- Level `end.next` (2026-12-25): the completion card gets a Continue button into that level, and closing the page on the card continues there.
  Level `end.completes`: a flag that closes the act; it is set and saved with the card, and Continue shows the card again.

- `xp`: number; experience for every available party member. Use it in quest `rewards`, encounter `rewards` (once) or `on_clear` (every time).
- `sanity`: number; negative = Sanity loss to the controlled warlock (reduced by Resilience), positive = restore.
- `checkpoint` also autosaves (versioned save, see `content/campaigns/`).
- `set_flag` on a character's `art_requires_flag` (e.g. `awakening_evan`) unlocks the Art level-up choice.

Level, dialogue and artreq formats are unchanged by mechanics v4 (still `/1`).

## Dialogue
- `entry` rules: first match wins. Nodes: speaker, 1–3 lines, then `choices` or `next`. `@end` closes.
- Wrong answers just end the conversation; the player retries by talking again.
- `narrator` lines are stage directions written `*like this*`.
- Trigger key `until_ready: true` (area triggers): a trigger entered while its `if` is false fires as soon as the condition turns true, without
  leaving and re-entering the area. Used where a quest step becomes due while the hero already stands there.
- Action choices (things the hero does) are written `*like this*`; spoken choices are shown once as the hero's
  line, so the destination node must not repeat them.
- Long authored scenes are written as `scenes/<id>.scene.txt` and converted to dialogue JSON with
  `./shadows dialogue scene <file>` (or written directly in the Studio's text mode). Dialogue editor, text mode,
  validation, preview and the flag index: `design/rules/narrative.md`. `_layout` (editor node positions) is ignored by the game.

## State
No variables. Multi-value state = mutually exclusive flags `<name>_<value>`, declared as a group in
`content/flags.json`.

## Mechanics data (repo-owned formats, v4)
Schemas: `tools/schemas.py` (written to `build/schemas/` by `build_registry.py`).
| File | Format | Holds |
|---|---|---|
| `content/rules/mechanics.rules.json` | `shadows2d.rules/1` | Party, combat state, HP regen, progression, respec, loadout, combo, Sanity, stagger |
| `content/campaigns/<id>.campaign.json` | `shadows2d.campaign/1` | Level cap, design ceiling, save version, levels |
| `content/classes/<id>.class.json` | `shadows2d.class/1` | Resource, Resilience behaviour, Mind choice, Art gate |
| `content/characters/<id>.char.json` | `shadows2d.character/2` | + exactly 3 `trees`, innate `utilities`, `art_requires_flag`, `story_grants` |
| `content/trees/<char>_<family>.tree.json` | `shadows2d.tree/1` | One of a character's three Art trees; `nodes` = ability ids |
| `content/abilities/<id>.ability.json` | `shadows2d.ability/1` | `kind` active/passive/toggle/modifier, cost + timing, hit, `modifies`, `prerequisites` |
| `content/utilities/<id>.utility.json` | `shadows2d.utility/1` | Innate utility intent and owners |
| `content/items/<id>.item.json` | `shadows2d.item/2` | `kind: weapon` needs `ammo` {magazine, reserve (null = unlimited), reload_s} and `scaling` |

Every v4 file has a `status` (locked / draft / open / candidate / partial). `open_values` lists keys holding
placeholders. ChatGPT may reference these ids but never sets their numbers.

## Rose / interlude additions (2026-11-29; all optional, absent = old behaviour)
- Level `player.roster`: the story party is a separate group (e.g. `"rose"`). On a hand-over between rosters the leaving
  group's inventory, marks and earned marks are stashed (saved as `rosters`) and the arriving group's are restored (empty the
  first time); control passes to the level's first party member. Flags and per-character state stay shared. Default roster `main`.
- Level `player.hud: false`: cinematic level, no HUD bars, room banner or minimap (dialogue, toasts and fades stay).
- `disabled: "offense"`: refuses every offensive input (attack, Arts 1–6, toggles, assists) while movement, jump, dash,
  interact and utilities stay. Level-scoped; character data never changes.
- Script `{"pose": {"name", "once", "live"}}` and effect `anim` with `once` (stop on the last frame) / `live` (keeps animating
  during dialogue). A hero with its own atlas plays `<anim>0..n` at its `atlas_meta` fps.
- Prop `"hidden": true` (not drawn until shown) and script step `{"prop_move": {"id", "x", "y", "h", "t", "ease": "fall"|"out",
  "arc", "spin", "fade_from", "hide", "wait"}}` (JSON px; presentation only, never collides or saved).
- NPC `"walk_anim"`: the cast animation played while wandering (e.g. a dockworker carrying a crate).
- A level that ends on a full cinematic fade opens the next level from black (1.4 s fade-in).


## Followers and changing leads (2026-12-25; all optional, absent = old behaviour)
- NPC `follow: {gap, dy, speed, leash, hold: {x, y, face}}` (JSON px): a story companion who keeps `gap` behind the controlled hero, on the
  side he is already on, `dy` deeper or nearer. He starts beside the hero in every room and after a load. `hold` is where he stands clear while an
  encounter runs. Movement only: never a target, never talked to (he cannot take the E key), never saved. Runs with the cast's `run` frames when fast.
  A cinematic may use him as an actor; it takes over from wherever he stands.
- Level `player.lead_rosters: {"<character>": "<group>"}`: which group's pockets a lead brings when the `lead` effect gives them control
  (Fang's Point: Sophetia and Emera have their own). Such a level must not set `player.roster`.
- Character `utility_requires: {"<utility>": "<flag>"}`: the innate utility opens with that story flag (GDD section 6: Telepathy).

## Act II systems (2026-12-25; all optional, absent = old behaviour)
- Room `wards`, `mist`, `hazards`, `plates`, `stealth`, `minds`, `trails`, `drills`; level `investigations`; prop `breakable`, `scry`,
  `telekinesis.activate`, `placeholder_box`; encounter `persistence`, `resolution`; NPC `telepathy.memory`; spawn `devour_memory`.
  Reference: `act2-systems.md`, `encounter-persistence.md`, `followers.md`.
- Effects `status`, `ward`, `allegiance`, `mist_command`, `ally_action`, `clue`, `memory`, `devour`, `drill`, `blindfold`, `route`,
  `catch_up`, `follower`, `encounter`: same references.
- Room `floor.walk_top`: the highest walkable line when the painted floor starts higher than people may walk.

## Ships, ropes and modular people (2026-12-29; all optional, absent = old behaviour; Godot only)
- Room `vessels`: `[{id, props: ["ts_*"], actors, pivot: {x, y}, sway: {h, rot, period}, rot, scale}]`. All parts and the people aboard share one transform, in play and in scenes.
- Room `rigging`: `{id, kind, ...}`. `rope`: `from` / `to` are a point `{x, y, h}` or a place on a prop `{prop, x, h}`; `slack`, `width`, `depth`, `water`, `if`.
- Room `seating` (Godot only, 2027-01-01): where somebody is **drawn** who sits, lies or leans on something. `[{who | prop, frames?, x, y, h, turn, sort, shadow}]`: `who` is a
  person of the room, `"hero"` or a lead's id (left out: everybody); `frames` the beginning of the drawings' names (`"rose_ai__asleep"`), left out: always. `x`, `y` (nearer), `h` (up) move the drawing in JSON px,
  `turn` in degrees clockwise, `sort` puts it in front of furniture without moving it, `shadow: false` takes the floor shadow away. The first entry that fits counts. The person's own place, walking, talk and saves do
  not change; `prop` entries move a chair along with its sitter. Use it to fit a drawing to a seat instead of changing `pos` or a cinematic's `place`. See all of them: `engine/godot/tests/seats.gd`.
  `foam`: a waterline between two points. `prints`: footprints. Ropes end on moving parts and follow them.
- Prop `cloth`: a sail as a mesh held at its edges; it swells and slackens.
- NPC and cinematic pose `motion`: a motion of `content/rigs/<rig>.rig.json` for a person of `content/rigs/*.people.json` (body, head, colours, cap, held thing).
- Atlas frames may carry `contacts` (hands, ankle), written by `tools/build_board_atlas.py`. A person on a rope is placed so that these touch it.
- Check: `python tools/rigfx.py check`, `engine/godot/tests/ships.gd`. Example: `act2_tulio_ship_escape`, room `ts_deck`.

## Haven morning additions (2026-12-19; all optional, absent = old behaviour)
- Level `player.entry_from`: `{"<level id>": {"room", "spawn", "cinematic"}}`: where this level starts when that level hands over to it
  as a fresh start (the opening resumes at Alex's alarm after `haven_morning`).
- Level `player.show_goal: true` keeps the current `objective` on the HUD; `player.knockout_text` replaces the knockout line.
- Bark text may contain `{key:attack}` (`attack`, `dash`, `jump`, `use`, `utility`, `inv`, `move`): shown as the key, gamepad button or
  touch button in use. Bark `"now": true` replaces whatever is being said.
- Effect `phone` takes `"frame": "ui_screen_thread"`: draws the kit's phone around the quad when the plate has no close-up phone.
  2026-12-24 (opt-in): `"frame_rect": [x, y, w, h]` places a frame whose glass is not centred (`up_phone_lit`, the HD phone);
  `"screen": "<ui_screen_* frame>"` fills the glass with a UI-001 template instead of the message thread, and `"items"` puts runtime text
  `{"text", "x", "y", "size", "align", "color", "head", "at"}` and icons `{"sprite", "x", "y", "h", "at"}` on it (glass = 300 x 540 units).
- Prop `composite` takes (opt-in, 2026-12-24) `"smooth": true` (filtered scaling for detailed plates), `"crop": [x, y, w, h]` (source px) and
  `"flip_x": true`. Such a composite is skipped while it is outside the view, so tall scrolling scenery is cheap. Prop `haze` takes `"smooth": true`.
  A `smooth` composite also follows the prop's fade (`prop_move` `fade_from`), for cross-fades between two plates.
- Room `first_magick` (2026-12-24): `{tether, embers, star, hand: [x, h], pose, focus_pose, release}`. Kit frames and hero_scene poses for telekinesis
  in that room: the tether runs from the drawn hand (sprite px from the feet) to the flying part; `release` is the cinematic played when U is let go.
- `lighting.soft_edges: true` (layered rooms, 2026-12-24): clean tinting of soft edges and smoke; costs more per tinted sprite, so only where it shows.
- NPC `idle_sheet: "<cast id>"` (2026-12-24): while the NPC stands or talks in `idle`, that cast's idle is drawn; walking keeps the NPC's own sheet.
- Room `hero_idle` (an anim of the room's `hero_scene`) is held while the hero stands; `hero_outfit_filter` replaces the placeholder outfit's canvas
  filter; `hero_outfit_until` names the flag that ends both, and also a room's `hero_sprite`.
- `hero_sprite` may name a cast character with role `hero` (`evan_hospital_walk`): it keeps the cast's own cell and anchor, and the room waits for it.
- Board-atlas cast field `left: {frame: drawing}`: facing left shows that character's own left-facing drawing instead of the mirror image.
- Costume `portraits.from_npc: true`: a character who is not controlled shows this costume's portraits while an NPC with one of its `legacy.actors` is in the room.
- A telekinesis placement target's `elev` is where the part comes to rest (inside a tray).
- A room's `hero_sprite` sheet is now waited for like a level outfit, so the default sheet never shows first.

### Hospital interaction fields

- An exit with `kind: "door"` can declare `lockpick: {flag, seconds, checkpoint?}` when its only lock condition is `locked_if: {not_flag: flag}`. The flag must be registered. `seconds` is positive. Set `checkpoint` only at a safe door. The utility respects ownership, reach and grounded state. Press interact to start, then interact again or move to cancel. A completed action sets the unlock flag. A subsequent interact uses the door.
- A room may declare `observer: {npc, range, suspicion_s, recovery_s, patrol | workstation}`. The NPC is a room-local actor. Range and patrol endpoints are logical room coordinates in JSON pixels. A patrol uses `{west, east, travel_s, pause_s}`. A workstation uses `{work_s, watch_s}`. Suspicion drains whenever facing, distance or a tall solid breaks sight. Full suspicion restores the same checkpoint snapshot for flags, inventory and location.
- `label` on a door or interact trigger names its contextual action. A collider with `art: "hospital_wall"` renders as a solid return wall. `hero_outfit: "hospital_placeholder"` enables a temporary hospital palette. An NPC with `resting: true` uses the temporary reclining Alex sprite.
- `give_item: {id, reward}` may attach a stable reward identity to a unit in an existing item stack. Inventory entries default to one unit. The optional `qty` number and `rewards` identity list persist in saves and stashed rosters. The Level 6 transfer hook moves only remaining registered supply rewards and needs an authored trigger in a later scene.

## Hospital escape / drone bay additions (2026-12-01; all optional, absent = old behaviour)
- Painted-plate kit rooms: one `background` entry whose sprite is an actor-free plate from `hospital_escape_kit_atlas` /
  `machine_room_kit_atlas` (tools/cut_escape_scenes.py), bottom at the floor front. Overlay frames carry `place` (top-left in
  their plate, engine px); tools/layout_hospital_escape.py turns that into a prop position so the layer lands on the plate's pixels.
- Room `hero_sprite`: a hero-format atlas that replaces the controlled hero's sprite in that room (hospital corridor/stairwell:
  `evan_alex_hospital`, Evan supporting Alex). Room `hero_scene`: the cast actor whose anims serve script `pose` steps there
  (default `<hero>_scene`). Room `hide_hero: true`: the hero and its shadow are not drawn (cinematic stills whose composite
  already shows the cast).
- Script step `{"hide_hero": true|false}`: hides the hero while a staged composite layer that contains them is shown; always
  restored when the script ends.
- Effect `sparks`: `{x, y, h, n, spread, color}` (JSON px; n default 6, spread default .35) - small 1 px contact sparks,
  presentation only.
- Cast sheets (tools/cut_cast_sheet.py): source `matte: "alpha"` (+ `threshold`), per frame `source` with character `scales`
  {source: scale}, per frame `lift`/`dx` (engine px), character `no_shadow` [anims] (no floor shadow: poses lifted onto furniture).

## Scripted camera reveal

A script step `{"camera_reveal": {"x":1238,"y":-1555,"rise_s":7,"hold_s":2,"return_s":5}}` pauses player control, smoothly pans the existing camera to the projected room-local point, holds, then returns to its original framing. Camera coordinates use the same content units as room bounds. This step requires tall scenery bounds for a vertical reveal. Painted rooms may extend camera bounds upward as far as `painted.top`; the walkable floor stays unchanged. Camera overrides are transient, cleared on room changes, and never saved. Use a completion flag after the step to prevent replay.

Lights may set `flicker: {amount, speed, seed}` for subtle deterministic intensity fluctuations. Amount ranges 0–1; speed is a positive oscillation rate; seed offsets each fixture. Light spill and emitter glow share the same factor. Omitted flicker preserves steady lighting. The room renderer samples it at `--time`.

## Cinematics and dialogue portraits (2026-12-02; all optional, absent = old behaviour)

Full format and authoring example: `design/rules/cinematics.md`.
- Files: `content/levels/<level>/cinematics/<id>.cinematic.json` (`shadows2d.cinematic/1`), injected as `CINE`.
- NPC `"cinematic": "<id>"` plays it instead of the NPC's plain dialogue; effect `{"cinematic": "<id>"}` starts one
  anywhere effects run (an `"attach": true` cinematic stages the conversation that started it).
- Dialogue lines may carry `"expression": "<portrait expression>"` (line object, node, or speaker entry). Speakers may
  set `"portrait": false`. Portraits resolve through the speaker's `character`.
- Props: `"flip_x": true` mirrors the drawing about its own position; `"unlit": true` leaves it out of the room's light tint (a piece cut from a
  plate already has its light painted in).
- A speaker entry may carry `"voice": "mind"`: the line is shown in lilac italics (telepathy).

## Alex illustrated outfits (2026-12-03; all optional, absent = old behaviour)
- Level `player.appearance`: ordered rules `{"character", "if", "outfit" | "carry", "notes"}`. The first matching rule per field
  wins. `outfit: "<name>"` draws the controlled hero from the `<hero>_<name>` atlas (Alex: `tank_top`); `carry: "board"` makes
  Alex walk and idle with the board under his arm (`carry_walk`, `carry_idle`) while he is off the board. Level 4 uses both:
  tank top until `l4_hoodie_collected`, board carried from `l4_board_collected` until `l4_skate_started`.
- While a non-default outfit is worn, the dialogue box prefers that outfit's portrait (`alex_portrait_tank_top_<expression>`,
  explicit-use cells) and falls back to the regular expression.
- Alex script poses (`{"pose": ...}` during a script) take priority over the board and airborne states, so story actions such
  as `lookback`, `dump_*`, `ladder` and `window` play on top of the board or a kinematic `move_to`. Scene-action anims listed
  in an atlas `hold_last` stop on their last frame; `no_mirror` anims (the back-view ladder) are never flipped.
- `board` on/off (B or the script step) shows a 0.4 s set-down / pick-up transition (`board_set`, `board_off`) when Alex is
  grounded and nearly still. Physics and timing are unchanged.
- Alex talk frames are gestures: one gesture is held per dialogue line (stable for that line), not a looping cycle.
- Frame counts are read from the atlas (`push`, `ride`, `walk` ...): an atlas may carry fewer or more poses than the legacy
  112 px sheet (Alex push/ride: 6; the paired hospital walk: 6).
- Shared-cast actors can be replaced by a dedicated illustrated atlas (`alex_hospital`, `alex_study`); legacy cells for
  actions without approved art are carried over into the new atlas at the same logical anchor (see the build report).
- Actor eye glow (`intrusion` kind `eye_glow` on an NPC): without an explicit `dy`, the glow sits on the actor atlas's `eye`
  point (`[dx, height, two_eyed]`, logical px from the feet, facing right). Xeras has one visible eye (`two_eyed` 0).

## Character framework (2026-12-08; all optional, absent = old behaviour)
Rules, formats and the effect reference: `design/rules/character-appearance.md`. Masters: `content/costumes/*.costume.json`,
`content/actions/*.action.json` (semantic actions), `content/paired_actions/*.paired.json`,
`content/attachments/*.attachment.json`. Validation: `tools/charfx.py check` (run by `validate.py`).
- `{"appearance": {"character", "costume"}}` (`costume: null` clears) — the character keeps its gameplay identity; saved.
- `{"prefetch_appearance": "<costume>" | [...]}` — decode a costume's art before a scripted change (no placeholder flash).
- `{"expression": {"character", "expression"}}` (`null` clears) — default portrait expression until cleared; saved.
- `{"action": {"actor": "hero" | <npc id>, "action", "facing", "target", "prop", "duration", "expression", "complete"}}`
  and `{"stop_action": {"actor"}}`. Script step `{"action": {..., "wait": true}}` waits until it completes.
- `{"attach": {"actor", "attachment"}}`, `{"detach": {"actor", "attachment"?}}` — held objects at costume anchors.
- `{"paired_action": {"id", "actors": {<role>: "hero" | <npc id>}, "anim"}}`, `{"end_paired_action": true}`; script step
  `{"paired_action": {..., "wait": true}}`.
- Legacy fields keep working and map to costumes: level `player.appearance` outfits, room `hero_sprite`, `hero_scene`,
  `hero_outfit`, `hero_seating`, NPC `character` actor ids (`legacy` block of each costume).



### Temporary encounter support (Godot)
An encounter may have a `support` block with `hp_mult` (boss spawns only) and `actors` entries. An actor selects the room NPC (`npc`), stat source (`character`), role `kind` (shadow, shot, light), desired boss-relative `distance` and `lane`, `speed`, `range`, initial `delay`, `cooldown`, and attack `multiplier`. Optional `color` and `width` draw the shot/tether; `pose` selects an existing `atlas` / `frame` (optional mirror); `action` uses an existing wardrobe action. Optional `guard` is a nearby hit-reduction cue with `range`, `cooldown`, `multiplier` and optional pose. Distances use room JSON pixels, times seconds. All numbers are tunable; encounter actors are neither party members nor independently damageable. Runtime state belongs to that active encounter and resets on retry. The legacy Studio preview ignores this gameplay block.
