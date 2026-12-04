# Xeras and Dr. Sadem illustrated handoff — December 4, 2026

Source: `SademXeras.zip` (21 PNGs) and the handoff "Process the approved Xeras and Dr. Sadem artwork". Art approval
covered the source boards. The crops, scales, anchors, portraits and runtime wiring below were checked in this integration.

## Sources

- The archive is kept unchanged: `art/source/xeras_sadem_illustrated_2026-12-04/SademXeras.zip`. The 17 approved boards
  sit beside it byte-for-byte under snake_case names. Original names (the zip spells U+2019 as `#U2019`), SHA-256 values,
  dimensions and roles are in `art/requests/xeras_illustrated.json` and `art/requests/sadem_illustrated.json`.
- Identified by looking at them, not by filename: the 17 RGBA boards match the approved list. Four opaque, magenta-backed
  Sadem boards are older versions and were excluded; each is listed with its hash and reason:
  - "Upgraded Sprite Sheet"
  - "restrained telepathic sleep command"
  - "Twelve Clinical Poses"
  - "Eight-Frame Walk Cycle"
- Counts found on the boards:
  - Xeras: idle 6, walk 8, briefing 6, orders 8, turnaround 8, terminal 6, plus the full-body reference = 43 sprite/view
    images, and 4 portraits. The handoff expected 46; there are no further Xeras poses on the boards.
  - Sadem: idle 6, walk 8, talk 6, glasses 6, clipboard 6, examine 6, Sleep 6, plus the reference = 45, and 4 portraits.
    This matches the handoff.
- Eyepatch: on Xeras's anatomical left eye on every board (checked on the front, both three-quarter views, the left
  profile and the portraits).

## Processing (`python tools/build_illustrated_npc.py art/requests/<id>_illustrated.json`)

- **Alpha:** the boards are RGBA, but a grey/black haze of alpha 1–19 covers up to 21% of the background, with red and
  white specks at some edges. Alpha is remapped (0 at 20, 1 at 230) and detached specks are dropped. There is no colour
  keying, so white hair and coats, gold trim, glasses, fine outlines and the crimson glow keep their own colours. Every
  frame was checked on light and dark ground (`contact.png`).
- **Crops:** explicit rectangles in reading order, proposed by figure detection and reviewed on numbered overlays. No
  board was cut on an assumed equal grid.
- **Scale:** one scale per board, from its standing poses (walks: 0.97 × standing).
  - Xeras is 80 logical px and Sadem 70 (their existing Level 5 world sizes; Evan is 68).
  - Frames are not resized to a common bounding box, so the lean, gestures and walk keep their real height changes.
- **Anchors:** planted feet for idle, talk and actions; hips for walks.
- **Console:** separated from the terminal frames.
  - The clean console beside frame 0 is the reusable prop (`art/atlases/prototype/xeras_console_prop.png`).
  - In frames 1–3 Xeras touches the screen. Console pixels matching the clean console are removed and the hand stays.
    Leftover outline fragments are opened away.
  - The board's two other console copies are duplicates and are not extracted.
- **Master sheets:** `art/sheets/xeras_illustrated/xeras_master.png` and `art/sheets/sadem_illustrated/sadem_master.png`.
  - Every frame is at one master scale (the finest animation-board density, so no animation board is reduced), with feet
    on a shared baseline in uniform cells and one row per board.
  - Portraits are in their own region below the rows, at source resolution.
  - Cell, foot and portrait regions are recorded in `<id>_master.json`.
- **Full-resolution crops and provenance:** `art/sheets/<id>_illustrated/full/` and `frames.json`.
- **Animation previews:** `art/sheets/<id>_illustrated/preview/`.

## Runtime

| Atlas | Replaces | Animations |
| --- | --- | --- |
| `xeras_illustrated_atlas.png` (42 frames, density 4) | cast actor `xeras` | idle 6, walk 8, talk 6, orders 8, terminal 6, `view_*` 8 reference frames; never mirrored |
| `sadem_illustrated_atlas.png` (44 frames, density 4) | cast actor `sadem` | idle 6, walk 8, talk 6, glasses 6, clipboard 6, examine 6, `lean` (examine2–3), sleep 6 |

- **Loading:** both atlases load when Level 5 starts and replace the cast actors.
  - Actor ids, positions, dialogue, story flags, collision and the "Scarred man" / "White-haired doctor" labels are
    unchanged.
  - Existing anim names keep working (`idle`, `talk`, `examine`, `lean`, `sleep`).
- **Eye glow:** the intrusion eye glow now sits on each atlas's `eye` point. Xeras gets a single glow on his visible eye;
  Sadem's sits behind his glasses. Before, it was a fixed 40-unit height (chest level on Xeras).
- **Portraits** (`art/sheets/xeras/portraits/`, `art/sheets/sadem/portraits/`, packed by `tools/build_portrait_atlas.py`):
  - Xeras: neutral (neutral command), assessing, warning, resolute.
  - Sadem: neutral, professional_smile, stern, and mental_intrusion. mental_intrusion is explicit-use only; it is set on
    the "Sleep." line.
  - Sadem's ordinary portraits and frames keep restrained red irises. The crimson glow appears only in sleep2–3 and the
    intrusion portrait.

## Verification

- `python tools/validate.py` OK.
- `python tools/build_registry.py` and `python tools/build_prototype.py` run.
- Regression harness: 94 baseline values, 0 unexpected differences, no page errors. Level 5 88/88, Level 5
  scenery/perception 51/51, cinematics + portraits 63/63, render scale 20/20. The only failures are the three an untouched
  checkout already has (Haven recipe rooms, unlit rooms, fog drift).
- Builder checks: source hashes and dimensions, rectangles inside their boards, no duplicate names, every animation frame
  present, every sprite inside its cell.
- In-game captures from the real engine at render scale 2 (`python tools/preview_npc_illustrated.py`):
  `art/sheets/xeras_sadem_review/`. They cover:
  - the whole group room;
  - Evan beside each character (scale and feet);
  - every animation;
  - both eye glows;
  - Sadem's Sleep at Evan.
- Room renders from `tools/render_room.py`: `review/room_group_testing*.png`. That renderer still draws the Level 5 cast
  participants as generic placeholders, an older limitation of the tool. Xeras and Sadem render correctly.

## Unresolved defects (need redraws or author decisions)

- **Xeras walk angle:** the second row (frames 4–7) turns him toward the viewer, while the first row is closer to profile.
  The loop changes body angle at frames 4 and 0. The approved art is kept; a consistent redraw is needed.
- **No left-facing Xeras:** he faces right in every animation and is never mirrored (asymmetric uniform). A left-facing
  walk or talk would need new art; the turnaround views are reference only.
- **Terminal fingertips:** in terminal frames 2–3, a few fingertip pixels that blended into the console glow are trimmed.
  With the console prop placed at the recorded offset, the hand meets the screen.
- **Unused animations:** no current scene plays Xeras's orders, terminal or walk, or Sadem's glasses, clipboard or walk.
  They are packed and previewed; the existing scenes use idle, talk, lean and sleep.
- **Double glow during Sleep:** the code-drawn eye glow also overlays Sadem's painted glow in sleep2–3; the two now
  coincide in position.
- **Build size:** the single-file build grows by about 6 MB, to 74.6 MB.
