# Haven personal items — approved source-art handoff

Seven approved 1536 × 1024 source sheets, each paired with a schema-validated art request. 42 nominal placements, including angle/state variants and one group of drawing tools. These are original source boards, not finished atlas frames.

## Processing
1. Inspect each sheet before slicing. All are RGB with approximate magenta backgrounds, not true alpha and not exact flat #FF00FF. Use a color-tolerant background mask, edge decontamination and manual checks; preserve fine outlines, holes, transparent-looking glass and red ichor. Avoid deleting legitimate red or purple pixels. Inspect on dark and light backgrounds.
2. Nominal grid is 3 columns × 2 rows (512 × 512); positions are a reading-order guide, not guaranteed safe crop rectangles. Use manual/object-aware crops for crossing objects, especially the sketchpad and backpack. Never clip a prop; split the drawing-tool group into individual sprites as well.
3. Keep high-resolution masters outside the runtime atlas if the pipeline permits. Preserve existing gameplay scale, sprite pivots, item IDs and held-prop attachment points. Do not assume all objects have the same physical size. Map suggested todo_ IDs to the current registry; do not duplicate existing sprites or gameplay items. Verify against approved character-held artwork before replacing any existing variants.
4. Add screen light as a separate effect using Emera Equipment Pack overlays: subtle cyan emission and nearby light spill for active phones, optional pulse for incoming calls, inactive phone unlit. Keep text dynamic in engine. Ichor can use a restrained red emissive overlay; wristbands are plain fabric and never emit light.
5. Integrate using the current project atlas pipeline, test inventory and held sprites as well as cinematic close-ups and room props. Check phone display states for stable alignment. Test the diner and party props at gameplay scale. No combat stats or item mechanics are specified by this art pack.
6. Keep source art until atlas generation, visual checks and replacement references are verified; then handle source retention/cleanup under the repository's asset policy.

## Reading order (left to right, top then bottom)

### ichor
ichor vial full, ichor vial angled, ichor vial empty, ichor medical pouch front, ichor medical pouch angled, ichor supply box.

Preserve red glowing flakes, not liquid. Use a separate subtle red emission overlay; retain glass highlights and pouch windows.

### evan_sketchpad
evan sketchpad closed, evan sketchpad angled, evan sketchpad blank, evan sketchpad drawings, evan sketchpad half open, evan drawing tools.

Bottom-left open book is wider than its nominal cell; manually crop. Bottom-right is a group: extract each of the three pencils and eraser independently as well as the group. Preserve drawing details.

### evan_wristband
evan wristband front, evan wristband seam, evan wristband angled, evan wristband flat, evan wristband folded, wristband navy.

Evan uses the charcoal fabric band; navy is an optional civilian variant. No electronics or light effects.

### haven_phone
haven phone off, haven phone back, haven phone angled, haven phone call, haven phone message, haven phone home.

Align front-view display states to one pivot and scale; composite readable caller/message text in engine. Reuse Emera pack device lighting with subtle screen spill.

### medical_supplies
gauze roll, antiseptic bottle, medicine bottle, dressing packet, first aid kit closed, first aid kit open.

Preserve consistent medical branding; match gameplay IDs to existing medicine/first-aid items.

### haven_food_drink
takeaway coffee, diner coffee mug, soft drink can, water bottle, snack bag, wrapped sandwich.

For the diner, party, inventory and background clutter. Scale per actual prop size, not source-cell dimensions.

### haven_belongings
keyring, wallet, transit pass, earbuds, backpack, messenger bag.

Use for civilian clutter and inventory; backpack begins above nominal lower row, so manually crop. Preserve holes between cords and straps.

## Status
Art approved by user. Manifests validated against supplied artreq schema. No chroma-key removal, slicing, atlas integration, or live repository verification performed. Proposed sprite IDs and processing details are handoff suggestions. Original ichor source recovered by exact file ID after a filename collision with the phone sheet.
