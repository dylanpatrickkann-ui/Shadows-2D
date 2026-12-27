# Godot runtime: what is missing, and defects found

Counts per level: [COVERAGE.md](COVERAGE.md) (generated). Every effect, condition, script step, cinematic step and AI behaviour that an Act I level
names is implemented (4,044 of 4,044 uses). Unknown content is skipped and reported at run time, never silent.

## Act I

Nothing known is missing that changes play. Small differences in look:

- Two rooms are over the still-picture limits by sub-pixel resampling (`tests/godot/picture_known.json`).
- Streets and interiors are drawn from the same recipes as on the page (`view/facade.gd`). Three old test rooms without a recipe
  (`utility_yard`, `alex_bedroom_test`, `test_hallway`) show a dark background.
- New in Godot: the menu has a sixth tab, **System** (resume, return to title, quit, full screen, screen distortion, vibration). The title
  screen is plain and needs art.
- Alex's dedicated combat art is not ported. Alex has no fight in Act I.

## Needed for Act II

| System | Notes |
|---|---|
| Quests runtime | `questfx.js` |
| Statuses, factions, followers, wards, Mist, hazards, drills, scrying, guard, disposition, encounter resolution | `act2_systems.js` and its helpers |
| Utilities other than telekinesis and lockpicking | telepathy, repair, charm, steal, arcane, strength, sketch |
| Foresight display (Precognition) | The toggle works; the warning marks are not drawn |
| Alex's combat art, Sophetia's light effects | Arts work and are drawn as simple shapes |
| Character actions, paired actions, attachments (`charfx`) | Also what the Animation Workbench previews |
| Room fog, light zones | |

Audio: neither engine has a backend. Audio steps are accepted and silent.

## Defects found in the page

Fixed in both engines (on `main` since 2026-12-26); the recordings were made again.

| Defect | Fix |
|---|---|
| Fifteen solid street props in Level 1 never blocked anyone: their collider had no width | Each has a footprint in `level1_errand.level.json`, sized like its neighbours; a prop without a width can no longer make an empty collider |
| A dash could fire on entering a level | The last direction tap is forgotten when a level starts |
| Two lines in `hospital_awakening` (the lights, the camera) were never shown | They use `start_dialogue`; changed in the generator `layout_hospital_escape.py` |
| Opening plates that are WebP files were named `.png` | 24 files renamed to `.webp` with all references; the bytes are the same |
| **Found while porting Arts:** Shadow Strike and other strikes pushed an enemy to the right always, so facing left it was pulled towards the hero | The push follows the hero's facing |
