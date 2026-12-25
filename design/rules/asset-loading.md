# Asset loading (external runtime artwork)

Since 2026-12-05 the prototype is no longer a single self-contained HTML file. The page holds code and data
(about 1 MB); the artwork stays in the repo and is fetched at run time. Approved art keeps its lossless files
(lossless WebP for the board-atlas pipeline; PNG for older atlases and painted plates). Nothing is re-encoded lossily
for delivery.

## Layout and serving

| Build | Page | Artwork base (`ASSET_BASE`) |
|---|---|---|
| `python tools/build_prototype.py` | `engine/prototype/index.html` (committed) | `../../`: the repo root |
| `python tools/build_prototype.py --dist build/dist` | `build/dist/index.html` | `""`: copies of only the referenced files, same relative paths, plus `asset_manifest.json` |

Browsers block canvas image loads from `file://`, so the game runs over HTTP:

```
python -m http.server 8000        # in the repo root
open http://localhost:8000/engine/prototype/index.html
```

For a dist folder, run the same command inside it and open `/`. `?assets=<base>` (or `window.S2D_ASSET_BASE`)
overrides the base, for example to point a page at a CDN copy.

## Authoring stays the same

- Engine code names artwork as `'@asset:<repo path>'`: `loadAtlas(META.x,'@asset:…')`, `LAZY_CASTS`, `LAZY_SHEETS`,
  `AM.img('@asset:…')` for kits and portraits. The builder no longer inlines these. It checks that every file
  exists and records `[bytes, width, height]` in `ASSET_INFO`.
- Level JSON keeps painted plates and composites as plain repo paths (`art/source/...`); the build marks them
  `@asset:`.
- Atlas registries, frame ids, animation definitions, `META`, `HENV.frames` (`im` indices) and `KITS_12` order are
  unchanged.
- The builder refuses a page over 16 MB, so artwork cannot silently become embedded again.

## Runtime asset manager (`AM`, engine/prototype/index.code.html)

Updated 2026-12-25 (streaming and budgets for Act II). Measurements: `design/infrastructure/performance_2026_12_25.md`.

| Scope | What | Loaded | Released |
|---|---|---|---|
| `shared` | The resident set in `engine/shared/asset_policy.json` (9 files, 10.5 MB: Evan, the NPC sheet, portraits, drone, Haven props and the two base kits) | At boot | Never |
| `level` | Everything else: hero, NPC and cast sheets, kits, plates, composites | When a room, a hero or a cinematic shows it, or ahead of time | On a level change, or when over budget |
| `cached` | Outfit and scene sheets that switch over at run time (`LAZY_SHEETS`), Alex's combat art | Same | Same, after level art |

Registration lines at the top of the engine only record what exists. `AM.boot()` fetches the resident set and gives everything
else to the rooms. To keep a file resident, add its path to `resident`.

**What a room needs** is read from the content, never listed by hand: kit frame ids, characters (`SPR` / `NSH` / cast
actors), painted images, costumes, enemies, facades, perception pools, and what its dialogues and events start. `AM.plan()`
sorts the result:

| Set | Contents | Effect |
|---|---|---|
| `need`, `heroNeed` | The room's own art, the running cinematic's cast, the controlled party | The clock waits for it. Loaded even past the budget |
| `soon` | Cinematics that can still play here, three hand-offs deep (`once` cinematics already seen are left out) | Prefetched first |
| `want` | Rooms within `prefetch_rooms` steps, each before its cinematics; then the next campaign level's first room; then casts with a `lazy_levels` hint | Prefetched while the budget has room, largest file first |

Starting a cinematic moves its cast from `soon` to `need`, so the clock waits if the prefetch has not arrived. Ending it, or
changing the lead, plans again. While the title screen shows, the level behind Continue or New Game is prefetched.

**Download ahead.** Art that does not fit in memory yet, and rooms up to `download_rooms` away, are still fetched into the
browser's cache as bytes, at the lowest priority. Nothing is decoded or kept, so it costs no memory budget; entering the room then
only decodes. A host that forbids caching (`no-store`) defeats this.

**Budgets and policy** (`engine/shared/asset_policy.json`, decoded megabytes):

| Setting | desktop | mobile |
|---|---|---|
| `art_mb` sprites, kits, plates | 384 | 192 |
| `baked_mb` room backgrounds | 96 | 40 |
| `resample_mb` high-density parts at screen size | 64 | 56 |
| `tint_mb` lit copies of sprites | 48 | 24 |
| `fetches` / `prefetch_fetches` at once | 6 / 4 | 6 / 4 |
| `prefetch_rooms` loaded ahead / `download_rooms` | 2 / 3 | 1 / 3 |
| `retries`, `retry_ms`, `timeout_s` | 2, 400, 45 | 4, 600, 90 |
| `trim_hidden` give memory back in the background | no | yes |

"mobile" is chosen on phones, tablets and machines with 4 GB or less. Override with `?asset_policy=mobile`, or before the page
runs with `window.S2D_ASSET_POLICY = 'mobile'` or `{base: 'desktop', art_mb: 256}`. `art_mb` limits speculative loads: a room
bigger than the budget still loads completely.

**Eviction.** Queued and in-flight prefetches nobody wants any more are cancelled. After a level change, everything the new level
does not name is released. Over budget, art out of reach goes first (least recently used), then the farthest prefetches.
Baked rooms are least recently used within a level. Released canvases are sized to zero and bitmaps closed at once, not
at the next garbage collection. A frame held past its release draws nothing.

