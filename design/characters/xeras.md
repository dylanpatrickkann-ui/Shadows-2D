# General Xeras — canonical visual reference

Status: author-approved character design, 2026-11-29.

## Canonical artwork
The approved General Xeras character bible sheet generated on 2026-11-29 is the authoritative visual reference for all future Xeras sprites, portraits, animation extensions and costume variants. Source handoff filename: `a_highly_detailed_pixel_art_character_sprite_sheet.png`; image asset ID `file_000000009e8882129953f5fad5b30a6e`; archived unchanged at `art/source/level5/character_bibles/2026-11-29_xeras_base_v1.png` (sha256 in `art/source/level5/PROVENANCE.json`).

- Tall, extremely muscular Black man in his mid-forties, bald, with eyepatch and long facial scar. Preserve the approved sheet's facial structure, facial hair, skin tone, eyepatch/scar placement, silhouette and proportions.
- Default idle: exceptionally straight, disciplined stance, hands clasped behind his back. His imposing stature must remain evident relative to Evan and Alex; do not normalize him to their standing height.
- Approved uniform: dark military coat with gold trim, insignia, medals, belt, dark trousers and tall black boots. Preserve the approved silhouette and detailing. Do not infer additional canonical ranks or heraldry from decorative sheet labels.
- Approved animation candidates: authority idle, walk, talk/brief, issue orders, directional turns and terminal interaction, plus dialogue expression portraits. Assess individual frames and isolate terminal art before atlas integration.
- All future Xeras artwork MUST directly reference this actual approved bible image, not merely a text description. Match the established pixel-art style and preserve character anatomy, asymmetry, palette and costume continuity. During atlas normalization use the existing feet anchor convention; account for his taller stature. Do not blindly mirror the eyepatch and scar when facing changes; use appropriate directional sprites or a documented temporary Alpha approximation.
- Preserve original source artwork unchanged. Follow the general red ichor/warlock eye convention where relevant. Do not introduce unapproved supernatural or combat effects in his Level 5 appearance.
- Level 5 player-facing identity remains unknown until the narrative reveals his name.

## Runtime (Level 5)
Cast atlas actor `xeras`: authority idle (6 frames) from the Bible, 80 engine px (heroes 66-68; provisional), `no_mirror` so the eyepatch/scar side never flips. Player-facing label "Scarred man". Faint actor-local red eye glow during the exposure. Visual debt: `art/character_art_registry.json`.

Changelog: 2026-11-29 — author approved this bible sheet and locked it as the direct reference for all future Xeras artwork.
