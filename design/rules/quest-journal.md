# Quest journal (Phase 7A)

The player-facing journal is a **view of quest state** (`QuestFX.journal()` in `engine/shared/questfx.js`): it reads
the `quest:<id>:*` flags and the quest masters, and keeps no progression of its own.

## Where

- Game menu tab **Journal** (between Inventory and Powers; `I` / `Tab` / `Esc`, ←/→ tabs, ↑/↓ select, `E` / pad
  confirm tracks or untracks, `J` / pad alternate archives a finished quest). A badge marks quests changed since last read.
- HUD tracker under the minimap: the tracked quest's title and up to three open objectives (optional ones dimmed),
  "Ready to turn in" when it is. Hidden in cinematics and while the menu is open.
- Objective notifications: completing (or failing) an objective of the tracked quest shows a toast; quest start /
  completion / failure toasts are unchanged (`notify: false` quests stay silent).

## What is shown

Sections Active (grouped by hub, `scope.hub`), Completed, Failed, Archived. Each row: title, Main / Optional
(`mandatory` or `category: main`), the lead for character-specific quests. Detail panel: description (`journal.summary`,
or `journal.completed` / `journal.failed` when finished), the current stage title, objectives with done / open marks
and "(optional)", quest items being carried, and archived evidence records.

## What is never shown (no spoilers)

- Quests not yet started (available or unavailable): undiscovered.
- Quests whose `lead` is not in the story party: other routes never leak.
- Objectives of later stages; objectives marked `"hidden": true` until they complete; objectives still waiting on
  `requires`; alternatives a choice closed.
- On finished quests, objectives that were never done.

## State

Tracking and "read" marks are UI preferences in `S.seen` (`questTrack`, `jr:<quest>`), saved with the game; they never
affect progression. Archiving uses the existing `{"quest": {"archive": id}}` transition. Saves, checkpoints, character
switches and hand-overs need nothing extra: the journal is recomputed from the flags each time.

## Style

Restrained: the existing menu palette (deep plum panel, brass rule, ember accent), Oswald headings, a thin double brass
rule under the quest title as the only Art Deco touch, ◆ / ◇ objective marks. No new artwork.
