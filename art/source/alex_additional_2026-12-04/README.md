# Alex Conant additional hoodie sprites

Integrate these seven approved illustrated sheets alongside Alex’s existing animations. Keep the source PNGs intact. Respect existing runtime animation keys and map the descriptive names in frames.json onto them. All sequences read left to right across the top row, then left to right across the bottom row.

## Extraction and scale

Each entry in frames.json gives the sheet dimensions, SHA-256, playback mode and six named source rectangles in pixels as [x, y, width, height], measured from the top left. Those rectangles are safe separation regions with padding. They are not packed atlas coordinates or animation pivots. The PNGs already contain alpha. Preserve it, including soft contour pixels.

Six sheets use 512 × 512 cells. For the wide study collapse, use the supplied rectangles with the row boundary at y = 432. Keep all frames of each clip at one scale. Use the existing Alex illustrated idle to match size in the scene. Never enlarge a crouching or prone frame to fill a standing box. If trimming transparent padding, retain offsets to the common gameplay anchor before packing. Register standing clips at floor level. For the chair fall, align frame 1 to the visible seat, then align the floor poses to the room floor. Keep a consistent body scale through the transition.

## Playback and scene cues

| Sheet | Use in the game |
| --- | --- |
| hit_stagger | Play once after a physical hit. Frame 2 takes the impact, frame 4 catches the backward step, frame 6 rejoins idle. |
| standing_instability | Play once for the whisper reaction. Feet stay planted. Frame 4 is the strongest temple-clutch pose. |
| knockdown_recovery | Enter from an already grounded state. Frame 1 is down and frame 6 is standing. |
| standing_pickup | Use this corrected pickup sheet. Keep the collectible separate. Frame 3 reaches, frame 4 grasps, and the item is pocketed by frame 5. |
| standing_turn | Play through once from right-facing to left-facing. Its final pose already faces left. Check the facing flag on exit so the engine does not flip the last frame twice. |
| study_seated_collapse | Use for Alex in the Level 5 group study. Keep chair and skateboard on their existing layers. Hold frame 6 while the scene continues. |
| party_walk | Loop frames 1–6 for Alex’s drunk walk in the party prologue. Frame 3 looks down and frame 4 takes the long balance step. Frames 1 and 4 have similar leg silhouettes in the approved art. Check the loop at gameplay scale, especially the transition from 6 to 1. |

Review against the current repo and its content pipeline before connecting scene triggers. Render the party walk in a prologue room and the collapse with the study chair to verify foot placement, seat height and floor alignment. In-engine timing, pivots and scene integration are left to the integration pass.
