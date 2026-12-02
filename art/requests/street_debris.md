# Street debris source sheet

Author requested sheet and direct push to main, 2026-12-02. Source: `art/source/2026-12-02_street_debris_v1.png` (1536 x 1024 RGBA). Preserve original unchanged.

Four columns by four rows, left to right:
1. Crumpled paper; newspapers; flattened teal carton; cup, lid and wrapper.
2. Tied rubbish bags; torn packaging and scraps; crushed cans and bottle; flattened delivery packaging and twine.
3. Plaster and stone chips; paving fragments; brick pieces; planter shards, soil and leaves.
4. Brass fasteners and offcuts; conduit and cable; cracked mechanical cover; gears and construct scrap.

Processing completed by `python tools/extract_street_debris.py`; individual sprites and manifest are in `art/sheets/street_debris/`, packed as `debris_*` in Haven kit. Nine small non-solid clusters dress outskirts; no NPCs or traversal changes. Pipeline: cut individual groups with padding, inspect alpha (transparent backing carries colored RGB), premultiply alpha when resampling, size relative to Evan (~68px tall), and pack into the environment atlas. Use sparse clusters along street edges and existing props, keeping traversal and interactions clear. The placement mockup is illustrative, not baked scenery; these should remain separate reusable props.
