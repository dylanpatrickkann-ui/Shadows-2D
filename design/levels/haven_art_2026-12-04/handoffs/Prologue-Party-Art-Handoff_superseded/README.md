# City of Shadows · Prologue house-party art

This checkpoint contains the approved source art for all eight living-room guests and the first four kitchen guests. Each of the 12 PNG sheets contains six poses. The four full-resolution room paintings are also included at their existing repository paths. They match the files merged in [PR #13](https://github.com/dylanpatrickkann-ui/Shadows-2D/pull/13).

## Guest mapping

| Guest | Level NPC ID | Existing sprite | Approved action and selection |
| --- | --- | --- | --- |
| Ted | ted | c9 | Sips and settles back. |
| Kayla | kayla | c8 | Beckons a friend over while dancing. |
| Amy | amy | c1 | Sniffs the punch and warns Alex. Approved second sheet, cup in right hand. |
| Guy in a white cap | u_cap | x4 | Turns a mistaken wave into a cap adjustment. |
| Girl on her phone | u_girl1 | c6 | Covers the other ear to hear the caller. |
| Guy swaying to nothing | u_sleep | c11 | Sways in place with hands pocketed. |
| Girl with blue hair | u_blue | x2 | Looks for a friend, then shrugs at Alex. |
| Guy in a white jacket | u_jacket | x7 | Glances back and gestures toward the stairwell. |
| Erik | erik | c7 | Holds eye contact, then smiles into his cup. |
| Rob | rob | c4 | Raises one finger, finishes the text, then looks up. |
| Marlowe | marlowe | c5 | Offers Alex a steadying hand. Approved third sheet. |
| Andre | andre | c0 | Signals that Ted is on his fourth drink. Approved revised sheet with the corrected counting hand in frame 4. |

## Handoff for Claude or Codex

1. Use the filenames and level NPC IDs in `manifest.json` when slicing the source sheets. Each sheet is 1536 × 1024 RGBA. Read the six 512 × 512 cells from left to right across each row, starting at the top left.
2. Keep the illustrated masters intact. Some source pixels carry faint background alpha, especially on Andre. For runtime cutouts, isolate each figure using the existing illustrated-sprite extraction workflow and inspect hair, fingers, cup rims and gaps between limbs against both a light and a dark background. A bounding box based on any nonzero alpha can include the whole cell.
3. Register the poses to a common foot position and scale per guest. Preserve small changes in posture and head height. Source figures face right. Apply the level's facing and display scale once at runtime. Check each loop at gameplay size beside Alex and against the restored room paintings.
4. Bind each sheet to its named guest in `content/levels/prologue_party/prologue_party.level.json`. Some older atlas keys occur elsewhere. Preserve other uses of those keys and the guest's existing dialogue, barks and room position. Ambient gestures can use idle holds between performances.
5. The paintings are already in `main`. Their Git blob IDs and SHA-256 hashes are in the manifest for matching existing copies. The guest sheets are approved for processing. Slicing, runtime integration and in-game playback review are pending.

## Continuation point

Two kitchen sheets remain: Girl in a black dress and Girl in a white hoodie. The five walkway guests are Amara, Rory, Guy with tattoos, Guy with dreadlocks, and Guy in the stairwell.
