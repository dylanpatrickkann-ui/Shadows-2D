# Haven art integration and legacy cleanup (handoffs of 2026-12-04)

Branch `art/haven-steamworks-integration`, base commit `e924b4b`. Machine-readable record of every replacement, deletion,
conversion and retained legacy asset: `art/requests/legacy_replacement_manifest.json`. Handoff READMEs, manifests and
cue sheets are kept verbatim under `handoffs/`.

## Packages

| Package | Result |
|---|---|
| Prologue-Party-Complete-Handoff | Integrated: 19 guests × 6 poses. |
| Prologue-Party-Art-Handoff | Not imported. It is a byte-identical subset of the Complete handoff; its four paintings were already in `main`. |
| Darcy-Level-4-Art-Handoff | Integrated. `darcy_atlas` is now illustrated. |
| Alex_Bedroom_Props_Claude_Handoff | Integrated: 22 pieces from the 8 approved sheets. The door sheet is pending author review and was not imported. |
| SademXeras | Already integrated before this pass. The 4 older Sadem boards stay excluded, as recorded in `design/levels/xeras_sadem_handoff/README.md`. |
| Haven_Residential_NPC_Art_Pack | Integrated: 16 residents and 3 ambient actors. |
| Haven_Vendors_Constructs_Environment_Art_Pack | Integrated: 12 vendors and workers, 12 service constructs and drones, the malfunctioning inspection drone, and 163 environment pieces. |
| Haven_Skyrail_Art_Pack | Integrated: reusable day/night carriage, passengers, staff and 2 seated pairs. |
| Haven_Steamworks_Cinematic_Art_Pack | Integrated as the scripted train and Steamworks cutscene. |

## Pipeline

`python tools/build_board_atlas.py build art/requests/<id>.board_atlas.json` (format `shadows2d.board_atlas/1`).

- **Sources.** Boards stay immutable: each manifest records the SHA-256 of every board, and the builder checks it. Crop
  rects are explicit. They were proposed by figure detection inside the nominal grid cells and reviewed on numbered
  overlays. Three irregular environment boards were mapped by hand.
- **Mattes.**
  - `magenta`: soft key with backing unmix and despill.
  - `alpha`: the board's own alpha, remapped by a per-board ramp that drops haze. Andre uses 232–251, Marlowe
    228–251, and residential board 04 (light background) 185–240.
  - `white_fx`: the effects board has no real alpha (its "checkerboard" is a near-white noisy backdrop). Emissive art
    (sparks, molten metal, Aether) is unmixed from white. Steam keeps its body through a region fill plus feather.
  - `none`: panoramas.
- **Casts.** Uniform rectangular cells at density 4 with the feet anchor at the cell centre. Scale rules:
  - Most boards: one scale per board, calibrated so the board's median figure matches a logical height. This keeps
    natural size differences between actors.
  - Walk boards: matched to the actor's own idle height × 0.97.
  - Prologue guests: the logical height of the `npc_atlas` sprite each one replaces, so the rooms' authored scale
    (2.55) is unchanged.

  Anchors come from content (planted feet, hips for walks, centroid for flyers), not from crop boxes, so animations
  don't jitter.
