# Build (generated)

Everything here is produced by `tools/` — never edit it by hand.
- `registry.json` — every id ChatGPT may use (`python tools/build_registry.py`)
- `gpt-pack/` — what you upload to ChatGPT: schemas, registry, guides, examples
- `bundle/bundle.js` — what the engine loads: levels, dialogues, props (`python tools/build_bundle.py`)
