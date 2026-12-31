# Case (`case`) — character context

Kind: npc · master: `content/npcs/case.npc.json` · speaker: `case`

Levels: act2_e1_first_camp, act2_e2_ostet, act2_e3_hopes_crossing, act2_e4_fourth_camp, act2_e5_veyrac · spoken lines: 13 · tracker: type=character, written=yes, art_requested=yes, art_in=yes, integrated=partial, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/case.webp`

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `case_cast` | `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 420×380 @x5 (logical 76.0) | 0 |  | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `case_cast` → `case` | `art/atlases/prototype/case_cast_atlas.webp` | 3780×3040 | 420×380 @x5 (logical 76.0) | 99 | activate:5, activate_talk:2, idle:4, remote:10, remote_sit:7, remote_sit_talk:2, remote_talk:2, run:8, sit:1, sit_talk:2, snap:2, snap_idle:8, snap_idle_talk:2, talk:2, tinker_bench:8, tinker_bench_talk:1, tinker_kneel:6, tinker_kneel_talk:1, tinker_sit:7, tinker_sit_talk:2, tinker_stand:7, tinker_s | approval **integrated** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `case_ritual_cast` | `art/atlases/prototype/case_ritual_cast_atlas.webp` | 2520×760 | 420×380 @x5 (logical 76.0) | 0 |  | approval **library** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |
| `case_ritual_cast` → `case_ritual` | `art/atlases/prototype/case_ritual_cast_atlas.webp` | 2520×760 | 420×380 @x5 (logical 76.0) | 11 | idle:1, overload:4, recover:4, ritual:2 | approval **library** · resolution hd (x5) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| case_open_coat | open coat, unkempt uniform / idle, walk, run, talk, tinkering, remote viewing, gestures, portraits | integrated | — / — | 3 |
| case_ritual | open coat, unkempt uniform / ritual, overload, recovery | library | — / — | 1 |


Open visual debt (active records, first items):

- case_open_coat: the walk and most of the run show the same arm forward in both halves
- case_open_coat: run, turnarounds and seven conversation poses have no scene yet
- case_open_coat: boards have 4.6 to 7 source px to a game px: soft in close-ups over zoom 3
- case_ritual: reserved for K06 (Kantsville); no scene yet


## Portraits (8) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `wry_smile`, `speaking`, `laughing`, `sarcastic`, `concerned`, `distant_focus`, `strained`

(* explicit: used only when a line asks for it)


## Dialogue

`a2d_e1_case`, `a2d_e1_q0_camp`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
