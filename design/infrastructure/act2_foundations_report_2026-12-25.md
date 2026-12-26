# Act II gameplay foundations: implementation and coverage report

2026-12-25. Branch `feature/act2-gameplay-foundations`, on top of `engine/act2-performance` (PR #44), itself on
`feature/act1-campaign-vertical-slice` (PR #43). Merge order: #43, #44, this. Rules reference: `design/rules/act2-systems.md`.

## 1. Result

The reusable systems asked for exist as data-driven rules, each with a test arena: 28 arenas in one level, not story. Act I plays as
before. What this is **not**: story content, the named Act II bosses, final art, sound, or approved balance.

## 2. Audit: what was already there

| Area | Found | Done |
|---|---|---|
| Precognition, Chronokinesis, Shadow Step, Devour, Time Stop, Sketch, Sophetia's six light Arts | Abilities, costs and grants working | Kept. Extended (section 3) |
| Enemy AI (modules, phases, guard, vanish, disposition) | Working | Extended with 11 modules, 3 moves, 11 conditions, 12 actions |
| Telepathy, telekinesis, sketch utilities | Working. **Bug: `sketch` was never copied from level data, so no authored Sketch site could work** | Fixed and extended |
| Followers, escort/protect quests, encounter persistence | Finished on `phase7a-runtime`, never merged | Brought over with their tests |
| Dollars/crowns wallets, journal screen (`phase7a-runtime`), 7B, 7C | Unmerged | Left there: your decision |
| Fang's Point companion (`follow` on an NPC) | Working, staged | Left as is; new work uses `follower` |
| Status effects | Approved document, almost no runtime | Built from the document |
| Factions, wards, Mist, hazards, stealth, objectives, scrying, routes | Absent | Built |

## 3. Coverage

"Built" = works and is checked in an arena. "Partial" says what is missing.

| Request | State | Notes |
|---|---|---|
| **Evan** Precognition: telegraphs, dodges, parries, environment | Built | Reveals only, never dodges for him. Areas and paths still need the Foresight Art |
| Shadow and reality-sketch abilities | Built | Sketch stays locked to its Act III grant |
| Telepathy, memory dive | Built | Placeholder text only |
| Rainoc's training and sparring | Partial | Reusable drills, trainer and spar rules. Rainoc himself, his lines and art are not made |
| **Alex** Chronokinesis, Shadow Step | Built | Existing abilities; now also govern hazards and new enemies |
| Devour, progression, consequences | Built | Marks and Sanity costs unchanged; scripted first use added. Memory flashes are a GDD proposal, opt-in |
| Mind sweep, tracking | Built | |
| Stealth, non-lethal restraint | Built | Restraint cannot kill |
| Rose follower and ally action | Built | Shot waits for `ally_rose_armed`; no story content sets it yet |
| **Sophetia** attacks, wards, beams, areas | Built | Existing six Arts |
| Investigation, scrying | Built | Mercury device locked to its Act III flag |
| Support, protection, refugee escort | Built | Visible threat meter and retry; nobody dies |
| Procedural vector light | Built | No image files |
| **Shared** factions, dynamic hostility | Built | Enemies opt in with one module; existing enemies are unchanged |
| Followers | Built | |
| Chain wards, suppression | Built | |
| Mist, warlock interactions | Built | Visual is temporary: flat overlapping shapes |
| Flyers, ranged, shields, casters, multi-phase bosses | Built | As fixtures; named bosses are not made |
| Traps, interactive combat objects | Built | |
| Status effects | Partial | Well Fed and Caffeinated need the item runtime |
| Reusable AI components | Built | |
| Objectives other than killing | Built | survive, protect, escort, escape, investigate, spar |
| Three campaigns, persistent state | Built | Shown with a fixture; the real hubs don't exist yet |

## 4. Placeholders

- Enemies `test_*` (Inquisitor, Warhawk, battlemage, captain, tutor, shade, rider, beast, dummy): stand-in looks and test numbers.
- Barrels, levers and similar: labelled dashed boxes. Mist: temporary drawing. Memory text: marked PLACEHOLDER, `canon: false`.
- Arena scenery and most soldiers use approved Imperial, settlement and wilderness art.

## 5. Tests on the final build

| Suite | Result |
|---|---|
| Engine regression, all suites | Pass. 94 baseline values, 0 unexpected differences, 0 page errors |
| Act II systems (`act2_systems.js`) | 160 of 160 |
| Act II bot playthrough, ordinary inputs | 18 of 18 arenas with a fight or an objective |
| Act II pure modules | 59 of 59 |
| Act I end to end by keyboard, with 55 save-and-resume interruptions | Pass |
| Performance budgets and leaks | Pass |
| Cross-system integration (Phase 6D) | 73 of 73. Two checks failed in an earlier run made while files were being edited; one of them also failed once on the untouched base, so that suite can be flaky |
| Validation, validator rules, quests, narrative, campaign, AI context, gallery, editor server | Pass |
| Quest, campaign, room, dialogue, cinematic and animation editors | Pass |
| Production pipeline | 3 of 33 fail, the same 3 as on the base: this lean checkout has no source art |
| Studio editor | 45 checks pass, then the browser page crashes, exactly as on the base |
| Room renderer, fog | **Could not run**: out of memory (8 GB), also on the base. Run them in CI |

The Act I end-to-end and performance runs came before the last documentation edits; no game code changed after them.

The bot run found one real fault, now fixed: knocking out the trainer during the blindfold drill left the player blindfolded in a locked
room. Drill encounters must now name a trainer, who cannot be knocked out; the validator enforces it.

**Not tested:** play by a person, a phone, a physical gamepad. The bot shows arenas can be finished, not that they are fun or fair:
it needed no retries at level 1, so the test numbers are probably too easy.

## 6. Known limits

- No touch buttons for the two new actions, ally (R) and mind sweep (V). Gamepad: right and left stick click.
- Status effects are not saved (a reload clears them), as the approved document says.
- Crowd conspicuousness, audio and the transmutation effect for Mist are not built.
- The "0 marks" label overlaps Sophetia's mana bar. This was there before.

## 7. Decisions for the author

1. A1: can players move freely between the five hubs, or in tiers? Both work.
2. Does the Mist harm warlocks? The canon note says no, the environment rules suggest yes. Set to no.
3. Do Chain wards hurt Beyond creatures? Set to no.
4. Can Alex Devour constructs? Still open, untouched.
5. Keep the Devour memory flashes?
6. Merge the 7A wallets and journal, and 7B/7C?
7. All numbers.
