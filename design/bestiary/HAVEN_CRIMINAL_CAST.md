# Haven criminals: shared look (2026-12-21)

The two approved Haven ruffians are the visual foundation for Haven's generic criminal enemies. This page says which planned enemies
can use the finished animations and what each still needs. **Art planning only:** no enemy, number, behaviour or encounter is added
here, and `street_thug` stays the AI test fixture with its placeholder figure.

- Cast `haven_street_tough_cast` (`art/atlases/prototype/`, density 4, 112 px logical cell, feet 56,108, lossless WebP, 68 frames).
- `haven_tough_a`: broad, charcoal bomber, rust-red tee. `haven_tough_b`: lean, olive hoodie, charcoal tee.
- Each has: idle 4, walk 6, run 6, jab 4, lunge (shoulder charge) 5, hurt 2, staggered 2, give_up 3, talk 2.
- Originals `art/source/haven_ruffians_2026_12_21/`; cutting manifest `art/requests/haven_ruffians_2026_12_21.board_atlas.json`.

## Look and behaviour are separate
Behaviour is the enemy's `ai` (modules in `content/ai/`). The look is its `render` block, and one encounter spawn can change only the
look: `"render": {"char": "haven_tough_b"}`. Reference block: `content/enemies/haven_tough.enemy.json`. Keys: `design/rules/enemy-ai.md`
"Sprite looks". Attacks find their art by attack id, so an AI module needs no art names in it.

## Who can use what
| Planned enemy | Base | Works now | Supplemental art |
|---|---|---|---|
| `street_brawler` (runtime `street_thug`, `melee_brawler`: jab, lunge) | A or B | **Everything its current behaviour uses.** Retreat and surrender included | Kick (4) only if kicks are added. Knocked-down pose (2) only if it may be beaten without surrendering |
| `enforcer` (`heavy_striker`: slam, sweep) | A | Idle, walk, run, charge, hurt, staggered, give_up, talk | Overhead heavy hit (5), wide sweep (5), grab: reach, hold, throw (6), frustrated/intimidate (2). Improvised weapon swing (5) if used |
| `blade_fighter` (`skirmisher`: lunge, slash, slash_2, hop back) | B | Idle, walk, run, hurt, staggered, give_up (empty-handed) | Blade guard idle (4) and walk (6), slash (4), second slash (4), blade lunge (5), hop back/dodge (3), drop the blade (2) |
| `gunman` (`ranged_shooter`: shot, burst) | A or B | Run, hurt, staggered, give_up, talk | Armed idle (2) and walk (6), draw/aim (3), fire + recoil (3), reload (4), retreat while aiming (4), drop the gun (2). Muzzle flash on a separate FX sheet. Needs a firearm design |
| `tech_runner` (support; engine S03, S13 not built) | A or B | Idle, walk, run, hurt, staggered, give_up | Device idle (2), control gesture loop (4), overcharge gesture (4), interrupted (2). Device design; green LED and spark overlays on their own sheet. Constructs reuse existing art |
| `street_mage` (`conventional_caster`) | A or B | Idle, walk, run, hurt, staggered, give_up | Implement-in-hand idle (2), cast wind-up (3), release (2), hold/channel (2), interrupted (2). Geometric effects on a separate FX sheet. Needs an implement design |

Frame counts are planning estimates, not approved requests. Armed poses need new drawings: a weapon pasted on would not follow the hands.

**Shared gaps**
1. **No knocked-out pose.** Surrender is the only defeat drawn. An enemy that dies without a `death` row holds its last stagger pose;
   nothing should ship that way. Use `"defeat": {"state": "give_up"}` or draw the pose.
2. **Only two people.** Three or more on screen will show twins. A third and fourth body, or recoloured outfits (S03 variants), come first
   for any larger group.
3. No turn, block or dodge frames; no dialogue portraits.

**Best next package:** enforcer on A, then blade fighter on B. Both behaviours already exist, so art is the only missing part.

**Do not use as final art:** Imperial bandit, brigand and highwayman (modern streetwear), security, military and warlock classes
(uniforms and powers). Pose and timing reference only.
