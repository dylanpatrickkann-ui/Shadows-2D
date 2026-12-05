# City of Shadows · Prologue party guest handoff

All 19 approved six-frame source sheets are in `sheets/` (eight living-room guests, six kitchen guests and five walkway/stairwell guests). The four full-resolution paintings from the earlier approved handoff are under `art/source/prologue_party/`. The rooftop painting accompanies the party rooms.

## Integration

1. Open `Dialogue-and-Gestures.md` for the exact lines, pause points and frame cues for each guest. The three branching conversations are also supplied under `dialogue-reference/` for easy lookup. Use the game’s dialogue assets as the source of truth for choices, flags and purchases.
2. Use each guest’s `npc_id`, `room_id` and six `frame_rects` in `manifest.json` to slice the approved sheet and bind its animations to the party NPC. Frame numbers in the cue sheet count from one. The dealer’s portrait-format master has different cell proportions.
3. Preserve the illustrated masters. For runtime cutouts, inspect edges against light and dark backgrounds. Faint alpha can extend outside the figure, especially on Andre. Register each pose to a common foot anchor per guest, keeping cups, fingers, hair, and other small details intact.
4. Apply the existing room position, facing and scale once. Preserve shared atlas keys used by other NPCs. Preview each gesture beside Alex at gameplay size, using the room painting. Check directional gestures against the actual stairwell and skyline.
5. The original checkpoint’s approved variants are included, including Amy’s second sheet, Marlowe’s third and Andre’s corrected fourth frame. The four paintings match the checkpoint hashes. This is a source-art handoff. Runtime slicing, binding and in-game playback review are pending.
