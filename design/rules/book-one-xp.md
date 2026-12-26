# Book One: experience (draft, 2026-12-26)

**Status.** The level targets are the author's [A 2026-12-26]: main path about 10 at the end of Act II, 13 at the end of Kantsville, 16 at the end of the
book; side quests or grinding can reach 20 by the end. Every amount below is the engineer's draft [P]. Act II is in the game; Acts III to V are
a plan, because their levels do not exist yet. This replaces the level and XP table in `book-one-economy-progression.md` §1.

## Rules

- The curve is unchanged: level L to L+1 costs 100 + 50 x (L - 1) (`content/rules/mechanics.rules.json`). Level 10 is 2,700 XP in total, 13 is 4,500, 16 is 6,750,
  20 is 10,450.
- XP is paid for a fight that is won and for a quest that is finished, never per kill. Summons, illusions, drills and flashback fights pay nothing, and
  letting someone live pays the same as killing them.
- Quests and story fights pay once. A **patrol** pays every time: one optional fight per region, off the main road, that comes back after the lead has
  returned to the home base (`book-one-checkpoints-rest-and-defeat.md`: leaving an area brings its ordinary enemies back).
- Avoiding an optional fight on the main road by stealth costs no XP: such fights carry none.
- The start of each region still lifts a lead to a floor, but the floor never exceeds what the main path has already paid. It only helps a save that
  skipped something.
- Each lead earns only on their own road. Everyone who is available in the party gets the full amount (`stats.md`).

## Act II (in the game; amounts in `tools/act2/xp.py`)

| Stretch | Evan and Alex: main path | Sophetia: main path | One side quest | One patrol |
|---|---:|---:|---:|---:|
| Prelude | 750 (level 3 to 6) | 600 (2 to 5) | | |
| Region 1 | 280 | 300 | 60 | 30 |
| Region 2 | 310 | 350 | 80 | 35 |
| Region 3 | 340 | 400 | 100 | 40 |
| Region 4 | 370 | 450 | 120 | 45 |
| Region 5 | 400 | 500 | 140 | 50 |
| Regions together | 1,700 (6 to 10) | 2,000 (5 to 10) | | |

All side quests of the act add 1,420 (Evan, 16 quests), 1,800 (Alex, 19) and 1,540 (Sophetia, 16), so a lead who does everything ends Act II at about
level 12.4, 13.0 and 12.6.

## Acts III to V (plan)

| Act | Main path | XP per lead | One patrol |
|---|---|---:|---:|
| III Kantsville | 10 to 13 | 1,800 | 60 |
| IV Pursuit | 13 to about 14.5 | 1,075 | 70 |
| V Gate | about 14.5 to 16 | 1,175 | 80 |

- Kantsville divides evenly over a lead's own units: about 300 each for Evan and Alex (six each), 360 for Sophetia (five).
- Alex has one playable stretch in Act IV and Sophetia none. They earn while they are in the party; whatever is missing comes from the catch-up at
  the start of their next stretch (GDD G6).

## Where a player ends up

| | Evan | Alex | Sophetia at the end of Kantsville |
|---|---:|---:|---:|
| Main path only | 16 | 16 | 13 |
| Plus every Act II side quest | 17.6 | 18.0 | 15.1 |
| Plus every side quest of Acts III to V | 20 | 20 | 16.2 |

The side quests of Acts III to V were approved on 2026-12-26: list and draft amounts in [acts3-5_side_quests.md](../gdd/acts3-5_side_quests.md). They give Evan exactly the
2,280 XP he is missing and Alex 430 more than his 1,900. Patrols are for players who skip some. Sophetia goes on earning in Acts IV and V while she is in the party.

## Checks

`tests/regression/act2_campaign.js`: the main road alone ends at exactly level 10 for all three leads; every region's side quests add XP; every patrol pays, stays
beaten on the same outing and is back after a return to base. Not tested: how the fights feel at these levels. Enemy numbers are still placeholders.
