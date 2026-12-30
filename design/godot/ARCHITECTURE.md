# Godot runtime: modules, and decisions that affect future content

## Who does what (`engine/godot/runtime/`)

| Module | Holds | Depends on the game? |
|---|---|---|
| `quests.gd`, `encounters.gd` | Rules of quests and of which encounters are over. State only in story flags | No: they see it through `story_host.gd` |
| `statuses.gd`, `factions.gd` | Rules of status effects and of who is whose enemy. Definitions are data | No |
| `followers.gd`, `routes.gd` | Rules of people who walk with the hero, and of the three leads who each keep their own place and pockets | No |
| `ailments.gd` | Statuses on the hero and enemies; the one place where damage to an enemy is adjusted | Yes |
| `allegiance.gd` | Dispositions, targets, hits meant for someone else | Yes |
| `terrain.gd` | What a room does to whoever stands in it: ward fields, Mist, traps, breakables, pressure plates | Yes |
| `watchers.gd` | People who watch a room, and restraining one of them | Yes |
| `utilities.gd` | The utility key: telekinesis, strength, theft, sketch sites, looking at things; decides which utility applies | Yes |
| `popups.gd` | What stops the world: telepathy, charm, repair and glyph puzzles, scrying, memories | Yes |
| `senses.gd` | Mind sweep, trails, the bearing toward another room | Yes |
| `foresight.gd` | Precognition, noticing evades, deflecting, drills | Yes |
| `charfx.gd` | What a costume can show: animations, actions, portraits, held objects, actions two people share | No |
| `wardrobe.gd` | Who wears, holds and does what; temporary looks of a cinematic; what a save keeps of it | Yes |
| `effects.gd` | Drawn effects with a life of their own (sheet pieces with clock, fades, anchor); no effect on the fight | Reads it only |
| `tackle.gd` | Ships as one moving body (`vessels`), ropes with weight and slack (`rigging`), people hanging from a rope; no effect on the fight | Reads it only |
| `rigs.gd` | Modular people: joints and motions from `content/rigs/`, feet kept on the ground (`view/puppet.gd` draws them) | No |
| `audio.gd` | What should be heard now: moments of the game, cues of scenes, a room's music and ambience (`view/speaker.gd` plays it) | Reads it only |
| `alex_moves.gd` | Alex's combat drawings over the phases of the fight, from `content/presentation/alex_combat_art.json`; the beat in which he falls | Yes |
| `company.gd` | Followers, ally actions, switching between routes, level catch-up | Yes |
| `objectives.gd` | What ends an encounter; investigations | Yes |
| `talents.gd` | The talent trees of the menu: shape, what shows, learning a node | Yes |
| `combat.gd` | Numbers, combo, waves, the enemy state machine and its basic vocabulary | Yes |
| `ai_more.gd` | The rest of the enemy vocabulary (guard, vanish, support, flight, false images...) | Yes |
| `arts.gd` | Magick: deliveries, fields, shots, barriers | Yes |

The seven rule modules are ports of the page's pure modules (`engine/shared/*fx.js`) and pass the same checks (`tests/rules.gd`).

## Adding content

- **An enemy archetype is data.** `content/enemies/<id>.enemy.json` composes modules of `content/ai/`. All 84 archetypes with AI run on the same code;
  the test suite records a new one automatically (`oracle.py arenas foes`). Code is needed only for a new *word* (a movement, condition or action): one entry
  in `ai_more.gd`, its name in `support.gd`.
- **Looks are separate from behaviour.** `render.kind` picks the view: `sprite` (atlas), `drone`, or a code-drawn `figure`, `brute`, `beast`, `bird`, `orb`.
  A modular rig is one more kind with its own view file, fed by the same state (`st`, `ph`, `atk_id`, `st_t`); no behaviour file changes.
- **Procedural magick** stays code-drawn from an Art's delivery and state (`view/arts_view.gd`); statuses, barriers and false images are drawn the same way.
  Sophetia's light is geometry too (`view/light_magic.gd`). Effects made of sheet pieces go through `effects.gd`: any kit frame, by name.
- **Combat drawings for another hero** are data plus one switch: a file like `alex_combat_art.json` and a packed sheet. `alex_moves.gd` is written for Alex
  alone, as on the page; it takes a hero's name instead when a second set of drawings exists.
- **A light zone** (`lighting.zones`: take colour, darken, tint, veil) works in any room, up to eight at once.
- **A room system** reads its own room field and is switched off when the field is absent. A new kind of trap is data (`kind` picks only its colour); its
  numbers are in the Studio's Tuning tab under "Rooms".

## Decisions (author, 2026-12-28)

| Question | Decision | Where |
|---|---|---|
| Stat curve for enemies | None: the author tunes each enemy by hand | Studio tab "Tuning", `tools/tuning.py` |
| Where an enemy's faction lives | In its own file; open to change by character and circumstances | `faction` in the enemy file or on a spawn: a name, or `{default, rules}` (`design/rules/act2-systems.md`) |
| Statuses and saves | They wear off after their time, which persists through saves | `ailments.gd` `held()`, `a2HeldStatuses()` on the page |
| Journal | Yes | Menu tab "Quests" in both engines (`design/rules/menu.md`) |
| Quests outside their hub | They don't run or show; flags stay | `design/rules/narrative.md` "Hubs" |
