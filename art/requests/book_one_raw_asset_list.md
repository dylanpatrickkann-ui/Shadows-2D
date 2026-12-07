# Book One raw asset list

`book_one_raw_asset_list.csv` lists every raw graphical asset (painted backgrounds, kits, character/NPC/creature
sheets, machinery, props, effects, portraits, UI) needed to complete Book One, derived from the manuscript and
`design/adaptation/` (see `asset_inventory.md` there for the reasoning and canon tags).

- One row per asset; ids are `BG-`, `KIT-`, `CH-`, `NPC-`, `CR-`, `MV-`, `PR-`, `FX-`, `PT-`, `UI-`.
- `Progress`: Not started / Requested / Received / Approved / Integrated.
- Mist/damaged variants of a location are overlay layers on the base painting, not separate repaints.
- Code-only effects (precog ghosts, time-stop colour drain) are excluded; only their painted inputs are listed.
- Delivery specs follow `art/README.md` (density 4, 448 px cells, feet at (56,108), hard alpha, no baked labels/shadows).

When an asset is ordered, create its `<id>.artreq.json` from `_template.artreq.json` and update `Progress` here.
