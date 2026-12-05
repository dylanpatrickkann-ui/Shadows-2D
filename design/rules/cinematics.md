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
  reel uses it so that a skip on any shot goes straight to the Prologue, while `end` chains to the next shot.

### Reels of painted shots (opening, 2026-12-05)
A reel is a level whose rooms are painted plates (`hide_hero`, fixed camera, `"smooth": true` plate scaling), one
cinematic per room. Each room's cinematic `end` runs a script `fade -> go next room -> fade in -> {"cinematic": next}`;
`skip_end` ends the level. A level with `LEVELS[k].freshNext` (the opening) hands over to the next level as a fresh start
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
