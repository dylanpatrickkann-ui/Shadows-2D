# Veraken approved art: integration record (2026-12-19)

Source: `Veraken_Approved_Art_Pack.zip` (28 PNGs), unchanged in `art/source/veraken_approved_2026_12_14/`; handoff documents in
`handoff/`. Chain: `tools/veraken_art.py package <dir>` → `./shadows art import build/veraken_package` → `art approve` →
`art/requests/veraken_approved_2026_12_14.board_atlas.json`. (The 2026-12-14 integration was never pushed; this is a new run.)

| Atlas | Frames | Atlas px | File MB | Decoded MB |
|---|---:|---|---:|---:|
| veraken_cast | 102 | 3840×2448 | 2.7 | 37.6 |
| veraken_hood_cast | 30 | 3200×816 | 0.8 | 10.4 |
| veraken_pairs | 18 | 2688×960 | 1.1 | 10.3 |
| imperial_civilians | 28 | 2240×864 | 0.7 | 7.7 |
| veraken_chain_fx (im 61) | 6 | 1640×357 | 0.3 | 2.3 |

- Costumes `veraken_default` (hood down) and `veraken_hood`; combined costumes `evan_veraken_pair`, `evan_veraken_drawing_pair`,
  `alex_veraken_pair`. All level-scoped; used only by `test_settlement`.
- **Scale:** standing 55 logical px (Evan 68, Alex 66), density 4 like both heroes. Sheets without an upright pose are drawn 3–58 % larger,
  so each sheet has its own factor, measured on the head (table `SHEETS` in the tool). Crouched 35–42 px, seated 32–36 px.
- **Anchors:** gaits stand on one ground line per row and are aligned on the head, so the cape does not shift the body; airborne run
  poses keep their lift. Climbs use the hip, seated and lying poses the bottom centre. Pairs are never split.
- **Mattes** (new opt-in builder options): torn-cloak holes cleared (`holes`), magenta rim on the scouting and climbing sheets
  (`despill_edge`), veil on the hooded dialogue sheet (alpha ramp), barrier glow and Chain FX unmixed from white (`glow_boxes`, `gain`).

## Not done, by the handoff's rules

No stats, abilities, stealth, climbing, barrier or Chain mechanics were added. Frame rates and FX sizes are DRAFT. Veraken is not wired as a
playable hero sheet, and he has no dialogue portraits.

## Flagged frames

- `combat/chain_cast_baked` is archived but not sliced: soft glow on a dark gradient cannot be keyed cleanly. Use `cast0–5` with
  `veraken_chain_fx`.
- `climb_rear` is redder than the other sheets in the source; not regraded.
- `pickup2–3` include the painted pouch. `barrier2–5` have baked magic (scripted scenes); the keyed shield is darker than on the board.
- Costume detail (cloak dots, brooch) differs between sheets in the source.
- Hooded `run2` is a high airborne pose (QC warns about its foot line): intended, check in motion.
