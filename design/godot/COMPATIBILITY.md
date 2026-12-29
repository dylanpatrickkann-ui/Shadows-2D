# Godot runtime: what is missing, and defects found

Counts per level: [COVERAGE.md](COVERAGE.md) (generated). Every effect, condition, script step, cinematic step and AI behaviour that an Act I level
names is implemented, and so is every one the Act II drafts name. Unknown content is skipped and reported at run time, never silent.

## Act I

Nothing known is missing that changes play. Small differences in look:

- Two rooms are over the still-picture limits by sub-pixel resampling (`tests/godot/picture_known.json`).
- Streets and interiors are drawn from the same recipes as on the page (`view/facade.gd`). Three old test rooms without a recipe
  (`utility_yard`, `alex_bedroom_test`, `test_hallway`) show a dark background.
- New in Godot: the menu has a sixth tab, **System** (resume, return to title, quit, full screen, screen distortion, vibration). The title
  screen is plain and needs art.

## Saves

The page's saves load here. One field differs in what is written: a follower's record names the level they come from (`level`) where the page stores a copy
of the whole person (`tpl`), so a save made here and opened in the page loses its followers.

## Needed for Act II

No system is missing. What waits for art or data, in both engines alike:

- Held objects (six in `content/attachments/`) appear only where a costume says where its hand is. No costume has a hand anchor yet, so none is drawn.
- Sophetia has no combat drawings; her cast stands in for them. Evan's and Sophetia's Arts other than light are simple shapes.
- When an enemy without artwork is hit, its white flash is a little greyer than on the page.

Sound exists in Godot only. All of it is placeholder audio ([audio.md](../rules/audio.md)).

## Defects found in this runtime

| Defect | Fix |
|---|---|
| **On `main` since the merge:** nobody was drawn while Sophetia leads in Fang's Point's service corridor | Her cast sheet stands in for a hero sheet, as on the page (phase 5 group 1) |
| The export dropped every quest as "not Act I"; three side quests of Arkham Park are. No text or reward was lost (their dialogues pay), only their progress flags | The export keeps the quests of the levels it ships |
| Enemies, walls and objects without artwork were invisible in Act II drafts | Drawn as the page's placeholders (`view/figure.gd`) |

## Defects found in the page

Fixed in both engines (on `main` since 2026-12-26); the recordings were made again.

| Defect | Fix |
|---|---|
| Fifteen solid street props in Level 1 never blocked anyone: their collider had no width | Each has a footprint in `level1_errand.level.json`, sized like its neighbours; a prop without a width can no longer make an empty collider |
| After a knockout, whoever the hero is, the message named Evan (or Alex) | It names the hero |
| After a knockout, wildlife and other ambient enemies lost the changes their spawn made to their behaviour | They keep them |
| A dash could fire on entering a level | The last direction tap is forgotten when a level starts |
| Two lines in `hospital_awakening` (the lights, the camera) were never shown | They use `start_dialogue`; changed in the generator `layout_hospital_escape.py` |
| Opening plates that are WebP files were named `.png` | 24 files renamed to `.webp` with all references; the bytes are the same |
| **Found while porting Arts:** Shadow Strike and other strikes pushed an enemy to the right always, so facing left it was pulled towards the hero | The push follows the hero's facing |
| **Found while porting stealth:** a guard restrained earlier stood up and watched again after a save was loaded, and could not be restrained a second time | He stays down (`a2Enter`, `watchers.gd`) |
| **Found while porting utilities, in Godot only:** E on something worth a look (crates in the errand, Arkham Park and Fang's Point) said nothing; the coverage count did not list it | It speaks (`utilities.gd` `examine()`); coverage counts every use of a prop or a person |
| **Found while porting character actions, on the page only:** after two people shared an action such as sitting together, the next action of either never ended, and the player could stay locked. No level uses this yet | One controller per person, whoever asks first (`cfxCtl`) |
| **Found while porting character actions:** giving someone a costume that has only seated drawings stopped the page's drawing with an error | They keep their own drawings, with a diagnostic, in both engines |
| **Found while porting utilities, on the page only:** people in a level registered from its folder had no conversation, only "...". One test character was affected, and every new level would have been | They find it (`DLGS` in the page) |
