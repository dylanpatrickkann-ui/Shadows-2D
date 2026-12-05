# Proposed Tim dialogue cues (not executable engine data)
Verified against `content/levels/level3_arkham_park/dialogue/l3_tim.dialogue.json` on main at handoff. Keep existing dialogue lines, choices, conditions and effects verbatim. Translate suggestions into supported engine-native cues after checking current schema.

| Existing node | Suggested pose / portrait |
|---|---|
| open | idle_slouch / neutral |
| moon | look_up → point_up, hold; distant or amused portrait |
| reply (Evan) | Tim holds or returns to idle; no new Evan art |
| answer | open_palm_talk then idle_recover / conspiratorial |
| shop | hazy_grin or open_palm_talk; do not transfer a vial here |
| sold | one-shot reach_pocket → retrieve_vial → present_vial → offer_vial → withdraw_empty_hand; return idle |
| leave | idle_recover / neutral |
| after | open_palm_talk or neutral idle |

`shop` full and half choices already deduct 20/12 marks, grant the matching existing item, and set `l3_ichor_bought` before entering `sold`. Never duplicate those effects on animation or item handoff. Decline goes to `leave`, and insufficient funds must not animate a sale. Both sale options share the same approved sequence: its drawn vial is full. If a clean half-vial overlay/variant is feasible, use it; otherwise use a brief generic handoff for half and report limitation. Do not show a full-vial close-up for a half purchase as if it were accurate. Cues are optional visual enhancements and must not block progression or alter dialogue timing in a way that traps the player.

Flyer dialogue `l3_medical_flyer`: `open` introduces graffiti and flyer; `flyer` lists benefits/compensation; `evan` sets `l3_flyer_read`. Use a readable close-up during `flyer` only if existing inspection supports it. No economy effect.
