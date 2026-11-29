# Acceptance and review checklist

Mark pass/fail/not implemented with evidence, not aspirational checkmarks. Archive creation verifies PNGs and ZIP only; no runtime tests have been run by ChatGPT.

## Assets
- All ten sources match manifest hashes. Existing Git originals unchanged; compare reference copies and report differences.
- Full-resolution crop review: clean alpha, no titles/borders or neighboring sprites, right-facing/mirrored where appropriate, stable anchors and consistent Rose proportions/palette. Check every loop and transition. Inspect cropped atmosphere against light and dark background; preserve soft edges where supported. No duplicated rails/doors/terminals/phone. Report missing or rejected frames and provisional fallbacks.
- Rose candidate atlas loads; no regressions for existing hero/NPC atlases. Portraits cropped cleanly, appropriate to scene. Generic dockworkers maintain individual identity; equipment separates or is an intentional background composite.
- Blue Rose cobalt exterior, emblem and deck silhouette match approved reference; no interior required. No generated numeric ship specs promoted to canon.

## Interlude
- Study still completes through Sleep/fade; cutscene starts once afterward. No accidental powers/stat changes. All 13 dialogue turns in supplied order; Durran is remote, no model. Wind, docking activity, phone disposal and fade legible; HUD/dialogue unaffected by camera. No playable movement/combat/choice/reward. If animation missing, use documented narrator/pose fallback, no invention of extra plot facts.
- At different viewport sizes camera keeps Rose and essential scene legible; no visible crop borders or broken parallax seams. Check nighttime continuity and ordinary Aetheric colors. Phone actually disappears below railing/clouds; no duplicate held phone.
- Interlude completion checkpoint/transition safe; reload neither repeats reward nor leaves control locked. Evan/Alex persistence survives switch. No incomplete campaign successor silently linked.

## Shared New Innsmouth
- Same station/plaza geometry, cameras, assets, pz_bin position; no duplicate map master that can drift. Rose gets her own objectives/triggers; no Alex or Evan study admission lines.
- Evan can ignore bin entirely or inspect optional lines once. No item, objective change or inventory mutation. Nearby directory/airship interactions remain reachable and unambiguous. Either Evan path leads to same staff pass for Rose.
- Rose starts at station; pickup from same bin exactly once; updated objective, item/flag retained after reload; no repeat grant. Staff pass does not confer universal access. Incomplete hospital route clearly labeled/test-only until approved.
- Rose attack/offensive input cannot damage targets or bypass constraints; movement/interaction/utility available; no new resource. Test level-specific restriction and later restoration where authorized.

## Future mechanics (only when implemented and approved)
- Lockpick compatible/incompatible/wrong-character targets, start/complete/cancel, repeat/reload and persistence. No bypass of keys/pass/story locks. UI and movement cancel correctly. No mandatory combat or permanent cost not authorized.
- Stealth behavior and reversible suspicion, logical depth/occlusion independent of rendering and zoom; readable state and noncombat recovery. Test controls and guard state/save/reset according to approved spec, not assumptions in source art.

## Repository / runtime
- `python tools/validate.py`, `python tools/build_registry.py`, `python tools/build_prototype.py`, `python tests/regression/harness.py run` (or latest documented equivalents). Report actual results; keep prior baseline tests. No manual edits to generated build output. Check prior Level 1/2 polish and Level 4/5 changes not overwritten.
- Return contact sheets, representative frames/animations, interlude screenshots, station/plaza and bin screenshots, completion/reload evidence, changed files and commits. Record all blockers, deviations, and remaining design decisions. Author playtesting is separate from engineering acceptance.
