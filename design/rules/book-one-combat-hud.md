# Book One — Combat feedback and HUD

General concept approved December 6, 2026. Design direction, not pixel-perfect layout or final artwork approval. Exact dimensions, colors, typography, durations, asset IDs and accessibility settings remain subject to implementation and visual playtesting. Companion to book-one-status-effects.md, book-one-items-equipment.md, book-one-presentation-scope.md and combat.md.

## Overall direction
Restrained dark Art Deco interface: charcoal panels, subtle metallic borders, cream typography, character-specific magical accents. Keep the painted backgrounds and character art visible. Reuse current HUD, floating damage, hitstop, boss bar, minimap, cinematic hide and controller feedback infrastructure rather than rewrite unnecessarily.

## Player HUD
- Upper left: active character portrait, name, level, HP current/max and bar. Proposed deep red health fill; retain readable low-health indication.
- Evan/Alex: Sanity bar hidden before Awakening; violet transitioning toward crimson as Sanity declines, numeric value and current band label. Sophetia: gold Mana bar. No extra resource bars for unavailable resources.
- Active status icons and toggles below resource bars, with remaining durations where relevant. Use the approved status framework; avoid duplicate representations.
- Six equipped Arts at bottom center, key/controller/touch binding hints, cooldown dimming and remaining cooldown, unavailable state distinct from ready. Toggles remain separate. Two quick-use item slots with quantities and shared cooldown feedback. Arts may fade outside combat and regain full visibility on combat/use. Keep dash feedback accessible.
- Upper right: existing minimap showing visited rooms and current position. No bestiary/weakness discovery information. Currency displayed in Dollars; less prominent in combat. Loot notifications on right, group identical pickups. Level-up indication noninterruptive.
- Hide ordinary HUD during cinematics and significant dialogue; preserve portraits, text, choices and contextual prompts. No overlay collisions with mobile/touch controls or dialogue.

## Enemy and boss feedback
Ordinary enemies: small overhead HP bar on engagement or damage, status icons when useful. No level, numeric HP, weakness, resistance or statistics disclosure. Bosses: prominent named upper-center HP bar; subtle phase divisions using existing authored thresholds where appropriate, readable invulnerability state; brief name introduction. Preserve narrative encounter outcomes, no misleading victory UI on scripted loss.

## Damage, recovery, and impact
Short-lived, legible floating numbers. Proposed palette: physical pale gray, eldritch violet, Light gold, incoming HP damage red, healing green, Sanity loss violet with distinct sign/label. Smaller periodic damage numbers; consolidate rapid hits as needed without changing actual combat calculations. Show Blocked, Dodged, Immune or Resisted only when corresponding resolved event occurs.
Light attacks: brief flash and modest hitstop; heavy attacks stronger impact/knockback and slight screen shake, within actual combat mechanics. Distinct parry/finisher visual cues. Character visuals: Evan graphite/pencil lines and unfinished geometry; Alex black shadows, crimson eyes/teeth and temporal distortion; Sophetia golden light, circles, runes, precise geometry. Audio production deferred to beta.

## Sanity presentation and accessibility
Lucid: stable; Strained: subtle bar distortion; Fraying: peripheral hallucinations; Breaking: intensified impossible shadows/eyes and character-specific hallucinations; Breakdown: distinct transition without changing established state mechanics. Essential HUD values, controls, telegraphs and prompts remain readable and truthful. Adjustable or reduced screen shake and flashing, independent of difficulty; retain existing accessibility controls. No new difficulty settings.

## Implementation and verification
Inspect current engine/UI, assets and mechanics before changing them. Use reusable layout and icon primitives; use existing portraits/art where available, placeholders for missing assets and report missing icons. No per-item art or new gameplay mechanics implied. Test all three leads, pre/post Awakening, status stacking/cures, cooldown and quick-item counts, boss phases/invulnerability, damage event fidelity, dialogue/cinematics, keyboard/controller/touch, viewport sizes and reduced visual effects. Provide screenshots or playable preview for visual approval before treating the layout as final. No engine changes or new artwork included in this design commit.
