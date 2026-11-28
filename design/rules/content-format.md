# Content format (summary)

Full schemas live in the gpt-pack (`shadows2d.level/1`, `shadows2d.dialogue/1`, `shadows2d.artreq/1`).
This page is the short version to keep beside you.

## Coordinates
Room-local pixels, origin top-left. x horizontal, y floor depth (bigger = nearer camera), z height.
Positions are feet. 1 unit = 32 px. Floor band in JSON: y 190–340.

## Conditions (single key)
`flag`, `not_flag`, `has_item`, `not_item`, `marks_gte`, `marks_lt`, `sanity_lte`, `in_party`, `all`, `any`, `not`

## Effects (single key)
`set_flag`, `clear_flag`, `give_item`, `take_item`, `add_marks`, `sanity`, `bark`, `anim`, `unlock_exit`,
`start_dialogue`, `start_encounter`, `end_level`, `checkpoint`, `todo` (request for a new effect)

## Dialogue
- `entry` rules: first match wins. Nodes: speaker, 1–3 lines, then `choices` or `next`. `@end` closes.
- Wrong answers just end the conversation; the player retries by talking again.
- `narrator` lines are stage directions written `*like this*`.
- Action choices (things the hero does) are written `*like this*`; spoken choices are shown once as the hero's
  line, so the destination node must not repeat them.
- Long authored scenes are written as `scenes/<id>.scene.txt` and converted to dialogue JSON by a script.

## State
No variables. Multi-value state = mutually exclusive flags `<name>_<value>`, declared as a group in
`content/flags.json`.
