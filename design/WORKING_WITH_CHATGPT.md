# Working with ChatGPT

ChatGPT authors; Claude integrates. ChatGPT always works from the latest gpt-pack
(`build/gpt-pack/`: schemas, `registry.json`, guides, examples). Re-upload it whenever it changes.
When ChatGPT reads the repository on GitHub, it starts at `ai_context/INDEX.md` and follows
`ai_context/ASSISTANT_PROTOCOL.md` (index first, one character or scene pack, previews before full-resolution art).

For every routine authoring job (rooms, NPCs, dialogue, quests, encounters, utilities, cinematics, progression, validation,
tests, AI packages) follow [AUTHORING_GUIDE.md](AUTHORING_GUIDE.md); an AI task starts with `./shadows task context`.

## Room planning workflow

Follow this order for each room, including rooms that reuse an existing kit.

1. **Describe the room.** Establish its purpose, mood, visual focus, and what the player does there. Note where the player arrives and where they can go next.
2. **Diagram the room.** Sketch the walkable floor, blocked areas, entrances, camera view, furniture, NPCs, and interactive objects. Mark where interactions happen and annotate each relevant flag and dialogue beat. For each flag, note what sets it and what changes as a result. Put longer dialogue beside the diagram and tie it to the spot that starts it.
3. **Generate the necessary assets.** Check the existing kits against the diagram first. Reuse pieces that fit and generate the missing ones at the intended game scale.
4. **Build and fine-tune in-game.** Assemble the room, render it at its actual camera zoom, and review the screenshot and play it. Adjust lighting, sprite placement, collisions, and prompts together so each interaction appears where the player expects it.

## Asking for new content — paste the template
| You want | Give ChatGPT | It returns |
|---|---|---|
| A level | `content/levels/_template_level/brief.md` + `_template.level.json` | Room descriptions and diagrams, then brief.md and level JSON |
| A scene | `scenes/_template.scene.txt` + character bios | scene .txt |
| A character / NPC | `design/characters/_template.md` | bio .md (+ artreq) |
| An enemy | `content/enemies/_template.enemy.json` | look, lore, behaviour (no stats) |
| An item / ability | the matching `_template` | JSON |
| Art | an artreq JSON + `art/README.md` sheet rules | image(s) |
| A rule change | the relevant `design/rules/*.md` | a proposed edit with reasons |

## Standing instructions for ChatGPT (put in its project instructions)
- Use only ids from `registry.json`. For anything new, invent a snake_case id and list it under "New ids".
- Don't set combat numbers; describe behaviour and feel.
- Missing engine features go in a `todo` effect, not invented keys.
- Missing art: use `todo_<name>` sprite ids and add an artreq.
- Multi-value state = mutually exclusive flags `<name>_<value>`; list every new flag.
- Follow `design/rules/content-format.md` for coordinates, dialogue and choice conventions.

## Lighting (2026-12-16)
Room lighting, shadows, atmosphere, magick zones and lighting presets are level data (`rooms[].lighting`, schema in the
gpt-pack as `shadows2d.room_lighting/1`; changes as the `lighting` effect, `shadows2d.lighting_change/1`). Copy the
examples in design/rules/room-lighting.md §3. Never invent new keys or bake light into art; Claude places and tunes.