- **Kits.** Shelf-packed with 4 px of transparent padding per frame. Frame `x`/`y` are atlas px, `w`/`h` are logical px,
  and `res` holds the density.
  - State pairs (chair, lamp, stereo, window, doors, machines) are registered on their stable lower part, so swaps
    never jump.
  - Densities: Alex bedroom 6 (1:1 at the room's 3× zoom), Skyrail 4 (1:1 at zoom 2), Haven street 3,
    Steamworks 2.5–3.
- **Atlases and review files.** Atlases are lossless WebP: bit-exact and about 30% smaller than PNG. Lossy WebP was
  rejected because its chroma subsampling smears painted detail (p99 error about 35 at q94–97). Review output is
  `art/sheets/<library>/contact_*.jpg` plus `frames.json` (crop boxes, scales, anchors, provenance). Full-resolution
  crops are not written: they are reproducible from source + rect.
- **Generators.** `tools/layout_steamworks_cinematic.py` plus `tools/steamworks_staging.py` write the Skyrail and
  Steamworks rooms, the 5 cinematics, the flags and the `test_skyrail` level.

## Engine changes (`engine/prototype/index.code.html`)

- **Atlas loading.**
  - `loadAtlas`: rectangular cells (`cw`).
  - `LAZY_CASTS` and `castsFor(level)`: every cast actor gets its `NSH`/`META` entry at boot, but its image is decoded
    only when a level in the meta's `lazy_levels` starts (prologue `party`; Haven `errand` and `breakfast`).
- **Sheet animations.**
  - `restart_on_change` (opt-in per actor): a spoken performance starts at frame 0, plays once and holds its last frame
    via `hold_last`.
  - Idle loops are phase-staggered by position.
- **Kit frames and backgrounds.**
  - Kit frames with `res`: `hPart` / `drawEntSprite` read atlas px and draw at logical size, smoothly unless the draw
    is 1:1.
  - Background entries with `"direct": true` are drawn live, so the density-4 carriage plate keeps its detail at 2×
    instead of being flattened into the logical-resolution background cache.
- **Props.**
  - Frame animations: `anims` / `anim` / `anim_phase`, plus the effect `{"prop_anim": {id, anim}}` (Skyrail door
    open/close, 4-state machines, effects loops).
  - `blend` (`lighter` for sparks and Aether).
  - `ambient_motion`: `sway` (with `pivot: "top"`), `pulse` and `range_y`, added to the existing `range_x` and `bob`.
- **Motion and painted plates.**
  - Motion layers: `"tint": "night"` uses `background_motion.night` `{color, amount, keep_emissive}`. A cached wash
    darkens and blues daytime sprites while keeping emissive pixels (saturated cyan Aether, warm lamps).
  - `painted.smooth` (opt-in): filters a finely detailed plate even in nearest-neighbour camera rooms. It is set on the
    four Steamworks plates; without it the 1×/2× layout probe failed at 1.0–1.3%.
- **Enemy drone.** The construct drone draws the approved malfunctioning inspection drone: hover0–3 for flight,
    charge0/1 for wind-up, `disabled` when dead, `hit0` on the damage flash. The legacy `drone.png` strip was retired.
- **Registration and test level.**
  - New kits register in `KITS_12` (im 12–16: haven street, Skyrail plates, Skyrail kit, Steamworks kit,
    Steamworks fx).
  - New test level `skyrailtest`, with a "Test: Skyrail carriage (day / night)" button on the start menu.

## Scenes

- **Prologue.** All 19 guests use their illustrated sheets: idle loops with irregular holds, and the spoken
  performance per the cue sheet. The stairwell dealer's price gesture plays only on node `e` (`npc_anim` cues on his
  dialogue nodes). Positions, facing, scale, dialogue, barks, dance and shade are unchanged; only the girl on the phone
  no longer turns on the beat.
- **Level 4.**
  - Bedroom props are served by `alex_bedroom_hd` under the same ids, so placement, collision and interactions are
    unchanged.
  - New state: after the diagnosis the stereo shows its empty mounting plate and the loose capacitor sits on the bench.
  - Darcy: illustrated atlas, plus two cue-sheet line cues (`open1` reaction hold, `e0` recoil).
- **Level 1 Haven.**
  - Streets: the residential street and market row no longer reuse prologue party guests as pedestrians. Each NPC keeps
    its id, position, barks, dialogue and wander, and gets a resident instead.
  - Market stalls are layered shell (behind) → vendor → counter (front) → merchandise on the counter.
  - New pieces: lampposts at 2.5–3 adult heights, signage and posters on the market wall, a street musician, a courier
    (carry walk), a window cleaner, a café construct, an information construct, a street sweeper and drones.
  - Placeholder `level5_kit` drones are replaced by construct NPCs.
  - Diner district: residents at scale 1.43. Service yard: maintenance worker and constructs.
  - Level 1 and Level 2 diner patrons are recast as residents.
  - Story-gated decals (Project and occult imagery, anarchist slogans, the Project flyer) are tagged `story_gated` and
    not placed in early Haven.
- **Skyrail (`steamworks_train`, `test_skyrail`).**
  - Carriage plate at 418 × 235 logical px. The camera is fixed at zoom 2.
  - Exterior parallax shows only through the window masks: panorama (tiled), far islands, independent air traffic in
    both directions, clouds, towers and bridges, near pillars. Nearer layers move faster.
  - Night: the dedicated night panorama, with day sprites tinted at runtime. Night airships and skyline are not tinted
    again.
  - The canonical 12-frame door sits over the painted doorway.
  - Six seated passengers with sparse actions, and the conductor.
  - The approved blond-Chuck pair (day); the casual Evan/Alex pair is used in the test level.
  - The occlusion-only ticket attendant is in the atlas but not placed: no counter exists yet.
