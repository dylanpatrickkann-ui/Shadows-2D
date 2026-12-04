# Prologue: The Party (`prologue_party`)

Alex only, drunk status, no combat. Find Evan; ends on the roof (`prologue_rooftop_evan`).

## Authoritative content

`prologue_party.level.json` owns the four rooms, starting state, artwork placement,
camera, lighting, collisions, named spawns, NPC placements and interactions.
`dialogue/` owns the opening exchange, Ted and Erik conversations, the stairwell
dealer and the playable rooftop scene `prologue_rooftop_evan.dialogue.json`.
The original numeric room keys are retained for runtime and save compatibility.

The prototype embeds these masters through `tools/proto_map.py`. Run
`python tools/build_prototype.py` after editing them, then open
`engine/prototype/index.html` and choose **Prologue: The Party (Alex)**.

## Visual rebuild (2026-11-30)

The playable build embeds the original full-resolution, actor-free paintings from `art/source/prologue_party/`. The living room is 1935×812, the kitchen is 1938×811, and the walkway and roof are 1888×833. Each original reproduces its November 30 handoff plate exactly when reduced to the handoff dimensions with Lanczos sampling. The level JSON sets the world scale independently of image resolution. Floor bounds, furniture
footprints, entrances and local light pools are authored against the plates.
The preview composites were used as references.

Use E at the painted doors and stairs. The right kitchen door connects to the
walkway. The shared apartment entrance offers Living room or Kitchen. Evan is
seated on the roof parapet, with the conversation reachable from the floor.

Exploration uses the live Alex and Evan atlases. Evan draws on the parapet until Alex speaks to him. The rooftop cinematic uses the approved charcoal-hoodie Alex and sketchbook Evan sprites from `art/sheets/prologue_rooftop/`. Their shared seat height and spacing line Evan’s fingertips up with Alex’s knee. Furniture, skyline and reflections are part of the static plates.

## Rooftop cinematic (2026-12-02)

Talking to Evan on the roof plays `cinematics/prologue_rooftop_sit.cinematic.json`: Alex sits beside him on the
parapet. Either opening choice brings them around to Corbin and the skate park. The camera eases closer as Alex asks about Chuck. Evan snaps, apologizes, and brushes Alex’s knee during a silent beat before he tries to explain. The exchange ends on "Just one
more." in every route. "Yo. Want a hit?" appears only while Alex carries ichor (either vial). The dialogue still ends
the level, so the completion screen and its inventory text are unchanged. Format: `design/rules/cinematics.md`.
