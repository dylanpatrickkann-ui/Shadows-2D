# Claude integration handoff — Subterranean EDK

## Objective
Integrate all 16 approved original artwork boards into reusable, scoped environment atlases for the Godot build of dylanpatrickkann-ui/Shadows-2D. Preserve current progress, existing asset keys, story, and level ownership. No new gameplay rules or balance changes are authorized. Author art approval is recorded in art_package.json.

## Before importing
1. Pull/inspect the current main or the author's chosen integration branch. Read current CLAUDE.md, CURRENT_ART_OBJECTIVES.md, INTEGRATION_QUEUE.md, design/infrastructure/art_packages.md, design/rules/render-scale.md, design/rules/art-registry.md, and existing wilderness/Imperial settlement EDK integration records. Inspect current Godot loader and relevant Act II masters; do not assume the historical browser runtime is authoritative.
2. Confirm all original PNGs against SHA256SUMS. Preserve their bytes under the package's source provenance; never upscale/repaint originals.
3. Review proposed_targets.json and asset_inventory.json. Crops are tight bounding boxes estimated from the actual non-magenta silhouettes (with small padding except tightly adjacent web pieces); not final reviewed alpha crops. Keep disconnected fragments belonging to their prop together (overturned cart, broken rail, rubble, etc.), but cut the four stepping stones and the SUB-10 header/brace as individual assets. Check the two top-left web crops manually, including any possible neighboring silk. No fixed-grid cutter.
4. Allocate 10 contiguous new kit image slots using the live repository's registry tool (e.g. python tools/registry.py --free if still applicable). The provided source manifest has no targets intentionally: numbers depend on main. Use prepare_targets.py --first-im N in the EXTRACTED PACKAGE DIRECTORY to add proposed kit targets after reviewing them. If current tooling changed, adapt targets without changing source identities. Never approve a source-only import as if the atlases had been built.
5. If kit ids collide with existing records, resolve collisions deliberately and retain the source asset ids or documented mappings. Recheck the current next free slot if another branch integrates art first.

## Processing
- Use the supported package pipeline (./shadows art import <extracted folder>). Stage first, inspect overlays and contact sheets on both dark and light grounds; fix crop recipes, not original PNGs. Use magenta soft key and native source density cap (suggest 4). Split atlases by family/size if necessary; obey current texture limits and level-scoped loading. Use modern registry and Godot integration conventions.
- Keep all 99 proposed assets accounted for in final inventory: integrated, deliberately unused, or blocked with a reason. Proposed crops, dimensions, anchors and roles are tuning suggestions; verify in engine against Evan at 68 logical px. Never resize every piece to the same cell.
- Floor tile seams: SUB-02's three square patches are only seamless in intent; crop exact clean rectangle, test repeats in both axes, and derive corrected tile variants if visible seams exist. Preserve originals. Walls SUB-01, SUB-09 stream/banks, and SUB-16 repeating strips likewise require seam tests. Match ends with derived seam/overlay corrections where necessary; do not claim repeatability until tested.
- Magenta edges: inspect fine web strands, the glass lantern, lavender geode, glassy crystals, rope bridge, rail gaps, arch openings, and paired columns with cutout spaces. Dark cavern interiors are painted and should stay opaque; negative spaces in timber supports/ropes/webs must remain transparent. Preserve genuine violet mineral color. No global hue changes.
- State swaps: use shared canvas and common scale, bottom/wheel/deck registration as appropriate. Validate ore pairs, square supports, cart empty/loaded and intact/broken bridge. Cart art has no separate wheel sprites; optional wheel separation is a later reviewed task.
- Lighting: add procedural glow/point lights for luminous crystals/fungi only when supported; no external bloom is in the boards. Do not tag them as Beyond. Static water pieces are visuals only; separate shore banks are suitable for later water work. No arbitrary water physics.
- Use manual colliders at the base of solid formations, not the entire painted height. For portals and timber supports, only jambs/posts should block (threshold stays traversable). Foreground/parallax are decorative and non-colliding. Raised walkway/bridge/ladder/stair art is not an authorization to introduce new elevation/climbing physics: use current room exits/flat crossing mechanics or document capability gaps. Keep anchor and collision suggestions distinct from runtime authored collision.

## Demonstration rooms and eventual usage
First stage a small visual test/demo level (separate from narrative, name per live convention): natural cave with dust/bedrock and tunnel portals; ore cavern with all four state pairs, crystals and fungi; abandoned mine with timber supports, rails, carts, props and bridge illustrations; creature den with webs and eggs; water chamber with static pond plus independent banks/stepping stones; a large deep cavern showing parallax and foreground. Demonstration should use representative modular construction, not one monolithic painted plate. Include a scale-check with Evan. Demonstrate no unintended background seam, transparent holes, no accidental solid foreground, and stable state swaps.

Then identify appropriate existing greybox destinations (verify current files):
- E2 Ostet cave (e2_cave)
- A1 Alainne ore road and cave (a1_orepath, a1_cave)
- Optional related underground predator/rocky den in Alainne exploration and A2 Calais / A3 Geralt Manor if those rooms warrant it.
- S2 Ardenne catacombs and S3 Fort Grossir maintenance tunnels can reuse natural passages and formations where appropriate, but still need dedicated masonry/crypt/fort architecture later.
Do not force generic rock assets into a distinct designed place just because they now exist. No new story beats, combat stats, resource recipes, loot, room links, progression or puzzles without author approval. Existing mining and quest behavior should be preserved. If natural caves already have hand-authored layouts, follow generated-room adoption/revision system and review before editing.

## Acceptance criteria
- 16 original files promoted byte-identically, checksum and approval provenance recorded.
- 99 unique asset IDs tracked, extraction results documented; no unwanted magenta speckling, clipping, or adjacent item fragments; no duplicate IDs/slots.
- Source-derived crop/build recipe reproducible, no silent destructive edits, resource and atlas limits checked.
- Paired art reviewed at actual gameplay scale. Test floor/wall/rail/parallax joins; note unsolved flaws rather than marking perfect.
- Test room snapshots in Godot, art QC, registry validation, current build graph, relevant Godot and campaign regression tests. Record commands and actual outcomes; if a check cannot run, state why. Verify load and appropriate atlas scope, not just registration.
- Update CURRENT_ART_OBJECTIVES.md, INTEGRATION_QUEUE.md, appropriate inventory/registry/tracker entries, and a new integration record with source/processed/integrated/tested/author runtime review statuses. Source approval is not in-engine approval.
- Deliver a concise report with what was integrated and what still awaits author's review. Do not merge without applicable permission.

## Optional follow-ups (not included/approved here)
Dedicated crypt/catacomb and fort masonry kit, Mist-transformed cave variants, seamless water-only textures, independent moving wheel art, swinging lantern/hoist animations, interactive mine/crafting design, and elevated movement. Treat these as separate tasks if requested.
