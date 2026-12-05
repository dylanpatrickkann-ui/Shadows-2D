# Book One adaptation plan — start here

Pre-production documentation for adapting *City of Shadows*, Book One (manuscript "Publish Cut 2", 214 pp., 26 chapters) into Shadows 2D. Written 2026-12-05 from a complete read of the manuscript and a survey of this repository at `main` e924b4b.

This folder is the reference future agents should consult **instead of rereading the manuscript** for routine work. Go back to the manuscript only for verbatim dialogue, or when a doc here says a detail needs checking.

**Status: planning only.** No level, dialogue, flag, enemy or engine data was created or changed. Everything marked **[P]** below is a proposal awaiting author approval.

## Sources and authority
Manuscript (Book One canon) → author decisions for game adaptations → the **author's adaptation bible** (supplied 2026-12-05; developer-only saga knowledge; **not committed** to this public repo, so ask the author) → the sequel outline (not yet supplied). Conflicts go in [decision_log.md](decision_log.md). Author-bible direction is tagged **[A-AB]**.

## Canon tiers (used in every doc in this folder)

| Tag | Meaning | Authority |
|---|---|---|
| **[C]** | Manuscript canon. Cited by chapter (`Ch7`). | The author's novel. Never contradict without explicit author approval. |
| **[A]** | Previously approved game adaptation. Cited by repo doc and date. | Author decisions recorded in `design/` (roadmap, boss tracker, general design notes, level designs). |
| **[P]** | Proposal made in this plan. | None until the author approves. Do not implement as canon. |
| **[?]** | Open question, conflict, or manuscript inconsistency. | Needs an author decision. Listed centrally in [fidelity.md](fidelity.md#decisions-needed). |

When [A] and [C] disagree, the [A] decision stands for the game, but the doc records the deviation so later work does not "correct" it by accident, and so the author can revisit it.

When two [A] documents disagree, the later one is assumed to win, but the conflict is still flagged. The main case is the 2026-12-02 decision that **Evan, Alex and Sophetia are the only playable leads** (`design/general_design_notes.md`). It supersedes parts of the 2026-11-28 roadmap and boss tracker, which assume eight playable characters, Rose recruitment, and so on.

## Documents

| Doc | Use it for |
|---|---|
| [bible/characters.md](bible/characters.md) | Who everyone is: canonical appearance, voice, arc, relationships, continuity flags. |
| [bible/world.md](bible/world.md) | Haven, the Empire, geography, history, factions, technology, everyday details. |
| [bible/magick.md](bible/magick.md) | Aether, warlocks, the red star, Awakening, ichor, the Beyond, the Mist, Gates, the Chain, wizards, and each power's first canonical appearance. |
| [bible/themes_imagery.md](bible/themes_imagery.md) | Themes, recurring imagery, horror escalation, and the foreshadowing ledger with each setup and its payoff. |
| [bible/continuity.md](bible/continuity.md) | Timeline, open threads at the end of Book One, and manuscript inconsistencies to resolve. |
| [chapter_index.md](chapter_index.md) | One-page map: chapter → PDF pages → POV → acts and levels (existing and proposed). |
| [chapters/](chapters/) | Chapter-by-chapter adaptation plan, one file per act. |
| [audit.md](audit.md) | Implemented game vs manuscript: strengths, inaccuracies, missing material, adaptations to keep. |
| [asset_inventory.md](asset_inventory.md) | Every art requirement for Book One against the existing registry: existing, reusable, variant, missing, procedural. |
| [engine_roadmap.md](engine_roadmap.md) | Recurring gameplay and cinematic needs, and the reusable systems recommended to meet them. |
| [production_roadmap.md](production_roadmap.md) | Milestones, Haven slice first, dependencies, risks, reuse. |
| [fidelity.md](fidelity.md) | Fidelity rules, gated reveals for powers and horror, list of decisions needed. |
| [decision_log.md](decision_log.md) | Author approvals, contradictions, assumptions. Start here for anything the author has decided since the first pass. |

## How to use this when building a level

1. Find the chapter in [chapter_index.md](chapter_index.md), then read its section in `chapters/`.
2. Check every name, costume and power against `bible/` before writing dialogue or requesting art.
3. Check [fidelity.md](fidelity.md) for the reveal gates: what the player may know, see or use at that point.
4. Check [asset_inventory.md](asset_inventory.md) before requesting art. Reuse is the default.
5. Write the level brief in `content/levels/<id>/brief.md` per `design/book_one_campaign_roadmap.md` §"Level brief format", citing the [C]/[A]/[P] tags for each beat.

## Maintenance

- When the author approves a [P] item, change its tag to [A] here and record the decision in the relevant `design/` doc with the date. Do not delete the history.
- When a level ships, update its row in `chapter_index.md` and the matching audit entry.
- Manuscript quotations here are short and only for lines that must be kept verbatim. Take longer dialogue from the manuscript itself.
- The repository is public. These docs contain full-plot spoilers for an unpublished novel. Moving them to a private location is an author decision.
