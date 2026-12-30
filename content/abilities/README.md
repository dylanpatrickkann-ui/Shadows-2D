# Abilities
One file per ability or modifier: `python tools/new.py ability <id>`. Place each id in a tree's `nodes`
(`content/trees/`). Formats and status rules: `design/rules/content-format.md`.

Current (mechanics v4): `shadow_strike` (shared Shadow base), `shadow_claw` (Alex) and `shadow_blade` (Evan) modifiers,
`devour` (Alex) and `precognition` (Evan) Eldritch toggles. Effects are locked; every number is draft or a placeholder.
Warlock powers stay locked until the Haven awakening flags are set.

## Giving a character a talent tree
The menu's Talents tab draws whatever is here (`design/rules/menu.md` "Talents"); no code names a character.
1. One file per node, `owner` the character, `tree_family` the tree's `family`. `prerequisites` are the lines of the tree.
2. Bought with a level-up: `"acquisition": "art_choice"`, `"unlock": {"story_flag": null, "art": true}`. Given by the story:
   `"acquisition": "grant"`, `"art": false`, and an entry in the character's `story_grants`.
3. An upgrade is `"kind": "modifier"` with `modifies`, and is listed in the base ability's `modifiers`.
4. Add the ids to `nodes` in `content/trees/<tree>.tree.json`; their order is the order of the branches.
5. `python tools/validate.py`, `python tools/build_registry.py`, `python tests/godot/test_godot.py`.

Each tree needs a root that the story gives (a `grant`): a tree in which nothing is known stays sealed.
