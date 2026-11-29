# Shadows 2D — Rose / Blue Rose interlude handoff

**2026-11-29 | Source-art approval + staged implementation handoff**

This package contains ten author-approved source boards for Rose, the Blue Rose exterior, the lower-district docks and reusable atmosphere. It is not a playable build, final atlas or authorization to invent the rest of Level 6. No engine or repository files were changed while preparing this archive.

## Start here

1. Read `CLAUDE_PROMPT.md` (implementation scope and order).
2. Read `ART_EXTRACTION.md` and `source_manifest.json` before cutting any board.
3. Read `design/INTERLUDE_SCRIPT.md` (complete spoken dialogue and staging), `design/LEVEL6_OPENING.md` (confirmed opening and proposed systems), and `ACCEPTANCE_TESTS.md`.
4. Pull/reconcile latest `main` in `dylanpatrickkann-ui/Shadows-2D` without discarding ongoing local work. Read authoritative Git design documents listed below. If they have changed, reconcile rather than overwrite them with this handoff.

## Existing repository authorities (verified at packaging)

| Path | Git blob SHA at review | Role |
|---|---|---|
| `design/dialogues/interlude_01_blue_rose.md` | `f4d268935ccd529e7c7cfd1efcd7bdbd26d6acc3` | Full interlude dialogue and staging |
| `design/levels/level6_infiltration.md` | `63a0af0196d8e8ebe5ed0f7772d6e341055b9a45` | Confirmed requirements and explicitly provisional Level 6 design |
| `design/dialogues/level5_the_study_new_innsmouth.md` | `882c54ea4eebf4b52f5a520e5c5d0139eeac2295` | Optional Evan observation, pending integration at review |
| `design/rules/character-art-lifecycle.md` | `50365e1c9bab91452bf5dd13f8b9b4a83fa535f0` | Reference-first art pipeline |
| `content/characters/rose.char.json` | `570ebdaead268140c664e302e17d1ae6d1e0cd62` | Existing character and stats; no changes to combat numbers |
| `content/utilities/lockpick.utility.json` | `1ac905fc2762c1dbd873ea6f01156426a8624ab5` | Locked gameplay intent, handler open at review |
| `CLAUDE.md` | `97b803f0a62686117e068a87c3bbdbc3e81ff43e` | Repo workflow |

Additional live references: `design/rules/content-format.md`, `design/rules/camera-and-interior-scale.md`, `design/rules/animated-backgrounds-and-perception.md`, `art/README.md`, `tools/layout_level5.py`, `content/levels/level5_the_study/level5_the_study.level.json`, `tools/proto_map.py`, `TRACKER.csv`. Do not duplicate their authority.

## Scope and approvals

- Approved: source appearance of all ten images, Rose's debut after Sleep, noncombat infiltration with attacks disabled, existing Lockpick utility, same New Innsmouth station/plaza, staff-pass garbage-can pickup and Evan's optional earlier observation.
- Proposed, not locked: cinematic shot changes, exact timing, new dialogue for Rose on arrival, staff-pass item ID, stealth state logic/parameters, lockpick duration and cancellation behavior, later hospital layout/evidence/ending. The infiltration happens off-page in the novel; it may be expanded creatively with author review.
- Art scope: Blue Rose exterior and deck only. It is destroyed shortly in the story. Do not build the interior, adopt the earlier elaborate ship interior board or treat printed ship dimensions as canon.
- Existing late-night Level 5 continuity is the default staging assumption; sunset examples on boards do not set canonical time. No mandatory new engine systems just to stage the interlude.

The two base reference images are the copies supplied directly by the author after Git image retrieval failed; they were visually reviewed, but their bytes could not be verified against the Git blobs. Keep existing repository originals unchanged. The remaining eight PNGs are the exact approved generated boards, copied without recompression. `source_manifest.json` records original filenames, generation IDs where available, hashes and dimensions. `CONTACT_SHEET.jpg` is a convenience preview only. All source boards require assessment, extraction and runtime tests; source approval is not approval of each frame.
