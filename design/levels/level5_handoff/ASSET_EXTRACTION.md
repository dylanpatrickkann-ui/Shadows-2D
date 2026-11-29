# Asset extraction and integration map

Use source_manifest.json as the exact original filename/asset ID/hash mapping. All source images are unchanged. Archive under the repository art/source convention, record source provenance, and normalize only into derived directories. Do not copy this archive into build/. Existing canonical references are not new revisions.

## transport

- `2026-11-29_air_train_exterior_v1.png` — **approved_source**. Canonical ivory/navy/brass single car; body, roof, endcaps, doors, couplers, propulsion, trim; window openings need masks.
- `2026-11-29_airships_v1.png` — **approved_source**. Independent air traffic; civilian, freight, military, utility, night, silhouettes; no collision for background craft.
- `2026-11-29_air_train_interior_v1.png` — **approved_source**. Interior reference and furnishings, modular bench/pole/strap/display; exterior from first sheet remains authority.
- `2026-11-29_station_modules_v1.png` — **approved_source**. Platforms, canopies, stairs, barriers, terminals; replace out-of-Haven station names on departure boards.

## parallax

- `2026-11-29_haven_city_layers_v1.png` — **approved_source**. Sky/far/mid/near/track strips, weather and rooftop props. Remove labels; separate baked skies and test seams.
- `2026-11-29_industrial_panorama_far_v1.png` — **approved_source**. Wide composite industrial background; inspect alpha/bottom, trim unused area, treat as one plane unless separated.
- `2026-11-29_industrial_panorama_near_v1.png` — **approved_source**. Wide composite near works; do not assume independent layers or perfect seams.
- `2026-11-29_haven_layers_expanded_v1.png` — **approved_source**. Additional far industrial silhouettes, city/works, track, atmospheric and daylight variants; no labels in crops.

## campus

- `2026-11-29_classical_institutional_v1.png` — **approved_source**. White stone facade, domes, columns, stairs, statuary; day composition reference only; dynamic night lighting.
- `2026-11-29_research_annex_plaza_v1.png` — **approved_source**. Glass/steel annex, connectors, plaza, landscaping, wayfinding; choose reusable pieces.
- `2026-11-29_civilian_drones_v1.png` — **approved_source**. Bottom-right six drone types; rest overlaps annex. Static/bob placeholders, no promised animation cycles.
- `2026-11-29_institutional_interiors_v1.png` — **approved_source**. Ornate academic interiors reusable elsewhere; do not substitute for sterile study clinic.
- `2026-11-29_elysian_civic_murals_v1.png` — **approved_source**. Modular mosaics, reliefs, medallions and friezes; match context; nonemissive; reusable Haven civic art.

## clinic

- `2026-11-29_clinical_architecture_v1.png` — **approved_source**. White tile, partitions, furniture, reception, art and signs; careful white-background extraction.
- `2026-11-29_medical_equipment_crimson_v1.png` — **approved_source**. Primary medical devices; red ichor, analyzer states, screens/lamps separate emissive and spill.

## supplementary

- `2026-11-29_urban_environment_v1.png` — **supplementary**. Additional city props and vehicles, not required this level.
- `2026-11-29_campus_extended_props_v1.png` — **supplementary**. Props and incidental NPC candidates; sinister specimens reserved for later; no unapproved combat/powers or Chain effects.

## character_bibles

- `2026-11-29_sadem_base_v1.png` — **canonical_reference**. Canonical Sadem; idle/walk/talk/examine/Sleep, crimson eye glow; ignore dossier as new lore.
- `2026-11-29_xeras_base_v1.png` — **canonical_reference**. Canonical Xeras, tall muscular rigid stance, hands behind back; preserve eyepatch/scar side.

## medical_npcs

- `2026-11-29_physician_candidate_a_v1.png` — **provisional_alpha**. Generic doctor option; not yet assigned a named identity.
- `2026-11-29_physician_candidate_b_v1.png` — **provisional_alpha**. Preferred candidate for interviewing doctor; role assignment provisional.
- `2026-11-29_staff_atlas_a_v1.png` — **approved_source**. Reusable medical staff, including Book Two; receptionist, doctor, nurses, tech, orderly; actual frames require assessment.
- `2026-11-29_staff_atlas_b_v1.png` — **approved_source**. Additional doctors, nurses, techs, surgeons, admin and support; reusable, not Level 5 exclusive.

## study

