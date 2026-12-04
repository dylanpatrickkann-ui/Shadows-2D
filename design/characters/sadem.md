# Dr. Sadem — canonical visual reference

Status: author-approved character design, 2026-11-29.

## Canonical artwork
The approved Dr. Sadem character sprite sheet generated on 2026-11-29 is the authoritative visual reference for all future Sadem sprites, portraits, animation extensions and costume variants. Source handoff filename: `a_detailed_pixel_art_game_character_sprite_sheet_i.png`; archived unchanged at `art/source/level5/character_bibles/2026-11-29_sadem_base_v1.png` (sha256 `8af16b6880706f30…`, asset `file_00000000f03881f78c4f6bdd8e73f1fc`; full record in `art/source/level5/PROVENANCE.json`).

- Late thirties; lean, hawkish face; long white hair tied back in a ponytail; glasses; red irises.
- White lab coat, white shirt, red tie, black trousers and dark shoes. Preserve his facial structure, silhouette, hairstyle, palette and proportions from the approved sheet.
- Crimson eye luminescence for mental intrusion; ordinary appearance more restrained. Follow the mandatory red ichor convention in `design/general_design_notes.md`.
- Approved sheet contains reference portrait/full-body pose, expression portraits, idle, walk, talk/explain, glasses/clipboard gestures, examine/lean-in and Sleep command sequences. Treat labels and frame counts as extraction candidates until individually assessed.
- Future artwork must use this actual reference image, not just a text description or a newly invented design. Match existing Evan/Alex pixel-art proportions, right-facing atlas convention and established feet anchors during normalization. Preserve raw source art.
- The Level 5 player-facing identity remains unknown until the story reveals his name. Do not use the sheet's dossier labels as evidence for additional canon or expose them in the player-facing interface.

## Runtime (Level 5) — earlier cast atlas (superseded)
Cast atlas actor `sadem` (`art/requests/level5_cast.json` -> `art/atlases/prototype/level5_cast_atlas.png`): idle 6, talk 6, examine 6 (`lean` = examine2-3), sleep 6, cut from the Bible, 70 engine px. Player-facing label "White-haired doctor". Eye glow is an actor-local perception intrusion. Visual debt: `art/character_art_registry.json`.

## Runtime (Level 5) — illustrated, 2026-12-04
Dedicated atlas `sadem_illustrated` (`tools/build_illustrated_npc.py art/requests/sadem_illustrated.json` ->
`art/atlases/prototype/sadem_illustrated_atlas.png`, 448 px cells at density 4, feet at 56,108 logical) replaces the cast
actor `sadem` when Level 5 starts: idle 6, walk 8, talk 6, glasses 6, clipboard 6, examine 6 (`lean` = examine2-3), sleep 6;
70 logical px (Evan 68). Ordinary frames keep restrained red irises; the crimson glow appears only in sleep2-3 and the
`mental_intrusion` portrait (explicit use: the "Sleep." line). Portraits `sadem_portrait_{neutral,professional_smile,stern,
mental_intrusion}`. The intrusion eye glow is placed from the atlas `eye` point. Player-facing label stays "White-haired
doctor". Master sheet and handoff notes: `art/sheets/sadem_illustrated/`, `design/levels/xeras_sadem_handoff/README.md`.
The cast atlas cells remain as the earlier Bible-derived version (not drawn).

Changelog: 2026-11-29 — author approved the sheet and explicitly required it as the reference for all subsequent Sadem artwork.
2026-12-04 — approved illustrated Dr. Sadem boards integrated (see the handoff README).