**Frames.** `loadAtlas` keeps only the visible box of each cell (`tr`, from `art/atlases/prototype/atlas_trim.json`); the outermost
`ctx.drawImage` hook puts it back in place. The art is untouched: no pixel with any alpha is outside its box
(`python tools/atlas_trim.py --verify`). Read a frame's size with `frameW(c)`, or take the whole cell with `frameFull(c)`; never
use `canvas.width`. The build refreshes the table when an atlas changes. The left-facing copy is still cut on first use.
Prefetched atlases are cut `slice_ms` at a time and appear together.

**Decoding.** Sprites and kits are decoded off the main thread into an `ImageBitmap` and only copied 1:1 from it. Anything drawn
scaled uses the `<img>`: Chrome filters a bitmap with a softer scaler, which was visible on every plate. Fetch with
`arrayBuffer()`, never `blob()`: Chrome 159 does not give back the bytes of a fetched blob.

**Loading gate.** While the resident set or `need` is pending, `loop()` does not step the game. The last frame stays for 0.25 s,
then a loading screen with a progress bar appears. `ENVOK()` is true once the room's kits and plates are here.

**Failures.** A failed or stalled load is retried with a doubling pause, the last times as a plain `<img>`. A 404 is reported at
once. A missing file never holds the game: it is logged with its path, the URL and the room, drawn as nothing, flagged by the
red badge, and tried again without waiting on the next visit. Art drawn without being asked for is loaded at once and listed
in `AM.late`; the end-to-end test fails on it.

**Tools and tests.**
- Overlay: F7, `?perf=1`, or Testing & development. FPS, frame times, assets by scope, cache use against budget, estimated decoded
  memory, retries, missing and late art. `S2D_PERF.sample()` returns the numbers.
- `window.S2D_ASSETS.summary()`; `AM.trim()` keeps only what is on screen.
- `AM.pinAll()` loads everything and disables release, so rooms enter synchronously (harness, previews).
- `tests/regression/asset_loading.js`, `asset_streaming.js` (budgets, cinematics, failures, leaks), both in the harness.
- `tests/perf/check_performance.py`: every campaign level against `tests/perf/budgets.json`, and a leak loop.

## Delivery

`python tools/build_prototype.py --dist build/dist --optimize` writes the same art in fewer bytes (`tools/delivery.py`): PNG
as lossless WebP where smaller, each decoded again and compared pixel by pixel; files named by content under `a/`, so a host can
cache them forever; `index.html.gz` and a `_headers` file. PNGs with a colour profile or gamma are shipped unchanged.

A lean checkout (game, tools, tests; no source boards) is described in `tools/lean_checkout.py`.

## Adding artwork

- **A new atlas** follows the existing patterns. Use `loadAtlas` for a cast or character sheet, `LAZY_CASTS` for a
  level cast (rooms that show its characters request it; `lazy_levels` is only an early-fetch hint),
  or `AM.img(src,'level')` plus `KITS_12.push({k,im,a:AM.byImg.get(im)})` for a kit. The Pillow room renderer
  (`tools/roomrender/engine.py`) parses these forms.
- **A new painted room** needs nothing extra: its plate is requested when the room or a neighbour is entered.

## Measurements (2026-12-05, history)

Measured in headless Chrome from a local HTTP server. Memory is the summed unique memory of the Chrome process tree,
and "decoded" is the asset manager's own count. "Before" is the last single-file build (commit 281d872, rebuilt for
the comparison and not committed).

| | Single-file build | External artwork |
|---|---|---|
| Page | 152.9 MB | 1.14 MB |
| Downloaded before play | 152.9 MB | 47.6 MB (page + 36 shared + the first room's needs) |
| Boot to playable | 14.7 s | 3.1 s |
| Browser memory at boot | 2,452 MB | 1,424 MB (−42%) |
| Browser memory in Level 1 | 2,433 MB | 1,415 MB |
| Full distribution | one 152.9 MB file | 1.14 MB page + 84 files, 113.8 MB (lossless, unchanged) |

- **Loading during play.** The Skyrail + Steamworks chain (diner → train → station → entrance → hallway → balcony →
  Level 3) had every room preloaded before entry: no stall frames, no loading screen.
- **Release.** Decoded artwork peaks at 778 MB in the chain and falls to 430–460 MB once Level 3 starts, when the 20
  Skyrail/Steamworks/Haven assets are released.
- **Level starts.** These can show the loading screen for under a second (prologue: about 0.7 s locally).
- **Lazy mirroring** alone halved decoded frame memory at boot (1,130 → 557 MB) with bit-identical pixels.

Per-level groups (`python tools/build_prototype.py --report` → `build/prototype_assets.json`):

| Group | Size |
|---|---|
| Shared | 32.2 MB |
| Hero outfit sheets (cached) | 13.5 MB |
| Prologue | 11.9 MB |
| Level 1 streets | 21.4 MB |
| Level 1 cinematic rooms | Skyrail +10.6, station +6.0, entrance +5.6, hallway +11.1, balcony +10.4 MB |
| Level 2 | 2.2 MB |
| Level 3 | 2.4 MB |
| Level 5 | 1.9 MB |
