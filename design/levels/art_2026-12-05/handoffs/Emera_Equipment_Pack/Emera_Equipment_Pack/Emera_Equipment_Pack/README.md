# Emera equipment & shared VFX — implementation handoff

14 primary approved art sheets, matching artreq manifests, and 2 optional alternate sheets. Raw source art only; not sliced or installed in the game. The last displayed explosion and multitool versions are selected as primary because approval followed both variants; earlier versions are retained separately for review, not imported by default.

## Import workflow
1. Inspect current repository atlas builder, registry, item/ability IDs and animation conventions first. Map proposed `todo_*` names to existing IDs instead of breaking references. Preserve existing art dimensions and physical scale in gameplay; source art is high resolution, not a request to enlarge props in world space.
2. Inspect alpha on black, white and actual Haven backgrounds. Four RGB sheets need manual cleanup: rifle, trail sensor, arcane discharge (baked checkerboard), and grenades (dark matte). The remaining sheets have an alpha channel but may contain faint opaque matte, halos, clipping or bleed. Preserve translucent smoke and glow; do not use hard thresholding on effects. If alpha cannot be recovered faithfully, flag for replacement. Keep raw originals untouched.
3. The manifest grids are nominal, NOT verified crop boxes. Inspect cell bounds and manually adjust, especially grenade board, welding sheet, and large effects near edges. Do not blindly split the irregular grenade board. The 3x2 FX sheets contain one continuous six-frame sequence, row-major; concatenate both rows. Props are alternative states/views, not necessarily animation frames.
4. Establish consistent pivots: ground center for blast/smoke/arcane dome; contact point for welding; center for electrical discharge/light overlays; physical contact point or grip for equipment. Keep animation frames on one fixed canvas rather than normalizing each crop independently. Pad atlas regions to avoid texture bleed. Preserve high-resolution source detail and downsample only to the project's established runtime resolution.
5. Add atlas entries and update existing item references; avoid duplicate textures for shared VFX. Test in actual rooms, on dark/light backgrounds and at gameplay zoom. Verify no checkerboard, matte halos, cropping, pivot jitter, or state-dependent size jumps. Do not change stats, cooldowns or story triggers as part of asset import.

## Lighting and shared effects (explicit user notes)
- All lit screens should have companion light effects. Attach light source to screen in each state; cyan wash for normal use, scan sweep/radar pulse for sensor scans, amber/red glow for warnings/faults, cyan-white burst for activation or success. Off state: no screen light. Drive pulse/opacity with engine, not by cycling unrelated overlay cells. Use additive or appropriate emissive blending for light only; smoke uses normal alpha. Where available, cast modest local colored light on nearby hands, face, surfaces and equipment; respect depth/occlusion. Apply to tablet, trail sensor and repair workstation; reuse on other Haven devices. Keep brightness adjustable.
- `fx_electrical_discharge` is a shared effect for both damaged equipment and lightning magick, not Emera-exclusive. Reuse frames, with separate gameplay events and timing; no duplicate atlas assets. Arcane violet discharge is distinct from ordinary cyan electricity.
- Explosion and arcane discharge play once; smoke can hold/crossfade dense middle frames before dissipating. Welding may loop active middle frames before fading. Start with 12–18 FPS for short bursts and tune visually; these are suggested visual timing defaults, not combat specifications.
- The wrench must remain visually recognizable for the two later Wolf of the Beyond knock-out sequences. No new cinematic implementation required now.

## Sheet index
- `emera_wrench` — 3x2; Signature wrench; preserve for both Wolf knock-out cinematics.
- `emera_rifle` — 3x2; Baked checkerboard; isolate before atlas import.
- `emera_grenades` — irregular; Irregular board: isolate top variants and optional angle views manually. Middle strip is optional presentation art, bottom three effects are references only; use dedicated VFX sheets. Baked dark background.
- `fx_explosion` — 3x2; Ground-centered; one-shot, ignition through embers. Alternate in alternates/.
- `fx_smoke` — 3x2; Ground-centered; hold or gently crossfade dense frames 3–4, then dissipate with frames 5–6.
- `fx_arcane_discharge` — 3x2; Ground-centered; one-shot. Baked checkerboard requires careful alpha reconstruction or replacement.
- `emera_multitool` — 3x2; Use states independently, not as continuous animation. Alternate in alternates/.
- `emera_trail_sensor` — 3x2; Baked checkerboard; preserve screen detail and recover glow around deployed state. Separate dynamic scan light.
- `emera_repair_kit` — 3x2; Bottom-middle has loose tools; keep as composite or extract separately. Workstation screen gets companion light.
- `emera_diagnostic_tablet` — 3x2; Attach separate light overlays to screen; align all front-facing states on same pivot.
- `fx_welding_arc` — 3x2; Anchor to tool contact point; loop middle frames while repairing, play fade on stop. Nonstandard source dimensions; inspect cropping.
- `engineering_components` — 4x3; Independent inventory or scene props. Set scale per actual item, not equal world size.
- `fx_electrical_discharge` — 3x2; Shared VFX for machinery malfunction, electrical impacts and lightning magick. Center anchor; reuse same atlas frames with tint/scale if needed.
- `fx_device_lighting` — 3x2; Six independent overlays, not one animation. Crop and feather boundaries; verify no adjacent color bleed. Animate intensity/scale in engine.

## Delivery status
All 14 primary manifests pass the supplied artreq JSON schema. No live repository validation, slicing, engine changes, or push performed. Once runtime assets are verified and source art is backed up, remove redundant raw sheets from the runtime asset tree; Git history cleanup is a separate operation.
