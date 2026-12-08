# Brief — <Title>

**Status: [P] brief, <YYYY-MM-DD>.** Unit `<unit_id>` in the [production register](units.csv) (copy this file to
`design/gdd/briefs/<working_label>.md`). Chapter <N> [C], pp. <…>. Design source: `<design_doc>` §<section>.
Canon digest: `design/adaptation/chapters/<act file>.md` §<…>. Working id: *<working_label>*.

Sections follow the roadmap's level brief format (`design/book_one_campaign_roadmap.md`, "Level brief format").
Tag every beat [C] canon, [A] approved adaptation (doc, date) or [P] proposal. No combat numbers here.

## 1. Canon anchor, entry and exit state
- Entry: <where the previous unit leaves the story; which unit precedes it in the register>.
- Exit: <story state on leaving; next unit>.
- Flags: <existing flags read; new flags set, marked [P]>.
- Hub units: is this unit the region's boss or point of no return? Departure warning text and what closes.

## 2. Party and powers
- Controlled lead, companions present, ally actions (E7) available.
- Powers enabled and disabled (check the story power schedule, GDD §6, and reveal gates).

## 3. Objectives, rooms and sequence

| Step | Beat | Player | Notes |
|---|---|---|---|
| 1 | | | |

Optional routes and rewards (descriptive until balanced).

## 4. Teaching focus
The one thing this unit teaches or tests; mentor lines and perception triggers.

## 5. Encounters
Factions and target eligibility (warlocks and the Mist; Imperials and Sophetia), story overrides, the boss and its
resolution type (defeat, survive, drive off, scripted loss, restrain), counterplay and retry behaviour.

## 6. Requirements
- Dialogue and cinematics (verbatim lines to keep, with page numbers).
- Art (reuse first: list existing sheets, rooms and props; then new requests).
- Engine support missing (E# from `design/adaptation/engine_roadmap.md`). Copy these into the register's `blockers`.

## 7. Acceptance tests
- Mandatory objectives reachable with the powers available here; optional content not required.
- Transitions preserve state; boss gates cannot be bypassed; scripted defeats do not end the game.
- Companion beats required by the route-wide requirements (hub outline) appear on the mandatory path.
- No softlocks from build choices.
