# Chuck (`chuck`)

Evan's dad. Sunday breakfast at the diner (Level 2). Blond.

## Look
Current approved illustrated reference: `art/source/chuck_illustrated_2026-12-03/2026-12-03_chuck_core_candidate_v1.png`. Original identity reference: `art/source/chuck_brewer/2026-12-01_chuck_brewer_approved_v1.png`. Broad muscular build, blond swept-back hair, mature square face and stubble. Ivory rolled-sleeve shirt, dark tie, brown shoulder-holster harness, dark trousers, badge and brown leather shoes. Existing standing design is approximately 70 logical pixels tall beside Evan at 68.

## Personality and voice
TODO

## Story
TODO

## Illustrated sharpening pass (approved, 2026-12-03)

The author requested: “This is a good basis. It just needs sharpening. Go”. Four source sheets in `art/source/chuck_illustrated_2026-12-03/` retain his approved design and use the new Evan as the detail reference. They contain 52 actor poses: core 16; movement/radio/watch 16; investigation/diner 12; sidearm 8. All six existing seated pose keys are represented.

Source hashes, observed dimensions, crop grids and intended keys: `art/requests/chuck_illustrated_candidate.json`. Exact prompts: `art/requests/chuck_illustrated_prompts.json`. The author approved all four boards with “Perfect. Approved. Save to main” on December 3, 2026. Approved source artwork is archived on main, with original candidate filenames and bytes retained. The game loads 46 standing and action poses from the Chuck atlas and six seated poses from the diner atlas. Both use four atlas pixels per logical pixel. The standing reference is 70 logical pixels tall. The diner poses keep their original booth anchor, idle and talk timing, and tabletop foreground. Rebuild the atlases with `python tools/build_chuck_illustrated.py`. Portraits and separate gear use the earlier source.
