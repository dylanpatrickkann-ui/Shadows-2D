# Boss training arena (development mode)
From the prototype start screen select the testing submenu, then **Boss training arena**, cycle the boss (Foreman or Dock Guardian) and level (1, 10, current campaign cap), then choose any defined hero. Both start solo in a standalone copy of the foundry. The Guardian variant removes the Foreman breaker and adds optional telekinetic cargo; the original AI test remains unchanged. Before crossing the encounter trigger, open the Powers menu (I) to assign Arts to keys 1–6, choose forms/upgrades, or activate toggles. All defined owned abilities, including story grants and passives, are known; forms and upgrades start off. This is intentionally not a progression-legal build. Hero stats, attack behavior, resources and boss tuning are unchanged. Some abilities/visuals remain draft; heroes without a playable atlas use the existing provisional renderer. Touch Arts buttons are available in the training toolbar. Restart retains slots and modifiers but resets resources, enemy state and toggles. Victory/defeat offers retry or character change. The original enemy AI test is unchanged; no campaign checkpoint is written.

Verification: run `python tests/regression/harness.py run` after rebuilding (the boss_arena.js probe is registered), then manually verify each hero's attacks, boss phase transitions and touch/controller inputs. Generated index.html is intentionally not edited.

## Dock Guardian (B01) art and campaign handoff

The Guardian is a distinct runtime enemy, `guardian`. Its authored three attacks are hydraulic sweep, piston slam, and interception charge. Its core opens on ordinary stagger, blocked charge, and natural slam recovery. Telekinesis is optional. Current numeric values are arena tuning placeholders, not campaign balance approval.

The existing `art/requests/guardian.artreq.json` specifies eight four-frame rows. Preserve the original security construct silhouette and the approved Evan illustration standard; regenerate at native density >=4 rather than upscale the old sheets. Split the sheets for generation if necessary to preserve source resolution. Keep the source art unmodified until the replacement is approved.

For the processed atlas, register metadata under a new key in `art/atlases/prototype/atlas_meta.json`. The enemy's optional `render.sheet` then references that metadata, the actual image path, and named frames. Suggested row-to-pose mapping (names are a proposed contract, not existing assets):

| AI pose | Atlas frames |
|---|---|
| idle | idle0–idle3 |
| walk | walk0–walk3 |
| sweep_tell / sweep_active / sweep_recover | sweep0–1 / sweep2 / sweep3 |
| slam_tell / slam_active / slam_recover | slam0–1 / slam2 / slam3 |
| charge_tell / charge_active / charge_recover | charge0–1 / charge2 / charge3 |
| core_exposed | core_exposed0–3 |
| hurt | hurt0–3 |
| defeat | defeat0–3 |

Set `render.sheet.atlas` to the metadata key, `render.sheet.asset` to the real repo-relative image path, `render.sheet.anims` to an object of pose names mapped to arrays of frame names, and optionally `render.sheet.fps` (default 8). Build tooling registers the atlas as a level asset automatically and rejects missing images, unknown frame names, or missing idle animation. Do not enable this mapping until the art exists. The placeholder remains a fallback, not the final art.

Run `python tests/validator/test_enemy_sheets.py`, `python tools/build_prototype.py --report`, and `python tests/regression/harness.py run`. Manually test level-appropriate Evan and Alex builds without telekinesis, cargo impact, cover collision, recovery windows, victory, retry, and art at native resolution. The arena's all-Arts mode is not evidence of campaign balance. Campaign placement at Fang's Point and the Xeras / party-split transition are separate authored work; no training flags or rewards should leak into campaign data.
