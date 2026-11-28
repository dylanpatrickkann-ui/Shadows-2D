# Shadows 2D — Approved artwork handoff (2026-11-28)

14 approved PNGs: 9 character sprite sheets, 4 portrait sheets, and 1 Beyond creature test sheet. All PNG bytes are preserved unchanged. Earlier rejected, superseded and unapproved versions are excluded.

## Import
Extract the ZIP into the repository root, preserving the `art/` paths. Raw sprite/creature sheets go into `art/source/`; original portrait reference sheets go into `art/reference/`. No existing atlases, engine files, or registries are replaced by this archive. See `art/approved_assets_2026-11-28.json` for per-file integration notes, original names, dimensions and SHA-256 hashes.

## Processing
These are approved visual references, not engine-ready atlases. Remove backgrounds, extract sprites and expression panels, review actual frame counts rather than trusting generated labels, normalize sprites, and pack engine atlases. Existing project conventions use right-facing frames (mirrored by the engine), 112×112 cells and a foot/wheel anchor of x=56, y=108; check the current repository schema and atlas metadata before integration. Do not assign new gameplay stats or treat generated captions as canonical. Keep original sheets unchanged.

## Priority corrections
- Evan's base hoodie must be brown to match the final joint portrait sheet.
- Alex's white tank top is the primary outfit; both earlier hoodie sprite sheets are superseded.
- Evan's shirtless sheet contains unused skateboard rows and requires character-specific animation supplementation; review inconsistent casting color.
- Rose's hatless sheet is primary; cap may be used as an optional accessory.
- Sophetia's final sprite and portrait sheets use white magick, not purple.
- The Beyond creatures sheet is approved concept art; enemy behavior and stats are not finalized by it.
