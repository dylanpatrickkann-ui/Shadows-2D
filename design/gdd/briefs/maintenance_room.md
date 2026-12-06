# Brief — Maintenance room (telekinesis tutorial)

**Status: [P] brief, 2026-12-06.** Unit 1.12 in the [campaign map](../campaign_map.md). Chapter 4 [C], pp. 22–29.
Scene design: `design/levels/haven_escape_scene_and_asset_plan.md` §2 [A author-confirmed as the TK tutorial].
Canon digest and keep-lines: `design/adaptation/chapters/act1_haven.md` §4.1. Working id: *maintenance_room*.

## 1. Canon anchor, entry and exit state
- Entry: from `hospital_awakening`. Moonlit, 4:12 a.m. Rose has left to find clothes. Evan and Alex in hospital whites.
- Exit: Rose returns with clothes; the boys leave for the Skyway Bar.
- Flags set: `awakening_evan`, `awakening_alex` (existing; first real use) [G1]; `l_maint_voicemail_left` [P] (read by
  `emera_drone_bay` / *emera_search*); `l_maint_sketch_done` [P] (sketchbook, G7).

## 2. Party and powers
- Controlled: **Evan only.** Alex is an NPC (pacing, demonstrating). No character switch.
- Disabled at entry: `powers`, `board`, combat. Telekinesis becomes available at the "think of the star" beat.
- No enemies. No Sanity loss required to finish; optional practice cannot drain Sanity below the Breakdown band
  [A tutorial safeguard].

## 3. Room and sequence
One compact room (escape plan §2 layout): shelves and door on the left; desk, wall phone and file cabinet on the right;
a broad rear window over the clouds. Camera fixed, interior scale per `design/rules/camera-and-interior-scale.md`.

| Step | Beat [C unless tagged] | Player | Ends when |
|---|---|---|---|
| 1 | Alex pacing: "they're gonna come for us"; the help argument ("Yeah—besides me!") | Free movement; inspect shelves, clock, window (Evan's voice). Low-intensity voices (perception, Evan pool). | Player talks to Alex. Dialogue fixed. |
| 2 | Evan draws the hospital to steady himself | **Drawing interaction [P]:** sit at the desk; a short non-failable trace of three strokes reveals a sketch of the hospital. Ordinary drawing, not Sketch. | Sketch done (`l_maint_sketch_done`). |
| 3 | Alex rattles a shelf: "I think I did magick, man." "Can you see the star, too?" "You gotta want it… think of the star." | Scripted. | Alex's coaching line. |
| 4 | Evan's first tendril | **The star [P]:** hold U; the red star appears in the vignette; release to "reach". Sets `awakening_evan`/`awakening_alex`. | First tendril shown. |
| 5 | TK practice | **TK tutorial** on three loose motor housings (see §5 engine need): grab one, place it in the parts bin. One object at a time, recoverable, short reach. | Two placed (the third is optional). |
| 6 | "Nothing's free."; Alex knocks over the file cabinet | Scripted. Inspect the fallen cabinet. | — |
| 7 | The wall phone | Walk to the phone; E to call. **Offer the choice "Call Dad" and have Evan decline it** [P characterisation]. The voicemail to Emera plays as an in-room scripted scene, powers paused; Alex covers his ears. Keep the full apology and "Thanks for loving me, even if I didn't deserve it." | Voicemail ends. |
| 8 | "I would kill for a cigarette."; "Who do you want to be?" / "Someone… important…"; "Time is precious…" | Optional talk with Alex at the window. | — |
| 9 | Land sighted through a cloud hole | Window **camera_reveal** of the coast (first sight of the world below). | Reveal ends. |
| 10 | Rose returns with clothes | Scripted; fade to the Skyway Bar. | Exit. |

No exit until step 10. No timer from the clock [A safeguard].

## 4. Dialogue and presentation
- Dialogue files (working names): `mr_help_argument`, `mr_magick_demo`, `mr_voicemail`, `mr_window`. All lines from the
  manuscript; Alex's hurt in "Yeah—besides me!" and "Nothing's free" are keep-lines.
- Perception: Evan pool at the lowest intensity; nothing new.
- Lighting: moonlight from the window, desk lamp; the tendril uses black particles with red specks [A utility look];
  Evan's irises softly red in the dark [A].

## 5. Engine needs
- **TK placement mode [engine request].** The Alpha TK handler launches a tagged prop *at an enemy* and consumes it
  (`design/rules/utilities-alpha.md`). This room has no enemies. Smallest change: allow the fragment's `target` to name a
  **prop anchor** (the parts bin), land the prop there instead of consuming it, and award no damage. Same input, so
  the player learns the combat throw by doing it; Fang's Point then uses the identical input against the Guardian.
- Drawing trace interaction: reuse the Level 3 sketch-view prop if it fits; otherwise a three-point trace prompt.
- Phone call scene: in-room script with a held receiver pose (no reel needed).
- Window camera reveal: existing `camera_reveal` step.

## 6. Art
Mostly listed in the escape plan §2 and `design/adaptation/asset_inventory.md`. Audit first: the `machine_room_kit_atlas`
(Emera's bay) and the hospital escape kits likely cover shelves, housings, pipes and the desk. New: wall phone with
brass keys (receiver on/off), file cabinet upright/fallen, the hospital sketch (desk and journal versions), coastline
layer. Character: Evan sit-and-draw, phone hold; Alex pace, demonstrate, cover ears. Hospital-white outfits exist in
`evan_alex_hospital`.

## 7. Acceptance tests
- The level completes with zero optional actions and with the minimum Sanity the hospital can leave.
- TK cannot softlock: every housing respawns at its shelf if dropped out of reach; only two are needed.
- The phone works only after the TK step; the call is uninterruptible; powers are paused during it.
- `awakening_evan` and `awakening_alex` are set exactly once, here; `test_level5_systems` behaviour is unchanged.
- "Call Dad" is offered and declined in every run.
- Exit flags read correctly in the next level after save/load.
- Regression harness passes; the validator prints OK.
