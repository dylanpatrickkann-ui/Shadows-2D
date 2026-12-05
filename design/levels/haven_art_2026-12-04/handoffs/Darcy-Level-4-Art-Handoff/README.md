# Darcy Conant · Level 4 art handoff

Six approved source sheets contain 34 poses for Alex’s older sister. Start with frame-map.json for slicing and Dialogue-Cues.md for the two conversations. Frame numbers in both files begin at 1.

| Sheet | Frames | Game action |
| --- | ---: | --- |
| Idle | 4 | Standing breath and listening |
| Talk | 6 | Empty-handed conversation and open-palm emphasis |
| Walk | 8 | One right-facing stride cycle |
| Fold | 4 | Fold arms, then hold the fourth pose |
| Spray | 6 | Recoil, cough, speak, then hold while Alex answers |
| Dresses | 6 | Compare two dresses, look toward Alex, resume comparing |

## Atlas integration

Slice the original PNGs using their individual rectangles. All face right. Retain the illustrated resolution, then register each figure by her feet at the original logical anchor (56, 108 in a 112-pixel cell). Use one scale per sheet. Match the idle standing height of 70 logical pixels and retain Alex’s relative height of 66. Use the character’s head and feet to set the scale on the mirror sheet, since lowering the rose dress changes the silhouette. Check the fingers, hanger hooks, curls and shoe edges over light and dark room art.

The frame map covers every named slot in the existing atlas. The five spray slots take source frames 1–5. Frame 6 provides an optional reaction hold. The six mirror poses start with both dresses in hand. For the older pickup lead-in slots, use standing idle for dress_idle and retain the existing dress_reach. The latter has no newly drawn equivalent. The current dresses and dresses_talk animation lists use dress0–5 and a subset of those poses.

Keep the original atlas order, scene events and dialogue branches when binding. The included JSON files in dialogue-reference are copies of the authored scene scripts. The cue sheet suggests where to hold or switch poses if adding line-specific playback. This package contains the approved art for processing. Runtime slicing and playback review are pending.
