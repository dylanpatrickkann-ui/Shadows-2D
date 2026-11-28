# Shadows 2D — Mechanical specification v4

Design handoff for Claude • Book One integration • cumulative five-book architecture

## 0. Authority and scope

LOCKED = user-confirmed decision or established v3 baseline retained here. DRAFT = numerical/formula baseline from v3 not fully balance-tested, or explicitly identified recommendation. OPEN = requires design/engineering decision. Do not silently promote proposals from previous design sessions to locked rules. This document is a design contract, not an engine-ready content manifest. Engine engineer owns implementation and tuning; existing level/dialogue/art schemas remain authoritative for their formats.

## 1. Core game and release model — LOCKED

- 2.5D action RPG adapted from City of Shadows. Real-time combat on a floor plane with depth; 32 pixels per tile. Three-hit basic combo, universal free dash. Internal class names do not appear in-game.
- Eight playable characters, four internal classes, five primary attributes, exactly three Art trees per character, innate utilities outside the Art trees (two for each warlock).
- Initial release covers Book One. Each subsequent release extends the same campaign through the end of the next book, rather than replacing earlier content.
- Book One level cap: 20. Existing v3 system-wide design ceiling: 50; later per-book caps are not locked. Store campaign caps in data; avoid hardcoding a 20-level engine limit. Save compatibility across releases is a design target, with migration specifics OPEN.

## 2. Party and combat lifecycle — LOCKED

- Exactly one actively controlled party character in ordinary play. Assist effects can bring eligible allies into the scene briefly without switching control. Veraken's Family tree is an explicit use of this mechanic.
- Character switching is allowed only outside combat. Story availability and any scene-specific restrictions still apply. Assists do not constitute character switching.
- All available party members receive the full XP award (not divided among them).
- HP regenerates outside combat only. No ordinary passive HP regeneration during combat; healing effects such as Devour can still work during combat.
- Simple hit-based stagger: individual attacks can cause hit reactions or stagger; no accumulating Poise meter. The basic combo's third hit staggers under the prototype rules.
- Six equipped Arts per character. Ordinary attack, dash and utility are distinct from Arts. Whether foundational toggles get an independent control, and when equipped Arts may be changed, remain OPEN (recommend separate toggle control and out-of-combat loadout edits).
- Ammunition is weapon-dependent. Do not apply either infinite reserves or finite reserves universally. Magazine capacity and reload behavior are weapon data where applicable.

### Integration semantics — recommended, not additional locks

Use an encounter/combat state distinct from room lock: an encounter can be active even if exits are not locked. Use the same combat state for switching and HP regeneration. Prevent switching during active encounters; an enemy's short recovery should not be treated as combat ending. Track HP, class resources, equipment, level choices and cooldowns per character; shared inventory is recommended, not locked. Define availability via the current story party, not the entire playable roster. Whether KO characters earn XP and whether inactive characters regenerate or tick cooldowns remain open. Do not let assists bypass narrative availability or revive a KO ally implicitly.

## 3. Progression — LOCKED baseline

- Each level-up grants automatic character-specific growth and exactly ONE player choice: Body (+3 Vigor), Mind (+3 Resilience; +3 Dexterity for Engineers), or Art (learn or improve ability / modifier).
- Lv1 starting values; automatic growth applied on subsequent levels. Growth grades per level: S=1.6, A=1.3, B=1.0, C=0.7, D=0.4.
- Book One offers up to 19 level-up choices from Lv1 to Lv20. Recruitment levels and XP curve OPEN.
- Respec at safe locations. Recommended scope: reallocate earned Body/Mind/Art choices while preserving level, automatic growth, story grants and quest progression. Exact price, location and refund rules OPEN.
- Warlock powers start locked. Alex and Evan unlock them over the first few levels in Haven; Art is not offered before the appropriate unlock. Recommend story-granted essential powers independent of Art spending. Exact story unlock order and whether early choices can be banked OPEN.
- Use stable snake_case IDs, separate base abilities from modifiers, and keep story prerequisites separate from player investments. Three trees per character is fixed, but number of nodes and ranks is not.

## 4. Character roster — LOCKED

Tree names are design labels. Shared tree means a common family, not necessarily identical individual nodes. Shadow is explicitly a shared base ability/modifier architecture. Shared Firearms, Element and Faith implementations are recommended where sensible; their exact node structures are not final.