- **Steamworks cutscene.** The chain runs diner → Skyrail → station → entrance → observation hallway → balcony →
  Level 3, about two minutes, and is skippable.
  - Each room starts its cinematic on entry (flag-gated trigger) and hands over with a fade. The hero is hidden;
    Evan and Chuck are the approved composites.
  - Character scale per room comes from painted objects of known size, mainly railing height ≈ 0.63 × a person:
    station 1.45, entrance 1.5, hallway 1.3, balcony 1.5. The rear composite is at 1.62, which makes its baked rail
    match the painted rail. Lantern posts at both ends cover the joins.
  - The hallway keeps its 3:1 source and the camera tracks across it.
  - Balcony: sheet A, then a tighter shot for sheet B, a fade, the rear view, and a 9 s pullback to the whole hall.
  - Animated additions sit only in free areas above the painted railings: crane trolleys traversing with swaying loads,
    a 4-state welding arm with sparks, steam, Aether pulses and a molten pour.
  - **Dialogue: none exists for these scenes, and none was invented.** The beats are timed key poses. Each cinematic
    is ready for a `dialogue` + `cues` block.

## Legacy cleanup

Details are in the manifest.

- **Replaced:**
  - Darcy pixel cells.
  - 18 `interior_kit` frames, rebuilt without them; 3 more library-only inspection crops were removed from the
    extraction manifest.
  - 107 `npc_atlas` cells, compacted. The kept cells are a0–a3, c6, c10, x0, x4, x7 and x9, used by Arkham, the New
    Innsmouth stations, test rooms, the diner server and engine fallbacks.
  - The `drone.png` strip.
  - The obsolete `darcy_sheet.json` manifest and its preview.
  - The 3 `CHARMAP` entries nothing used.
- **Repository size:**
  - The three source ZIPs (112 MB) were removed. Every approved board inside them is byte-identical under
    `art/source`. The archives stay in git history and as the external originals; their hashes are in the manifest.
  - The illustrated builders now verify an archive only when a copy is present.
  - Generated review captures (64 MB) and the illustrated builders' source-resolution crops (49 MB) were removed and
    added to `.gitignore`. The preview and build tools regenerate them.
- **Kept:**
  - `haven_kit`, `haven_env` and `level5_kit`: still used by other rooms.
  - The `cut_library_pieces` `full/` libraries: the icon and inspection convention in `art/README.md`.
  - Unique bedroom states with no replacement (closed window, partial blinds, trucks).
  - The legacy Darcy reach cell.

## Source artwork decision

Approved boards are stored byte-for-byte in dated `art/source/<pack>_2026-12-04/` folders with `PROVENANCE.json`
(hash, original path, status). They are the canonical sources: every atlas rebuilds from them plus a manifest. The
ZIPs are not kept in the repository. Painted Steamworks backgrounds are referenced directly from `art/source`, so there
are no runtime copies.

## Verification

- `tools/validate.py`: OK.
- `tools/build_registry.py`: OK.
- `tests/regression/harness.py run`: 0 unexpected baseline differences and 0 page errors. One expected change was
  recorded: Level 1 room list. The only failures are the three that the untouched base commit also has (Level 3
  recipe, room lighting, fog drift).
- `tests/render_room` and `tests/fog`: the same two failures each as the base commit.
- `tests/validator/test_v4_rules.py`: the same 54 failures as the base commit (temp-dir fixture).
- **Harness transport.** The page is now served by a local HTTP server, with Chrome resolving `study.test` to it, so
  the origin, `localStorage` and the network block are unchanged. Reason: routing the single-file build through
  `route.fulfill` grows superlinearly with size (89 MB: 48 s; 168 MB: 182 s), while the server loads in about 11 s.
- **Probe updates.**
  - `chuck_booth.js`: "both Brewers arrive on the Steamworks train" now checks for the seated pair.
  - `expected_changes.json`: Level 1 now has the Steamworks rooms.
- Headless captures at 2× of every affected room and of the whole cinematic chain were reviewed.

## Open items

- Steamworks dialogue (the beats are timed and ready for cues).
- Approval of the bedroom door sheet.
- Author review of outfit drift between walk and idle boards (grocery woman's bag and shoes, grocery man's hair).
- Placement for the occlusion-only ticket attendant once a counter exists.
- Use of the Evan/Alex Skyrail pair in the Study journey.
- Story-location placement for the gated decals.
- Marlowe keeps a faint soft shadow that is part of the painting.
- Two windows in the old interior kit (`bedroom_window_closed`, `bedroom_blinds_partial`) were re-canvassed slightly;
  both are unreferenced.
- **Blocker: the single-file build is 153 MB (89 MB before) and is not committed.** GitHub rejects files over
  100 MB, so committing it would make the branch unpushable, and the `rebuild-prototype` workflow on `main` would fail.
  Measured options:
  - Re-encode all inlined images as lossless WebP: about 94 MB raw, about 126 MB built. Still over.
  - Also make the opaque painted plates lossy (q92): about 76 MB raw, about 102 MB built. Still at the limit.
  - The remaining routes need a decision: lossy sprite atlases; loading per-level atlases from files next to
    `index.html` instead of inlining them; or tracking `index.html` with Git LFS.
  Until then, build it locally with `python tools/build_prototype.py`.
