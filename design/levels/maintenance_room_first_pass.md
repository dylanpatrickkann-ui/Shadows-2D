# Maintenance room first pass

Draft implementation of GDD unit 1.12. Hospital awakening -> maintenance room -> Emera drone bay. The test menu also opens this room directly. No locked campaign-list expansion.

- E: argument, three non-failable drawing stages, phone, optional Alex conversation, window. U: hold/release to awaken; then press near any two of three components to place them. No combat or Sanity cost. Progress flags and landed part anchors persist through checkpoints. Ordinary combat TK is unchanged by design.
- Temporary clinic/interior room, modular components, hospital outfits, generic reach pose and star VFX. Missing final moonlit plate, coast layer, clock, sketch illustration, authentic phone/cabinet states, Alex pacing/ear-covering, clothes bundle and audio. Drawing is a three-stage E interaction, not a real trace canvas. No final visual QA.
- Validate, build registry, build prototype from complete checkout, then exercise hospital and utility regressions. The hospital regression probe now expects the new transition and checks the maintenance flow, including the two-of-three requirement and reload after one part; it has not been executed in a complete checkout. Check minimum Sanity, release/repress U, save/load after one and two parts, alternate parts, phone gating, and direct menu start. Do not publish generated HTML before testing.
