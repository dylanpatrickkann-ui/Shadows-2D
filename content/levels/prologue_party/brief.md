# Prologue: The Party (`prologue_party`)

Alex only, drunk status, no combat. Find Evan; ends on the roof (`prologue_rooftop_evan`).

**Not yet data:** the prologue's rooms and dialogue trees live in the engine code as JavaScript
(`PARTY` and `TREES` in `engine/prototype/index.code.html`). Pending: convert them to
`prologue_party.level.json` + `dialogue/*.dialogue.json`, and add them to `tools/proto_map.py`.
Authored rooftop scene source (`prologue_rooftop_evan.scene.txt`, `scene_rooftop.py`, `check_rooftop.py`)
is still to be moved in from `rooftop_scene_integration.zip`.

TODO: write the full brief using `content/levels/_template_level/brief.md` as the shape.

## Visual rebuild (2026-11-30)

The clean living room, kitchen, walkway and roof PNGs from the approved Codex handoff
are preserved byte-for-byte in `art/source/prologue_party/`. Their SHA-256 hashes
were verified during import. The prototype embeds them at their native resolution
and draws them at 2× with nearest-neighbor sampling. Floor bounds, furniture
footprints, entrances and local light pools are authored against the plates.
The preview composites were used as references.

Use E at the painted doors and stairs. The right kitchen door connects to the
walkway. The shared apartment entrance offers Living room or Kitchen. Evan is
seated on the roof parapet, with the conversation reachable from the floor.

The rebuild uses the live Alex and Evan atlases. Alex still wears the older grey
hoodie rather than the approved white tank top. Evan uses the existing cross-legged
drawing pose. Furniture, skyline and reflections are part of the static plates.
