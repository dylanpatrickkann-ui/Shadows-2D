# Alex’s bedroom props for Claude

Eight approved source sheets provide 22 props, views and states for Level 4, Sneaking Out. The corrected skateboard sheet is the approved six-view version. Two door states are in the separate review folder pending author approval. Alex’s character animations are in the earlier character handoffs.

## Import

Use manifest.json to locate each source PNG and sprite. Rectangles use top-left pixel coordinates in the order x, y, width, height. Each rectangle includes the padding of its source cell. The source_alpha_bounds_over_16 field gives the visible extent in absolute sheet coordinates for inspection. Use the original alpha for extraction to retain soft edge pixels.

Match the existing room’s logical prop dimensions, draw order, collision footprint and interaction IDs. These high-resolution illustrations have independent source scales. Register paired states against the stable parts of each object before atlas packing. Preview the opening and pickup interactions at gameplay size.

## Placement and state cues

| Asset | Integration cue |
| --- | --- |
| Skateboard | Place the tail-leaning view beside the workbench for the bedroom pickup if it fits the existing staging. Use the wheels-down view for floor placement, side profile for rolling, and underside for a carry overlay when the character art has empty hands. Existing carry sprites already contain a board. Use the wheel contacts or tail tip for floor placement. The overhead view shows six visible mounting bolts. |
| Bayze stereo | Start with the open unit and the capacitor installed. Change to the empty mounting plate when Alex lifts the part. Place the enlarged loose capacitor at hand scale when he sets it down. The cover and screws can sit independently on the bench. Match the front feet and lower panel across states. |
| Desk lamp | Anchor at the center of the base. Begin lit, aimed at the stereo. Drive the light pool from the scene’s existing lamp light. |
| Workbench | Use the desk_secondhand footprint. Drawers face left, knee opening faces right. Match seat height and Alex’s hands to the tabletop. |
| Workbench chair | Start with the hoodie draped. Switch to the bare chair when it first appears in Alex’s hands. Align the center post and front caster in both states. |
| Bed | Use the existing bed_single_messy footprint, left-hand headboard and walkway behind the bed. |
| Nightstand and Sword Bodyspray | Place the isolated can on the tabletop at the scale shown in Alex’s spray animation. Hide the tabletop instance when he picks it up. |
| Window | Use the closed blinds at scene start. Align the two sills, keep the fire escape behind the opening, and switch to the open casements on frame 4 of Alex’s window interaction. |
| Door, pending review | The door opens on the left hinge. Match jamb widths and bottom contact points before testing Darcy’s entrance. Leave it in review until approved. |

The source PNGs and crop regions have been checked. Room-scale registration, timing and runtime integration still need an in-game preview.
