# Maintenance room — first playable pass (draft)

> Presentation superseded 2026-12-24 by the approved art: [integration record](maintenance_room/INTEGRATION.md). The route below still applies.
 
Manuscript: City of Shadows, Chapter Four "Flight", pp. 22–25. This ports the older PR #29 onto current main. No prior production branches or approved sheets are modified.
 
## Playtest route
 
From the title screen choose **Maintenance room (Evan)**, or complete the hospital's outside beat. The objective guides the sequence:
 
1. Talk to Alex: fear, argument and his hurt response. Inspect the clock or room first if desired.
2. At the desk press E three times for an ordinary hospital drawing. Alex demonstrates magick.
3. Hold U until the red star appears; release to reach and awaken. Attack, offense, dash and board remain disabled.
4. Approach any two of the three loose parts, press U for each. They arc into separate bin slots, with no enemy hit or placement resource cost. The third is optional. Save/reload after landing restores the placed parts.
5. Talk to Alex, then inspect the fallen cabinet. The cabinet changes state at the dialogue's impact cue.
6. Use the phone. The apparent choice reflects Evan considering his father; both branches lead to Emera, the canon destination. Hear the full apology.
7. Talk to Alex at the window for the future conversation, then look outside. The provisional coastline appears on his line; Rose enters after the reveal.
8. Fade and hand off to Emera's drone bay with flags retained.
 
## Presentation and pending author review
 
This is staging, not final illustrated art: the existing clinic/interior kit, temporary hospital outfit/approved scene reach, reused Alex and Rose artwork, simple window vector, existing procedural sparks and telekinesis particles. The drawing, phone handset, knocked-over cabinet, Alex's privacy pose and Rose's clothes need dedicated scene art. No painted character composites or baked magick effects added. Final lighting, cloud reveal, room scale and character blocking require a visual pass. The drawing uses three interactions rather than a trace canvas; the practice challenge is a gameplay adaptation between the page's first-magick and cabinet beats. The future conversation is mandatory so its foreshadowing can't be missed.
 
Validation: local syntax checks on the changed JS with JSON include stubbed, Python compilation, fragment schema checks, all 13 dialogue graphs checked for reachability/termination, existing sprite keys verified against runtime atlas maps. The full engine, build, and browser probe are **not run** in this partial checkout. Run the normal build and regression harness on the branch, especially `hospital_escape.js`; review reachable controls, black handoff, bin placement/reload, phone choice and actual scene composition before merge.
