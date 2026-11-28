# Approved art: processing report (2026-11-28)

Input: the 14 files in `art/approved_assets_2026-11-28.json`. All SHA-256 hashes were verified,
and the files are untouched (tools refuse to run if a hash changes). Everything below is
generated and can be rebuilt with:

```
python tools/cut_approved_art.py       # 10 sprite boards  -> art/sheets/<id>.png/.json
python tools/cut_portraits.py          # 4 portrait sheets -> art/sheets/portraits/
python tools/pack_approved_atlases.py  # candidate engine atlases -> art/atlases/approved/
python tools/check_approved_art.py     # must print OK
```
(needs numpy, scipy, Pillow; output is byte-for-byte reproducible). Contact sheets for review
land in `build/art_review/`.

## Method
- The boards are labelled presentations (gradients, glow halos, captions), not grids. Panels
  are found from their divider lines. Each panel is segmented against its local background,
  labels are dropped, and each frame is cut with its effects attached.
- The baked-in ground shadow is removed (the engine draws its own). Background trapped
  between limbs, under spell glows and inside the slash arc is reopened.
- One scale per sheet, set so that the median idle height hits the target (Evan 68 px,
  Alex 66 px like the prototype atlases; Rose 66, Emera 64 and Sophetia 64 are provisional).
- Feet on row 107 (anchor 56,108). The horizontal anchor comes from a regular grid fitted
  to each row, so the artist's frame-to-frame registration is kept without per-frame jitter.
  Hard alpha. Every source box is recorded per frame in the sheet JSON.
- **Evan's hoodie is recoloured brown** (charcoal/purple → brown ramp sampled from the
  approved joint portrait sheet). Jeans, shirt, bag, hair and the blue casting are untouched.

## Results
| Sheet | Frames | Scale | Board vs actual |
|---|---|---|---|
| evan_base | 67 | 0.782 | all match; brown hoodie applied |
| alex_base | 61 | 0.673 | all match |
| evan_hospital | 67 | 0.731 | all match |
| alex_hospital | 52 | 0.496 | unlabelled 8×8 grid: idle 7, walk 8, run 8, jump 4, land 2, talk 2, hurt 1, push 7, ride 7, ollie 6 |
| evan_shirtless | 61 | 0.701 | all match |
| alex_shirtless | 61 | 0.680 | all match |
| emera_base | 61 | 0.703 | + unlabelled row of 5 (`unlabeled_a0–4`) |
| rose_base | 61 | 0.702 | **TALK says 8, has 6**; + unlabelled row of 5 |
| sophetia_base | 44 | 0.646 | all match (interact 2) |
| beyond_creatures_test | 81 | 0.667 | **6 rows say 6 but have 5** (mist hound run, seer move, revenant walk, flesh bloom grow, gate warden phase and strike); + 7 variants |

Portraits: 76 lossless crops (no resampling), captions excluded, one size per character:
Evan 12, Alex 12, Emera 12, Rose 12 + 6 alternates (incl. `with_cap`), Sophetia 15 + 4
alternates (incl. white-magick `in_ritual`) + 3 profiles. Index: `art/sheets/portraits/portraits.json`.

## Needs a decision or more art
1. **Alex board frames**: the tank-top sheet has push 6, ride 6, ollie 5; the engine expects 7/7/6.
   The candidate atlas aliases the missing ones (see `art/atlases/approved/README.md`). Either
   change the engine counts or request supplemental frames. (The hospital sheet does have 7/7/6.)
2. **Seated Evan**: no seated pose in the brown hoodie; the prototype's seated `draw` is kept.
3. **Evan shirtless**: casting is purple with a book, unlike base Evan's blue. The effect palette
   needs a decision. The skateboard rows are cut but flagged `unused`. There is no sketch or
   jab/cross row, so those need supplementing.
4. **Alex casting**: every Alex sheet has a purple CAST row, but the engine has no Alex cast.
   It's kept in the sheets as generated art, not as canon.
5. **Unlabelled rows**: Emera (crouched poses) and Rose (coat-swirl poses) are kept as
   `unlabeled_a0–4` until named.
6. **Alex hospital**: the land0/land1 order, the two talk frames and `hurt0` (could be interact)
   were inferred from the poses. There is no interact frame.
7. **Scale of new characters and creatures** is provisional (see the spec). The Beyond sheet is
   concept art; it's cut at hero pixel scale with no names, stats or behaviour implied.
8. Emera `rifle3` loses 15 source px of muzzle flash at the cell edge (cosmetic).

Generated captions (surnames, roles, powers, equipment) were not treated as canon anywhere.
