# Infrastructure Phase 6: audit (2026-12-08)

Audit before implementation (brief §0). Sources read: `design/infrastructure/studio_tracker.json`, the Phase 3–5 reports,
`ai_context/INDEX.md`, `design/rules/content-format.md`, `design/rules/cinematics.md`, the Book One rules listed below,
`design/gdd/{README,decisions}.md`, PR #16 (branch `design/production-register`, read through `git fetch`), and the
engine functions named below. Tags: **[A]** approved, **[P]** proposal, **[C]** canon.

## 1. Existing systems kept as the foundation (no second implementation)

| System | Where | What Phase 6 reuses |
|---|---|---|
| Dialogue runtime | `regDialogue`, `talkTree`, `enterNode`, `dlgInput` in `engine/prototype/index.code.html` | Studio preview runs these functions on the draft |
| Dialogue format | `shadows2d.dialogue/1`, 107 files, one format (no variants) | Kept as is: no migration. Text mode round-trips all 107 files byte for byte |
| Authored scenes | `scenes/<id>.scene.txt` (template only; the "converter script" the format names did not exist) | `tools/dialoguefx.py scene` is that converter |
| Conditions | `cond()` (12 keys) | Unchanged; Python mirror `tools/narrcore.py` is held to it by conformance vectors run on the engine's own function |
| Effects | `runEffects()` (+ vocabulary `engine/shared/cine_vocabulary.json`, `persistent` per effect) | Preview sandbox reuses the vocabulary's persistence classes |
| State | `S.flags` (no variables; exclusive groups expand to `<group>_<value>`), `S.inv`, `S.marks`, `S.party`, per-character Sanity; saved by `serialize()` / checkpoints | The only narrative state. Quest progress (6B) is stored in namespaced flags like the existing `utility:` keys |
| Flag declarations | `content/flags.json` (flags + exclusive groups; `set_in`, `meaning`) | Stays the one master; the index is derived |
| Events | `shadows2d.event/1`, `evHook` triggers incl. `flag`, `item`, `objective`, `encounter_clear`, `utility` | Quest objectives listen to the same state; no new trigger runtime |
| Cinematic Director | Studio tab, `bridge.js cine*`, preview mode `S.preview` | Dialogue preview extends `S.preview` with a sandbox |
| Objective text | effect `objective` → `S.goal` (text only) | Quest journal text is separate data; `objective` stays |
| Level 3 side quests | Nessa (Technical Difficulties), Kit / Mrs. Venn (Last Mile), sketch (Forgotten Towers): flags + dialogue entries + `add_marks` | The representative quests for 6B (described, not re-implemented) |
| Encounters | room `encounters` (waves, `when`, `manual`, reactions, `on_clear`, `reset_effects`, boss) — `design/rules/enemy-ai.md` | 6B encounter designer edits this format |
| Utilities | `content/utilities/*.utility.json`; prop fields `telekinesis`, `sketch`, `arcane`, `repair`, `strength`, `steal`; NPC `telepathy`, `charm`, `steal`; exit `lockpick` | 6B interaction authoring edits these fields |
| Campaign | `content/campaigns/book_one.campaign.json` (3 levels, `save_version`) | 6C reads it; not rewritten |
| CLI / build | `./shadows`, `tools/build_graph.py` targets, `./shadows test` suites | New commands, targets and suites registered there |
| Studio | module host `window.Studio.register`, `bridge.js` inside the engine closure, `server.py` (local, token, revision-checked atomic writes) | New tabs follow the same pattern |
| AI context | `tools/build_ai_context.py` registries, handoffs | New `registry/narrative.json` |

## 2. Approved mechanics vs drafts

| Document | Status | Phase 6 treatment |
|---|---|---|
| `book-one-quest-items.md` quest framework | **[A rules / P item mappings]** | Implement lifecycle, objective types, key-item cleanup and once-only rewards. Item roster stays planning data |
| `book-one-environmental-interactions.md` | **[A]** (2026-12-06) with the Book One roster restriction (Evan, Alex, Sophetia only) | Interaction authoring exposes only approved utilities; Book Two utilities stay dormant and are flagged |
| `book-one-exploration-rewards.md` | **[A framework / P tuning]** | Discovery tracking and overlay; no reward values |
| `book-one-discovery-placement.md` | **[P]** | Not implemented as content |
| `book-one-dialogue-consequences.md` (local reputation) | **[P]** whole document | Not implemented. Approved pieces that already exist (conditional dialogue, flags, conditional services through conditions) are documented; reputation groups and reactions are a marked extension point (`scope` metadata on flags) |
| `book-one-economy-progression.md` | **[P]** | Not used. No economy values anywhere in Phase 6 |
| Enemy AI / encounter format | implemented (`design/rules/enemy-ai.md`) | Reused as is |
| Story power schedule (GDD §6) | **[A 2026-12-06]**, partly applied to `content/characters/*.char.json` `story_grants` | 6C continuity reads `story_grants` (the applied part) |

## 3. Open author decisions found (not resolved by Phase 6)

1. **PR #16 (production register) is open, not merged.** `design/gdd/production/units.csv` is not on `main`. 6C reads the
   register when it exists and reports its absence; it never invents rows.
2. **Fifteen-hub interleaving** across the three routes: open (PR #16 description, campaign whiteboard).
3. **Mandatory first-hub quests (E1, A1, S1):** open.
4. **Blindfold trial:** G9 [A 2026-12-06] made it Evan's Part 2 gate; PR #16's mapping folds it into E1.q1 [A H2] and also
   lists it as an open question. Treated as open until the register lands.
5. **Rose's lockpick in `level6_infiltration`** (`staff_corridor` exit, flag `l6_service_open`): the approved interaction
   rules restrict Book One utilities to Evan, Alex and Sophetia and ask for such conflicts to be reported, not removed.
   Reported here; content unchanged.
6. **Two currencies (D2):** the engine has one wallet (`S.marks`). Quest rewards and preview state use the existing wallet.
7. **Story power flags not yet set by content** (`power_precognition_evan`, `power_devour_alex`, `power_sketch_evan`,
   `power_time_stop_alex`, `power_chronokinesis_alex`): their scenes are unbuilt. The flag index reports them (warnings).

## 4. Pre-existing test failures (brief §21)

`tests/validator/test_v4_rules.py` "untouched content validates" fails identically on `main` (Phase 5 report); the two
Level 3 probes ("every room composes from a Haven recipe", "existing rooms: no lighting pass") wait for an author
decision. Investigated in 6C (report there).
