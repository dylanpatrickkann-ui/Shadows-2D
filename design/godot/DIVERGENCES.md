# Two engines: what each is for, and where they differ

Author's decision, 2026-12-29: **Godot is the game.** It is the primary gameplay engine and the only one that ships. The page
(`engine/prototype/`) stays as the preview engine of the Studio, the Cinematic Director and the Animation Workbench.

## What that means for work

- New gameplay, sound and presentation are written in Godot only. They are not ported to the page.
- The page is changed only when a preview would otherwise fail or mislead an author: it must load every level, room, dialogue and cinematic, show people,
  costumes, props and lights where they will be, and step over what it does not know without an error.
- The data formats stay independent of both engines. A new word goes into `engine/shared/cine_vocabulary.json` with `"support": "godot"` when only the game runs it;
  the Studio then offers it and says so.
- A defect found in both is fixed in Godot; on the page only if authors meet it.
- The recordings in `tests/godot/golden/` were made on the page. They now guard Godot against accidental change. When Godot is changed on purpose and a recording
  no longer applies, name it with a reason in `tests/godot/retired.json` and cover the new behaviour with a test of its own (`engine/godot/tests/`).

## Differences today

| Topic | Godot | Page |
|---|---|---|
| Fang's Point Guardian | Subject retrieval cinematic; encounter-local autonomous combat support and boss HP scaling (`support` block); Godot only | The cinematic previews, but companions hold at the entrance and the old solo health remains |
| Sound | Yes ([audio.md](../rules/audio.md)) | Cues are logged, nothing is heard |
| Menu | Tab "System" with window, sound and comfort settings | None |
| Level-up, Art choice | Opens the tab "Talents": the character's trees ([menu.md](../rules/menu.md)) | A flat list of the Arts that can be learned; no such tab |
| Ships, ropes, sails, foam, modular people | Room `vessels` and `rigging`, prop `cloth`, steps `rope` and `traverse`, pose `motion` | Parts and people stand where they belong but do not move together; no ropes, sails hang still, the crew are baked standing pictures, rope crossings are stepped over |
| Drawn magick | Step `strokes` | Stepped over |
| Act II from 2.07 to 2.17, staging | Followers stand still when a scene starts; a level-up waits until the picture is back; a place that needs a finished fight waits until the fallen lie; a lost fight can always be started again | Previews only; none of these four |
| Evan and Alex spare people | Human enemies they beat lie unconscious and stay (`spares` in the character file), unless Alex has Devour on or the encounter is `to_the_death` | They fall and fade like any other |
| Emphasis | *Words between asterisks* inside a line are italic; a line somebody else calls out carries his name | Shows the asterisks |
| People who only mind magick | Room `stealth.only: "magick"` (the farm in A1): walking past is fine, telekinesis in sight is not | Anybody in sight is sent back |
| Keys and buttons | The player can move all of them (menu, tab "Controls"); an Arts bar shows what casts what ([gamepad.md](../rules/gamepad.md)) | Fixed; no bar |
| People on chairs, beds, benches | Drawn where the room's `seating` puts them | Drawn at their own place, often beside or above the seat |
| Ropes, foam, Mist | A rope at rest is not worked out; the lay of a rope is a repeating picture; puffs are textured quads | Ropes not drawn; puffs are ovals |
| Saves | Written by the game; the page's saves load | Its own; a Godot save loses its followers and sound cues there |
| Followers in a save | Name the level they come from | A copy of the person |
| Streets and interiors | Drawn from the same recipes; sub-pixel differences | Reference |
| Three old test rooms without a recipe | Dark background | Painted by old code |
| White flash on code-drawn enemies | Slightly greyer | Reference |
| The campaign from Act II on | Played by `tests/story.gd`, keys only, with a save and reload in each level | Loads and previews; the end-to-end player stops at Act I's card, the structure test still walks every Act II level |

Add a row whenever a change to one engine is not made in the other.
