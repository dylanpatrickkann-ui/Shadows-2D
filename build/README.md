# Build (generated)

Everything here is produced by `tools/` — never edit it by hand.
- `registry.json` — every id ChatGPT may use (`python tools/build_registry.py`)
- `gpt-pack/` — what you upload to ChatGPT: schemas, registry, guides, examples
- `bundle/` — what the engine loads

The committed AI retrieval index lives in `ai_context/` (not here): `python tools/build_ai_context.py`.
