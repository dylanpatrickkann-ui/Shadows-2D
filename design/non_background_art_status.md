# Art Upgrade Status

City of Shadows — non-background elements

Reviewed December 3, 2026. Runtime inventory: [source snapshot c33adb4](https://github.com/dylanpatrickkann-ui/Shadows-2D/commit/c33adb4a94ad71e61e29ae268d149314596fbb14). Artwork status includes the subsequently approved Emera package and Chuck source boards.

Eight characters have processed illustrated artwork. Chuck’s four approved sheets are integrated into the regular game. The six street characters and Emera have separate review packages. The regular game supports 1920 × 1088 rendering.

Painted backgrounds are excluded. “Pending” means not yet converted to the newly approved illustrated standard; it does not mean the earlier asset is absent or was never improved.

## Reference for every upgrade

Use the approved illustrated Evan as the detail reference for every asset reviewed in this tracker: [approved Evan style](../art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png). Match the clarity of the line work, facial features, material shading and readable detail. Pair that standard with each asset’s own approved reference to preserve its identity, outfit, shape and function.

Review assets one family at a time. **Emera’s illustrated replacement is approved and normalized**: 52 source actor poses, 62 atlas slots covering all 43 existing keys, and four independent equipment states. Her scale and animation preview are recorded in `art/sheets/haven_illustrated/emera/`; production scene checks and activation remain pending. Source manifest: `art/requests/emera_illustrated_candidate.json` (original filename retained). **Chuck is active in the game.** Both diner encounters use his illustrated booth poses. His 46 standing and action poses are available to NPCs and cinematics.

## 1. Updated artwork

The first six characters appear in the matched room preview. Emera has a separate animation preview. Chuck appears in the playable diner.

| Element | Updated coverage | Regular game |
| --- | --- | --- |
| Evan | Four source idle poses and eight walk poses in 15 compatible atlas slots. Six additional dialogue poses approved and uploaded. Finer face, hair and clothing; revised walk extraction and hip alignment. | Earlier atlas active. New set pending activation. |
| Alex | Gray hoodie and beanie. Four idle, eight walk and four talking poses. 21 compatible atlas slots. | Earlier atlas active. New set pending activation. |
| Mira | Two idle and two talking poses. Four atlas slots; matches the new illustrated style. | Earlier street NPC active. |
| Jon | Two idle and two talking poses. Four atlas slots; purple hair and original outfit retained. | Earlier street NPC active. |
| Sana | Two idle and two talking poses. Four atlas slots; stocky build and blue hair retained. | Earlier street NPC active. |
| Outside diner patron | Two idle and two talking poses. Four atlas slots; dreadlocks and long coat retained. | Earlier street NPC active. |
| Emera | 52 source actor poses mapped to 62 slots: all 43 existing movement, talk, work, hurt and interaction keys, plus repair, deployment and rifle actions. Four independent toolbox/turret states. | Earlier 43-key atlas active. New set pending scene checks and activation. |
| Chuck | Four approved sharpened source sheets: 52 poses covering idle, walk, talk, run, jump/land, radio/watch, investigation, sidearm and all six diner poses. | Active at four atlas pixels per logical pixel. Both diner chapters use the six seated poses. Portraits and separate gear use the earlier source. |

Across eight characters, 148 processed source poses map to 166 atlas slots. Evan has six additional approved dialogue poses awaiting extraction. Emera has four independent props. Chuck stands 70 logical pixels tall beside Evan at 68.

Sources: [Approved cast package](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/sheets/haven_illustrated/cast.json); [Frame approval and integration record](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/character_art_registry.json).

Chuck source records: [Approved manifest](../art/requests/chuck_illustrated_candidate.json); [Character reference](characters/chuck.md).

Latest Emera records: [Approved package](../art/sheets/haven_illustrated/emera/package.json); [Current lifecycle register](../art/character_art_registry.json); [Integration handoff](levels/emera_illustrated_review/INTEGRATION.md).

## 2. Evan and Alex animation coverage

This table tracks the new illustrated versions only. Earlier production animations remain available, but have not been converted by this batch.

| Animation family | Evan | Alex |
| --- | --- | --- |
| Idle | Updated: four source poses under seven keys. | Updated: four source poses under seven keys. |
| Walk | Updated: eight source frames. | Updated: eight source frames. |
| Talk / gestures | [Six approved dialogue poses](../art/source/haven_illustrated_2026-12-03/evan_talk_gesture_v1.png) for `talk0`–`talk5`, in reading order on a 3 × 2 sheet. Source uploaded December 3, 2026. Extraction and activation pending. | Updated: four source poses under six keys. |
| Run / dash | Pending. | Pending. |
| Jump / landing | Pending. | Pending. |
| Combat / hurt | Pending. The separate attack atlas also needs a matching pass. | Pending. New street set does not cover these actions. |
| Casting / utility actions | Pending: cast, sketch, investigate, draw, create and help. | Pending: interactions and any power-specific poses needed by scenes. |
| Skateboard | Not applicable to Evan’s current set. | Pending: push, ride, ollie and associated transitions. |
| Seated / cinematic poses | Pending: diner, rooftop and study variants. | Pending: rooftop, companion and study variants. |
| Hospital / paired poses | Pending: gown, patient and supporting-Alex variants. | Pending: patient, collapse and paired variants. |

First activation priority: finish the commonly used movement and action families, then check scene-specific overrides. Avoid switching to an older outfit or lower-detail body whenever the character attacks, sits or enters a cinematic.

Sources: [Illustrated extraction manifest](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/requests/haven_illustrated_cast.json); [Current production animation keys](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/atlases/prototype/atlas_meta.json).

## 3. Other characters and variants

The following assets exist in earlier packages or planning data. No conversion to this illustrated standard was verified for them.

| Element | Existing position | Upgrade still needed |
| --- | --- | --- |
| Darcy | 35-frame live atlas, including conversation, movement and wardrobe actions. | Re-extract or redraw at the new detail level; retain outfit and prop alignment. |
| Tim | Three-frame live idle/talk atlas. | Upgrade the basic idle/talk set; preserve his established appearance. |
| Rose | 154-frame street atlas and 78-frame hospital-disguise atlas are wired into the engine. | Assess source detail, then match both outfits and interaction families. |
| Evan in diner | Four seated frames use a separate atlas. | Match the new Evan; preserve booth, table and seated anchors. |
| Rooftop scene | Four cinematic pose frames use a separate atlas. | Match both boys’ new designs and preserve contact / sitting alignment. |
| Hospital escape | 50-frame shared cast plus a nine-frame paired hero atlas. | Upgrade patient, paired and support poses consistently. |
| Study scene | Shared cast includes Evan/Alex poses, Sadem, Xeras and medical staff. | Match new figures; resolve existing provisional outfit and chair inconsistencies. |
| Other playable cast | Tulio, Sophetia, Veraken and Gretta have character data; no dedicated live hero atlas was found. | Verify available source art and define the required pose coverage. |

Existing live character and shared-cast atlases in this section use the earlier density setting. Approval of those earlier designs remains useful for identity and costume; it does not establish completion of the illustrated upgrade.

Sources: [Live character atlas inventory](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/atlases/prototype/atlas_meta.json); [Existing character lifecycle records](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/art/character_art_registry.json).

## 4. Population, props and effects

These families need an assessment against the new characters. Existing detailed source art may be reusable; do not assume every asset needs to be regenerated.

| Element | Current position | Status / next work |
| --- | --- | --- |
| Other street / party NPCs | 195-slot shared population atlas remains active. The four new civilians are separate assets. | Pending: remaining designs and any required walking / dancing frames. |
| Dockworkers / commuters | Dock cast has 103 slots; commuters are in the study cast. | Pending: assess source detail and match the cast family. |
| Medical staff / participants | Earlier shared cast contains doctors, nurses, technicians and study participants. | Pending: richer bodies, expressions, seated states and interactions. |
| Constructs / drones | Existing drone and kit sprites are active; detailed security-construct source art also exists. | Pending: ordinary moving constructs. Compare the boss sources before redrawing. |
| Furniture / interactive props | Existing modular kits, diner objects, medical equipment and room props remain in use. | Not upgraded by this pass. Re-extract useful source detail and check scale beside the new cast. |
| Emera’s equipment | Four new independent states: toolbox closed/open and turret folded/deployed. | Approved and extracted. Proposed sizes recorded; scene placement, hand alignment and collision checks remain pending. |
| Debris / held objects | Existing refuse, bottles, vials, phones, tools and board assets remain available. | Not upgraded by this pass. Check edges, detail and hand/contact alignment. |
| Raster FX / mist | Existing Beyond, attack and fog libraries remain in use. | Review pending: detail, transparency and consistency at the new presentation size. |
| Lighting / procedural FX | Code-drawn lighting and effects continue through the 2× renderer. | Existing rendering works. Check appearance; no blanket redraw required. |
| Dialogue portraits | Alex, Evan, Emera and Rose have a live 112 × 132-cell portrait atlas. | Compare identities and style; assess higher-resolution crops where close-ups need them. |
| HUD / menus / icons | Existing interface is drawn through the upgraded renderer. | Resolution supported. Art-style review pending; no UI redesign approved here. |
| Gate / gala Alex boss art | Detailed references, combat sheets and aftermath/attack sources are archived. | Source available. No matching live boss-atlas activation verified; assess before recutting or redrawing. |

Sources: [Current atlas and kit files](https://github.com/dylanpatrickkann-ui/Shadows-2D/tree/c33adb4a94ad71e61e29ae268d149314596fbb14/art/atlases/prototype); [Boss source artwork](https://github.com/dylanpatrickkann-ui/Shadows-2D/tree/c33adb4a94ad71e61e29ae268d149314596fbb14/art/source/bosses).

## 5. Rendering, activation and next steps

The rendering upgrade is ahead of the production asset replacement. Use the approved cast package as the target and keep artwork readiness separate from engine activation.

| System / deliverable | Status |
| --- | --- |
| 1920 × 1088 rendering | Updated and live. Logical layout remains 960 × 544. |
| High-density sprite loader | Updated and live. The engine supports denser atlas cells without enlarging characters. |
| Earlier Evan 2× atlas | Available as an opt-in 53-frame comparison. It is not the new illustrated set. |
| New cast extraction | Updated and uploaded. Reproducible source crops, scaling, hip registration and alpha checks. |
| Emera extraction | Updated and uploaded. All 43 current keys retained; kneeling scale correction and aliases documented. Separate props and animation GIF available. |
| Chuck integration | All 52 approved poses are extracted. Both diner encounters passed the 95 Chuck checks. [Breakfast capture](../art/sheets/level2_diner/breakfast.png). |
| Matched cast review | Updated. Video, stills and interactive HTML demonstrate all six figures together. |
| Production activation | Chuck is active. The six street characters and Emera are awaiting activation. |
| General room-render parity | Pending for this new package. The dedicated review tool handles it; check new density and actor mappings in the standard renderer when integrating. |

Recommended order

1. Finish Evan and Alex’s required animation families and scene variants; keep the approved faces, outfits and logical sizes.
2. Upgrade the named Haven cast, then the remaining population and constructs. Match special outfits and paired or seated poses together.
3. Review props, effects and portraits for reuse or higher-detail extraction. Regenerate only where the comparison shows a need.
4. Activate atlas, metadata and mappings together. Rebuild and validate the prototype; check movement, facing, attacks, dialogue, cinematics and foreground occlusion.

For each future element, record: artwork status, upload status, live-game status, covered animations, missing animations, source reference, approval date and verification. An upload alone must not mark an element active in-game.

Sources: [Rendering rules](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/design/rules/render-scale.md); [Integration queue](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/INTEGRATION_QUEUE.md); [Approved cast handoff](https://github.com/dylanpatrickkann-ui/Shadows-2D/blob/c33adb4a94ad71e61e29ae268d149314596fbb14/design/levels/haven_illustrated_review/INTEGRATION.md).
