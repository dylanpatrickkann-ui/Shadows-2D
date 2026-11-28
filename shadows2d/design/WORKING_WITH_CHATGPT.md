# Working with ChatGPT

ChatGPT authors; Claude integrates. ChatGPT always works from the latest gpt-pack
(`build/gpt-pack/`: schemas, `registry.json`, guides, examples). Re-upload it whenever it changes.

## Asking for new content — paste the template
| You want | Give ChatGPT | It returns |
|---|---|---|
| A level | `content/levels/_template_level/brief.md` + `_template.level.json` | brief.md, level JSON |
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
