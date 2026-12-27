# Godot runtime: performance

Measured on a two-core machine **without a graphics card**; both engines drew in software. Script times are comparable. **Frame times say
nothing about a player's machine**, and are given only to say why.

| | Page (Chrome) | Godot 4.7.2 |
|---|---|---|
| One game step, mean | 0.03–0.11 ms (`haven_morning`) | 0.11–0.33 ms; 95th percentile 0.53 ms or less |
| Preparing the picture (script) | included in drawing | 0.08–1.7 ms |
| Draw calls | – | 50 or fewer |
| Whole frame, software drawing | 0.6–18.6 ms | 39–70 ms |
| Loading the content bundle | – | about 90 ms |
| Entering a room | – | 40–494 ms |

- GDScript runs our logic about 2 to 3 times slower than Chrome runs the same logic. It still uses about 3% of a 16.7 ms frame.
- Godot's frame time here is the cost of drawing 1920 × 1088 textured pixels on the CPU: an empty window takes 7–8 ms and one
  full-screen picture 24–28 ms. A graphics card does that work in a different way, so **the frame rate is open**.
- For the same reason a machine without working graphics drivers can play the page but not the Godot version.

## Texture memory

| Level | Godot, peak | Budget (`asset_policy.json`) |
|---|---:|---:|
| `haven_morning` | 344 MB | 400 MB |
| `fangs_point` | 824 MB | 400 MB |

The page trims empty space from sprite frames when it loads them (1,734 MB becomes 468 MB over the cast); Godot uploads whole
atlases. Two ways out:

1. **Pack trimmed atlases at export** (recommended). No loss of picture quality; generated files only.
2. GPU texture compression. Smaller still, but it is lossy, and the art fidelity rule needs the author's approval for that.

## Measure it on a real machine

```
python tools/godot/build_content.py
godot --path engine/godot -s tests/bench.gd -- <repo root> bench.json fangs_point
```

Gate for phase 1: 95th percentile frame of 16.7 ms or less in `fangs_point` and `haven_morning` on the weakest machine we mean to support,
at 1920 × 1088, with peak texture memory inside the budget after trimming.
