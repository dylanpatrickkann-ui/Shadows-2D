# Cinematics and dialogue portraits

Status: implemented in the prototype engine (2026-12-02). Values in the two shipped cinematics are first-pass direction,
not locked. Engine: `startCine` / `stepCine` / `endCine` in `engine/prototype/index.code.html`. Tests:
`tests/regression/cinematic.js` (harness label "Cinematics + dialogue portraits").

## Cinematics

A cinematic borrows an ordinary room for a staged scene. It is data: `content/levels/<level>/cinematics/<id>.cinematic.json`
(`shadows2d.cinematic/1`), injected into the engine as `CINE` by `tools/build_prototype.py`. While it runs it owns control,
the camera, actor poses, the HUD (hidden) and a letterbox. Room geometry, collisions and saved positions are untouched.

### Starting one
- NPC: `"cinematic": "<id>"` on a room NPC. Talking to that NPC plays the cinematic instead of its plain dialogue.
- Effect: `{"cinematic": "<id>"}` from a trigger, interaction, script or dialogue node.
- Attached (`"attach": true`): started by a dialogue node of the running conversation. The cinematic stages the rest of
  that conversation until a cue `{"end": true}` or the conversation ends. Example: the diner plate beat.

### Phases
1. `intro`: timeline steps (walks, sits, shots, holds).
2. Dialogue (owned cinematics with `dialogue`): starts at `start_node` or the dialogue's entry rules. Lines advance only on
   player input. `cues` stage lines: key `"<node>"` = the node's first line, `"<node>#N"` = its line N (1-based).
   A cue runs when its line appears. A cue with a wait (`hold`, `wait`, a `shot`/`move` that waits) is a **silent beat**:
   the box is hidden and input is ignored until the beat has played, then the line shows. So slower readers see the
   same acting and fast clickers can't skip past it.
3. `outro`: timeline steps after the last line (e.g. a held reaction).
4. `end`: effects applied once on completion or skip. Never on abort.

The level finish (`end_level`) waits for the outro and `end` effects, then the normal level transition runs.

### Steps (one key each)
| Step | Meaning |
|---|---|
| `{"shot": {x, y, h, zoom, frame_y, move, ease, wait}}` | Frame room point (JSON x, floor y, height h) at `zoom`, placed at `frame_y` of the view height (0.5 = centre). Cut by default; `move` = seconds to move/zoom there. Clamped to the room camera bounds. Zoom other than the room's needs a room `camera` object. Prefer integer zooms. |
| `{"walk": {actor, x, y, speed, face}}` | Hero walks a straight authored path (no collision: author it clear). |
| `{"move": {actor, x, y, h, t, arc, ease, pose, face}}` | Tween any actor (sit on a ledge: `h` = seat height). |
| `{"place": {actor, x, y, h, pose, face}}` | Same, instant. |
| `{"pose": {actor, pose}}` | Set a pose (`null` = back to the gameplay sprite). Other actors hold theirs. |
| `{"face": {actor, dir}}` | `left` / `right`. |
| `{"beam": {from, to, sweep, t, width, color, depth}}` | A ray of light drawn in code. `from`: a point or `{actor, x (forward), h}`; `sweep`: its far end moves there over `t` s; `depth` (room y) puts nearer actors in front of it. Presentation only, gone on skip and abort. |
| `{"motes": {at, n, radius, t, color, prism, depth}}` | Points of light circling a hand (`{actor, x, h}`) or a point, drawn in code. |
| `{"rig": {id, props, actors, drop, pivot, x, h, rot, scale, sway, t, ease, wait, release}}` | One shared transform for a set of props (ids, or a prefix ending in `*`) and actors: a ship tilts with its rails, cargo and crew. Offsets in JSON px, `rot` in degrees clockwise, `scale`, all about `pivot {x, y, h}` and tweened over `t` s; `sway {x, h, rot, period}` rocks it. Members keep their own positions, poses, `prop_move` and depth, so choreography inside the ship is authored as if it lay still. Repeat the id to move on. `beam` and `motes` follow an actor on a rig; `{rig, x, y, h}` names a point on it. Only drawing changes; gone on end, skip and abort. |
| `{"card": {text, sub, t}}` | A title card over the picture (use it over black). |
| `{"hold": s}` / `{"wait": s}` | Timed beat. In a cue it is a silent beat. |
| `{"letterbox": bool}`, `{"portraits": bool}` | Bars; dialogue portraits on/off for the following shots. |
| `{"effects": [...]}` | Ordinary effects. |
| `{"end": true}` | (cue) End the cinematic here. The conversation continues normally. |

