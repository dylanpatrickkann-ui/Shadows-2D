# Godot runtime: performance

Measured on a two-core machine **without a graphics card**. Script times and memory are valid; frame rate is not measurable here.

| | Result |
|---|---|
| One game step | 0.04–0.14 ms mean, 0.25 ms or less at the 95th percentile (`fangs_point`) |
| Preparing the picture | 0.2–3.1 ms mean |
| Draw calls | 45 or fewer |
| Loading the content bundle | about 0.1 s |
| Entering a room | 46–303 ms |

One 60 Hz frame is 16.7 ms, so the scripts leave most of it free. In the first frames of a level, uploading the next rooms' art took up to about 20 ms
in one frame (`fp_skyport`); that can show as a small hitch and is the first thing to look at on real hardware.

## Texture memory

| Level | Before | Now | Budget |
|---|---:|---:|---:|
| `haven_morning` | 344 MB | 180 MB | 400 MB |
| `fangs_point` | 824 MB | 393 MB | 400 MB |

Two changes: the exporter packs 63 character sheets without their empty space (lossless, generated files), and a heavy room no longer reads
its neighbours ahead of time. Texture compression was not needed. The figures include about 130 MB of render targets.

## The beach of the wreck and the Mist run (2027-01-01)

The author met heavy lag in 2.10 (Sophetia on the beach) and 2.15 (Evan runs from the Mist). Measured with `engine/godot/tests/profile.gd` at a tenth of the
size, so that pixels hardly count: milliseconds of processor time per picture, mean, before and after, on the same two-core machine without a graphics card.

| Scene | Before | After | Draw calls | Canvas items |
|---|---:|---:|---:|---:|
| Beach, walking | 18.0 | 8.2 | 90 > 90 | 165 > 165 |
| Beach, the blast | 21.9 | 9.6 | 88 > 88 | 752 > 168 |
| Beach, the tear | 22.2 | 10.8 | 206 > 139 | 3465 > 425 |
| Mist run, the Mist grown | 7.3 | 5.3 | 208 > 24 | 245 > 131 |
| Tulio's ship, deck | 13.9 | 9.9 | 121 > 65 | 627 > 212 |
| Tulio's ship, shore | 17.7 | 11.7 | 182 > 84 | 3762 > 288 |

One picture at 60 Hz has 16.7 ms, so the beach could not keep up on a processor like this one, whatever the graphics card. Causes and what was done:

- **Ropes.** Nine ropes were worked out 52 times over in every picture and drawn with a line for every strand. Now a rope that hangs still is left alone (`tackle.gd`
  `_rests`), one out of sight is not worked out, and the strands are one strip with a repeating picture (`puppet.gd` `_lay`).
- **Lights.** Each of 87 props asked each light again where it was and how strong. Now that is worked out once per picture (`lighting.gd` `begin`).
- **Out of sight.** Props, sails, foam and loose-limbed people outside the view are not prepared (`stage.gd` `_away`).
- **Mist.** Every puff was a polygon of its own, sent anew in every picture, and the Mist kept every puff it had left behind: about 185 at the end. Now only those in view, as quads
  with one picture, which go out together. Foam likewise.

Rules: no `draw_circle`, `draw_arc` or `draw_line` in a loop that grows with the scene: use one small picture (`systems_view.gd` `filled_circle`) or one triangle strip. Give
`_own` a `sig` when the drawing can be kept. Not measured: a real graphics card. In the Mist run the gain there should be larger than here, because small polygon uploads
are what drivers dislike most; F10 in both scenes will tell.

## Still open: a real machine

Start a build, press **F10**, and play. The overlay shows the graphics card, frames per second, the 95th percentile, the worst frame and texture
memory. Gate: 95% of frames within 16.7 ms in `haven_morning` and the Guardian fight at 1920 × 1088 on the weakest machine to be supported.
