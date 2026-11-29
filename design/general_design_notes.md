# General design notes

Cross-level author-approved design conventions. Consult these notes before generating artwork, extracting sprites, or integrating visual effects.

## Ichor — mandatory color convention (2026-11-29)

**Ichor and ichor-related phenomena are ALWAYS RED.** This is a locked visual convention, not an optional palette choice.

- Ichor liquid, glowing particles, vials, inventory icons, sample containers, and ichor-related emissions or effects use red, crimson, ruby, or deep blood-red tones. Do not depict ichor as purple, violet, blue, or cyan.
- Warlock irises exhibit soft crimson luminescence in darkness. Keep this subtle in ordinary scenes; intensity may vary with the authored scene.
- Ichor-handling equipment and active ichor-specific analyzer effects use red illumination. Ordinary medical screens and unrelated magitek may retain their appropriate colors; this does not impose a universal red palette on all magic or all phenomena of the Beyond.
- Use matching red emissive masks and local light colors when appropriate, following `rules/room-lighting.md`. Preserve the red identity under ambient lighting.
- Correct noncompliant candidate art before atlas integration; preserve original source files unchanged. For Level 5, the revised crimson medical facility equipment sheet supersedes the earlier purple-ichor version for extraction of ichor-related assets.

Changelog: 2026-11-29 — author explicitly approved the crimson revision and requested a permanent general design note.

## Character Bible and replacement protocol

Follow `rules/character-art-lifecycle.md` for all named and recurring character artwork. Preserve canonical source references, track candidate/approved/integrated revisions, retain provenance and rollback paths, and use the actual approved image for future generation. End-of-Alpha author review may supersede any current character design; never overwrite source artwork or silently activate a candidate.


## Beyond hallucination libraries (approved 2026-11-29)

Three separate reusable visual pools: shared, Evan-specific and Alex-specific. The actual approved sheets are visual references for future expansions. Use the shared pool for either boy, and character-specific pools only for the appropriate viewpoint unless an authored scene explicitly overrides this. The Beyond exposes reality beyond its constraints; do not frame every manifestation as corruption. Effects are initially cosmetic, driven by the perception controller or authored scene cues; see rules/animated-backgrounds-and-perception.md.

### Shared hallucinations
Eyes, watching figures, shadowy humanoids, tentacles/tendrils, small skittering creatures, eldritch runes, unreadable writing and complex symbols. Approved source assets:
- crimson_horror_sprite_library.png (file_0000000050d08212aa7347cdfd7ac92f)
- a_flat_poster_like_concept_art_sprite_sheet_on.png (file_00000000077081f78f143655a6957fa7)
- wide_dark_high_resolution_concept_asset_sheet_po.png (file_000000001c2081f7a08143d05990d00c)
Earlier beyond_intrusion_sprite_sheet.png is supplementary source material, not a replacement for these approved pools.

### Evan-specific — sketched manifestations
Approved reference: a_detailed_concept_art_sprite_sheet_reference_bo.png (file_0000000041248212bf6456f8636cb980).
Distinctly hand-drawn: smeared ink, scratched graphite, crosshatching, construction lines, impossible geometry, Escher-like contorted stairs and architecture, sketched humanoid forms, figures that draw or erase themselves. Maintain contrast with ordinary pixel-art surroundings. Preserve this visual language for future sketch-related manifestations. Not a universal color restriction.

### Alex-specific — predatory manifestations
Approved reference: a_detailed_cinematic_pixel_art_style_sprite_sheet.png (file_000000008e5481f7bc2544f556626abb).
Strict black/red palette for this library; no purple or blue accents. Predatory eyes, wolf silhouettes, antlered figures, teeth, claws, hunting shadows, living tendrils, time-like afterimages and fractured motion. Emphasize organic, instinctual imagery rather than Evan's pencil/architectural forms. These hallucinations are not automatically physical wolf summons.

### Integration
Preserve raw source art and archive in the consolidated Level 5 handoff. Separate actual sprite crops from captions, arrows, borders and composite examples; inspect alpha, scale, animation continuity and actual frame counts. Maintain distinct shared/evan/alex tags and stable effect IDs. No new character powers, combat entities or actual Sanity mutation from scripted pre-Awakening study effects. Apply the red ichor rule independently of other shared effect colors. No flashing or mandatory intense distortion; respect accessibility controls. Source approval does not imply extraction, binary archival or runtime integration has occurred.


## Elysian progress murals — reusable civic artwork (approved 2026-11-29)

Approved source: `elysian_progress_mural_sprite_atlas.png` (asset ID `file_000000003dbc81f7ae86fcdb9795fd48`). Archive original unchanged during Level 5 handoff; extraction and runtime integration pending.

Treat these blue, gold and ivory Art Deco mosaics, stone reliefs, medallions, friezes and decorative borders as a shared Haven civic art library, not New Innsmouth-exclusive scenery. Select and distribute them sparingly where appropriate across medical facilities, universities, research laboratories, government buildings, transit stations, public plazas, schools and industrial institutions. Match each mural's subject to its setting: medicine and care, scientific discovery, education, engineering, industry, transportation, astronomy and Elysian progress. Use them as environmental storytelling reflecting Haven's civic confidence in science, human achievement and progress. Avoid indiscriminate repetition or implying that every decorative symbol represents an established religious or political institution.

Extract independent mural panels and trim modules at appropriate architectural scale; retain neutral base colors and apply existing room ambient and local lighting. Do not treat mosaics as intrinsically emissive. Use reusable asset IDs independent of Level 5.
