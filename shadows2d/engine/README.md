# Engine

Game / prototype code. Goal: the engine loads `build/bundle/` (generated from `content/` and `art/atlases/`)
instead of having level JSON and PROPMAP pasted into the code.

Migration: pull `L1`, `L1DLG`, `L2`, `L2DLG` and `PROPMAP` out of the prototype into
`content/levels/...` and `content/props.json`.
