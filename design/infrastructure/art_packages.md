# Art packages: ingestion, staged review, approval and QC

Art from ChatGPT (or any artist) arrives as a **package**: a zip or folder with `art_package.json` at its root and the
artwork beside it. `tools/art_ingest.py` processes it in a staging area; nothing canonical changes until the author
approves it explicitly. Approval is a statement in the manifest plus a command; it is never inferred from a file
existing, from its folder or from its name.

```
./shadows art import incoming/courier.zip            # validate + stage + QC; prints the review path
./shadows art import incoming/courier.zip --approve --yes   # same, then promote (only if every check passes)
./shadows art approve example_courier --yes          # promote a package staged earlier
./shadows art review example_courier --anim          # visual QC with contact sheets and animated previews
```

Example: [`examples/art_package.example.json`](examples/art_package.example.json) (the test generator
`tests/pipeline/make_example_package.py` builds a matching zip with placeholder geometry).

## Manifest (`shadows2d.art_package/1`)

| field | |
|---|---|
| `format`, `id` | `shadows2d.art_package/1`; snake_case package id (becomes `art/source/<id>/`) |
| `approval` | `{status, by, date, notes}`; `status` ∈ approved, design_approved, candidate, reference_only, superseded |
| `files[]` | `{path, kind, key?, approval?, matte?, grid?, ramp?, holes?, despill_edge?, notes?}`. `kind` ∈ character_sheet, animation_board, costume, portrait_sheet, environment_board, prop_board, enemy, pair, effects, plate. `matte` ∈ alpha, magenta, backdrop, white_fx (default alpha for RGBA, backdrop otherwise). A per-file `approval` overrides the package's. |
| `expected.animations` | `{character: [anim names]}`: reported as missing if the build doesn't produce them |
| `targets.casts[]`, `targets.kits[]` | the `shadows2d.board_atlas/1` cast and kit specs (`tools/build_board_atlas.py`). Frames and pieces name a file `key` as `source`; a missing `rect` is filled from the frame proposals in reading order |
| `handoff` | optional path of the handoff manifest this answers |

Rejected outright (nothing staged, every problem listed): no manifest, invalid JSON, unknown format/kind/approval/matte,
absolute or `..` paths, symlinks, more than 400 files or 1.5 GB, a file that is not a decodable PNG/WebP/JPEG, an image
side above 16384 px, duplicate paths or keys, frames naming an unknown file key, animations naming unknown frames.

Matte options (2026-12-12, opt-in): `holes: true` (backdrop matte) keys small see-through gaps in foliage on near-white
boards; `despill_edge: n` (magenta matte) neutralises magenta baked into opaque outline pixels within n px of the edge.
`solid_core: n` (magenta matte, 2027-01-01) keeps everything deeper than n px inside the silhouette opaque and in its own colour, for
subjects as violet as the backing (amethyst); `spill_ref: [r, g, b]` makes `despill_edge` measure the tint against the subject's own
colour (cream silk, brown earth), which the neutral limit misses.
Per kit piece: `matte_opts` overrides the source's options (e.g. `{"holes": false}` for white bark or petals), `erase`
boxes remove separators or neighbours. Per kit: `native_max: N` keeps each piece's native source density up to N
(never upscaled; frame `res` per piece). Per kit piece: `wrap: "x"|"xy"` (repeating strips and tiles) fills the atlas margin with the piece's
other end, so no hairline shows at the repeats. Example: `art/requests/wilderness_edk_v1.board_atlas.json`.

## The 14 steps (`build/art_staging/<id>/`)

1. validate the package; 2. keep the original bytes (`originals/`, promoted byte-identical); 3. SHA-256 every file;
4. find duplicates against all of `art/` and inside the package; 5. propose frames (grid cells or connected components,
rows by vertical overlap, left to right); 6. annotated overlays (`overlays/<key>.jpg`); 7. extract frames with the
board mattes; 8. normalise anchors, pivots and logical scale; 9. pack the runtime atlases; 10. write metadata
(atlas_meta entries, kit JSON, `frames.json`) — steps 7–10 run the real `tools/build_board_atlas.py` with its root
pointed at the staging copy; 11. prepare character-art registry records (status `library`); 12. contact sheets;
13. missing or conflicting animations and ids; 14. `REPORT.md` and `report.json`, plus QC in `qc/`.

Conflicts that block approval: the meta id already exists from another source, a character already has frames in
another sheet, a kit frame id exists in another kit (the engine merges kits by frame id), or the kit image slot `im` is
taken. Resolve them in the manifest and import again.

Re-importing an unchanged package (same bytes, same pipeline and tool versions) reuses the staging and rebuilds nothing.

## Approval (`shadows art approve <id> --yes`)

Refused unless: the staged import is OK, every file is recorded as `approved`, there are no conflicts, and no canonical
file the approval would write changed since staging. Every write is planned and checked first, then written atomically:
originals into `art/source/<id>/` (never overwriting different bytes) with `PROVENANCE.json`, runtime atlases and kit
JSON, the `atlas_meta.json` entries, `art/requests/<id>.board_atlas.json` (so `shadows build` reproduces the atlases),
the library `art/sheets/<id>/` and the registry records. Candidate and reference art can be staged and reviewed but is
never promoted. Placing the new art in levels and wiring new casts or kits into the engine loader are separate steps.

## Visual QC (`tools/art_qc.py`)

`shadows art review` checks every atlas in `atlas_meta.json`, every kit, and the portrait atlas, and writes
`build/qc/REPORT.md`, `report.json` and annotated WebP contact sheets (`--anim`: animated WebP previews per animation).
Results are cached by metadata and image hash. QC reads art; it never modifies it.

**Errors** (structural, definitive): missing image or alpha channel, texture above 16384 px, duplicate frame names, frames
outside the image, animations naming missing frames, empty frames, overlapping kit rects.

**Warnings** (heuristics for a person to judge): art touching the cell edge (cropping), opaque cell corners (background
left in), feet off the anchor line, scale changes inside a looping animation, horizontal jitter (walk/run exempt),
repeated identical frames, density below what the rooms that use the atlas display at their zoom, mostly empty atlases,
textures above 8192 px, kit pieces opaque along three or more edges (surface roles such as wall, floor, sign or
poster are rectangular by design and exempt).

## Memory and fidelity

Atlas density, lossless WebP and logical sizes follow `art/README.md` and `design/rules/render-scale.md`; the import
reports each atlas's pixel size so the memory cost per level can be added to the integration report. Approved art is
never downscaled or re-encoded lossily by these tools.
