# Godot runtime: modules, and decisions that affect future content

## Who does what (`engine/godot/runtime/`)

| Module | Holds | Depends on the game? |
|---|---|---|
| `quests.gd`, `encounters.gd` | Rules of quests and of which encounters are over. State only in story flags | No: they see it through `story_host.gd` |
| `statuses.gd`, `factions.gd` | Rules of status effects and of who is whose enemy. Definitions are data | No |
| `ailments.gd` | Statuses on the hero and enemies; the one place where damage to an enemy is adjusted | Yes |
| `allegiance.gd` | Dispositions, targets, hits meant for someone else | Yes |
| `objectives.gd` | What ends an encounter; investigations | Yes |
| `combat.gd` | Numbers, combo, waves, the enemy state machine and its basic vocabulary | Yes |
| `ai_more.gd` | The rest of the enemy vocabulary (guard, vanish, support, flight, false images...) | Yes |
| `arts.gd` | Magick: deliveries, fields, shots, barriers | Yes |

The four rule modules are ports of the page's pure modules (`engine/shared/*fx.js`) and pass the same checks (`tests/rules.gd`).

## Adding content

- **An enemy archetype is data.** `content/enemies/<id>.enemy.json` composes modules of `content/ai/`. All 84 archetypes with AI run on the same code;
  the test suite records a new one automatically (`oracle.py arenas foes`). Code is needed only for a new *word* (a movement, condition or action): one entry
  in `ai_more.gd`, its name in `support.gd`.
- **Looks are separate from behaviour.** `render.kind` picks the view: `sprite` (atlas), `drone`, or a code-drawn `figure`, `brute`, `beast`, `bird`, `orb`.
  A modular rig is one more kind with its own view file, fed by the same state (`st`, `ph`, `atk_id`, `st_t`); no behaviour file changes.
- **Procedural magick** stays code-drawn from an Art's delivery and state (`view/arts_view.gd`); statuses, barriers and false images are drawn the same way.
- **A room system** reads its own room field and is switched off when the field is absent.

## Decisions for the author

| # | Question | Why it matters | Current behaviour (as on the page) |
|---|---|---|---|
| D1 | Which stat curve do enemies follow? | `design/rules/stats.md` has none, so every enemy number is a draft typed by hand. With 180 archetypes, retuning one level band means editing each file. A curve (level band × role) with per-enemy multipliers would make it one table | Fixed numbers per file; the Tuning tab edits them one enemy at a time |
| D2 | Where does an enemy's faction live? | `factions.factions.json` has a central list; 35 archetypes are not in it and count as neutral if they ever use the shared table. An enemy file may also say `"faction"` itself | Both work. Recommended for new archetypes: in the enemy's own file |
| D3 | Do statuses survive a save? | Long ones (Intoxicated 60 s, Hangover 90 s) disappear on loading | Never saved |
| D4 | Is there a journal screen? | 92 quests run; the player only sees toasts and the goal line | None in either engine |
| D5 | Do quests run outside their level? | Every quest listens everywhere. A check of all 92 takes 1.3 to 2.3 ms, five times a second, on the test machine; fine now, worth limiting to the current level's quests if the count grows several times | All quests, always |
