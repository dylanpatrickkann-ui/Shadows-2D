# Content pipeline: ChatGPT → engine

Level design, dialogue and art direction are handled in ChatGPT. It works from the "shadows2d-gpt-pack" (schemas, guides, registry, validator, examples), and its output is loaded by the engine as-is.

## Formats (v1)
- `*.level.json` (`shadows2d.level/1`): rooms with size, a floor band (top/bottom y), named spawns, background layers, props, npcs, exits (with `locked_if`), triggers, encounters (waves of `enemy_type` at positions, `lock_room`), and hazards. Player block: party, start room/spawn, marks, status, disabled abilities.
- `*.dialogue.json` (`shadows2d.dialogue/1`): a node graph. `entry` rules (first match wins), nodes with a speaker, 1–3 lines, and either `choices` or `next`. `@end` closes the conversation. Wrong answers just end it, and the player retries by talking again.
- `*.artreq.json` (`shadows2d.artreq/1`): a sheet manifest giving grid, background, rows→anims (characters) or items in reading order (boards), plus the prompt.
- Shared single-key **conditions**: flag, not_flag, has_item, not_item, marks_gte, marks_lt, sanity_lte, in_party, all, any, not.
- Shared single-key **effects**: set_flag, clear_flag, give_item, take_item, add_marks, sanity, bark, anim, unlock_exit, start_dialogue, start_encounter, end_level, checkpoint, `todo` (a request for a new effect).

## Conventions
- Room-local pixels, origin at top-left. x is horizontal, y is floor depth (bigger means nearer the camera), z is height. Positions are feet. 1 unit = 32 px.
- New sprite frames are named `todo_*`. NPCs without sprites yet are red_cap_guy, cup_girl and bucket_hat_guy.
- ChatGPT doesn't set combat stats. New enemies arrive as behavior descriptions in `notes`.
- The `narrator` speaker is for stage directions.

## When the engine changes
Update the schema generator and `registry.json` in the pack, re-run `validate.py` on the examples, and send ChatGPT the new pack.
