# Fang’s Point / Skyway Bar / Blue Rose — recovered original-art handoff
**Date:** 2026-12-19. **Target:** PR #33 `feature/fangs-point-wrench-blocking` (commit `55e4e6ef6af968d2bae8a16ed2c637c19de009ba`); baseline main `e6052666c84e160ae80000a61161a00f43fc8c8c`.
This archive recovers source PNGs from the Dec 14–15 art work and the Dec 19 approved Sophetia reference. No source pixels were edited, re-encoded, resized, or sliced. Archive names are ASCII/Windows-safe; `asset_inventory.csv` retains the original Library names, IDs, SHA-256, dimensions, classification and provenance. 
**Recovery does not imply approval**. Only the Sophetia design master is verified as design-approved from its exact hash. Other production candidates must be matched to the author's recorded approval or explicitly reviewed before promotion. Older compositions and layouts are reference-only. The manifest is deliberately a staging inventory with no runtime targets or new animation mappings.
## Contents
- `airships/`: 4 PNGs
- `character_boards/`: 2 PNGs
- `effects/`: 7 PNGs
- `environment_plates/`: 12 PNGs
- `layout_reference/`: 3 PNGs
- `prop_boards/`: 7 PNGs
- `staging_reference/`: 9 PNGs
- `visual_reference/`: 2 PNGs

## First task: replace the wrench-blocking placeholders
1. Keep PR #33 draft until the load, contact, animation continuity and skip path are reviewed. Do not discard the existing Director scene or move the story into a new duplicate level.
2. Hash-compare `visual_reference/sophetia_silver_haired_imperial_wizard_sprite.png`: SHA-256 **7b22f6a026d91be5ba91f2b5d700efef9c2dbcdd77b2517c73a2cbd63c59b9bb**, 1024×1536 RGBA. This is the exact source named in `design/characters/sophetia_visual_reference.md`. Archive that exact approved design reference (not an animation atlas). The older mage board is supplementary only.
3. Inspect `character_boards/emeras_wrench_throw_sprite_sheet.png`. It is the original six-pose 1536×1024 RGBA sheet, not a cropped preview. Row-major: ready, aim, raised wrench, release (separate drawn wrench and streak), follow-through, recovery. Check the alpha, individual poses and actual silhouette bounds. Map the reviewed windup/release/recovery frames to the existing Director clips. Confirm approval and compare proportions/outfit to Emera's current illustrated atlas. Use semantic names only after matching the actual pose. Do NOT stretch frames to fill a cell. Because early poses contain a held wrench and the release pose has a separately drawn flying wrench, avoid drawing both that image and the runtime wrench. Prefer masking/slicing the detached wrench separately, or use the registered wrench for Director-driven flight. Keep the source untouched.
4. Import staged candidates via the project art workflow. `art_package.json` describes the files, not cut rectangles, final mappings or atlas slots. `./shadows art import <this zip>` is a staging-only action; don't run `--approve` on the recovered manifest. Build a reviewed extraction manifest separately; use existing atlas density and anchor conventions; preserve source hashes and avoid kit/atlas/frame collisions. Reference-only assets should stay references, not render assets.
5. Existing scene: `content/levels/test_fangs_point/cinematics/cine_fp_wrench_throw.cinematic.json`, room `fp_lower_dock`, trigger `fp_wrench`. Preserve the current editable timeline. Contact clips `soph_hit`, `evan_free`, `sparks_hit`, `wrench_drop`, `cam_contact` begin when `wrench_flight` ends. Keep hand-back, restart, and skip. Verify wrist and flight contact at the actual game zoom.
## Environment and future finale
- Checkpoint/skyport plates: compare the standalone variants before selecting a concourse. The three multi-panel layout sheets are references only. Keep a spatially consistent upper corridor/window, service descent and lower dock/ship relationship from the approved Fang’s Point brief.
- Skyway Bar: full-width bar plates plus two prop boards. Existing approved characters/props may be reused; avoid duplicates.
- Lower dock: standalone hangar plate, dock boards and engineer workshop board (contains intact/damaged door/frames and workbench objects). Inspect its door variants; verify whether they cover the required blasted service door.
- Airship: Blue Rose full ship and deck components, intact/wrecked states, military airship candidate with turrets, drive states/effects, cloud/ocean/coast/splash assets. Inspect whether the boards actually provide the required six-drive failure states and boarding/fall positions. Ship states and localizing damage still need canon review. No mechanics added here.
- The older cinematic stills show the desired action/framing only. The current author direction is sprite-based cinematics using Director; do not implement these as full-screen mandatory painted shots by default.
## Still genuinely missing / unverified
- Sophetia's production HD locomotion, casting, portraits, wrist grab/drag and grip break.
- Evan's synchronized wrist-held/dragged/grip-break poses. The recovered railing sequence is for later on the Blue Rose, not a substitute.
- Hostage pose set (Sophetia ring threat, Emera restrained and Evan surrender); boarding/fall paired body poses, if not already present in registered art.
- Production Fang’s Point level, Sophetia's descent and Alex's run, approved story handovers, unique guardian encounter and the finale. The test room is not those story units.
## Acceptance
- Confirm approved design hash; all source images match the inventory hashes; preserve original bytes.
- Compare before/after in the real game at gameplay zoom; inspect sprite contact, wrench duplication, consistent feet and anchor placement, hand-back, skip, restart.
- Rebuild validator/registry/prototype, run targeted scene/Guardian probes and regressions; distinguish inherited failures. Record any unresolved frame/matte/color/asset decisions. No change to combat values, plot, final scene order or approved designs without author instruction.
