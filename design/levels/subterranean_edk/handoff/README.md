# City of Shadows — Subterranean Environment Development Kit v1

**Source art approved:** all original boards SUB-01 through SUB-16 were explicitly approved by the author on 2027-01-01. This approval is for the source artwork only. No final extraction, runtime scale, room placement, controls, quest design, material economy, or gameplay behavior has been approved or implemented in this handoff.

## Contents
- artwork/: 16 original, byte-preserved PNG sheets.
- sheet_inventory.csv and SHA256SUMS.txt: dimensions, counts, identity checksums.
- asset_inventory.csv / .json: 99 individual source pieces in reading order, with proposed IDs, approximate source crop rectangles, size and placement hints.
- art_package.json: source-approved manifest (shadows2d.art_package/1). Deliberately source-only until kit numbers can be assigned from the live checkout.
- proposed_targets.json: 10 proposed atlas families with explicit source rectangles, density cap, asset IDs, role/tags, and state pairs. These are preliminary extraction specs, not a claim of successful atlas builds.
- prepare_targets.py: small optional helper that adds those targets to the extracted package using contiguous image slots selected in the live repository.
- CLAUDE_HANDOFF.md: implementation instructions and review checklist.

## Design intent
A reusable ordinary underground environment kit for caves, mines, creature dens, and underground passages across Mardenne and later locations. This is NOT the Beyond or Mist-transformed geology. Reuse established Imperial storage, lighting, tents, furniture, and wilderness props rather than duplicate them. Keep original source assets independent of engine-specific behavior; possible future reuse in the other City of Shadows games.

All art uses the approved illustrated Evan style and consistent warm grey-brown limestone. Scale hints use the live convention of Evan about 68 logical pixels at 1.75 m (about 38.86 logical pixels per metre). These hints need an in-engine review. Source images are native resolution; do not upscale or destructively edit originals.

## State families
- SUB-07: four ore pairs (iron, copper, silver, gold); same solid footprint and stable lower band.
- SUB-10: squared support intact/damaged; round-log alternative.
- SUB-11: empty and loaded cart pair; overturned wreck; straight, stop and broken rails.
- SUB-12: intact/broken rope bridge pair.
- SUB-08: selected glowing crystals/fungi may use separate procedural light.
- SUB-09: static baked pond/stream plus separately extracted banks and four stepping stones; use procedural water separately.

## Quick verification
From extracted folder:
    sha256sum -c SHA256SUMS.txt
Originals are the approved material. Proposed target recipes and crop rectangles require visual QC. See handoff for integration sequence.
