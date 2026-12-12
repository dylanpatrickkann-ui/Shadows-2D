# Combat effects and character combat art (presentation layer)

Status: draft (2026-12-11). Presentation only: nothing here changes a hitbox, a timing, a cost, a cooldown, a resource or
an unlock. Combat numbers stay in `content/abilities/` and `content/rules/mechanics.rules.json` (`combat.md`, `stats.md`).

## Engine-managed effects (`CVFX`, `engine/shared/combat_vfx.js`)

Standalone effects are engine objects, never baked into a character frame.

| Feature | How |
|---|---|
| Spawning | `CVFX.spawn({...})` from animation-phase events (the frame on screen when an Art enters its wind / act / rec phase) and from gameplay events the engine already raises (`artDamage`, `killEnemy`, a projectile leaving `S.art.shots`). |
| Attachment | `attach.kind`: `hero` (follows the hero, offset mirrored with the facing), `enemy` (follows one enemy; fades out if it dies or leaves the room), `ground` (under an actor), none = world point (contact points, projectile ends). |
| Playback | own clock: `frames`, `fps`, `loop`, `life`, or `frameFn` (driven by a gameplay phase, e.g. the maw slams on the frame the damage lands). Static pieces (the modular board) are animated procedurally: drift (`vx/vz/vy`), `spin`, `grow`, `fade_in/out`. |
| Transform | `scale`, `sx`, `rot`, `face` (mirroring), `alpha`. |
| Layers | `back` (drawn after the floor effects, before the actors) and `front` (after the actors, before the Arts overlay). |
| Lifetime | killed at `life`, when offscreen by more than 260 px (unless `keep`), on room change (`enter` -> `ACOMBAT.roomReset`). |
| Pooling | dead effect objects are recycled; at most 64 live (the oldest disposable effect yields). `CVFX.stats()` reports live, pooled, spawned, culled, peak. |
| Determinism | no `Math.random` (own xorshift stream); reads game state, never writes it. The regression probe runs a scripted fight with the layer on and stubbed out and compares HP, positions and Sanity. |

Frames come from packed atlases (`shadows2d.packed_frames/1`: trimmed frames, `x, y` atlas px, `w, h` logical,
`res` density, `ox, oy` logical offset of the top-left from the pivot), cut by `loadPacked` into per-frame canvases and
mirrored on demand (`mirrorPair`).

## Alex (`ACOMBAT`, `engine/shared/alex_combat.js`; data `content/presentation/alex_combat_art.json`)

Art: `art/atlases/prototype/alex_combat*.json` (+ `_atlas.webp`), built by `tools/build_alex_combat.py` from
`art/requests/alex_combat.json`. Used for the default hoodie only (`outfits`); other outfits, scripted story poses, the
board, skate rooms, cinematics and dialogue keep their existing art.

- **Phase mapping.** Each Art's 6 frames are spread over the existing phases (`wind`, `act`, `rec` lists of 0-based
  frame indices). The first frame of `act` is the strike/contact frame, so it is on screen in the step the engine applies
  the damage. Frames left after an action (`tail`) play only while the player gives no input; any input cancels them.
- **Combo.** Hit 1 jab, hit 2 cross, hit 3 a finisher chosen when it starts: front kick if the nearest enemy ahead is
  beyond the punch reach of hits 1-2, otherwise hook and uppercut alternate. Same hit data for every finisher.
- **States.** `S.inCombat` rising edge: combat entry, then combat idle (ping-pong); falling edge: entry reversed. Hurt:
  hit_light / hit_heavy (heavy = multiplier >= 1.5 or >= 20 % of max HP) spread over `p.hurtT`. The Agility dodge roll
  plays duck-and-weave / backward lean. KO: the knockdown beat (`knockdown.beat_s`, 0 = off) delays the existing
  `knockedOut()`; the ground recovery plays at the respawn while the screen fades in.
- **Arts.** Shadow Strike (lash, baked), Claw form (claw slash, baked, + rising-claw piece on contact), Shadow Bolt
  (drawn bolt masked out of the launch frame; the engine projectile draws the snapping-jaw loop, impact on contact,
  wisps on a miss), Shadow Grasp (clean cast + channel loop; the tendril is stretched from the hand to each pulled
  target, holds while the engine pulls, withdraws; a miss reaches the ability's range), Savage Rush (hips over the
  root, streak trail), Frenzy (approach on the rush frames; at contact one clip per pulse, left -> right -> left, one
  slash piece per hit), Gnashing Maw (clean cast; the standalone maw in front, its slam frame on the damage step),
  Shadow Step (dissolve frames until 60 % of the transition, shadow-only transit at the relocation, re-form after;
  streak along the path), Time Stop (activation frame at once: the ability has no startup), Devour (flourish and jaws /
  essence on a credited kill with the toggle on). Eldritch hits reuse the shadow impact (rate-limited).
- **Sanity.** By band (`mechanics.rules.json` sanity.states): lucid = a brief wisp at the end of a cast; strained =
  occasional wisps / eyes; fraying = the approved low-Sanity idle and involuntary tendrils / eyes; breaking and breakdown
  = a persistent shadow at the feet and frequent manifestations that turn toward the nearest enemy. Capped per band;
  never in dialogue or cinematics; no gameplay effect.

All values in `content/presentation/alex_combat_art.json` are draft and tunable.
