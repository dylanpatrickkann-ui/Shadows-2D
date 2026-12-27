# Godot runtime: compatibility with the page

Generated counts per level are in [COVERAGE.md](COVERAGE.md). It counts what **content** names. Things a player starts from the
keyboard or the menu (Arts, equipment) are not content references, so they are listed only here.

## Act I: missing and noticeable in play

| Gap | Where | Effect |
|---|---|---|
| Arts and toggles | `fangs_point`: on the page Evan can cast Shadow Strike from the checkpoint on (checked in campaign order) | The key does nothing. The fight can be won without it, and the recorded playthrough does. |
| Game menu: inventory, equipment, powers, options, save slots | everywhere | Title and end card are placeholders. One autosave slot. |
| Level-up choice (Body / Mind / Art) | when a level is gained | Reported at run time; the choice stays pending. The recorded playthrough gains no level in Act I. |
| Perception and intrusion effects | `level5_the_study`, `skyway_bar` | Skipped and reported. Presentation only: the story and timing are equal. |
| `lighting` effect and presets | `opening`, `level1_errand`, `emera_lift_restaurant` | The room keeps its base light. |

## Act I: small differences in look

- Not drawn: dust motes, ambient emitters, embers, light shafts, Alex's dedicated combat art and hit effects, costume attachments,
  the seated booth pose in Level 1.
- Drawn more simply: soft and directional shadows are plain ellipses; the warm pixel tint of moving layers is a flat tint.
- Two rooms are over the picture limits, with reasons in `tests/godot/picture_known.json`.
- Text: Godot uses the real Barlow and Oswald files (OFL, in `engine/godot/fonts/`). Line breaks can differ from a browser.
- Backdrops of `residential_street`, `market_row` and `diner` are drawing code on the page. They are baked to images by
  `oracle.py backdrops` until the recipes are ported.

## Not ported, not needed to finish Act I

Across **all** content, Act II drafts and test levels included, 76.7% of references are implemented (`python tools/godot/coverage.py --all`).

Quests runtime; telepathy, repair, charm, steal, arcane, strength and sketch utilities; character actions and paired actions
(`charfx`); room fog; touch controls; every Act II system (statuses, factions, followers, wards, Mist, hazards, drills, scrying, guard,
disposition, encounter resolution). Audio: neither engine has a backend; audio steps are accepted and silent in both.

Saves use the same JSON layout, but loading a save made by the page has not been tested.

## Defects found in the current engine

Kept in the port so both engines behave alike. **Nothing was fixed; each needs the author's decision.**

1. **Fifteen street props in Level 1 never block.** Ten in `market_row` and five in `residential_street` are marked solid, but their
   placeholder block has no width, so the collider's edges are not numbers and the player walks through.
2. **A dash can fire on entering a level.** The double-tap timer is not cleared when the clock restarts, so the first direction press in a
   new level can count as the second tap. Seen between Level 1 and Level 3.
3. **A line in `hospital_awakening` is never shown.** The effect `say` is used twice as a level effect, where the page does not know it.
4. **Thirteen opening plates are WebP files named `.png`.** Browsers and our loader look at the bytes and cope; Godot's importer and other tools will not.