| ID | Class | Tree 1 | Tree 2 | Tree 3 | Innate utilities |
|---|---|---|---|---|---|
| alex | warlock | Shadow | Time (includes space) | Eldritch | telekinesis, telepathy |
| evan | warlock | Shadow | Sketch | Eldritch | telekinesis, telepathy |
| sophetia | wizard | Element (Light) | Warding | Apocrypha | arcane |
| tulio | wizard | Element (Wind) | Bladework | Footwork | charm |
| rose | engineer | Firearms | Stealth | Blades | lockpick |
| emera | engineer | Firearms | Craft | Aethertech | repair |
| gretta | chainer | Faith (Ancestors) | Slayer | Bulwark | strength_utility |
| veraken | chainer | Faith (Chain) | Survival | Family | steal |

Utilities: telekinesis moves objects remotely; telepathy reads thoughts; arcane interacts with conventional magick; charm is a social power; lockpick opens locks; repair restores machinery; strength moves/breaks obstacles; steal obtains items through theft. These are gameplay intents; individual puzzle conditions/effects require engineering support. Utility IDs are proposed registration names, not verified existing registry entries. The suffix in strength_utility avoids confusing the utility with the Strength attribute.

### Character bases and growth — v3 retained data

Values are Lv1 attribute/grade. HP, Atk and Arm are base constants, not derived totals.

| Character | HP | Atk | Arm | Str | Agi | Vig | Dex | Res | Melee multiplier |
|---|---:|---:|---:|---|---|---|---|---|---:|
| Alex | 75 | 10 | 5 | 8 C | 13 S | 7 C | 12 A | 8 B | 1.0* |
| Evan | 95 | 14 | 8 | 13 A | 6 C | 11 B | 7 C | 12 A | 1.0* |
| Sophetia | 50 | 4 | 3 | 4 D | 7 C | 5 D | 9 B | 14 S | 0.4 |
| Tulio | 85 | 14 | 6 | 12 A | 13 S | 9 B | 11 A | 7 C | 1.1 |
| Rose | 65 | 6 | 4 | 7 C | 14 S | 7 C | 13 S | 7 C | 0.5 |
| Emera | 60 | 5 | 4 | 5 D | 8 C | 7 C | 12 A | 9 B | 0.5 |
| Gretta | 140 | 15 | 18 | 13 A | 5 D | 15 S | 4 D | 10 B | 1.2 |
| Veraken | 60 | 4 | 4 | 4 D | 12 A | 7 C | 12 A | 14 S | 0.5 |

*Warlock melee multipliers assumed 1.0 for reference calculations; confirm actual prototype data. Gretta has +50% damage vs eldritch per v3; stacking order OPEN.

## 5. Primary stats and formulas — v3 draft retained

Firearms scale on Dexterity (locked); no new scaling formula is finalized here. Carry these formulas forward as tuning baselines, not proof of balance. Retain fractional internal growth; display rounding TBD.

```
stat(L) = stat_at_1 + grade_growth*(L-1) + investment_bonus
max_hp = base_hp + Vig*8 + L*4
melee_atk = (base_atk + Str*2 + weapon) * character_melee_multiplier
ranged_atk = base_atk + Dex*2 + weapon
armor_pierce = Str/(Str+150)
armor = base_armor + Vig*0.25 + gear
effective_armor = armor*(1-attacker_pierce)
damage_reduction = effective_armor/(effective_armor+100)
attack_speed = min(1.5, 1+Agi*0.005)
move_speed = min(1.08, 1+Agi*0.001)
dodge_percent = min(40, 40*Dex/(Dex+80))
damage_per_hit = Atk*skill_multiplier*(1-DR)
dash_distance_tiles = 2.5*character_dash_multiplier*move_speed
dash_iframe_seconds = min(0.25, 0.15+Dex*0.001)
dash_cooldown_seconds = max(0.5, 0.8*(1-Agi*0.003))
```

Dash cancels basic attack recovery, not spells, per v3. Character dash multipliers, attack damage types, ranged pierce, supernatural scaling, passive dodge semantics, and status resistance formulas remain OPEN. Resilience is class-dependent; do not silently assign universal magick damage scaling. Knife Dexterity scaling remains proposed, not locked.

### Reference values (no equipment/investments; Lv25 and Lv50 beyond Book One)

| Character/metric | Lv1 | Lv20 | Lv25 | Lv50 |
|---|---:|---:|---:|---:|
| Alex max HP | 135 | 317.4 | 365.4 | 605.4 |
| Evan max HP | 187 | 415 | 475 | 775 |
| Alex Resilience | 8 | 27 | 32 | 57 |
| Evan Resilience | 12 | 36.7 | 43.2 | 75.7 |

No formula changed here. These are arithmetic checks, not new playtest results. The v3 drone test reported HP 140, Atk 22, Arm 6; Evan killed it in four hits (reported 38/hit), Alex six (25/hit), Evan received 20/hit. Basic combo multipliers 1/1/1.5. Reconcile reported numbers with live combo, gear, rounding and multipliers before claiming exact damage parity.

