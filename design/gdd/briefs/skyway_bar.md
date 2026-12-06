# Brief — Skyway Bar

**Status: [P] brief, 2026-12-06.** Unit 1.14 in the [campaign map](../campaign_map.md). Chapter 4 [C], pp. 22–29.
Scene design: `design/levels/haven_escape_scene_and_asset_plan.md` §4 [A: only a few patrons]. Canon digest:
`design/adaptation/chapters/act1_haven.md` §4.3. Working id: *skyway_bar*.

## 1. Canon anchor, entry and exit state
- Entry: after the maintenance room. Morning at Fang's Point. Evan, Alex and Rose in borrowed clothes.
- Exit: Sophetia has named herself; the group leaves for the docks. Next: *emera_search* then *fangs_point*.
- Flags [P]: `sophetia_met`; `l_bar_alex_felt_room`.

## 2. Party and powers
- Controlled: **Alex** for the arrival (a short walk-in), then **Evan** seated for the conversation [P: matches the
  escape plan's "Alex briefly explores, then booth dialogue"; the chapter is Evan's POV].
- Powers: TK disabled (public place; canon: they hide it). Telepathy not yet granted. No combat.

## 3. Room and sequence
One room: entrance, bar counter and stools, a booth by the dock windows, a background table. Population [A]: bartender,
waitress, one patron at the counter, two at a back table. No crowd.

| Step | Beat [C] | Player | Notes |
|---|---|---|---|
| 1 | The owner kills the cameras (contraband) | Alex walks in; inspect the dead camera light, the bottles, the dock view (the Blue Rose's livery is visible) | Alex: "left my wallet in my other pants" when the waitress comes. |
| 2 | Rose orders three; "An airship captain." | Switch to Evan seated; dialogue | Fixed. |
| 3 | Rose explains: Awakening, targeting ichor addicts; "Why us?"; Evan: "Then whose fault is it?" | Dialogue with one or two tone choices for Evan, outcome fixed | Canon choice lines only where the manuscript allows variation. |
| 4 | Sophetia arrives (grey hooded coat, white skirt, grey bun with pins, accent) | Dialogue | Her "striking distance of the shore", "the specter of war". |
| 5 | Alex slams the table | **"Feel the room" beat [P]:** brief Alex-POV insert; the room quiets, nearby sounds swell, patrons' glances register as faint eye glyphs; a temple-throb. No readable thoughts [A]. Evan pulls him down by the arm. | Ambience returns gradually [A]. Sets `l_bar_alex_felt_room`. |
| 6 | "Magick that's going to eat you from the inside out."; the apologetic "he's a problem" look; "Sophetia." | Dialogue | Evan's "Lady, if I'm going with you…" closes it. |

No dialogue failure state and no alternate plot outcome [A]. The player cannot leave before step 6.

## 4. Engine needs
- Seated dialogue with portraits (existing: Evan, Alex, Rose, Emera portraits; **Sophetia portraits needed**).
- Ambience duck and recovery (E20; silent until the audio bus).
- A short POV insert inside a dialogue (cinematic cue switching the camera focus to Alex). Check `cinematics.md` cues;
  if unsupported, play it as a 3-second cinematic between two dialogue files.
- Eye-glyph overlay: a perception cue (`level5_fx` shared pool has eyes).

## 5. Art
Bar kit (counter, stools, bottle shelves, signage, booth, dead-camera indicator, beers and tray), dock panorama through
the windows (reuse `haven_dock_kit_atlas` from the Blue Rose interlude), three patrons and two staff reused from the
Haven resident library with idle and glance poses. Character: Sophetia walk and seated; Alex drum, drink, slam, temple
touch; Evan calming touch; Rose signalling. **Sophetia's full package is the long pole for all of Fang's Point.**

## 6. Acceptance tests
- Completes with no choices made; every choice converges by step 6.
- Patron count never exceeds five NPCs.
- The POV insert plays once and cannot be skipped into a broken state (skip lands after step 5 with the flag set).
- Sophetia is labelled "Old woman" until she says her name, then "Sophetia" [P, the label rule used for Sadem].
