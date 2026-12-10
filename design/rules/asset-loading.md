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

Scopes:

| Scope | What | Loaded | Released |
|---|---|---|---|
| `shared` | Hero and main-character atlases, NPC sheet, portraits, drone, haven_props, the older kits (im 0–11) | At boot, in the background while the menu shows | Never (cached) |
| `level` (level sheets, Phase 7B) | Story NPC sheets owned by levels (see "Level sheets") | With the levels and rooms that name their actors | With the level |
| `cached` | Hero outfit and scene sheets (`LAZY_SHEETS`) | On the level or appearance rule that asks for them | Never (main characters) |
| `level` | Cast sheets (`LAZY_CASTS`), the new kits (im 12+: Haven street, Skyrail, Steamworks), painted plates and composites | When a room needs them, or for the whole level through a cast's `lazy_levels` | On a level change, or least-recently-used when decoded memory passes `AM.budget` (256 MB) |

**Room needs.** On `enter(k)` the manager walks the room's own data and collects:
- kit frame ids, through `HENV.frames[id].im`;
- cast characters, through `META[id]._cast`;
- painted and composite images;
- cinematics that play in the room, or that the room names;
- other room ids, which mark rooms reachable from this one.

This needs no hand-written asset lists. It follows the content, including cinematic hand-offs (the breakfast
cinematic's move to `steamworks_train`, each Steamworks cinematic's move to the next room).

**Preload.** Assets of rooms reachable within two steps are prefetched as soon as the current room's own assets
have started. The current room's assets jump the queue. Up to 6 fetches run at once, and each image is decoded
(`img.decode()`) before it counts as ready.

**Loading gate.** While the shared set or the current room's needs are pending, `loop()` does not step the game.
Timers, cinematics and physics wait. The last frame stays on screen for 0.25 s, then a loading screen with a
progress bar (by bytes) appears. `ENVOK()` is true only when the room's art is ready, so background caches are
never baked with missing pieces.

**Frames.** `loadAtlas` cuts each frame into a right-facing canvas and adds the left-facing copy on first use
(`mirrorPair`). Pixels are identical to the old eager mirroring. Most frames never face left, so this halves frame
memory. The decoded source image is dropped after cutting.

**Release.**
- Kit images and plates release by removing `src`; such an image draws nothing and does not throw.
- Cast sheets release by deleting their frames, and `regCast` keeps the slicer so they can be cut again.
- Re-entering a room re-fetches what it needs, normally from the browser's HTTP cache.

**Diagnostics.**
- A file that fails to load is logged once, with its path, the URL tried, the level and room that needed it, and a
  hint.
- The image is left empty (a broken image would make `drawImage` throw).
- A red badge in the corner names the missing file during play.
- A kit frame drawn without being requested is loaded at once and logged as a "late" frame, which means the room's
  needs missed a reference.
- `window.S2D_ASSETS.summary()` reports scopes, bytes, decoded memory, missing and late assets.

**Tools and tests.**
- `AM.pinAll()` loads everything and disables release, so rooms enter synchronously exactly as the embedded build
  did.
- `tools/proto_serve.py` serves the repo plus a patched page on `study.test` for Playwright. The regression
  harness, screenshot and preview tools all use it.
- `tests/regression/asset_loading.js` runs unpinned and checks lazy loading, prefetch, release, budget eviction,
  diagnostics and the full Skyrail + Steamworks chain.

## Phase 7B: profiling, ownership and lifetime (2026-12-10)