### Actors, poses and presentation scale
- `actors`: `{"ref": "hero"}` or `{"ref": "npc", "npc": "<room npc id>"}`, optional `scale` (multiplies the room's own
  hero/NPC scale, default 1, so relative sizes stay as approved).
- `poses`: `{atlas, frames, fps, once, anchor, density, offset, mirror, booth, shadow, art_needed}`.
  - `anchor` [x, y] in frame px is the point that sits on the actor's position (feet, or the seat contact for seated
    art). Keep the same anchor across a seated actor's poses and they stay on the bench when the pose changes. Default:
    the atlas's feet anchor.
  - `density` is art px per world px. Dedicated cinematic frames drawn at 2x detail use `density: 2` and stay the
    gameplay world size. A close shot at zoom 2 then shows them 1:1. Gameplay frames are density 1.
  - `booth: true` draws the frame through the booth seating (same anchor, table-front foreground on top).
  - `art_needed` marks a temporary gameplay-frame fallback and names the cinematic art still required. `validate.py`
    lists every one as a warning.
- `release` {x, y, face}: where the hero stands after completion (defaults to where they started). Abort always puts
  the hero back where they started and restores NPC positions/facing.

### Skip and interruption
- Skip: hold Esc / Tab / I for 0.6 s, or tap/click the on-screen "Skip" control. Staging completes instantly. Dialogue
  fast-forwards to the next **unresolved choice**, shows it, and continues after the pick. Node effects run exactly
  once (they run on node entry); `end` effects run once.
- Abort: a room change, reload or level reset. The camera override, poses, letterbox and lock are dropped. Hero and NPCs
  return to their pre-cinematic places. An owned conversation is closed. No outcome is applied, and the scene can be
  replayed. Nothing about a cinematic is saved.
- Shares camera ownership with the Crown Tower `camera_reveal` script step: a cinematic never runs during a script
  (`S.run`), and both use `camShot`, which `enter()` clears. A `{"cinematic": id}` requested while a script runs (e.g. the
  last step after a `go`) is queued and starts as soon as that script ends (2026-12-05).
- `skip_end` (optional, 2026-12-05): effects applied instead of `end` when the cinematic finishes by a skip. The opening
  reel uses it so that a skip on any shot goes straight to the Prologue. `skip_end` also replaces a `transition` step: a
  skip during the fade-out cancels the transition and runs `skip_end` (2026-12-17).

### Reels of painted shots (opening, 2026-12-05)
A reel is a level whose rooms are painted plates (`hide_hero`, fixed camera, `"smooth": true` plate scaling), one
cinematic per room. Each shot's outro ends with a `transition` step to the next room and cinematic (see "Transitions
between shots"; before 2026-12-17 the chain was a script in `end`, which released the camera first and snapped every
shot back to the room framing before its fade). The first shot opens from black itself (`hold`, its shots, then a
`fade` to 0); the last fades to black inside the cinematic and its `end` runs `end_level`. `skip_end` ends the level. A level with `LEVELS[k].freshNext` (the opening) hands over to the next level as a fresh start
(no carried marks, inventory, flags or hero), exactly like that level's own start button. Generator:
`tools/layout_opening.py` (content/levels/opening/). Effects used in reels:
- `phone`: runtime phone UI (UI-001) over a close-up plate: `{"quad": [[x, y] x4 logical screen px, TL TR BR BL], "time",
  "contact", "messages": [{"from": "in"|"out", "text", "at"}, {"typing": "in"|"out", "at", "until"}]}`; `null` clears.
  Text is never baked; the gold/cyan bubbles are 3-sliced from `haven_phone_ui`.
- Overlay props on plates: kit frames with `anims` (+ `prop_anim` to restart them), `ambient_motion` for drifting smoke,
  clouds and dragons, and flags in prop `"if"` to show a one-off overlay (alarm arm, second shadow).

