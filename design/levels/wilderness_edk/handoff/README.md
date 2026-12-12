# City of Shadows — Wilderness Environmental Development Kit v1

**Art approval:** complete. **Runtime integration:** pending. This is a source-art handoff for Claude/Codex, not an installed engine update. Includes 25 source boards, 18 parallax strips within three boards, a CSV/JSON inventory, and a matching art request for every board. Native source resolution preserved; some approved composite boards were previously cropped into separate boards. WLD_04D is a new lossless crop of the remaining undergrowth rows. All art requests validate against the provided November 27, 2026 `shadows2d.artreq/1` schema; that does not guarantee automated cutter compatibility. No repository or current engine inspection was performed.

## Start here
1. Read `CLAUDE_HANDOFF.md` and `WREP.md`.
2. Compare current repo schema, atlas conventions, asset IDs, renderer and optimization changes with this handoff. The supplied development pack is a historical reference, not an instruction to downgrade the engine.
3. Use `asset_inventory.csv` or `.json` to track every board. Each entry has dimensions, background type, source checksum and manifest path. Art requests are descriptive, not pixel-exact slicing maps; irregular sheets intentionally omit grid and sometimes item lists. Item names beginning `todo_` are temporary identifiers, not existing registered frames.
4. Extract in staging, review the contact sheets of cut assets, build runtime atlases, update registries and test a sample wilderness room. Keep original sources out of distributed builds. Do not delete source art or rewrite Git history without separate authorization.

## Contents
- WLD_01 — nine ground materials.
- WLD_02A–E — deciduous, conifer, broadleaf, weathered and bonus mixed trees. WLD_02B covers the originally planned WLD-03 conifer category.
- WLD_04A–D — shrubs, berries, brambles and additional undergrowth.
- WLD_05A–C — rocks, landmarks and cliffs (also covers planned WLD-08).
- WLD_06 — woodland debris.
- WLD_07A–C — flowers, herbs, grasses, ferns, fungi, vines and groundcover.
- WLD_09 — waterways, static water landmarks, shoreline art.
- WLD_10 — trails, boundaries and crossings.
- WLD_11 — foreground and occlusion art.
- WLD_12 — environmental particle source art.
- WLD_13 — **conventional Imperial magickal anomalies**, not the Beyond.
- WLD_14A–C — three sets of six parallax layers.

## Known limitations
All source PNGs are RGB, including the baked checkerboard images. The magenta backgrounds are not actual transparency. Some fine edges and soft glows/fog require hand masks or procedural reconstruction. Generated strips and tiles are not proven seamless. Some closely spaced objects require manual segmentation. Supplemental tree board overlaps conceptually with other boards; review for useful variants rather than import duplicates blindly. The inventory records board counts, not final verified sprite counts. No finished runtime atlas is included. WREP is an approved conceptual protocol, not implemented code. The BYD (Beyond) environment kit is separate and deferred.
