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

## Still open: a real machine

Start a build, press **F10**, and play. The overlay shows the graphics card, frames per second, the 95th percentile, the worst frame and texture
memory. Gate: 95% of frames within 16.7 ms in `haven_morning` and the Guardian fight at 1920 × 1088 on the weakest machine to be supported.
