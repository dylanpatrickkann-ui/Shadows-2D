# Haven morning: the playable part of the opening (2026-12-19)

Level `haven_morning` (engine key `morning`). Generator: `tools/layout_haven_morning.py`. Art: package `haven_opening_2026_12_19`
(twelve images, all approved by the author; originals byte-identical in `art/source/haven_opening_2026_12_19/`).

## Flow
`opening` (Elysium, fall, hall, Haven, the Project) → **`haven_morning`** → `opening` again from `op_alarm` → `prologue_party`.

| Room | What happens |
|---|---|
| `hm_wake`, `hm_phone` | Stills. Slow push, breathing lamp and aether tube, dust; runtime phone UI (Dad's reminder, then a message to Alex) |
| `evan_bedroom` → `brewer_living` → `brewer_hallway` | Movement, look-at spots, doors. No fighting indoors |
| `haven_promenade` → `haven_row` | Civilians; checkpoint at the street door |
| `haven_commercial` | Two toughs and a civilian: the combat tutorial, the aftermath, then the corner (Alex / park / service street / stay) |
| `haven_park`, `haven_service` | Optional. No timer, no fights. The park also leads to Alex's |

- All thirteen opening shots still play once, in order. Skipping a history shot now lands on this section instead of the party;
  skipping a present-day shot still goes to the party.
- `opening.level.json` `player.entry_from` names the shot a level hands back to. Nothing carries over in either direction.
- Pre-Awakening: `powers` disabled, no Sanity bar, no story grants, no XP or marks.

## The fight
1. The leader only crowds Evan until he has been hit three times (or 9 s pass): **attack, combo**.
2. He squares up and commits to a 0.85 s wind-up lunge that can't be staggered: **dodge**.
3. After his first swing and at about half health, the second tough joins from the far side: **positioning**.
At 0 HP a tough gives up (winded, hands up, backing away) and runs. He is never dead, gives no kill credit and can't be hit again. A knockout restarts the
fight at full health without the talk. Numbers (`haven_tough`, `street_tough`) are DRAFT.

## Engine additions (all opt-in)
- Enemy `"defeat": {"state", "text"}`, AI action `leave`, events `yield` / `ally_yielded` (`design/rules/enemy-ai.md`).
- Level `player.entry_from`, `show_goal`, `knockout_text`; bark `{key:attack}` and `"now": true`; phone `"frame"`
  (`design/rules/content-format.md`).
- Fix: a fresh hand-over now really opens from black (it was read after the reset; also affects opening → prologue).

## Art import
- The manifest's lower-row slices were shortened 512 → 480 px (matte residue below the feet overflowed the cell) and
  `despill_edge: 3` removes a purple fringe. No image was changed.
- Plates are drawn whole from the originals: interiors at zoom 3, streets at zoom 1.5, uniform scale, floor depth from each plate's
  own wall/kerb line. Measured door heights are 76–94 px against Evan's 68.
- Decoded art per room: stills 19 MB, interiors 6 MB, streets 61–87 MB (budget 256 MB). Nothing new loads at boot.

## Missing art
- Audio: none staged (the prototype has no audio bus).

## Street toughs (2026-12-21)
Package `haven_ruffians_2026_12_21`: eight approved boards, 68 frames, originals byte-identical in `art/source/haven_ruffians_2026_12_21/`.
- **Who:** spawn `hm_leader` draws `haven_tough_a`, `hm_second` draws `haven_tough_b`. Both are still the one enemy `haven_tough`.
- **Talk:** the leader holds out a hand on "Bag. Now.", then points Evan away on "Keep walking." while the second sneers.
- **Attacks:** jab tell 0-1, strike 2, recover 3; shoulder charge tell 0-1, dash 2-3, recover 4. The AI's own phase timing drives them.
- **Beaten:** winded, hands up, backs away facing Evan, then turns and runs. The old 1.1 s stop is now 0.55 s still + 0.55 s stepping back
  (about 33 px). HP, damage, attack timing, flags, rewards and the escape anchor are unchanged.
- **Registration:** centring each frame on its feet moved the torso by up to 28 px between run frames. Per-frame `dx` in
  `art/requests/haven_ruffians_2026_12_21.board_atlas.json` keeps it on one line (walk, run, charge). No pixel, crop or scale was changed.
- **Memory:** 2.3 MB file, 52 MiB decoded while this level is loaded, nothing at boot, released afterwards. The fight room needs 105 MiB
  of the 244 MiB budget.
- **Colour (author, 2026-12-21):** the denim, the bomber and the second's tee lean plum in the approved boards (the handoff text says
  charcoal-blue and slate). Accepted as drawn; no regrade.
- **Reuse:** `design/bestiary/HAVEN_CRIMINAL_CAST.md`.

## Author decisions
1. All new lines and both text threads are PROPOSED. README's "You up yet?" to Alex became "heading over in a bit", because the next
   scene already has Evan text "You awake?" at 07:01.
2. The 07:01 phone close-up shows only its own two messages, not the 06:25 one. Left untouched.
3. "Dad's already gone" (living room) explains why Chuck texts; confirm or cut.
4. Evan has no bag here, but carries one in the approved "Evan waits" plate.
5. Skip behaviour for the history shots (above).

## Tests
`tests/regression/haven_morning.js` (50 checks) plays New game → party with real inputs. `cinematic.js` and
`cinematic_transitions.js` were updated for the new hand-over (eleven in-reel transitions instead of twelve).
