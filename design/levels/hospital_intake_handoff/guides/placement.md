# Room-specific implementation notes

All positions below are **approximate normalized image-space feet anchors** for calibration, not engine coordinates. Existing master scene scripts and animations remain authoritative for timing. Use actual atlas anchors: 112px character cells and 160px medical cast cells have different baselines; do not align cell tops.

## Reception

Receptionist upper body centered approximately x=.52, masked at countertop around y=.55. Keep her full sprite internally and hide lower torso/legs behind desk. Match scale in approved mockup. Use the actual receptionist atlas idle/talk frames. Reception desk is solid at its base but check-in interaction must remain reachable from front. Entry left; interview door right. Doors retain their existing check-in-dependent locks.

## Interview

Doctor behind desk around x=.67; upper body above y=.54 countertop and lower body masked. Evan standing reference around (.27,.75), facing right. The approved chair is permanent room furniture; existing scene narrates seated/wristband actions. Do not invent a new seated animation or alter dialogue to solve that visual debt. Preserve automatic interview trigger and waiver-to-lounge transition. No Alex in this room.

## Lounge

Evan standing approximately (.275,.78), Alex (.60,.78), orderly (.79,.76). Alex appears only after `l5_alex_returned`; orderly only after `l5_reunited`. The approved populated mockup depicts the summons stage, not initial entry. Preserve terminal/vending/painting/phone interactions and left-armchair wait trigger. Chairs are baked into this background; keep seat interactions but avoid drawing duplicate chair props. Do not reuse group seated composites with integrated chairs on these armchairs without a compatible mask/pose. Current waiting action is narrated and fades through time; retain that behavior. Right door leads to tests.

## Preliminary testing

Approximate standing anchors: Alex (.18,.80), Evan (.24,.80), vitals nurse (.37,.76), samples orderly (.50,.76), lab technician (.77,.77). Match native sprite designs and preserve feet anchoring. Staff remain tied to their station dialogues; actors need reachable approach positions. Small held clipboard/tablet are visual props only.

Four existing station flags remain independently completable in any order. Questionnaire kiosk is left; vitals couch/cart next; sample chair/worktop next; aetheric scanner and fridge right. Keep scanner a separate state-changing visual using existing idle/active assets or approved aligned derivatives; `l5_aetheric_done` changes cyan to crimson. Avoid pasting the existing analyzer on top of a different painted ring without first making a clean backing plate. Keep red vial rack decorative; do not turn it into collectible ichor. Group-testing exit remains locked until the existing completion condition.

## Group testing

Use **backgrounds/group_testing.png**, the approved version with NO CHAIRS. All thirteen seated composites already include chairs. The final approved populated reference is `approved_mockups/group_testing.png`, corresponding to the SECOND Xeras adjustment (source `exec-d10314fd-4d37-4526-9a7b-8de222a4220c.png`). Do not use the first adjustment, which damaged another doctor's head.

| Actor | Approximate feet x,y |
| --- | --- |
| participant_01 | .285,.53 |
| participant_02 | .395,.53 |
| participant_03 | .505,.53 |
| participant_04 | .610,.53 |
| participant_05 | .715,.53 |
| participant_06 | .240,.69 |
| Evan | .360,.69 |
| Alex | .490,.69 |
| participant_07 | .635,.69 |
| participant_08 | .765,.69 |
| participant_10, elderly man | .220,.87 |
| participant_11, elderly woman | .350,.87 |
| participant_09 | .605,.87 |
| White-haired doctor | .440,.84 |
| Attending doctor | .850,.77 |
| Xeras | .845,.545 |

Maintain thirteen participants (Evan + Alex + eleven others), two doctors, and one Xeras. `sadem_woman` and `sadem_evan` are two conditional placements of ONE doctor, never two simultaneous people. Xeras uses native facing, never mirrored. His final position is lower than the original wall-level reference, with feet near the wall/floor junction. Ensure depth ordering keeps the attending doctor's head intact and visible.

Alex's skateboard is a separate object beside his chair, approximately (.525,.68). His existing animation set includes seated/slump/floor states; Evan has seated/hold/drink frames; patients have seated/hold/drink/slump/floor variants. Use existing condition-driven sequences, including two elderly losing consciousness seated and nine other patients collapsing. Preserve white-haired doctor's movement and Evan's stand-up behavior.

The clean painting retains trolley and closed case at far right. Existing ichor-case reveal requires an aligned separate state layer/overlay and clean plate as necessary; do not paint a second trolley. The case and its vials remain narrative props, never inventory rewards. Empty chair props appear only where existing transition logic needs them after the relevant composite disappears, not beneath seated composites.