### Authoring example (two people, one gesture)
```json
{
 "format": "shadows2d.cinematic/1", "id": "bench_talk", "room": "park",
 "dialogue": "bench_talk_dlg",
 "actors": {"alex": {"ref": "hero"}, "evan": {"ref": "npc", "npc": "evan_bench"}},
 "poses": {
  "alex_sit":  {"atlas": "alex_cine", "frames": ["bench_sit"], "anchor": [64, 150], "density": 2},
  "evan_sit":  {"atlas": "evan_cine", "frames": ["bench_sit"], "anchor": [64, 150], "density": 2},
  "evan_reach": {"atlas": "evan_cine", "frames": ["reach0", "reach1", "reach2"], "fps": 6, "once": true, "anchor": [64, 150], "density": 2}
 },
 "intro": [
  {"walk": {"actor": "alex", "x": 300, "y": 240, "face": "right"}},
  {"move": {"actor": "alex", "x": 310, "y": 232, "h": 14, "t": 0.4, "pose": "alex_sit"}},
  {"pose": {"actor": "evan", "pose": "evan_sit"}},
  {"shot": {"x": 322, "y": 232, "h": 30, "zoom": 2, "frame_y": 0.38}}
 ],
 "cues": {
  "touch": [{"portraits": false}, {"pose": {"actor": "evan", "pose": "evan_reach"}}, {"hold": 1.5},
            {"pose": {"actor": "evan", "pose": "evan_sit"}}, {"hold": 0.6}]
 },
 "outro": [{"hold": 1.2}],
 "end": [{"set_flag": "bench_talk_seen"}]
}
```
Start it with `"cinematic": "bench_talk"` on the `evan_bench` NPC.

### Shipped cinematics
- `prologue_party/cinematics/prologue_rooftop_sit`: talk to Evan on the roof. Alex sits beside him, then a two-shot
  at zoom 3. On `contact`, Evan reaches, brushes Alex’s knee, and pulls back in a silent beat with portraits off. The exchange ends on
  "Just one more." and a held reaction, then the prologue completion screen shows. The ichor offer needs the item
  (either vial size). Without ichor, "Stay beside him" ends on the same line. Release spot: the floor below the seat.
- `level2_breakfast/cinematics/diner_booth_plate`: attached at node `breakfast`. Booth two-shot at zoom 3. Chuck's
  slide is a silent beat before "He slides the plate across." The cinematic ends at `breakfast_finish`.

### Art still needed (fallbacks in use)
- `chuck_diner` `plate_slide`, 3 frames on booth anchor [38,114] (fallback: `seat_talk` gesture), plus a
  `diner_plate_half_eaten` tabletop prop.

## Dialogue portraits

The shared conversation box shows the current speaker's portrait beside the name and text, in screen space.
- Speaker → character: the dialogue's `speakers` map (`"character"`, else the speaker id). Narrator, `"portrait": false`
  on a speaker, unknown speakers and characters without portrait art get the full-width text layout. There is no empty
  frame, and the previous speaker's face never carries over.
- Expression: `"expression"` on a line object, else on the node, else on the speaker entry. Default `neutral`. An
  expression the character lacks falls back to that character's neutral.
- Explicit-use-only: portraits whose library status is not `library` (e.g. Rose `injured`, `with_cap`; every `hurt`)
  never appear by default. They appear only when a line names them.
- Engine-authored lines without a speaker id resolve the hero's name and unambiguous `CHARS` names only.
- Cinematics hide portraits per shot with `{"portraits": false}`.
- Narrow screens (canvas under 640 CSS px) get up to 1.75x type and a smaller portrait. Choices wrap.

Libraries: `art/sheets/<character>/portraits/` (cut by `tools/crop_portraits.py art/requests/<character>_portraits.json`
from the approved boards). Pack: `python tools/build_portrait_atlas.py` → `art/atlases/prototype/portraits_atlas.png` +
`portraits.json` (generated; injected as `PORT`). Current sets: Alex, Evan, Emera (12 each), Rose (18), Tim (6; 2026-12-05).

Expression override example:
```json
{"speaker": "alex", "text": "Yo. There you are.", "expression": "smirk"}
```

## Event scripting and timelines (Infrastructure Phase 5, 2026-12-08)

One runtime, one vocabulary. `engine/shared/cine_vocabulary.json` lists every cinematic step, script step, effect
(with `persistent`), condition, event trigger and timeline track kind. The engine inlines it (`CVOC`), the validator and
compiler `tools/cinefx.py` read it, and the Studio Cinematic Director is served it byte for byte. The engine's existing
cinematic runner (`cineRun`, extended by `cineExt`) and script runner (`scriptStep`) execute everything; there is no
second runtime and no general-purpose language. Authoring formats (timelines, templates, staging markers, macro steps)
are compiled into these steps by `tools/cinefx.py` at build time (`tools/build_prototype.py` transform), so the game, the
Studio preview and the validator read identical data. Legacy cinematics are passed through unchanged.

