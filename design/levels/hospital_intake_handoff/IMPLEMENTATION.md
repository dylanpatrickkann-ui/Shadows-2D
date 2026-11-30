# Painted hospital interiors in The Study

Open `engine/prototype/index.html` in a browser and choose **Level 5: The Study**.
Use WASD or the arrow keys to walk and E to interact or advance dialogue.
After the air-train call, approach the doors and use the arrival prompt. Cross
the station and medical plaza, then enter the annex. Check in at the desk,
complete the interview and sign the waiver. Use the left armchair in the
lounge to wait for Alex, then approach the right-hand door when staff are
ready. Complete the questionnaire and speak to each of the three station
staff. Approach the group-testing door, then take the empty chair. Continue
through the collapse to the Blue Rose interlude.

Rebuild with `python tools/build_prototype.py`. The game runs from the generated
HTML with the room images embedded. The five room masters live in
`content/levels/level5_the_study/level5_the_study.level.json`. The WebP files in
`art/rooms/study/` are runtime derivatives of the approved clean backgrounds.
The scanner bay uses two registered patches at the same pixel origin, and the
group case uses an aligned open-case patch over the painted trolley. The desk
staff use clipped live atlas animations. The interview retains its narrated
chair and wristband actions.

For a painted room, the background starts at world x=0 and the authored
`painted.top`. The engine scales it uniformly to `painted.height`. Each state
patch uses the same origin and scale, with x/y offsets in runtime image pixels.
Floor bounds, foot-level collision, interaction areas and sprite anchors use
the regular level coordinate system. Older checkpoints in these rooms resume
at the aligned entrance with their saved story state.
