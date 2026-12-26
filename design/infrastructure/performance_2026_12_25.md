# Performance and scalability pass for Act II (2026-12-25)

How it works: `design/rules/asset-loading.md`, `design/rules/render-scale.md` "Static stage". Raw results:
`performance_2026_12_25/*.json` (print with `python tests/perf/stream_bench.py --compare before after`).

## What the profile showed

1. **Padding.** Every sprite frame was kept as a full cell. 73% of that was transparent: 1,734 MB for all 67 atlases, of which 468 MB
   holds the art.
2. **Retention.** Nothing leaked per cycle, but finished levels were never released: live canvases grew from 406 to 903 MB over Act I.
3. **Boot loaded everyone.** 47 MB downloaded before the title screen was usable, mostly heroes and casts of later levels.
4. **First frames.** Up to 560 ms after entering a room: Chrome had dropped the decoded atlases and decoded them again on the main thread.
5. **Lit rooms redrew a still picture.** Plate, light map and haze cost up to 55 ms of a 58 ms frame while nothing behind the
   characters moved.

## Before and after

Headless Chrome 159, software rendering, 2 CPU cores. Times are for comparing the two builds, not a promise for a device; they vary
by 10-30% between runs. Phone profile: 4x slower CPU, 20 Mbit/s, the mobile policy.

### Measured

| | Desktop before | after | Phone before | after |
|---|---|---|---|---|
| Playable after opening the page | 7.0 s | 2.9 s | 24.8 s | 7.7 s |
| Downloaded by then | 47 MB | 13 MB | 44 MB | 11 MB |
| Chrome memory at the title (process size) | 1,608 MB | 687 MB | 1,583 MB | 537 MB |
| Live canvases, end of the Act I chain | 903 MB | 72 MB | | |
| Chrome memory, highest in the chain | 2,396 MB | 1,360 MB | | |
| Live canvases, Fang's Point, highest | 831 MB | 283 MB | 833 MB | 198 MB |
| Waiting at level starts, Act I chain | 20.1 s | 7.9 s | | |
| Waiting at room changes, Haven | 1.5 s | 0 s | 4.1 s | 0.3 s |
| Waiting before cinematics, Fang's Point | 4.6 s | 0.4 s | 18.1 s | 15.0 s |
| First frame in a room, Fang's Point, mean | 167 ms | 96 ms | 769 ms | 372 ms |
| Steady frame, Fang's Point, mean | 21.9 ms | 8.8 ms | 86 ms | 37 ms |
| Steady frame, Haven, mean | 21.9 ms | 15.6 ms | 109 ms | 68 ms |

### Estimated (the engine's arithmetic: width x height x 4)

| | Before | After |
|---|---|---|
| All sprite frames | 1,734 MB | 468 MB |
| Peak art, Fang's Point | 984 MB | 384 MB desktop, 248 MB phone |
| Peak art, Haven | 746 MB | 285 MB desktop, 192 MB phone |
| Peak art, Act I chain | 1,006 MB | 182 MB |

The estimate leaves out Chrome's own caches of decoded images, which it frees under pressure. That is why process size falls less.

## What got slower

- **Rushing through a level on a slow connection.** The phone profile leaves each Fang's Point room after 2-3 s and waits 14.3 s
  at its doors (before: 1.9 s). The waiting moved: from opening the page to the last room it is about 30 s instead of 37 s.
- **Jumping between unrelated test levels** from the menu: 9.4 s of loading in the crowded-room tour, before 7.6 s, because
  heroes are no longer all in memory.
- **Rooms with flickering lights** gain little (Steamworks hallway 75 to 65 ms): their light map really changes every frame.

## Fidelity

`tests/perf/pixel_ab.py` compared 213 rooms and cinematic moments between the two builds; 101 are identical. The others differ in two ways:

- Sprite edges at exact half-pixel ties, where either source pixel is equally right. Moving the *old* build's sprites by
  0.00001 px changes the same edges by similar amounts.
- Kit parts whose stored size is rounded (246 px kept as 110.7 x 2.2222) were copied through a tiny resample. They are now exact copies
  of the atlas, so they are marginally sharper (at most about 17 of 255 levels at edges, up to 25 in one wilderness test room).

Decoding plates into bitmaps was tried and dropped: Chrome scales a bitmap more softly than an image.

## Repository and delivery

| | Before | After |
|---|---|---|
| Distribution | 416 MB, page 2.7 MB | 378 MB, page 0.6 MB compressed (`--dist --optimize`; lossless, each file verified) |
| Checkout | about 4.1 GB with Git data | about 1.0 GB (`tools/lean_checkout.py`) |

No artwork was deleted or changed. Exact duplicates in the repository come to only 9.5 MB. 85% of it is PNG, mostly source boards.

## For Act II

- A new campaign level is checked by `tests/perf/check_performance.py` as soon as it is in the campaign file. Fang's Point is the
  heaviest so far: 363 of 400 MB allowed.
- Split large casts by scene: a sheet loads as a whole, so one 60-frame sheet for a hub costs more than three of 20.
- For phones, download size is now the limit, not memory. Keep what a room adds under about 10 MB.
- Not done: tests on real devices, a compressed texture format, a build of the source boards into a separate repository.
