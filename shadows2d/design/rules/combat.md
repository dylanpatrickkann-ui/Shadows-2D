# Combat

Placeholder values the prototype chose that `stats.md` doesn't fix yet. Promote them to `stats.md` once settled.

- 1 unit = 32 px (one floor tile).
- Basic combo: 3 hits, multipliers 1.0 / 1.0 / 1.5. Timings before attack speed: 0.07 s wind-up, 0.09 s active,
  0.20 s recovery. Third hit staggers non-charging enemies.
- Knockout: full HP restore; respawn at last checkpoint; unfinished encounter's enemies removed, trigger re-armed.
- Encounters: every wave spawns at once; second and later enemies get a staggered first tell (~1.2 s).

## How to design an enemy (for ChatGPT)
Describe behaviour, not numbers: what it does at range, its tell (what warns the player, how long),
its attack, its punish window, what it's weak to. Claude sets stats from the curve so all enemies stay comparable.
Reference: `content/enemies/construct_drone.enemy.json` (4 hits from Evan, 6 from Alex at level 1).