## 6. Class resource systems

| Class | Resource | Resilience behavior (v3 baseline) |
|---|---|---|
| Warlock | Sanity (100 max) | External loss reduction Res/(Res+100); self-cost reduction half that rate capped at 25%; signatures ignore reduction |
| Wizard | Mana (Sophetia 150, Tulio 60) | Regeneration = 1+Res*0.04 per second |
| Engineer | Weapon-dependent ammunition/reload + gadget cooldowns | Status resistance and gadget durability; formulas OPEN |
| Chainer | Cooldowns only | CDR = min(0.30, Res/(Res+150)); Veraken ward = 20+Res*3 |

### Warlocks — confirmed behavior

- Sanity persists between encounters and naturally regenerates. No ichor withdrawal mechanic. Ichor restores Sanity. Safe-point behavior and exact restoration/regeneration values are not finalized.
- v3 states (continuous boundaries): Lucid >=70; Strained >=40 and <70 (+5% eldritch damage); Fraying >=15 and <40 (+15%); Breaking >0 and <15 (+25%, misfires); Breakdown at 0. Low Sanity produces escalating hallucinations.
- Casting is not gated by sufficient Sanity under v3: overcast clamps to zero and triggers Breakdown. Signature cost around 75 is a draft baseline; flat 75 for Time Stop is recommended, not locked.
- Breakdown outcome: temporary instability (locked). Exact duration, penalties, recovery, retrigger behavior, toggle behavior and signature anti-spam rules OPEN. Recommended implement as explicit timed state, keep movement and ordinary attacks responsive, guard against repeated Breakdown triggering/reward loops. Prior suggestions of 6 seconds, return to 15 Sanity, disabling toggles, combat regen 0.5/s, exploration regen 1.5/s and full ichor +35 are all DRAFT, not confirmed values.

### Foundational Eldritch Arts — confirmed effects, draft numbers

| ID | Owner | Type | Locked effect | Draft values |
|---|---|---|---|---|
| devour | alex | toggle | Killing an enemy while active restores HP and causes Sanity damage | +5% max HP and -4 base Sanity per eligible kill |
| precognition | evan | toggle | While active, passively drains Sanity and predicts enemy attacks | -2 base Sanity/s, 0.6s early warning, 192px radius |

Draft self-cost reduction applies to both. Recommend Devour triggers once per credited eligible enemy death, even at full HP (eligibility, ally credit and simultaneous kill semantics OPEN). Recommend Precognition reveals intended attacks, not automatic evasion; enemy telegraph pipeline must expose predictions. Specify regen interaction so active Precognition actually drains net Sanity under intended combat conditions. Toggle controls, behavior when inactive, and whether toggles can persist between rooms OPEN.

## 7. Art tree content intent

The 24 trees are locked; detailed nodes beyond explicitly confirmed examples are candidate content only.

- **Shadow (Alex/Evan):** same base abilities, first attack `shadow_strike`; Alex quickly unlocks Claw form and Evan Blade form. Alex's shadow attacks favor speed/tendrils; Evan's favor weapons/reach/stagger. Candidate shared families: projectile, grasp, guard, burst. Their numerical stats and prerequisite order OPEN.
- **Time (Alex):** unique temporal and spatial manipulation; e.g. slow, slip, rewind, time stop. Rewind resource restoration restrictions and Time Stop scheduling OPEN; suggested never refund Sanity or consumed items through rewind.
- **Sketch (Evan):** unique creation; e.g. objects, barriers, platforms, weapons and constructs. Environmental creation solutions should be authored and story-safe.
- **Eldritch:** some shared abilities, mostly unique. First tier toggles Devour/Precognition as above. Later ideas: Alex's wolves, Evan's perception and protection; no commitment to implement all Herald-scale powers in Book One.
- **Firearms (Rose/Emera):** shared weapon foundation, Dexterity scaling. Rose favors precision/quick handling, Emera weapon modifications. Innate basic shooting/reload, candidate aimed shot and specialized fire.
- **Stealth (Rose):** concealment, ambush and escape. **Blades (Rose):** knives, quick attacks and conditional damage. No finalized Dexterity knife formula or awareness model.
- **Craft (Emera):** conventional crafting, devices and consumables. **Aethertech (Emera):** magick-powered engineering, elemental devices and constructs. Scrap economy and reusable gadget rules OPEN.
- **Element (Sophetia/Tulio):** light and wind respectively. **Warding (Sophetia):** defensive magick. **Apocrypha (Sophetia):** esoteric magick; scope OPEN. **Bladework (Tulio):** fencing. **Footwork (Tulio):** movement and evasion.
- **Faith (Gretta/Veraken):** Ancestors and Chain respectively. **Slayer (Gretta):** heavy axe and monster combat. **Bulwark (Gretta):** defense and interception. **Survival (Veraken):** evasion and resourcefulness. **Family (Veraken):** summons select allies to jump in and protect him, as actual assists rather than mandatory AI squad or character switching. Which allies and exact assist effects/costs/cooldowns OPEN; recommend requiring story presence and non-incapacitation.

