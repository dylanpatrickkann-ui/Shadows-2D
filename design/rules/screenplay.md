# Writing scenes as text

`tools/screenplay.py` turns a page of text into the files a scene is made of: the dialogue, the cinematic, and the quest steps and places that start it.
`tools/roomkit.py` gives a greybox room a look from approved kits. Both only write ordinary masters, so everything can be opened and changed in the
Studio afterwards. The text is a way in, not a second master: it is not kept in the repository, and an existing scene is only replaced with `--force`.

    ./shadows scene write scene.play            # many scenes in one file; --dry-run, --force
    ./shadows scene show cine_a2_ts_escape_mind # an existing scene as text, to read or start from
    ./shadows scene poses emera                 # approved drawings that can be named with @
    ./shadows scene orphans act2_alainne_inn    # dialogues and cinematics nothing starts any more
    ./shadows dress act2_alainne_inn ai_room --look timber --put imp_set_bed@290,262*1.3 --lamp 510,206,56,210,.9,#ff7a60
    python tools/roomkit.py --list imp_set_     # approved pieces and their size

The full list of directions is at the top of `tools/screenplay.py`. An example that shows most of it:

    === act2_alainne_arrival / quest act2_av_arrival | The Kid
    step carry | Go back for Rose | use av_edge 330 262 70 60 "Help Rose" | cine_a2_av_arrival_carry
    step village | Follow the lights north | at av_village | cine_a2_av_arrival_village
    step guards | The city guard | fight cs_alley cs_thief_guards 0 1300

    === act2_alainne_arrival / cine_a2_av_arrival_carry | 2.08: slow us down is all | av_edge | Ch. 8 "The Kid"
    cast alex=hero rose=npc:av_rose
    - place alex 404 288 left; pose rose @winded; on alex,rose 2.6 t=0.6; hold 0.7
    narrator: *Then, silently, he pulled her arm over his shoulder.*
    - face alex right; pose alex @stand
    alex: Yo, I just... you're gonna slow us down is all.
    end [{"follower": {"add": "av_rose", "distance": 26, "speed": 70, "transitions": true}}]
    release 384 288 right

What the tool takes care of, because it was done by hand for every scene before:
- **Staging:** poses are found on the approved sheets and turned the right way (`tools/screenplay_poses.json` says which drawings look left); people walk with their
  walking animation at a speed instead of a time; `&` runs directions side by side.
- **Camera:** `on alex,rose 2.6` frames people, `cam x y h zoom` a place. Good values: 1.4 to 1.8 for a room, 2.4 to 2.8 for two people, 3 to 3.6 for one. A height of 30 keeps a face above the text box.
- **Quests:** a step's scene reports its objective and puts the next step's title on screen. Rewards, start and what follows a quest are never touched.
- **Fights:** the place that starts a fight is written as a trigger, so it starts again after a knock-out. A scene must never start a fight itself.
- **Magick:** `draw` (smoke, glyph, web of light) and `lash` (a tendril) write the step `strokes`, drawn in code by the game (`design/rules/cinematics.md`).
- **Sound:** `sfx`, `music`, `ambience` by the ids in `content/sounds`. Whispers are ambience.

- **Directions only:** a `restage` block stages an existing scene again, for new drawings or a new room: `> first words` stands where a spoken line stands. Lines, names and the end are read from the
  masters and never written.
- **Words only:** `talk`, `barks` and `words` blocks give an existing conversation, place or quest its lines and leave conditions, choices' effects and rewards alone.
  `draft` marks a proposal; `./shadows scene drafts` writes them all to `design/levels/act2/DRAFT_LINES.md` for the author to read.

Things that went wrong once and are worth knowing:
- After a scene that ends in black and changes the room, fade back in the same script: `[{"fade": {"to": 1, "duration": 0}}, {"go": ...}, {"wait": 0.3}, {"fade": {"to": 0, "duration": 0.8}}]`.
- A memory stops the world while it plays, fades included: fade back before starting one.
- Give each room a checkpoint before its first fight or run.

Tests: `python tests/screenplay/test_screenplay.py`. Then `python tools/validate.py`, `python tools/godot/build_content.py` and `engine/godot/tests/story.gd` (part of `tests/godot/test_godot.py`),
which plays every finished level on foot; `--shots <dir>` draws every line.
