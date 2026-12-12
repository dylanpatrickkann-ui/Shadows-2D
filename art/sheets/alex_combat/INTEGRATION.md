# Alex Conant combat art: integration record (2026-12-11)

Handoff `Alex_Combat_Asset_Pack.zip`: 32 approved sheets (28 character, 3 animated VFX, 1 modular board), README and
manifest. Approval: the handoff README ("Approved source artwork") and the author's integration request of 2026-12-11.
Rules for the runtime: `design/rules/combat-vfx.md`.

## Files

| What | Path |
|---|---|
| Originals (byte-identical, SHA-256 verified against the handoff manifest), README, manifest, PROVENANCE.json | `art/source/alex_combat_2026-12-11/` |
| Approved contact sheet, Evan style reference | `art/reference/alex_combat_2026-12-11/` |
| Request (mattes, scale references, anchors, per-frame fixes, effect fits, inventory aliases) | `art/requests/alex_combat.json` |
| Mattes and segmentation / builder (`--check` verifies committed outputs, `--review` writes strips to `build/`) | `tools/alex_combat_matte.py`, `tools/build_alex_combat.py` |
| Body atlas: 168 frames, 28 anims, density 4, virtual 448 cell with feet 224,432 (same as `alex_atlas`), trimmed + packed | `art/atlases/prototype/alex_combat_atlas.webp` + `alex_combat.json` |
| Effects: bolt chomp loop, standalone maw, shadow impact (6 frames each), 12 modular pieces, 2 grasp-tendril frames | `art/atlases/prototype/alex_combat_fx_atlas.webp` + `alex_combat_fx.json` |
| Provenance per frame (source rect, sheet scale, anchor), contact sheets on dark / light | `art/sheets/alex_combat/frames.json`, `contact_*.webp` |
| In-engine captures (real engine, render scale 2, both facings for the key Arts) | `art/sheets/alex_combat/review/` (`python tools/preview_alex_combat.py [--face -1]`) |
| Runtime | `engine/shared/combat_vfx.js` (CVFX), `engine/shared/alex_combat.js` (ACOMBAT), hooks in `engine/prototype/index.code.html` |
| Presentation data (draft) | `content/presentation/alex_combat_art.json` (engine `ACP`) |
| Probe | `tests/regression/alex_combat_art.js` (in the harness, 37 checks) |

## Processing

- **Backgrounds.** RGBA sheets: alpha through a [40, 200] ramp (drops the haze of `shadow_grasp` / `savage_rush`, alpha
  never 0 on those), rim colour pulled from the nearest solid pixel (no brown or white fringe). White RGB sheets:
  `build_board_atlas.matte_backdrop` for the body plus white unmixing of light wisp tails within 6 px of the backdrop.
  `frenzy_02_right` (painted brown backdrop + the merge seam): edge-stopped flood fill of the backdrop from each frame
  border (the orange glow around the fists has no outline and goes with it), backdrop-coloured enclosed pockets removed
  (arm gaps, between tendril strands), soft rim unmixed from a smooth backdrop field; the darker merge panel is its own
  backdrop field and its edge is not an outline; one 14 px panel sliver erased by a reviewed box.
- **Slicing.** Not a uniform grid: the six largest parts are the frames, in reading order; every other part (wisps,
  teeth, fragments) goes to the nearest frame silhouette, so effects crossing a cell boundary stay with their frame.
  Effect sheets keep loose fragments in their own cell. Bolt cast frame 4: the drawn projectile (parts right of the
  fingertips) removed; the engine projectile replaces it.
- **Scale** (never per frame): standing = 268 atlas px (the existing idle), guard = 254.3 (standing x the combat_entry
  guard / casual ratio). Each sheet scales from its guard frame (frenzy_02 from its ready pose matched to frenzy_03,
  channel_loop from cast_clean's extended pose, the low-Sanity idle from standing). Scales 0.45-0.62 of the source.
- **Anchors.** `rear_foot` (attacks, casts, idles: the planted rear foot is pinned and the root keeps the combat-idle
  offset from it), `cell` (hit reactions, knockdown, recovery, Shadow Step: the drawn motion is kept relative to the
  reference frame), `hip` (Savage Rush, backward dodge: travel is the engine's, not drawn twice). Baseline = the frame's
  lowest silhouette pixel; Shadow Step transit (no feet) uses the row baseline.
- **Not changed:** `alex_atlas.png` and every other Alex atlas (existing animations, story scenes, outfits).

## Memory and fidelity

Body 7.1 MB + effects 1.1 MB lossless WebP; decoded 30.2 MB (body, right-facing; up to 60 MB if every frame is also
shown facing left) + 6.7 MB (effects, mirrored by transform). The same frames in uniform 448 cells would decode to
135 MB. Density 4 like the hero atlases; no lossy encoding; effects stored at 4x their gameplay size. Loaded only once
Alex is the hero (scope `cached`), registered unfetched otherwise (tools / harness pin them).

## Checks (2026-12-11)

- `python tools/build_alex_combat.py --check` OK; `python tools/validate.py` OK; `./shadows art review alex_combat
  alex_combat_fx`: 0 errors, 1 warning (empty area in the effects atlas).
- `python tests/regression/harness.py run`: 94 baseline values, 0 unexpected differences, page errors 0; Alex combat
  art 37/37; Book One reviewed combat 189/189; every other probe as on main (the two failures, Level 3 recipe grades and
  tim_apartment lighting, are on main too). `./shadows test`: the same three suites fail as on main.
- `python tools/combat_art_inventory.py`: Alex is missing only the Time Stop wave / frozen tints, Temporal Drag field,
  Ambush cue and Predatory aura (not commissioned).

## Open

See the integration report in the project (`claude/alex-combat-art-integration.md`): Gnashing Maw shape, block and
backward dodge rules, the KO beat, Frenzy / Time Stop timing, Evan's integration not on GitHub.