### Flow steps (cinematic and script runners)
| Step | Meaning |
|---|---|
| `{"sequence": [steps]}` | Steps one after another. |
| `{"parallel": [[steps], [steps]]}` | Lanes run together; done when every lane is done. Script lanes run on the same step code. |
| `{"branch": {"if": cond, "then": [...], "else": [...]}}` | Condition evaluated once (ordinary conditions). |
| `{"wait_until": {"if": cond, "max": s}}` | Waits for a condition, never longer than `max` (required). |
| `{"marker": "name"}` | Named point (preview jumps here). |
| `{"event": "id"}` | Queue an event (its conditions and repeat rules apply). |
| `{"play": {"cinematic": id}}` (script) | The script yields to the cinematic and continues when it ends. |
| `{"music"|"ambience"|"sfx"|"volume": {...}}` | Sound cues, heard in the Godot game (`design/rules/audio.md`). The page logs them in `S.audio` and reports `audio_no_backend`. |

`__ev_done` is an internal script step that closes an event (applies `on_complete`); authors never write it.

### Cinematic steps added (all restored when the cinematic ends)
- Actors: `action` (semantic action, owner `cine`; `wait` ends at completion or when a held animation reaches its hold,
  bounded by `max`, default 10 s), `stop_action`, `paired` / `end_paired` (roles map to cinematic actors), `path`
  (waypoints at `speed`, legs measured from the actor's actual position), `hide` / `show`, `face` with `target`,
  `appearance` (temporary unless `persist: true`), `expression` (temporary unless `persist: true`), `attach` / `detach`.
- Camera: `focus` (an actor), `focus_between` (midpoint of actors), `follow`, `shake` (deterministic, no randomness),
  `restore_camera` (cut or `move` back to the gameplay camera), plus the existing `shot`. Logical coordinates and room
  camera bounds are kept (`cineCamApply`); camera steps never move actors.
- Environment: `light` (switch a room source), `ambient`, `fog` (opacity multiplier), `prop` (`visible`, `anim`),
  `prop_move` (`from` {x, y, h}, `x`, `y`, `h`, `t`, `arc`, `spin`, `ease`, `wait`: a thrown or carried prop; back in its place at the end),
  `perception` and `intrusion` (scope `cinematic`), `fade`, `transition` (a directed cut to a room and/or the next
  cinematic: fade through a colour, cross-dissolve or cut; "Transitions between shots").
- Dialogue: `{"dialogue": {"node", "tree", "until"}}` starts the conversation (or its entry rules when `node` is omitted)
  and waits until the player has advanced to node `until` (not entered: a later dialogue step starts there and runs its
  effects once) or the conversation ends. Lines advance only on player input; cues (`"node#N"`) still stage single lines.
  `speaker_shots` `{speaker: shot/focus step}` frames the active speaker when the speaker changes on a line with no cue.
- Ropes (Godot only, 2026-12-29): `rope` (throw, tighten, slacken, cut or remove a rope of the room's `rigging`) and `traverse` (an actor crosses it hand over hand, `from` / `to`
  as shares of its length; hands and ankles follow the rope's own curve). The page steps over both.
- Drawn magick (Godot only, 2026-12-29): `strokes` draws lines that grow in the air and fade: smoke, a glyph, a tendril (`at`, `lines` as lists of points, `color`, `w`, `draw`, `hold`,
  `fade`, `sway`, `light`, `flat`; units and defaults in the vocabulary). Dark lines stand among the people, `light` ones shine over them. Whole scenes as text: [screenplay.md](screenplay.md).
- Compiled away by `tools/cinefx.py`: `enter` (show, place at `from`, move), `leave` (move, hide), `camera_marker`, and
  `"to": "<marker>"` on `walk` / `move` / `place`.

### Timelines (`"timeline"` instead of `"intro"`)
```json
"markers": {"seat": {"x": 485, "y": 224, "h": 28.6, "face": "right"}},
"timeline": {"tracks": [
  {"id": "camera", "kind": "camera", "clips": [{"id": "wide", "at": 0, "dur": 2.4, "step": {"shot": {"x": 142, "y": 190, "zoom": 2}}}]},
  {"id": "alex", "kind": "actor", "clips": [{"id": "walk", "at": 0, "dur": 1, "step": {"walk": {"actor": "alex", "x": 480}}},
                                           {"id": "sit", "at": {"after": "walk"}, "step": {"move": {"actor": "alex", "to": "seat", "t": 0.45}}}]},
  {"id": "sync", "kind": "gameplay", "clips": [{"id": "seated", "at": {"after": "sit"}, "step": {"sync": true}}]},
  {"id": "talk", "kind": "dialogue", "clips": [{"id": "d1", "at": 3, "dur": 2, "step": {"dialogue": {"node": "a", "until": "b"}}}]},
  {"id": "evan", "kind": "actor", "clips": [{"id": "speak", "at": 3, "step": {"pose": {"actor": "evan", "pose": "talking"}}, "until": "d1"}]}],
 "markers": {"two_shot": 1.95}}
```
- Clip: `id`, `at` (seconds, `{"after": clip, "offset"}` or `{"marker": name, "offset"}`), `dur` (timeline length;
  never changes a step's own timing), `step` (one vocabulary step), `if` (condition: the clip becomes a branch),
  `until` (a dialogue clip id, or `end`: hold until then, then revert), `revert: true` (revert after `dur`).
- Tracks become parallel lanes; gaps become waits. Fixed-duration visual sequences are plain timed clips.
- Sync points: a **dialogue clip** stops the clock at its start until the player has advanced through it, then the
  timeline resumes at `at + dur` (`dur` is its nominal width in the editor). A **sync** clip is a barrier: every track
  finishes what it started, then later clips start (offsets from the barrier). A clip may not start inside a dialogue
  clip's window. Variable-length steps (`walk`, `path`, waited actions) push later clips on their own track.
- Reverts: `pose` -> gameplay pose, `action` -> stop, `light` / `prop` / `appearance` / `expression` -> the state before
  the cinematic, `hide` <-> `show`, `attach` -> detach, `ambient` / `fog` -> room values, `follow` -> gameplay camera.
- Branching: clips with `if`, `branch` steps, and dialogue cues (which already follow the player's choices). Use existing
  conditions only (flags, items, sanity, party): no separate narrative state.

### Staging, templates
- `markers` (staging markers, JSON coordinates; `rel` + `dx`/`dy` for relative positioning). The Director drags them in
  the live room; every step that uses `"to"` follows.
- `staging`: `[{"arrangement": id, "at": {x, y} | marker, "roles": {role: actor}, "flip", "place", "prefix"}]` with
  arrangements in `content/staging/*.staging.json` (`shadows2d.staging/1`: seated at a table, face to face, seated side
  by side, supporting companion, interrogation, medical examination, group conversation, travelling together,
  confrontation). Generates markers `<prefix>.<role>` and `<prefix>.camera`; `place` (default true) places the actors.
- Templates: `content/cinematic_templates/*.cine_template.json` (`shadows2d.cine_template/1`, `params` + `body` with
  `${param}` placeholders). An instance is a cinematic with `"template"` and `"params"`; its own fields override the body
  (`actors`, `poses`, `markers`, `speaker_shots` merge). Templates never embed flags, rewards, outcomes or dialogue text
  (validator errors `template_embeds_*`). Shipped: approach_and_hold, conversation_alternating, approach_conversation,
  seated_conversation, examine_object_scene, receive_item, change_clothing, character_awakens, character_collapses,
  paired_support, environmental_revelation, fade_room_transition, encounter_introduction, encounter_conclusion.

### Ownership, restoration and failure
A cinematic owns the camera, input, the actors it names and every presentation change it makes. `cineRelease` restores
all of it on completion, skip, abort (room change, reload, level reset), error and watchdog: camera, poses, hidden NPCs
(`cineHid`), props, lights / ambient / fog (`PRES`), perception cues of scope `cinematic`, attachments it added,
temporary appearance and expression, semantic actions it owns (owner `cine`) and paired actions. Only `persist: true`
and persistent effects commit. A step that throws aborts the cinematic with a `cinematic_error` diagnostic; a cinematic
whose non-dialogue time exceeds `max_s` (default 180 s) is aborted (`watchdog`). Missing art, poses, actions, costumes,
camera targets and audio produce diagnostics (`CDIAG`, the Studio shows them); the actor keeps its gameplay sprite.
A save taken during a cinematic stores the pre-cinematic checkpoint place and the committed appearance, never staging.
`"once": true` records `S.seen["cine:<id>"]` and refuses replays; completion effects run exactly once (also on skip).

### Transitions between shots (2026-12-17)
`{"transition": {"room", "spawn", "cinematic", "style", "fade", "hold", "fade_in", "color", "then", "settle"}}` hands a
running cinematic over to a room and/or the next cinematic as one directed cut. Everything is optional: no `room` keeps
the current room (two cinematics in one room); no `cinematic` hands back to gameplay. Engine: `cxBegin` / `cxTick` /
`cxHandoff` / `cxDraw` (`CX`), next to `cineRelease`.
- **Outgoing shot held until concealed.** While the transition covers it, the cinematic keeps owning everything it
  owned: camera position and zoom, a camera move in progress (it keeps moving), lighting overrides of scope
  `cinematic`, props, perception cues, hidden actors and the letterbox. Nothing is restored on screen.
- **Hand-off in one step.** Once concealed (fade: after `fade` + `hold` s; dissolve: on the frame after the snapshot;
  cut: at once), with no frame drawn in between: the rest of the outro runs at once (or the outro, if the step sat in the
  intro or a cue), the cinematic is released (`endCine('complete')`: camera, lighting, props, cues restored; `end`
  effects run), `room` / `spawn` is entered, the gameplay camera is snapped, `cinematic` starts with the letterbox carried
  over and is pre-rolled one zero-length step, so its first `shot` / `focus` framing (and any move it starts) exists
  before a pixel of it is shown. `then` effects run after arrival; `settle` s of locked control follow when no cinematic
  follows.
- **Reveal.** `fade`: fade in over `fade_in` s (default `fade`) while the incoming shot already plays (its camera move
  proceeds during the fade-in). `dissolve`: the outgoing frame cross-dissolves over the live incoming shot for `fade_in` s
  (default `fade`, 0.5). `cut`: none. The incoming cinematic's dialogue waits until the reveal is complete, and the phone
  UI of a close-up is revealed with its plate, so no line or overlay of the new shot appears over the old picture.
- **Dissolve resources.** The snapshot is one canvas at the canvas's device size, taken from the frame already drawn
  (world pass, under letterbox and UI) on the first frame of the transition, blended with `drawImage` under the
  letterbox, and freed (`width = 0`) as soon as the dissolve ends, is skipped, aborted or replaced. No texture is
  duplicated, nothing is allocated per frame. At render scale 2 it is 1920 × 1088 × 4 B ≈ 8 MB for at most `fade_in` s.
  If no frame was drawn since the step began (hidden tab, tests), the hand-off draws the outgoing frame once.
- **Letterbox.** Carried from the outgoing to the incoming cinematic, so bars never slide in or out between shots. A
  cinematic that starts on a fully black screen starts with its bars already in. A dissolve back to gameplay fades the
  bars out with the outgoing frame.
- **Ordering.** A transition does not start while the previous dissolve is still revealing (no double exposure, no
  cut-short reveal). A `transition` reached through an `end` step (instant outro) becomes a cut.
- **Skip, abort, level change.** Skip: `skip_end` replaces the transition (cancelled, its cover removed, `skip_end` runs);
  without `skip_end` the transition still plays (as before). Skip of the incoming shot during a dissolve drops the
  snapshot at once. Abort (room change, reload, error, watchdog) cancels the transition, clears its fade over 0.3 s and
  releases the snapshot; the gameplay camera and control return as for any abort. `reset()` (level change) releases any
  transition. Preview lists the transition as the outcome and never plays it.
- **Instant fades.** `fade` with `duration` 0 covers the screen on the frame it is applied (it used to take effect one
  frame later, which let one uncovered frame through).
- Validation (`tools/cinefx.py`): `room` and `spawn` must exist when given (a `spawn` needs its `room`); `cinematic` must
  exist and play in the room the transition lands in (`invalid_room_transition`); `style` is `fade`, `dissolve` or `cut`
  (vocabulary `values`, checked for every step). Probe: `tests/regression/cinematic_transitions.js`.

#### Opening reel transitions
Every hand-off inside the reel is in `tools/layout_opening.py` (`TRANS`). Shots, plates, overlays, narration and dialogue are unchanged.
Fades through black keep the 2026-12-05 timing (0.7 s out, 0.1 s covered, 0.9 s in) unless noted.

| Out of | Into | Style | Why |
|---|---|---|---|
| Elysium before the fall | The fall | dissolve 1.6 s | the same city before and during its fall |
| The fall | Victory hall | dissolve 1.4 s | "The Empire declared its victory" carries straight into the hall |
| Victory hall | Haven | fade 0.9 / 0.3 / 1.1 s | the "But …" turn from the Empire to the refuge; the hall's 14 s push is still moving as it fades |
| Haven | The Project | dissolve 1.2 s | Haven waited → what Haven did |
| The Project | *`haven_morning` (playable)* → Alex's alarm | level hand-over on black, both ways (2026-12-19) | the shot already hard-cuts to black; Evan's morning opens from it, and the alarm opens from black after it |
| Alex's alarm | Alex's phone | dissolve 0.8 s | the alarm is silenced → the phone in the same hand; the phone UI dissolves in with the plate |
| Alex's phone | Evan waits | fade (unchanged) | time passes; outside |
| Evan waits | Alex emerges | cut | Evan's line → Alex's answer (reverse shot) |
| Alex emerges | Morning walk | dissolve 1.2 s | out of the door → on their way |
| Morning walk | Skatepark | fade 0.9 / 0.2 / 1.0 s | morning → afternoon |
| Skatepark | Sunset | dissolve 1.6 s | afternoon → sunset |
| Sunset | Evening | dissolve 1.6 s | sunset → evening |
| Evening | Prologue | fade 1.4 s + 0.1 s in the cinematic, then `end_level` | hands over to the party (fresh start from black) |

Shots with long camera moves (Elysium, The fall, Victory hall 14 s; Haven 12 s; The Project 10 s; Skatepark 10 s;
Evening 12 s; the 5 s kiosk move in the morning walk) are usually still moving when the player advances the narration.
Their transitions now begin from wherever the move has reached, and the move continues under the fade or dissolve.

### Preview, scrub, skip
- Player skip (unchanged policy): hold Esc / Tab / I or the on-screen control; skippable unless `"skippable": false`.
  Choices are never skipped; node and `end` effects run exactly once.
- Authoring preview (`cinePreview`, Studio): `S.preview` suppresses every persistent effect and the outcome (`end`,
  `skip_end`, `transition`), fires no events, records no once-only state. The suppressed list is shown.
- Deterministic scrub (`cineSeek`): restart from the room's first spawn and simulate fixed 1/60 s frames, with dialogue
  autoplay (scripted choices, else the first), to a marker or time. Same input, same result.

### Events (`content/levels/<level>/events/*.event.json`, `shadows2d.event/1`)
```json
{"format": "shadows2d.event/1", "id": "roof_arrival", "on": {"room_enter": {"room": "2,-1"}},
 "if": {"not_flag": "roof_seen"}, "once": true, "checkpoint": "after", "interrupt": ["room_change"],
 "steps": [{"wait": 0.3}, {"play": {"cinematic": "prologue_rooftop_sit"}}],
 "on_complete": [{"set_flag": "roof_seen"}], "on_cancel": []}
```
- Triggers (`on`, one or a list): `level_start`, `room_enter {room}`, `area {room, area}`, `npc {npc}` (`consume: true`
  replaces the NPC's own dialogue or cinematic), `dialogue_node {dialogue, node}`, `flag {flag, clear}` (quest
  progression), `objective`, `item {item}`, `encounter_clear {room}`, `utility {utility}` (exploration abilities),
  `cinematic_end {cinematic}`, `event_end {event}`, `manual`. Dialogue choices and interact triggers fire an event with
  the effect `{"event": id}`; `{"cancel_event": id}` cancels the running one.
- Steps run on the script runner (input locked, never saved, so a reload always returns control). Events are queued
  while a script, cinematic, conversation or menu is busy. Repeat rules: `once` (default true; completion saved in
  `S.seen["ev:<id>"]`), `repeat {cooldown_s, max}`. `on_complete` runs exactly once when the steps finish;
  `on_cancel` when cancelled (`cancel_event`, `interrupt: ["room_change"]`). `checkpoint: before|after`.

### Validation and reports
`python tools/cinefx.py check` (part of `tools/validate.py`), `./shadows cinematics report` ->
`build/reports/cinematic_coverage.{json,md}` (build target `cinematic_coverage`) and `ai_context/registry/cinematics.json`.
Definite errors vs heuristic warnings (`(heuristic)`): missing_actor, missing_appearance, missing_animation,
missing_portrait, unsupported_action, invalid_attachment(_anchor), invalid_camera_target,
unresolved_dialogue_reference, invalid_room_transition, unreachable_branch, conflicting_actor_ownership,
conflicting_camera_tracks, unbounded_wait, missing_completion_behavior, possible_duplicate_persistent_effect,
asset_requires_preload; plus per-cinematic assets and decoded memory.

### AI collaboration
`python tools/cinefx.py context <id>` (or Studio "Export AI context") writes a compact zip: context (id, source
revision, schedule, markers), cinematic and compiled data, room excerpt, actors with costumes / resolvable actions /
portraits / paired actions, dialogue, flags, vocabulary, camera conventions, props, validation, missing assets, a
staging screenshot (960 px JPEG) and a patch template. Patches (`shadows2d.cinematic_patch/1`): `add_clip`,
`remove_clip`, `set_clip`, `set_step`, `set_params`, `move_clip`, `reorder`, `add_track`, `remove_track`, `set_marker`,
`set` (JSON pointer). A stale `base_revision` is rejected unless every op carries `expect` values that still match.
`python tools/cinefx.py patch check|apply <patch.json>`; the Studio previews a patch, applies it as one undo step and saves
only when asked. Handoffs: `design/handoffs/` (`shadows2d.handoff/1`) may name a cinematic and attach the context zip.

### Lighting steps (2026-12-16)
`{"lighting": {...}}` in a cinematic (any lane) changes the room's lighting with a transition: presets, ambient,
lights, zones, emissives, influence (design/rules/room-lighting.md §7). It is temporary: when the cinematic ends
(complete, skip, abort) the lighting fades back in 0.4 s. The older `light` / `ambient` steps still work.

### Performance and timing (2026-12-15)
Measured with `tests/perf/` (headless Chrome, render scale 2; see `tests/perf/README.md`). Checks:
`tests/regression/engine_perf.js` (harness label "Engine performance paths").
- **High-density frames** (`res` > 1 kit frames: Skyrail carriage and motion layers, opening reel overlays) drawn on the
  main canvas every frame go through a resample cache (`hPartLive`, `HRS` in the engine): the frame part is copied out
  of its atlas once, resampled once (`high` quality) to its device size and blitted 1:1 afterwards. Drawing straight from
  a multi-megapixel atlas cost 7–30 ms of main-thread time per frame (Skyrail cinematic 30 → 5 ms; opening shots
  `op_project`, `op_fall`, `op_elysium`, `op_alarm` 7–11 → under 1 ms). While the zoom changes (camera tweens) nothing new
  is cached; those frames resample the small per-frame copy. Builds are spread over frames (`HRS.budget` ms each);
  cache size is bounded (`HRS.max`, 64 MB, LRU). Edges can be a little crisper than the direct resample (Chrome may use
  a different `high` scaler for small offscreen canvases); placement is identical.
- **Room caches belong to one level**: baked backgrounds, motion segments, skies and resamples are dropped when another
  level starts (`roomCachesFor`). They were never released before (38 MB after seven levels and growing), and the sky
  cache was keyed by room only.
- **Timing is frame-rate independent**: `walk` advances by the frame's dt (it used a fixed 1/60 per frame, so walks ran
  2.4x fast at 144 Hz and slow below 60 Hz), and timers that tick inside draw code (NPC talk gestures, AI walk blend,
  exit cooldown) use the last step's dt (`FDT`). Scrubbing (`cineSeek`) and tests still step 1/60 and are unchanged.
- Not yet: a global time scale with per-actor exemption (engine roadmap E4: time stop, "Pause.", slow motion). Plan it
  as one engine clock: world dt scaled, director, camera, UI and exempt actors on unscaled dt.

### Studio Cinematic Director (tab "Director")
Cinematic and room selection, actors and appearance, timeline tracks (visibility, locking), clips (add from the
vocabulary per track kind, drag to move, drag the right edge to resize, copy / paste / delete), zoom and scroll, timeline
markers (double-click the ruler), play / pause / stop / restart / frame step, scrubbing (click the ruler; deterministic),
inspector with vocabulary-driven fields, a dialogue-node inspector, "Preview in Animation Workbench" for action clips,
staging overlay in the live room (draggable markers, movement paths, camera framing per shot, draw order), staging
arrangements, undo / redo, validated atomic save with revision conflicts, JSON view, patch import and context export.
Tests: `tools/room_editor/test_director_e2e.py`.
