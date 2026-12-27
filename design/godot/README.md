# Godot migration: feasibility report

Experiment on branch `experiment/godot-runtime`. The JavaScript engine, `content/`, `art/` and `main` are unchanged.

- Gaps and defects: [COMPATIBILITY.md](COMPATIBILITY.md) · content coverage (generated): [COVERAGE.md](COVERAGE.md)
- Measurements: [PERFORMANCE.md](PERFORMANCE.md) · phases and gates: [ROADMAP.md](ROADMAP.md)
- How to run it: [engine/godot/README.md](../../engine/godot/README.md) · tests: [tests/godot/README.md](../../tests/godot/README.md)

## Conclusion

**Feasible, and worth one more phase before committing.** One Godot scene plays all 15 Act I levels from the existing masters; no
level was recreated by hand and no schema changed. The logic follows the page step for step on a recorded playthrough of the
whole act.

**It is not yet a finished Act I.** Missing: Arts (Evan can cast Shadow Strike at Fangs Point on the page), the game menu, the level-up
choice, Sanity's perception effects and some lighting and particle looks. The full list is in COMPATIBILITY.md.

**Do not commit to the migration until two questions are answered**, because neither could be answered here:

1. Frame rate on real graphics hardware. This environment has none.
2. Where the game will ship. If a browser link stays the main way to play, the page is already good at it, and Godot's web export is
   untested here. If a desktop or console build is the goal, Godot's case is much stronger.

## What was proven

| Question | Evidence |
|---|---|
| Can the existing JSON drive it? | `tools/godot/build_content.py` reuses the page build's own injection table (`tools/proto_map.py`) and Python compilers: 52 levels, 412 dialogues, 140 cinematics in one bundle, about 1.6 s. |
| Does it behave the same? | Inputs recorded on the page are replayed; position, speed, HP, camera, clock, flags, dialogue, cinematic, enemies and NPCs are compared after every step. New Game to the end card: 27,639 of 27,639 steps equal within 0.002 px. |
| Is the 2.5D space the same? | 88 rooms, 12,081 checks (floor depth, elevation, colliders, props, anchors, sort offsets, spawns, camera targets): 0 differ. |
| Does it look the same? | Every Act I room drawn by both engines: 86 of 88 within the limits, the other two explained. HUD, particles and moving effects are not in that comparison; 11 full-frame moments were compared separately. |
| Does the real program run? | `haven_morning` is played through `main.tscn` with keyboard events and ends where the page does. |

The limit of the replay: it is **one** scripted playthrough. A branch it does not take is only covered by the static count in
COVERAGE.md, and a feature it never uses (Arts, the menu) is not covered at all.

The three proofs of concept asked for: exploration `haven_promenade` / `haven_row` (`haven_morning`), combat the street fight and
the Guardian (`fangs_point`), cinematics `cine_hm_intervene` and the finale. They run in the same runtime as everything else.

## Native Godot or our own code

| System | Choice | Why |
|---|---|---|
| Drawing, transforms, tint, fades | Native canvas items | Direct match for sprites, plates and per-entity light tint. |
| Light map, colour grade | Native shaders | Replaces per-pixel canvas work with two small shaders. |
| Threaded image loading, fonts, keyboard and gamepad input | Native | No reason to own these. |
| Particles, audio, menus | Native later (GPUParticles2D, audio buses, Control nodes) | Not built yet. Audio is where Godot gives most: neither engine has a backend today. |
| Depth order | Ours, on native draw order | Godot's Y-sort has no second key; ours is `floor depth + sort offset`, then list order, and rooms rely on it. |
| Movement, floor depth, elevation, collision, hit tests | Ours | Boxes in x/z with height y. Godot's 2D physics has no floor depth; its solver would change jumps, ledges and reach. |
| Enemy AI, encounters, combat | Ours | Already data (`ai.states`, attacks, phases). Godot has nothing that reads it. |
| Scripts, cinematics, transitions, dialogue, quests, saves | Ours | They run the compiled output of `cinefx.py`. AnimationPlayer or a dialogue plugin would mean a second master. |
| Camera | Ours | Camera2D smoothing would not reproduce the authored framing. |
| Scenes per level | Not used | A `.tscn` per room would be a second master next to the JSON. |

Two traps already handled: `Vector2` is 32-bit, so the simulation keeps plain numbers; and `==` on two dictionaries compares their contents.

## Studio, Cinematic Director, Animation Workbench

All three stay the authoring tools **without change**, because they write `content/` and Godot reads the same files.

| Tool | Now | Still needed |
|---|---|---|
| Studio (rooms, dialogue, quests, encounters, campaign) | Saves are exported by `tools/godot/watch.py`; a running game started with `--watch` reloads. | A "Preview in Godot" button. Quests need the quest runtime ported first. |
| Cinematic Director | `--level <id> --cinematic <id> --watch` plays one cinematic in its room and restarts it after a save (tested: edit to reload in about 3 s). Same compiled timeline as the page. The preview starts from a fresh level, so actors that story flags put in place can be missing. | Scrubbing: the Director's timeline preview still runs on the page. |
| Animation Workbench | Atlases, anchors and timings are read from the same files. | `charfx.js` (costume actions, attachments, paired actions) must be ported before its preview matches Godot. |

Their built-in previews embed the page. **If the page were retired those previews would go with it**, so either keep the page as the
preview engine or embed a Godot web export. That decision belongs to phase 5.

## Cost

Sizes are the page's own code, the only measure we have. They are not schedules.

| Work | Page code | Size | Notes |
|---|---:|---|---|
| Done: core runtime and view for Act I | – | – | About 7,400 lines of GDScript and 2 shaders, plus tests and tools |
| Arts, Sanity costs, casting poses and effects | 32 KB + drawing | Large | Shadow Strike alone is small; all 18 deliveries are not |
| Menu: inventory, equipment, powers, level-up, save slots, options | about 280 dense lines + HTML | Large | Best rebuilt with Control nodes; needs approval of the look |
| Perception and intrusion effects | about 135 lines | Medium | Presentation only |
| Remaining Act I looks (motes, embers, shafts, soft shadows, Alex combat art) | about 40 KB | Medium | |
| Other utilities | 9 KB | Medium | |
| Costume actions, attachments, paired actions | 27 KB | Medium | Needed by the Workbench |
| Quests | 19 KB | Medium | |
| Act II systems | about 95 KB | Large | Statuses, factions, wards, followers, Mist, stealth, scrying |
| Engine-owned tables into `content/` | 306 KB of data | Medium | `engine/godot/tables/engine_tables.json` is a snapshot of data that lives inside the page's code |
| Packed atlases | exporter only | Small to medium | Needed for memory, see PERFORMANCE.md |

**The running cost is the bigger one.** While both engines live, each new mechanic is written twice or the port falls behind. Act II is in
active work on the page, so a long overlap is the most expensive way to do this.

## Risks

1. Hardware speed is unmeasured (phase 1 gate).
2. Texture memory is over budget in the heaviest level until atlases are trimmed at export.
3. Two engines drift. The replay tests catch it, but only for recorded play.
4. The baselines freeze the page's behaviour, defects included. A fix has to be made in both engines and re-recorded.
5. Desktop, web and mobile exports have not been built.
