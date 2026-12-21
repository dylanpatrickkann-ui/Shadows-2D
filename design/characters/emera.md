# Emera (`emera`)

Playable mechanic in `emera_drone_bay`.

## Approved appearance

Warm tan skin, dark brown messy ponytail, goggles on her head, teal rolled-sleeve utility jacket over an off-white shirt, charcoal cargo trousers, brown boots, tan tool belt and compact backpack. Preserve her own identity and outfit when adding poses.

Original identity reference: `art/source/2026-11-28_emera_base_v1.png`. Current illustrated reference: `art/source/emera_illustrated_2026-12-03/2026-12-03_emera_core_candidate_v1.png`. The author approved all four illustrated boards on December 3, 2026 with “Approved.” Original source filenames and bytes are retained.

Use `art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png` as the shared detail reference. Emera remains 64 logical pixels tall; Evan is 68. Atlas density is four source pixels per logical pixel, with a 112-logical-pixel cell and feet at (56, 108).

## Illustrated package

`art/sheets/haven_illustrated/emera/package.json` describes 52 actor drawings mapped to 62 atlas slots, retaining all 43 existing keys. The additional coverage includes six repair poses, crouch hold, six deployment poses and rifle aim/fire/recoil/recovery. Toolbox closed/open and turret folded/deployed are four independent prop states.

Sources, hashes, crops, aliases and scale corrections: `art/requests/emera_illustrated_candidate.json` and `art/sheets/haven_illustrated/emera/frames.json`. Regenerate with `python tools/build_emera_illustrated.py`.

Artwork is approved and normalized; production activation remains pending. The regular game continues to use `art/atlases/prototype/emera_atlas.png`. See `design/levels/emera_illustrated_review/INTEGRATION.md` for scene checks and `art/character_art_registry.json` for lifecycle status. New equipment and rifle drawings do not define gameplay mechanics or combat values.

Confirmed 2026-12-20: the teal jacket and backpack stay canonical everywhere, Fang's Point included; the red-jacket throw poses were replaced on 2026-12-20 by the approved teal throw (`emera_wrench_throw_hd`).
