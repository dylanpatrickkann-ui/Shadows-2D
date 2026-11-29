# Bedroom design | Level 4A

## Visual direction
Afternoon, upstairs in the Conant residence above the family bar. Modest, respectable apartment; the room is untidy and personal, not a ruined tenement. Blue-grey plaster, restrained bronze Art Deco geometry, dark wood floor, subdued modern magitek fixtures. Haven has advanced technology, not a historical setting. Alex owns salvaged and secondhand belongings. The workbench is the visual focus, not a gaming setup. No supernatural imagery that implies prior knowledge of the Beyond; use ordinary music/street art and engineering clutter.

## Proposed test geometry
Start from the camera brief: about 4 × 3 m impression, Alex height ~66 logical px. Suggested room width 160–200 px, wall height ~100 px, projected floor depth ~72 px. These are visual design targets, not real unit conversions or final engine values. Fit actual room geometry and projected depth to current renderer. Existing conventions x horizontal, y floor depth (larger nearer), z elevation; positions for ground objects are feet/base. Camera fixed or tightly bounded follow, 2–3x candidate. HUD screen-space, neutral dark outside fill. No scaling physics/collision with camera.

Candidate layout uses a 192 × 172 logical reference rectangle, wall y 0–100, projected floor y 100–172. Coordinates below are approximate footprint spans or wall rectangles; convert to current engine's floor-band/room-origin conventions (older pack commonly uses y 190–340; never blindly copy these coordinates). Adjust for actual extracted art and collision footprints. Preserve a walkable path between door, desk, nightstand and window.

| Element | Reference placement (logical px) | Size / notes |
|---|---|---|
| Back wall | x 0–192, y 0–100 | Plain + subtle Deco panel; avoid excessive ornament |
| Floor | x 0–192, y 100–172 | Wood; repeat carefully, no baked shadows |
| Window | x 30–66, y 28–76 | Open/closed same pivot; independent exterior view; reachable approach x 30–65, y 110–130 |
| Door | x 162–190, y 18–100 | ~80 high, threshold near y 104–116; separate opening |
| Messy bed | x 8–84, y 136–166 | ~76 long, ~30 projected depth; unmade top-left variant |
| Nightstand | x 8–26, y 106–124 | Bodyspray on surface; keep window approach free |
| Desk | x 104–160, y 101–120 | ~56 wide, ~30 high; clear approach from below |
| Chair | x 120–139, y 129–145 | Hoodie overlay or state; leave route around side |
| Board | near x 145–173, y 155–166 | Leaning or flat, no mandatory collision blocking route |
| Small storage / salvage | x 92–104 near desk or below it | Avoid filling central corridor; omit if cramped |
| Posters / pictures | on free wall between window and door | Select ordinary non-occult imagery; no walk collision |

This is a composition sketch rather than authoritative coordinate data. Central passage around x 85–103 plus a route to right-side door must be verified against actual player collision radius. Do not force every proposed prop into room. A little negative space and a coherent route matter more than using all art.

## Desk composition
56px-wide desk as tentative scale: stereo centered (~20–28 wide), removed cover and tools grouped nearby, salvaged adjustable lamp toward right (~15–22 high), a small meter and component tray. Phone within reach. Select only enough clutter to fit. Place lamp, stereo, cover, instruments and tray separately where possible; fine individual capacitors/resistors read as grouped sprites at game scale. Use separate icons or inspection images for detail.

## Lighting and layers
1. Dark outside fill and independent window/exterior backdrop.
2. Wall panels, door/window, wall trim, fixtures and posters.
3. Floor and base trim, separate floor contact shadows where supported.
4. Depth-sorted furniture, characters, board and floor props. Desktop items attached to furniture or sorted as a group so items don't appear through Alex; no accidental floating props.
5. Room lighting pass for world, not HUD; optional emissive bulb/indicator after light map.
6. Screen-space UI and interaction text.

Starting scene: ceiling fixture off/omitted, blinds suppress daylight, cool dim ambient ~22–35% illustrative, one warm desk lamp around #FFD795. Local falloff centered at lamp head and tabletop; tune radius to keep nearby Alex visible without lighting whole room. Avoid a flat orange overlay or giant baked glow. Lamp on/off demonstration requested; actual scene begins on. Window opening may change light only if desired after playtest. Contact shadow support where available; advanced real-time shadows deferred. See committed room-lighting brief for implementation/acceptance requirements.

## Audio / atmosphere (optional)
Quiet room tone, faint downstairs bar activity, subtle footsteps before Darcy enters, phone notification and window movement. No need for elaborate audio engine in Alpha. Keep mood intimate; the scene is a character introduction before the horror escalates.
