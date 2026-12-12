# EDK-02 — Imperial Encampment Environmental Development Kit
Claude handoff • City of Shadows 2.5D • 2026-12-12

## Contents
- 43 selected native-resolution source PNGs, paired with schema-validated `.artreq.json` manifests (same directory).
- 283 static prop/cluster entries (including 12 camp clusters accepted for reuse), plus 66 frames across 11 effect sequences. Count is visual groups, not individual objects inside a group.
- `asset_inventory.csv` / `.json`: per-prop estimated scale, anchor and collision guidance; `sheet_inventory.csv` / `.json`: original source names, dimensions, grid, status and SHA-256; `animations.json`: frame order and suggested timing.
- `PROCESSING.md`, `INTEGRATION.md`: extraction and engine handoff.
- `reference/`: project art spec, content pipeline, artreq schema and Evan reference for comparison. No game runtime files modified.

## Approval scope
ENC-01–16 and ENC-18 were approved sheet by sheet. ENC-17A/B are the final two separate camp cluster sheets that the user said could be used; they are marked accepted_for_reuse rather than formally approved in the inventory. The two earlier rejected/superseded parallax drafts are not included. All native PNG bytes are unchanged. No slicing or runtime integration has occurred. Per-item measurements, FPS, names and anchors are suggested starting points, not verified runtime values.

## Start here
1. Read PROCESSING.md and INTEGRATION.md; inspect current repo conventions and EDK-01 to avoid duplication.
2. Validate/check manifests and extraction geometry visually. `grid` for effects is nominal and not a guaranteed crop boundary. Environment boards intentionally omit fixed cell grids and instead list props in reading order.
3. Slice, de-key, align and register the selected art. Use actual engine character scale and test scenes before committing. Preserve raw sheets outside runtime atlases.
4. Report missing/colliding assets, fixes, and integration tests; don't invent item stats or lore.