**Profiler.** `./shadows profile assets | level <id> | campaign | compare A B | baseline P --out L` (`tools/perf_profile.py`)
runs the real page unpinned in headless Chrome, cold (HTTP cache disabled) then warm, and writes
`build/reports/perf/<name>.{json,md}`. Per asset (`AM.profileRows()`): id, source, scope, category, dimensions, encoded
bytes, estimated decoded bytes, load and decode ms, loads (re-fetches), hits, misses, releases, errors, owners
(level/room that requested it), holds, need/want, residency and last use. Per frame: update and render CPU ms by state
(explore, dialogue, cinematic, script, encounter, loading). Transitions: time the loading gate stays closed. Memory:
**estimated decoded** (the manager's count, never a GPU measurement), JS heap (`performance.memory`) and the measured RSS
of the whole Chrome process tree (includes GPU/renderer processes; not attributable to textures). Counters are always on
and cheap; the event log (600 entries) only while `AM.profile(true)`.

**Level sheets.** Story NPC atlases that used to be `shared` (decoded at boot, never released) are `level` scope:
Darcy, Chuck, Chuck/Evan diner, the Level 5 cast (+ illustrated Evan), the hospital escape cast (+ illustrated Evan),
the dockworkers, and the illustrated replacements of Alex (study, hospital), Xeras and Sadem (`LEVEL_SHEETS`). A sheet
loads for every level whose rooms or room cinematics name one of its actors (or seat Chuck in a booth), for any room
that names one, and is released with the level. Safety net: a frame read before its sheet was requested loads it at once
and is reported as late (`AM.late`, console warning), like a late kit frame. The regression and profile runs report none.

**Ownership holds.** `AM.hold(owner, keys)` / `AM.unhold(owner)`: held assets are never released (stats.protected). A
running cinematic holds its room's needs (`cine:<id>`), so hand-offs between rooms cannot unload art under it.

**Bounded cache.** `cached` sheets (hero outfits) stay unless decoded memory passes `AM.budget`; then, after level
assets, cached sheets whose owner character is not in the story party go least-recently-used first. A party member's
sheet is never evicted; `ensureSheet` loads a released sheet again. An eviction pass also runs when a finished load
pushes memory over budget (not only on room entry). Shared assets are never evicted.

**Policy** (`AM.policy`, all run-time configurable): `prefetch_depth` (2 rooms), `evict_cached` (true), `prefetch_cap_mb`
(null = no cap: speculative prefetch is skipped beyond this estimated decode), `trim_frames` (false, below). Fetch
concurrency stays `AM.maxActive` (6); decodes are async per image.

**Frame trim (opt-in, author decision A10).** `tools/atlas_trim.py` writes `art/atlases/prototype/atlas_trim.json`
(generated; each atlas's sha256; stale entries are dropped by the build): per frame, the alpha bounds padded by 2
logical px and aligned to the atlas density. With `?trim=1` (or `window.S2D_TRIM=1`) loadAtlas cuts only those bounds;
the frame keeps its full cell size (`fw`, `fh`) and offset (`ox`, `oy`), and a global `drawImage` mapping draws it where
the full cell would draw. Nearest-neighbour at fractional scales, smoothed upscales and rotations draw the reconstructed
full cell (bounded LRU of 96). Measured: peak estimated decoded 745 → 290 MB on the campaign run. Not bit-identical for
every smoothed scale (Chrome's sampling depends on the texture size: up to 20/255 on edge pixels at some fractional
scales; identical at the engine's 1:1 paths and in the regression suite), so it is off by default
(`tests/perf/trim_identity.js` proves default draws identical to the pre-7B cut).

**Budgets.** `design/infrastructure/perf_budgets.json` (from the measured baseline, warnings only) and structural checks
(textures over 4096 px, big shared atlases, duplicate textures, stale trim bounds): `./shadows profile check` /
`structure`. The development report, the AI context (`registry/performance.json` from the committed
`design/infrastructure/perf_baseline.json`) and the Studio (`/api/perf`) show them. Atlas audit: `./shadows profile atlases`
(`tools/atlas_audit.py`, read-only recommendations).

## Phase 7C: the manager core is a shared module (2026-12-10)

The manager's core moved unchanged into `engine/shared/assetfx.js` (`AssetFX.create(hooks)`, inlined by the build at
`/*@include engine/shared/assetfx.js*/`). `AM` is still one object with the same API; the engine builds it with

    const AM = AssetFX.create({base: ASSET_BASE, info: ASSET_INFO, trim, extraDecoded, cachedOwner, party});
    Object.assign(AM, {needCache, roomNeeds, enterLevel, enterRoom, lateFrame, lateSheet, category, pinAll});

**In the module (no engine globals):** entries and scopes (`key`, `url`, `entry`, `img`, `slice`), the fetch queue
(`request`, `done`, `pump`, `start`; needs first, `maxActive` at once, decode before ready), `release`, holds
(`hold`, `unhold`, `held`), the profiler (`P`, `log`, `profile`, `mark`, `profileRows`), memory (`decoded`,
`noteDecoded`, `budget`, `evict`, `releaseCached`), missing-asset reports (`report`), readiness (`ready`,
`sharedReady`, `blocking`, `progress`), `policy` and `summary`.
**Hooks:** `base` (URL prefix), `info` (path → [bytes, w, h]), `makeImage()`, `now()`, `extraDecoded()` (the frame-trim
LRU), `cachedOwner(key)` (character owning a cached sheet), `party()`, `trim` (policy default), `log(msg)`.
**In the engine (reads game data):** `roomNeeds` (walks room data, casts, sheets, cinematics), `enterLevel`,
`enterRoom` (needs, prefetch ring, eviction), `lateFrame` / `lateSheet` (late-load safety nets), `category` (asset
kinds from the registrations), `pinAll` (tools and the regression harness).

Behaviour was verified unchanged: regression 94 values / 0 unexpected differences, asset loading 20/20, Phase 7B 36/36,
plus `tests/phase7/assetfx_node.cjs` (18 checks with fake images: concurrency, need-first ordering, hits, holds,
budget eviction, party-aware cached eviction, error reports, profiler rows, policy).

## Adding artwork

- **A new atlas** follows the existing patterns. Use `loadAtlas` for a cast or character sheet, `LAZY_CASTS` for a
  level cast (set `lazy_levels` only if the whole level needs it; rooms that show its characters request it anyway),
  or `AM.img(src,'level')` plus `KITS_12.push({k,im,a:AM.byImg.get(im)})` for a kit. The Pillow room renderer
  (`tools/roomrender/engine.py`) parses these forms.
- **A new painted room** needs nothing extra: its plate is requested when the room or a neighbour is entered.

## Measurements (2026-12-05)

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