- `2026-11-29_participants_v1.png` — **approved_source**. 11 other participants; first nine collapse on floor; last two elderly slump seated. Swallowing ichor valid. Empty chair separate.
- `2026-11-29_evan_study_candidate_v1.png` — **provisional_alpha**. Recovered earlier file by asset ID; blond but appearance mismatch. End-of-Alpha visual debt; no main atlas replacement.
- `2026-11-29_alex_study_candidate_v1.png` — **provisional_alpha**. Extract ONLY Alex seated and collapse candidates approved for Alpha. Do not extract dark-haired Evan, unapproved effects, labels or dossier.

## reference_only

- `2026-11-29_rejected_combined_hero_board_v1.png` — **reference_only**. Rejected for character consistency; no extraction into current level.
- `2026-11-29_beyond_initial_v1.png` — **supplementary**. Initial general concept, superseded by categorized visual libraries for new extraction.
- `2026-11-29_medical_equipment_purple_superseded_v1.png` — **superseded_do_not_extract**. Historical source only; do not extract purple ichor; crimson revision authoritative.
- `2026-11-29_alex_existing_bible_v1.webp` — **canonical_reference**. Existing canonical Alex image for comparison; do not replace or archive as new revision if already in Git.
- `2026-11-29_evan_existing_combat_reference_v1.png` — **reference_only**. Available blond combat sheet, NOT verified original Evan Bible. Original WebP listed in Git; obtain from checkout before final review.

## beyond_shared

- `2026-11-29_eyes_figures_tendrils_skitter_v1.png` — **approved_source**. Shared hallucinations; inspect transparency and edge artifacts; cosmetic only.
- `2026-11-29_runes_and_animated_forms_v1.png` — **approved_source**. Shared glyphs, eyes, silhouettes, skitterers, loops; inspect alpha and remove board labels/arrows.
- `2026-11-29_sigils_and_distortion_v1.png` — **approved_source**. Shared symbols and geometry/overlays; separate from backgrounds; shared unrelated effect colors allowed.

## beyond_evan

- `2026-11-29_sketched_hallucinations_v1.png` — **canonical_reference**. Locked Evan hallucination style: graphite/ink, impossible geometry, figures and redraw effects; no requirement to be red.

## beyond_alex

- `2026-11-29_predatory_hallucinations_v1.png` — **canonical_reference**. Locked Alex hallucination style: black and red exclusively; not physical summons.

## seated_civilians

- `2026-11-29_seated_civilians_a_v1.png` — **approved_source**. Seated idle, device, reading, talk, rest; independent chairs/benches; reusable throughout Haven.
- `2026-11-29_seated_civilians_b_v1.png` — **approved_source**. Second seated atlas; same original basename as Evan candidate, distinct bytes and asset ID. Some groups have identity changes; select consistent frames.

## Common extraction rules
- Inspect every crop; labels, arrows, frame borders, composited rooms and generated technical text are not authoritative art. White and dark backgrounds require masks that preserve interior white/black; magenta key needs edge cleanup. Inspect actual alpha, not just displayed black background. Do not bulk auto-key by color if it removes legitimate dark shadows or white coats.
- Use existing tile IDs, coordinate conventions, atlas metadata, stable semantic frame keys and author-approved scale. The 112-cell convention applies to characters, not every architectural tile. Keep furniture/props and actors independent; if composite seated sprites must be used, hide the matching separate chair only during that composite pose. For collapse, reveal empty chair and place actor on floor without snapping. Preserve board ownership and position.
- Source images are production candidates, not guaranteed seamless tiles/ready atlases. Verify seams, frame counts, crop overlap, baseline, asymmetry, lighting, scale and consistent character identities. Xeras requires a taller/wider silhouette than heroes and no careless patch mirroring.
- Use generic reusable library IDs for medical staff, seated civilians, transportation, civic murals, architecture and drones. Keep Sadem/Xeras canonical character records separate. Maintain shared/evan/alex hallucination effect tags.
- Red ichor and ichor-associated effects always. Alex-specific hallucinations black/red only. Evan sketch forms and unrelated shared runes may use other colors. No unapproved powers before Awakening.
- Lighting: base art + optional emissive mask + modest bound light source for screens; broad white pools for clinical lights; illuminated windows on night exteriors; murals nonemissive. Preserve occlusion and UI isolation.
- Existing active hero atlases are authoritative. The original Evan Bible is not included because retrieval did not supply image bytes; locate it in the Git checkout. Evan study candidate is explicit visual debt, Alex only seated/collapse subset accepted. No wholesale atlas replacement.
