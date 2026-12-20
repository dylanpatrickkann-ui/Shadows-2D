# City of Shadows — Haven / Fang's Point HD art handoff

**Author-approved source-art package — 20 December 2026.** This is the 47-sheet production batch from the City of Shadows 2.5D RPG art conversation. The artwork is approved at sheet level. It is **not yet sliced, registered, composited, tested, or committed to Git**. Claude owns extraction and integration.

## Start here

- Target: `dylanpatrickkann-ui/Shadows-2D`, branch `feature/fangs-point-wrench-blocking`, draft PR #33 (do not merge to main or disturb another agent's work).
- Read the current `design/levels/fangs_point/INTEGRATION.md`, `design/gdd/briefs/fangs_point.md` and `design/characters/sophetia_visual_reference.md` before changes.
- Read `CLAUDE_INTEGRATION.md` for Director mapping, actor synchronization, Blue Rose composition, and tests.
- Read `EXTRACTION_RECOMMENDATIONS.md` before importing. `FRAME_CROPS.json` and `FRAME_CROPS.tsv` offer 275 proposed frame/item crop rectangles using actual opaque silhouettes instead of blind equal cells. These are advisory, not an engine importer manifest.
- `APPROVALS.tsv` lists each accepted sheet, its reading-order mapping and specific issues. `PROVENANCE.json` maps the original generation filenames and source references; `SHA256SUMS.txt` verifies originals.
- `SOPHETIA_LIGHT_RENDERING.md` is the author's explicit decision to favor runtime vector/particle light effects.

## Contents

| Folder | Sheets | Purpose |
|---|---:|---|
| `original_pngs/01_emera_wrench/` | 1 | Corrected six-frame wrench throw, canonical teal jacket and backpack |
| `original_pngs/02_sophetia_atlas/` | 24 | HD character locomotion, dialogue, portraits, hurt/KO, light/onyx/ward gestures, ritual and utility, refugee/aid, equipment |
| `original_pngs/03_fangs_point_cinematics/` | 14 | Grab/drag/break; hostage; surrender; railing; boarding; sabotage, plunge, climb, repair, deceleration and wet recovery |
| `original_pngs/04_blue_rose/` | 8 | Definitive 36-ft schooner master, bare/damaged hull, separate deckhouse, rail layers/gate, healthy/damaged/repaired drive states |
| **Total** | **47** | **275 recommended frame/item cuts** (including assembled-reference views, portraits and props) |

All packaged PNGs are byte-identical to the approved originals, with descriptive filenames. The old reference sheets and recovered environment art are deliberately not duplicated. Their reference paths/hashes are recorded in provenance; use the repository's already recovered/staged assets. The archive is an interchange handoff, not a shipping texture pack.

## Canonical decisions

- **Evan:** HD benchmark in project sources. Blond, brown bomber jacket over charcoal hoodie and light shirt, ripped blue denim, burgundy/cream sneakers. Never revert to the old scarf/gloves/black trousers.
- **Emera:** teal jacket, cream shirt, brown backpack, goggles, dark curly ponytail, cargo pants, tool belt and brown boots. Replace old red throw stand-in.
- **Sophetia:** Dec 19 master remains definitive, not the old atlas. See locked palette in the repo and this package's extraction guide.
- **Blue Rose:** small **36-ft (approximately 11 m)** civilian cargo schooner, navy/brass Art Deco hull, open timber deck, single rear deckhouse, blue rose insignia, exactly six independently switchable drives (three per side). Supersedes the large liner, blimp, and worn berth placeholder.
- **Cinematics:** animate individual actor sprites through Director. No flattened character/background stills. Props, beams, particles, cables, railing and drive state layers stay independently controllable.

## Scope boundaries

This package completes the art production list agreed in this conversation, **not the entire vertical slice implementation**. Fang's Point's current integration inventory also calls out the Xeras split, doorknob close-up, Alex/Rose/Sadem window confrontation, foreground crane occlusion, Guardian/follower/hazard logic and other implementation gaps. Audit those against current registered art before commissioning more. The five existing cinematic files are drafts. Do not change the Act I end card at the fall: repair and post-splash poses are available for the Chapter Six continuation unless the author changes the cut.

The raw sheets have not been retouched or recolored after approval. Several require low-alpha-matte cleanup and hand/foot/contact registration before engine use; detailed issues are documented. A few generated geometry details differ slightly across views, so verify actual composites instead of assuming perfect pixel alignment.
