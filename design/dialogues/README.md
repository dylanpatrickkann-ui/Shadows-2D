# Dialogue drafts

Editable dialogue trees and scene barks for review before integration.

Use one Markdown file per scene, named `<level_id>_<scene>.md`. Include speakers, entry triggers, choices, branch destinations, and playable transitions. These are authored design drafts; playable dialogue JSON belongs in `content/levels/<level_id>/dialogue/` after integration. Keep implementation status explicit.

| Draft | Level | Status |
|---|---|---|
| [Sneaking out](level4_sneaking_out_dialogue.md) | level4_sneaking_out | Working draft accepted; integrated 2026-11-29 as `content/levels/level4_sneaking_out/dialogue/l4_*.dialogue.json` (edit the draft, then re-convert) |
| [The Study — Air-train](level5_the_study_air_train.md) | level5_the_study | Author-approved 2026-11-29; integrated 2026-11-29 as `content/levels/level5_the_study/dialogue/l5_train_*` (converted by `tools/layout_level5.py`; edit the draft, then re-convert). Tested: `tests/regression/level5.js` |
| [The Study — New Innsmouth](level5_the_study_new_innsmouth.md) | level5_the_study | Author-approved 2026-11-29; integrated 2026-11-29 as `content/levels/level5_the_study/dialogue/l5_station_alex`, `l5_obs_*`, `l5_plaza_*`, `l5_reception` (converted by `tools/layout_level5.py`; edit the draft, then re-convert). Tested: `tests/regression/level5.js` |
| [The Study — Private interview](level5_the_study_interview.md) | level5_the_study | Author-approved 2026-11-29; integrated 2026-11-29 as `content/levels/level5_the_study/dialogue/l5_interview` (converted by `tools/layout_level5.py`; edit the draft, then re-convert). Tested: `tests/regression/level5.js` |
| [The Study — Lounge and preliminary tests](level5_the_study_lounge.md) | level5_the_study | Author-approved 2026-11-29; integrated 2026-11-29 as `content/levels/level5_the_study/dialogue/l5_lounge*`, `l5_obs_*`, `l5_station_*`, `l5_tests_*` (converted by `tools/layout_level5.py`; edit the draft, then re-convert). Tested: `tests/regression/level5.js` |
| [The Study — Group session and exposure](level5_the_study_group_session.md) | level5_the_study | Author-approved 2026-11-29; integrated 2026-11-29 as `content/levels/level5_the_study/dialogue/l5_group_*`, `l5_sleep` (converted by `tools/layout_level5.py`; edit the draft, then re-convert). Tested: `tests/regression/level5.js` |
| [Interlude I — The Blue Rose](interlude_01_blue_rose.md) | Post-Level 5 cinematic | Draft for author review; assets and integration pending |
