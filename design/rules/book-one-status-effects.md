# Book One — Status effects (approved December 6, 2026)

Author-approved design baseline; numerical values are initial playtest targets. Scope: Book One, levels 1–20. Companion to book-one-items-equipment.md, book-one-item-system-handoff.md, combat.md, stats.md and mechanics v4. Preserve existing combat, resource and story rules. This document is not runtime implementation.

## Damage over time
| Status | Effect | Duration | Removal / notes |
|---|---|---|---|
| Bleeding | 2% max HP damage per second | 5s | Coagulant; mechanical enemies immune |
| Poisoned | 1% max HP damage per second | 15s | Antidote; mechanical enemies immune |
| Burning | 3% max HP damage per second | 4s | Burn salve |
| Electrified | 2% max HP damage per second; attack speed -20% | 3s | Some constructs especially vulnerable |

For bosses and exceptionally high-HP enemies, use authored caps on percentage-based damage to preserve encounter balance. Exact caps and periodic damage mitigation/tick ordering remain implementation tuning questions; document defaults.

## Movement and combat impairment
| Status | Effect | Duration |
|---|---|---|
| Slowed | Movement speed -30% | 5s |
| Rooted | Prevent ordinary movement; attacks and casting allowed; teleport bypass where appropriate | 3s |
| Staggered | Interrupt actions; existing per-hit stagger, no poise or buildup meter | Per attack |
| Stunned | Prevent movement, attack and cast | 1s |
| Blinded | Attack accuracy -40%; smoke grenades and certain magic | 5s |
| Weakened | Outgoing physical damage -25% | 8s |
| Exposed | Incoming damage +20% | 8s |

Bosses generally resist hard crowd control; brief post-stun resistance prevents indefinite stunlock. Keep existing per-enemy resist overrides, stagger immunity and super armor. Exact post-stun immunity period and accuracy integration remain open; do not silently redefine dodge or hit geometry.

## Magical conditions
| Status | Effect | Duration |
|---|---|---|
| Silenced | Prevent conventional spellcasting; warlocks immune | 3s |
| Mana Burn | Drain 3% max Mana per second; no effect on entities without Mana | 5s |
| Hexed | Magical resource expenditure +25%; conventional mages and warlocks | 10s |
| Bound | Eldritch damage -30%; Sanity expenditure +25%; Chain and anti-eldritch attacks | 5s |

Purification draughts and appropriate dispelling Arts remove conventional magical debuffs. Bound is not removable by ordinary purification; preserve the distinction between Chain, conventional magic and the Beyond.

## Eldritch conditions
| Status | Warlock effect | Conventional character effect | Duration |
|---|---|---|---|
| Dread | Natural Sanity regen -50% | Outgoing damage -15% | 10s |
| Reality Fracture | Lose 2 Sanity per second | 2% max HP damage per second | 5s |
| Marked | Incoming eldritch damage +25% | Incoming eldritch damage +25% | 10s |

Marked includes restrained visual/audio indications of being watched. No separate madness meter for conventional characters.

## Existing special states
- Breakdown at zero Sanity retains existing mechanics and is not removable by ordinary purification.
- Time Stop uses the existing dedicated freeze clock, not stun. Stun resistance does not imply time immunity.
- Lucid, Strained, Fraying and Breaking are resource bands, not separately inflicted statuses.

## Alcohol — Alex
- Intoxicated: 60s, natural Sanity regen +50%, temporarily reduced hallucination intensity, accuracy -15%, Dexterity -20%.
- Hangover: 90s after intoxication ends, natural Sanity regen -40%, movement speed -5%.
- Drinking again refreshes intoxication rather than stacking; hangover starts when intoxication ends. Interaction with an already active hangover is not specified; document a prototype default rather than introduce an addiction system.
- No withdrawal/addiction meter. Do not change established warlock resource mechanics.

## Positive status effects
Reuse one shared status framework across consumables, Arts, enemies and environments. Source-specific magnitude/duration follows approved consumable and ability data.
- Regenerating: gradual HP restoration.
- Stabilized: increased natural Sanity regen.
- Focused: reduced Mana expenditure.
- Strengthened: increased physical damage.
- Empowered: increased magical damage.
- Protected: reduced incoming damage.
- Hastened: increased movement speed.
- Well Fed: increased max HP.
- Caffeinated: reduced dash cooldown (no new stamina mechanic).

## General rules
- Same status does not stack. Reapplication refreshes duration; stronger version replaces weaker. Different statuses can coexist. Exact weaker-on-stronger refresh behavior and combined modifier ordering are implementation details to document and test.
- Pause durations during menus/dialogue/cinematics. Persist across ordinary room transitions. Clear on knockout/checkpoint respawn. Save/load persistence beyond these rules is unspecified; reconcile with checkpoint semantics and existing transient buffs rather than silently losing or duplicating effects.
- During Time Stop affected enemies' status timers and periodic damage pause alongside their other timers; preserve the existing freeze-clock rules.
- Individual resistances/immunities reflect nature and authored enemy/encounter overrides. No universal Resilience-to-status-resistance rule; preserve existing class-specific rules. Mechanical enemies cannot bleed or be poisoned; some constructs vulnerable to electricity. Mist resistances authored individually.
- Use small reusable HUD icons, remaining-duration indicators and character menu descriptions; modest existing fire/electric/shadow/hallucination effects. Examples: blood droplet for bleeding, green droplet for poison, flame for burning, lightning for electrified, chain for Bound, eye/crimson symbol for eldritch conditions. Preserve red ichor convention and accessibility. No dedicated character animation sheets.

## Implementation checklist
Use data-driven status definitions and shared lifecycle/tick/refresh/cure handlers. Integrate approved consumables/equipment and existing Arts/control effects without duplicate stagger or freeze systems. Keep eligibility, immunity, caps, resource costs and effect tags explicit. Test same-status refresh/stronger replacement, independent statuses, duration pause, periodic damage and boss caps, immunity, cures and Bound exclusion, warlock vs conventional effects, stun anti-lockout, Time Stop, alcohol transition, knockout and room transition, and HUD/menu display. Preserve existing regression tests, document unresolved tuning, and report missing icons. No changes to engine, runtime data or artwork in this design commit.
