# Godot migration: roadmap

Each phase ends in a gate. Until phase 5 the page stays the shipping engine and `main` stays as it is.

| Phase | Work | Gate |
|---|---|---|
| **0. Proof** (this branch) | Exporter, runtime, all Act I levels, replay / geometry / picture tests | Done: replay equal on the recorded act |
| **1. Decide** | Benchmark on real hardware; trimmed atlases at export; one desktop build and one web build; choose where the game ships | Speed and memory gates in PERFORMANCE.md; author's go or no-go |
| **2. Finish Act I play** | Arts (Shadow Strike first), Sanity costs, level-up choice, menu, perception effects; load a page save | A recording that casts, levels up and uses the menu matches; no gaps left in COVERAGE.md |
| **3. Finish Act I look** | Motes, embers, shafts, soft shadows, Alex combat art, attachments, seated pose; port the three code-drawn backdrops | Full-frame moments approved by the author; no unexplained room; **complete playable Act I: the acceptance criterion** |
| **4. One set of masters** | Move engine-owned tables into `content/` for both engines; Studio "Preview in Godot"; charfx for the Workbench; tests in CI | `engine_tables.json` is gone; the page's regression suite still passes |
| **5. Act II and the switch** | Quests, remaining utilities, Act II systems; audio on Godot buses; Studio preview without the page | Act II recordings match; author decides whether the page is retired or kept as the preview engine |

Order matters in two places. Phase 1 comes first because its answers can end the project cheaply. The move of tables (phase 4) touches the
page's build, so it needs its own approval and a run of the existing regression suite.

**Overlap rule while both engines live:** new mechanics land on the page first with a recording; the port is done when the recording replays.

## Decisions needed

1. Main release target: browser, desktop, or both.
2. Go-ahead for phase 1, and the weakest machine to support.
3. The four defects in COMPATIBILITY.md: fix or keep.
4. Texture compression: allowed or not. Trimming alone may be enough.
5. Whether Act II work on the page pauses, continues, or moves over once Act I is done.
