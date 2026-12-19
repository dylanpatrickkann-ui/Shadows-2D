# Visual review gallery

Phone-friendly screenshots of every level, room, encounter and cinematic, newest changes first.

**Bookmark:** <https://github.com/dylanpatrickkann-ui/Shadows-2D/tree/main/ai_context/gallery>

It is an extension of the AI context pipeline (`tools/build_ai_context.py`, `.github/workflows/ai-context.yml`), not a
separate system. Content comes from the level files through the same registry helpers, so nothing has to be registered.

## What is stored where

| what | where | lifetime |
|---|---|---|
| Index, one page per level | `ai_context/gallery/README.md`, `levels/<level>.md` | committed, regenerated |
| Thumbnails (720 px WebP, about 30 KB) | `ai_context/gallery/thumbs/<level>/<shot>.webp` | committed; names are stable and a file changes only when the picture visibly does |
| Fingerprints, dates, links | `ai_context/gallery/gallery.json` | committed |
| Full resolution (1920×1088) | artifact `visual-review--<level>.html`, one self-contained page per level | 30 days, or until a newer page replaces it |
| Whole-room overview | `ai_context/previews/rooms/` (the existing room renderer) | linked from the level pages |

Artifacts are uploaded un-zipped, so a page opens straight in the phone's browser. GitHub requires being signed in.

## How a picture is made

`tools/review/capture.js` drives the real engine through the regression harness hook: the canvas the player sees, at the
game's camera and zoom, with people, props and lighting.

- **Room**: the arrival point that shows the most people and props, plus a second view for wide rooms. Rooms that look
  different by story state get one shot per state.
- **Encounter**: the fight started and frozen on an attack wind-up.
- **Cinematic**: up to three clear frames spread over its length.

## What is captured again, and what counts as "changed"

- The **render fingerprint** (engine code, the level's files, the art it loads, the capture tool) decides which levels
  are captured again.
- The **content fingerprint** (the item's own data) decides the "changed" date and the order. An engine edit therefore
  refreshes pictures without pushing every room to the top.

## Order of a run

1. Capture. 2. Upload new full-resolution pages. 3. Commit the index that links them. 4. Only then delete the pages they
replace. 5. Fail the run if anything did not render.

- A shot that fails keeps its previous picture, is marked on the level page, is listed in the run summary and is tried
  again on the next run. If the browser does not start at all, no picture changes.
- A failed upload keeps the previous page and link.
- Deletion is limited to `ai_context/gallery/thumbs/**/*.webp` whose room, encounter or cinematic is gone, and to
  artifacts named `visual-review--*.html` made on the same branch that the index no longer links. Artwork, atlases and
  source files are never candidates.

## Running it

- **Automatic:** every push to `main` that touches content, art, engine code or tools.
- **By hand:** Actions → *Maintain AI context* → *Run workflow*. `review_levels` takes level ids (or `all`) to get fresh
  full-resolution pages, for example after the 30 days are over. `force` rebuilds everything.
- **Locally:** `./shadows gallery` (needs Playwright and Chrome), `./shadows gallery render --levels level1_errand --full`.

Settings are in `tools/ai_context_config.json` under `gallery`. Tests: `python tests/ai_context/test_visual_review.py`.
