# Room PNG renderer

One-time setup:

```sh
python -m pip install playwright
python -m playwright install chromium
```

Render directly from the checked-out JSON and artwork:

```sh
python tools/render_room.py prologue_party '0,0'
python tools/render_room.py prologue_party '1,0' --guides -o build/kitchen.png
python tools/render_room.py prologue_party '2,0' --spawn from_roof
```

The command prints only the output path on success. Default output is
`build/room_renders/<level>_<room>.png`. Images use the game's normal canvas size
and camera framing; a large room may need another `--spawn` to review its far end.

This reuses the desktop editor's preview builder and the actual game renderer.
It reads current master files without rebuilding or editing the playable HTML.
Assets are served directly from the checkout through an in-process Playwright
route, with no web server or external site. Menus and gameplay simulation are
skipped; random values are seeded and `--time` selects a fixed animation time.
The default image includes the normal game HUD. `--guides` adds the editor's
floor band, collider, spawn, object and light guides.

Only registered JSON-backed levels are supported. Missing rooms, spawns, images
and JavaScript errors fail the command instead of silently saving a bad preview.
Use `--browser /path/to/chrome` or `CHROME_EXECUTABLE` for an existing browser.
This renders a static view; gameplay and interaction checks remain separate.
