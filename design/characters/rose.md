# Rose (`rose`)

**Role:** playable (first playable in Level 6: Infiltration); captain of the Blue Rose
**First appears:** `interlude_01_blue_rose` (cinematic), then `level6_infiltration`
**Speaker id:** `rose` (thoughts: `rose_thought`, "Rose (thinking)")

## Canonical visual reference (character art lifecycle §1)

The approved images are the authority; this page only points at them and records what was checked.

| What | Path | Status |
|---|---|---|
| Base sprite sheet, hatless (Bible) | `art/source/2026-11-28_rose_base_hatless_v1.png` (Git blob `c1927a5`, sha256 in `art/character_art_registry.json`) | design approved; visually inspected 2026-11-29 |
| Portrait board | `art/reference/rose_portraits_v1.png` (Git blob `d45e4b8`) | design approved; visually inspected 2026-11-29 |
| Supplemental boards (stealth, Lockpick, interlude, investigation) | `art/source/rose_blue_rose/rose/` (+ `PROVENANCE.json`) | source design approved 2026-11-29; frames pending author review |
| Handoff reference copies | `art/reference/rose_blue_rose_reference_copies/` | traceability only: recompressed/resized copies of the two Git originals, never extracted from |

Distinguishing features to keep in every new piece (as drawn on the Bible, not from board captions): warm skin, long
wavy dark hair worn loose, gold hoop earrings, red long coat with gold trim and epaulette cord, cream/white shirt,
dark fitted trousers, tall brown boots, belt. **No cap** in the base look (the cap in the board caption and the "with cap"
portrait are not the default). Board captions (roles, "Powers", archetype, outfit list) are not canon.

Runtime: `art/atlases/prototype/rose_atlas.png` (`atlas_meta.json` → `rose`), cut by
`python tools/cut_character_sheet.py art/requests/rose_sheet.json`. 67 engine px standing (Alex 66, Evan 68), 112 px
cells, feet x56 y108, right-facing. Portrait crops (library only): `art/sheets/rose/portraits/`.
Coverage, deferred rows and visual debt: `art/character_art_registry.json` (records `rose_*`).

## Personality and voice
Controlled, dry, decisive; protective of her people (refuses to risk a team). Lines are the author's (interlude) or
marked as proposals (Level 6). Samples from the author's excerpt:
- "One or two might get by. A team? No. We'll all get ourselves killed."
- "Of course. Take care of yourself."

## Story
Works with Durran (remote contact, voice only so far). After the study she plans to go into the hospital alone with one
staff pass, reach the record rooms and gather evidence about the ichor study and the Project. Those are her intentions;
the mission's outcome is not designed.

## Gameplay data (do not change here)
`content/characters/rose.char.json`: engineer, no resource, utility `lockpick`, trees Firearms / Stealth / Blades. Level 6
disables all of her offensive input for the level only; her stats, trees and utility are unchanged.
