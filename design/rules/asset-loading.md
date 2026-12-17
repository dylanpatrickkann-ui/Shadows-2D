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
| `cached` | Hero outfit and scene sheets (`LAZY_SHEETS`) | On the level or appearance rule that asks for them | Never (main characters) |

`LAZY_SHEETS` options (2026-12-17, Rose HD): `hero: <character>` requests the sheet when that character is in the level's
party (`begin`), `outfit_room: <hero_outfit>` only when a room of the level wears that outfit, `merge: <sheet>` adds the
frames to that hero sheet, and `gate: true` makes the loading screen wait for it (`AM.gate`, like a room's needs), so a
hero never shows a placeholder or another outfit's frame while a lazy sheet decodes. `pinAll` cuts gated sheets too.
Rose's four HD sheets are gated lazy sheets: they cost nothing in levels without Rose (their decoded frames, about 190 MB
with the hospital disguise, would otherwise sit in the shared set).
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
