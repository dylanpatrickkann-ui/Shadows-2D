# Reuse plan — master art library and Emera's crafting

The six sheets are shared source assets, not an exclusive level library. Keep the original PNGs under art/source, derivatives in the existing normalized sheet/atlas pipeline. One semantic item definition per gameplay object; multiple art representations may point at it. Art existence does not confirm an item, recipe, stat, rarity, price or character ownership.

## Suggested classifications
- `environment`: architectural shell and furniture (walls, doors, floors, windows, beds, desks, cabinets).
- `prop`: standalone world art, e.g. phone, speaker, tools, bins, boxes, bottles.
- `interactable`: a prop with gameplay behavior or state, e.g. lamp, door, stereo, board, hoodie; definition/logic separate from art.
- `icon`: centered, transparent inventory/equipment representation, normalized to current UI cell standard (check current engine, do not invent new fixed size).
- `material`: candidate Emera crafting resource, not a registered crafting recipe.
- `inspection`: detailed image for future examination interfaces; preserve high-resolution originals.
- `decal`: posters, photos, stickers, graphics applied to existing art.

Tags are recommendations, not a new required registry schema. Cross-tag existing IDs rather than duplicating them.

## Emera — electronics candidates
| Source art | Potential reuse | Status |
|---|---|---|
| Capacitors, resistors, diodes, ICs, LEDs, connectors | Circuit materials | Icon candidates only |
| Wire, solder, tape, coils, relays, switches | Assembly/electrical materials | Icon candidates only |
| PCB, salvage boxes, component bins | Salvaged electronics/material bundles | Icon candidates only |
| Power supply, batteries | Power-system components | Icon candidates only |
| Soldering iron, meter, pliers, screwdrivers, cutters, tweezers | Workshop/diagnostic tools | Props/icons; no recipes |
| Parts drawers, tool trays, desk lamp | Workshop/lab set dressing | Reusable props |

Use grouped components on world desks; detailed original parts for icons. If an existing item already has an icon, do not silently replace it; compare and retain existing IDs. Alex's possible repair/salvage utility remains deferred; Emera crafting specifics remain open.

## Personal belongings and world reuse
| Art category | Other applications |
|---|---|
| Beanie, hoodies, jeans, jacket, shirts, belt | Equipment icons, wardrobe/shop decor, future variants |
| Skateboards, board decals | Equipment and shop display, possible cosmetics |
| Cigarettes, bottles, flask, cans | Existing consumable icons, bar/party props; do not introduce new effects |
| Phone, headphones, keys | Inventory/quest icons, civilian rooms |
| Books, notes, photos, notebooks | Libraries, schools, labs, quest art |
| Posters/stickers | Residential, shop, alley decoration; lore review before placing occult motifs |
| Backpacks, clothes, shoes, hampers | Bedrooms, shops, NPC clutter |
| Food containers, cups, dishes | Diner/bar/street decor |
| Fan, speaker, toys, plant, decorations | Residential/commercial interiors |
| Red vial, pills, crystals in sample icons | Library candidates only; compare established ichor art, do not create new mechanics |
| Made bed and storage variants | Other residential interiors, potentially Darcy's room |

## Derivative quality checks
Use identical icon padding and readable silhouettes. Keep alpha clean; strip board backgrounds and sample icon frames. Preserve world/inspection art separately. Keep a source-to-derived mapping for provenance and future replacement. Review item icon consistency in inventory at actual scale; don't blow up room props just because an inventory icon is detailed.
