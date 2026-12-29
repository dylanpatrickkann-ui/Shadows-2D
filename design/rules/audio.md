# Sound

Only the Godot game makes sound (author, 2026-12-29). The page accepts the same cues and logs them, so scenes stay editable in the Studio.
**Every sound in the repository today is a placeholder**: synthesized by `tools/audiofx.py`, marked `"status": "placeholder"`, kept in
`audio/placeholder/`. None is final. `python tools/audiofx.py needs` lists what has to be made, with a brief and where it is heard.

## Files

| Master | Holds |
|---|---|
| `content/sounds/<id>.sound.json` | One sound: `kind` (`music`, `ambience`, `sfx`, `voice`), `status` (`placeholder`, `delivered`, `approved`), `files` (Ogg Vorbis; several = variations), `loop`, `loop_from_s` (an intro before the loop), `volume` 0–2, `pitch` [low, high], `voices` (how many at once), `cooldown_s`, `range_tiles`, `positional`, `brief` |
| `content/rules/audio.audio.json` | `events`: which moment of the game makes which sound. `animation`: which frame of a sheet is which event. `mix`: fades, how music makes room for talk, muffling. `volumes`: the player's starting volumes. DRAFT numbers, in the Studio's Tuning tab |
| `content/level_audio/<level>_audio.level_audio.json` | `music`, `combat_music`, `ambience` (a list), `sources` (things that sound where they stand: `{sound, pos: {x, y}, range_tiles, if}`), and `rooms` with the same fields where a room differs. DRAFT choices |

`python tools/new.py sound <id>`; `python tools/audiofx.py placeholders` makes the files of sounds with a `recipe`.
A produced file: `python tools/audiofx.py deliver <id> <file>` (wav, flac, mp3 or ogg; converted, placeholder removed). `--approved` only on the author's word.

## Moments of the game

`events` maps a name to a sound or a list. The game reports a moment with details and the most exact name wins: `hit.eldritch`, then `hit`;
`enemy_down.<enemy id>`, `enemy_down.<drone, beast, brute…>`, `enemy_down`; `cast.<ability id>`, `cast.light`, `cast`. An enemy or an Art can also carry
`"sounds": {"enemy_down": "<sound>"}` in its own file. A new enemy therefore sounds right without a line of code or data.

## Cues in scenes

Cinematic steps, script steps and effects (so also dialogue nodes, choices, triggers and quests):

| Cue | Meaning |
|---|---|
| `{"music": {"id", "volume", "fade", "persist"}}`, `{"ambience": …}` | Replaces the room's; `null` or `id: null` is silence. Ends with the cinematic, or when the room changes; `persist: true` lasts through the level and its saves |
| `{"sfx": {"id", "volume", "at"}}` | One sound; `at`: an actor, `"hero"` or `{x, y}`. A skipped scene plays none |
| `{"volume": {"channel", "value", "fade"}}` | `master`, `music`, `ambience`, `effects`, `dialogue`. Back to 1 when the cinematic ends or the room changes |

A dialogue line written as an object can carry `"sfx"` (heard when it appears) and `"voice_line"` (a `voice` sound; music and ambience step back while it lasts).

## How it works

`runtime/audio.gd` decides what should be heard and is tested without a sound card; `view/speaker.gd` plays it (buses Music, Ambience and
Effects through World, which low Sanity muffles; Dialogue and Interface beside it). Sounds outside the view fade with distance and are panned.
The `whispers_gain` and `muffle` channels of perception are heard now. Sound never uses the game's random numbers: recordings are unaffected.

Checks: `python tools/audiofx.py check` (part of `validate.py`), `tests/audio/test_audiofx.py`, `engine/godot/tests/audio.gd` (records the mixer's output).
Studio: tab **Sound** (listen, see state and uses, set a level's or room's music and ambience).

## Open

- Music direction, instrumentation and all final audio: the author's. Which level plays which placeholder is a proposal.
- Footsteps have one surface. Enemies are silent on foot. No voices are recorded; `voice_line` is ready for them.