## 8. Ability implementation contract — recommended architecture

Versioned definitions separate from save state. Base ability fields should cover ID, owner/class eligibility, tree, active/passive/toggle/modifier/utility kind, cost and cost timing, cooldown, cast and recovery timing, range and hit geometry, targeting mode, scaling, effects, compatible modifiers, rank, and prerequisites. Store unlocked abilities, selected modifiers, toggles and six equipped Arts independently. Clarify whether six means six active slots (recommended) versus six including toggles/passives. Support damage, healing, status, motion, summon/assist, on-kill and periodic effects through reusable execution primitives. Avoid speculative custom scripting for every node. Candidate IDs in this document are not yet registered.

For simple hit-based stagger, attacks carry hit reaction/stagger parameters, with enemy-specific immunity or reduced duration if needed; no poise stat or stagger accumulation. Avoid permanent stunlocks; boss and combo rules are OPEN.

## 9. Open rules / default decisions for engineering discussion

| Topic | Open question / recommendation |
|---|---|
| Combat lifecycle | Define exact entry/exit conditions, including hazards and hostile actors outside locked encounters |
| Recovery | HP regen rate, inactive recovery, checkpoints, incapacitation, revival, death and save/load |
| XP | XP curve, recruitment floors, KO and absent party XP, cap behavior |
| Loadouts | Toggle/utility bindings, changes outside combat, rank and modifier compatibility |
| Damage | Supernatural scaling, damage types/resistance, knife scaling, ranged armor pierce, hit/crit/dodge order |
| Stagger | Hit duration, immunity, recovery and anti-stunlock rules |
| Sanity | Regen rates, ichor amounts, Breakdown timing/penalties/recovery and signature cost/cooldown |
| Items | Equipment slots, shared inventory, weapon ammo definitions, consumable/crafting economy |
| Respec | Costs, safe locations, prerequisite validation, preserving story unlocks |
| Save evolution | Versioned save schema, migrations, later caps, preservation of prior campaign content |

## 10. Integration sequence and acceptance checks

1. Implement per-character state, party availability, combat state and out-of-combat switching. Verify no switch during combat; assist keeps active character; unavailable members cannot be selected.
2. Add XP, level cap, automatic stat growth and individual Body/Mind/Art selections. Verify full XP for all available members, +3 correct stat, Lv20 cap, safe-location respec only, locked warlock Art before Awakening. Preserve story grants in respec if recommendation accepted.
3. Add six-slot loadout and generic ability/modifier runner, shared Shadow Strike and unique forms, toggle event hooks, utility dispatch. Verify Claw/Blade remain modifiers of the base ability; Devour heals and drains Sanity only on qualifying kills while on; Precognition predicts and drains while on.
4. Integrate class resources, weapon-specific ammo, simple per-hit stagger and HP regen outside combat. Verify no ordinary HP regen during combat; finite and unlimited reserve weapon configurations can coexist if selected; reload behavior honors weapon data; no hidden poise accumulation. Test Breakdown as a temporary state once its parameters are chosen.
5. Add save/load and campaign metadata; validate resource persistence between encounters and room transitions; ensure earlier campaign saves are migration candidates, not invalidated by new content. Establish new schema/registry support and tests before expanding content.
6. Re-run existing content examples through the updated validator. Baseline content should still load without changed meanings. Playtest the existing drone encounter and new mechanics before tuning additional Arts.

## 11. Existing pipeline and boundaries

Inspected `shadows2d-gpt-pack.zip` (2026-11-27) and `content-pipeline.md`. The pack has schemas for level, dialogue and art request v1 only, and an existing registry/validator. Current level player fields include party, start room/spawn, marks, status, disabled abilities. Existing conditions include flag/not_flag, item checks, marks comparisons, sanity_lte, in_party and logical combinators. Existing effects include flags, item/currency changes, sanity, bark, anim, unlock_exit, start_dialogue, start_encounter, end_level, checkpoint and todo. Do not add new fields to those manifests until engineer updates schemas. Proposed new character/ability/tree/status data is not currently a supported format. Engineer should update schema generator, registry and validator and return the revised pack. No engine source was available or changed; no new mechanics have been playtested. This handoff contains confirmed decisions and explicitly identified candidate content, not finalized balance or a replacement for v3 engine data.
