# General design notes

Cross-level author-approved design conventions. Consult these notes before generating artwork, extracting sprites, or integrating visual effects.

## Ichor — mandatory color convention (2026-11-29)

**Ichor and ichor-related phenomena are ALWAYS RED.** This is a locked visual convention, not an optional palette choice.

- Ichor liquid, glowing particles, vials, inventory icons, sample containers, and ichor-related emissions or effects use red, crimson, ruby, or deep blood-red tones. Do not depict ichor as purple, violet, blue, or cyan.
- Warlock irises exhibit soft crimson luminescence in darkness. Keep this subtle in ordinary scenes; intensity may vary with the authored scene.
- Ichor-handling equipment and active ichor-specific analyzer effects use red illumination. Ordinary medical screens and unrelated magitek may retain their appropriate colors; this does not impose a universal red palette on all magic or all phenomena of the Beyond.
- Use matching red emissive masks and local light colors when appropriate, following `rules/room-lighting.md`. Preserve the red identity under ambient lighting.
- Correct noncompliant candidate art before atlas integration; preserve original source files unchanged. For Level 5, the revised crimson medical facility equipment sheet supersedes the earlier purple-ichor version for extraction of ichor-related assets.

Changelog: 2026-11-29 — author explicitly approved the crimson revision and requested a permanent general design note.

## Character Bible and replacement protocol

Follow `rules/character-art-lifecycle.md` for all named and recurring character artwork. Preserve canonical source references, track candidate/approved/integrated revisions, retain provenance and rollback paths, and use the actual approved image for future generation. End-of-Alpha author review may supersede any current character design; never overwrite source artwork or silently activate a candidate.


## Beyond hallucination libraries (approved 2026-11-29)

Three separate reusable visual pools: shared, Evan-specific and Alex-specific. The actual approved sheets are visual references for future expansions. Use the shared pool for either boy, and character-specific pools only for the appropriate viewpoint unless an authored scene explicitly overrides this. The Beyond exposes reality beyond its constraints; do not frame every manifestation as corruption. Effects are initially cosmetic, driven by the perception controller or authored scene cues; see rules/animated-backgrounds-and-perception.md.

### Shared hallucinations
Eyes, watching figures, shadowy humanoids, tentacles/tendrils, small skittering creatures, eldritch runes, unreadable writing and complex symbols. Approved source assets:
- crimson_horror_sprite_library.png (file_0000000050d08212aa7347cdfd7ac92f)
- a_flat_poster_like_concept_art_sprite_sheet_on.png (file_00000000077081f78f143655a6957fa7)
- wide_dark_high_resolution_concept_asset_sheet_po.png (file_000000001c2081f7a08143d05990d00c)
Earlier beyond_intrusion_sprite_sheet.png is supplementary source material, not a replacement for these approved pools.

### Evan-specific — sketched manifestations
Approved reference: a_detailed_concept_art_sprite_sheet_reference_bo.png (file_0000000041248212bf6456f8636cb980).
Distinctly hand-drawn: smeared ink, scratched graphite, crosshatching, construction lines, impossible geometry, Escher-like contorted stairs and architecture, sketched humanoid forms, figures that draw or erase themselves. Maintain contrast with ordinary pixel-art surroundings. Preserve this visual language for future sketch-related manifestations. Not a universal color restriction.

### Alex-specific — predatory manifestations
Approved reference: a_detailed_cinematic_pixel_art_style_sprite_sheet.png (file_000000008e5481f7bc2544f556626abb).
Strict black/red palette for this library; no purple or blue accents. Predatory eyes, wolf silhouettes, antlered figures, teeth, claws, hunting shadows, living tendrils, time-like afterimages and fractured motion. Emphasize organic, instinctual imagery rather than Evan's pencil/architectural forms. These hallucinations are not automatically physical wolf summons.

### Integration
Preserve raw source art and archive in the consolidated Level 5 handoff. Separate actual sprite crops from captions, arrows, borders and composite examples; inspect alpha, scale, animation continuity and actual frame counts. Maintain distinct shared/evan/alex tags and stable effect IDs. No new character powers, combat entities or actual Sanity mutation from scripted pre-Awakening study effects. Apply the red ichor rule independently of other shared effect colors. No flashing or mandatory intense distortion; respect accessibility controls. Source approval does not imply extraction, binary archival or runtime integration has occurred.


## Elysian progress murals — reusable civic artwork (approved 2026-11-29)

Approved source: `elysian_progress_mural_sprite_atlas.png` (asset ID `file_000000003dbc81f7ae86fcdb9795fd48`). Archive original unchanged during Level 5 handoff; extraction and runtime integration pending.

Treat these blue, gold and ivory Art Deco mosaics, stone reliefs, medallions, friezes and decorative borders as a shared Haven civic art library, not New Innsmouth-exclusive scenery. Select and distribute them sparingly where appropriate across medical facilities, universities, research laboratories, government buildings, transit stations, public plazas, schools and industrial institutions. Match each mural's subject to its setting: medicine and care, scientific discovery, education, engineering, industry, transportation, astronomy and Elysian progress. Use them as environmental storytelling reflecting Haven's civic confidence in science, human achievement and progress. Avoid indiscriminate repetition or implying that every decorative symbol represents an established religious or political institution.

Extract independent mural panels and trim modules at appropriate architectural scale; retain neutral base colors and apply existing room ambient and local lighting. Do not treat mosaics as intrinsically emissive. Use reusable asset IDs independent of Level 5.


## Opening cinematic — approved direction (2026-11-30)

Status: approved narrative design; artwork, audio and runtime integration pending. This sequence establishes the history before the story, hints ominously at the Project, then narrows to Evan and Alex's ordinary lives and longstanding affection.

### Presentation

Use the established reduced-resolution, pixel-painted background style, with slow pans, layered movement, restrained lighting and small animated details. Move from historical catastrophe and political scale into intimate, everyday character interaction. Keep the Project's nature unexplained; the audience sees a threat the boys do not yet recognize.

### Historical sequence

1. **Elysium before the fall.** A sprawling city of luminous towers, machinery and magick. Smoke begins rising at its edges.

   Narration: “Fifteen years ago, the Great War brought an end to Elysium.”

2. **The destruction.** Imperial banners above shattered streets. Dragons pass through smoke. The city's lights go out district by district.

   Narration: “Its towers fell. Its people scattered. The Empire declared its victory.”

3. **The victorious Empire.** A grand imperial hall. Captured Elysian machinery displayed as trophies; celebrating nobles beneath ancient banners. Convey an Empire resting on its laurels.

   Narration: “And in the years that followed, victory became certainty.”

4. **Haven in hiding.** Clouds drift across an apparently empty sky. A few cyan lights reveal Haven's immense silhouette. Haven hides, rebuilds and bides its time.

   Narration: “But Elysium’s survivors had built a refuge. Hidden beyond the Empire’s reach, Haven waited.”

5. **The Project.** Descend into a sterile corridor: sealed doors, an observation window, red fluid moving through clear tubing beside an occupied bed. The patient remains obscured.

   Narration: “They studied. They rebuilt. And where others had forbidden inquiry, they continued.”

   A monitor registers something impossible. Behind the glass, a second shadow moves while the patient lies still. The monitor gives one last irregular pulse.

   Final narration: “They would be ready for the next war.”

### Transition to Evan and Alex

Cut to black. The monitor's tone becomes an alarm.

**Alex's bedroom:** a hand emerges from tangled blankets and silences it. His skateboard rests beside discarded clothes. His phone lights up with a message from Evan:

- Evan: “You awake?”
- Alex types: “unfortunately”

Cut to **Evan waiting outside**, checking his phone. Alex finally emerges, pulling on his hoodie. Evan gives him a familiar, unsurprised look.

- Evan: “You said you were ready.”
- Alex: “I am ready. Look at me. Dressed and everything.”

They head into the morning crowd together. Stay with them briefly, then shift the camera toward a recruitment advertisement:

**PAID RESEARCH PARTICIPANTS WANTED**

The same institutional emblem seen on the laboratory doors appears beneath it. Its final design is pending; do not invent an established faction symbol.

The narration ends with Haven's intentions. The boys enter through their own voices and easy, longstanding affection. The advertisement quietly connects their ordinary day to the secret research.

### Continuity and integration

- Evan is blond. Alex has black hair; preserve the approved character references.
- Ichor and its associated illumination are red, following the mandatory convention above.
- Treat the morning scene as an introductory vignette. The existing playable opening remains `prologue_party` (The Party); this cinematic does not replace it or move the study ahead of established story events.
- The precise time transition from the morning vignette into the party still needs to be authored during integration. Preserve the approved cinematic beats and existing campaign chronology.
- This update records design only; no cinematic playback, new gameplay flags, runtime IDs or engine effects are implemented here.

## Book One campaign architecture (2026-12-02)

### Five-act structure

| Act | Campaign function |
| --- | --- |
| I · Haven and the Project | Open play as Alex looking for Evan at the party. Establish their lives in Haven before the Project and hospital escape. |
| II · Three routes through the Empire | Evan travels with Rainoc. Alex travels with Rose. Sophetia hunts Rainoc with Tulio and Gretta. Sophetia’s pursuit is a full third storyline with its own objectives and payoffs. |
| III · Kantsville | Bring all three routes together during the siege. The reunion at the Honeyed Ham pays off the time the player spent on opposite sides of the search. |
| IV · The pursuit | Follow the reunited group as they chase Rainoc toward the Gate. Continue assigning the lead by level while the companions travel together. |
| V · The Precursor city and the Gate | Follow the separation in the city, the confrontation between Evan and Alex, and the fallout. Carry the ending through the return to Haven and the view of the Mist below. |

### Playable leads and viewpoint

- **Evan, Alex, and Sophetia are the three playable characters.** This decision supersedes earlier playable-roster and companion-combat plans for Book One. Build ordinary encounters for the assigned lead to handle alone.
- **The campaign author chooses the route order and the lead for each level**, including after Kantsville. Give each Act II route enough uninterrupted time to pursue a local objective and see its outcome.
- Rose, Emera, Veraken, Tulio, and Gretta contribute through dialogue, knowledge, support, and authored story actions. Veraken using the Chain to save the group can remain a decisive moment in his own right.
- Tell most of the story from the three leads’ viewpoints. Use occasional supporting-cast cutscenes where witnessing the discovery matters. Emera reading Ellis’s journal is a candidate.

### Progression and exploration

- Each lead earns and retains their own XP, levels, and Body, Mind, or Art choices. Grinding a side area as Alex advances Alex alone. Players can also bypass optional fights. Balance required encounters around the growth available on that lead’s main route.
- Allow backtracking among rooms and side areas within the current area. A viewpoint cut preserves that character’s place and access when play returns to them. **Once the character leaves an area, the player cannot travel back to it.** Make departures recognizable so players know when to finish exploring.

### Investigations and combat

Build each of Sophetia’s investigations around its particular discovery. At Kantsville, for example, sensing one isolated warlock near a group of others can be a brief authored interaction. Story, character development, and combat take priority over a recurring investigation mechanic.

The adaptation has broad latitude to add original enemies, minibosses, and combat sequences wherever the setting and pacing support them. Quiet scenes can carry a level on their own. Give extended fights to encounters that develop through play, particularly Evan facing abilities the player learned firsthand as Alex.

**Encounter proposals for later design.** At the Honeyed Ham, Alex could hold off the horror before Evan arrives and the player lands the shadow spear. An optional Kantsville miniboss could occupy a shortcut the player used before the siege, leaving a longer route open. Both are examples for level planning. Their placement and mechanics are provisional.

## Book One story adaptation

Recorded December 2, 2026. These notes guide viewpoint, dialogue, and performance within the five-act campaign above.

### Haven · The party, the flyer, and the study

- **The roof ends in uneasy intimacy.** Alex finds Evan, tries small talk, and pushes a little too hard when he asks about Chuck. Evan wants Alex beside him even as he asks him to ease off. Keep the brush of Evan’s hand against Alex’s knee and the withdrawal. “Just one more” gives them an easy way to stay together and carries a cost into Evan’s morning.
- **Evan finds the study and sells Alex on it.** The flyer catches Evan’s artist’s eye because of where it sits on the hooded figure’s painted hand. The pay, outpatient arrangement, and medical ichor make sense to him. The patriotic slogan gains its bite from his afternoon with Chuck. Alex’s first reaction is simply *money and drugs*. Play that excitement straight. Doubt creeps in on the journey, after he has committed. The clinic smell brings back rehab.
- **Stay with Evan during the private interviews.** The doctor gives him room when he shows his wrist, then asks about Cassandra Brewer by name. Evan asks about anonymity and gets an assurance of confidentiality. Alex’s interview happens behind a closed door. When he comes out, Evan recognizes the look and asks if they brought up his father. Alex’s quiet “Yeah” gives way to a joke. Their familiarity does the work.
- **Evan wakes in the hospital focused on getting Alex out.** Let him check Alex’s breathing, wake him, steady him, and get him to the door. Evan blaming himself for bringing Alex to the study belongs later. The precise onset of that guilt remains open.

### The hangar and the wreck of the Blue Rose

**Follow Evan and Emera the instant the ship falls.** In the hangar, Alex sees Sophetia’s burning hand at Emera’s neck, strikes Rose, and checks his shadows. The doctor’s praise reduces him to “C-49” again. Once the ship drops, cut directly to the deck. Evan clings to the rail while Emera makes her way to the engine. Her repair slows the descent enough for them to survive impact. Give her the first words after impact, including her check on Evan.

**Sophetia stays on mission aboard the wreck.** Her priorities are reaching shore and preventing war. Emera has good reason to demand answers and to keep a piece of wood in her hand while she listens. When Tulio’s crew throws the ropes and the two refuse to catch them, Sophetia can tie them herself. The timing of any later apology is open.

### The Empire · Evan with Rainoc, Alex with Rose

**Rainoc knows Evan is lying when he calls Veraken his son.** What interests him is why Evan would reach for that particular claim and stand by it. Rainoc has yet to make up his mind about what it means. Give him a beat to register Evan’s second “yes.” At camp he introduces the boy as “Veraken Brewer” and moves on. Leave the curiosity in the performance without assigning him a settled motive.

**Alex feels responsible for Rose’s injury at her bedside.** Let the player in on that thought while Alex checks her fever. With Rose he asks practical questions, finds out how to recognize an apothecary, and gets moving. She never has to reassure him about the harm he caused. At the counter there is a second, distinct realization when he hears the price and remembers where their money went.

### The Gate and the final walk

At the Gate, Alex can still feel that Gretta is alive. When he insists that they can get her to Haven, let him briefly sound like the boy who went looking for Rose’s medicine. Evan can see Gretta bleeding and Sophetia trying to close the wound. Carry both understandings into their confrontation.

In the Ricos Plaza alley, let Alex recognize home through ordinary street conversation as he clutches his board and says “I did it.” Keep his accusation that Rose started this by getting them out of the hospital. The player remembers what he privately admitted at her bedside. Give Rose room to hear him in silence. Evan’s rejection and Alex’s final “I-I saved us, Evan” land before Alex disappears.

**Give the last walk to the player.** Emera touches Evan’s shoulder. Veraken calls from the alley mouth. Return control to Evan for the short walk through the crowd to the rail. Reveal the Mist when Evan can see over the edge. His quiet “Fuck” is the final line. End on the Mist.

### Presentation and staging references

Use dedicated cinematic framing and larger, pose-specific sprites for intimate scenes. Show speaker portraits during ordinary overworld conversations. The rooftop hand gesture and Chuck sliding his remaining breakfast across the diner table are reference scenes for the cinematic work. The diner gesture lets Chuck notice that Evan is hungry even while the two struggle to talk. The precise point at which his worry becomes clear to the player is still an authoring choice.

For the medicine sequence, possible staging includes keeping Alex’s exchange with Yarth private, leaving the skateboard visible beside Rose’s bed as the player walks out, and letting Alex walk past the recruiter because Rose needs him. These are scene-direction suggestions.


## Haven illustrated character standard — approved 2026-12-03

The author approved the finer illustrated Evan study and its diner-street animation preview as the target for Haven, then approved the matching Evan, Alex and street NPC source sheets and requested upload. Preserve the painted environment direction and render at 1920×1088 using the existing 960×544 logical viewport. Higher source density supplies the extra detail; changing room scale or enlarging every character is not part of the upgrade.

Use the approved Evan style reference in `art/source/haven_illustrated_2026-12-03/approved_evan_style_v1.png`. Match fine contour lines, natural adult proportions, readable facial features and richer cloth shading. Preserve each character's identity, outfit and body shape. Alex's initial street outfit is the gray hoodie and beanie from his original reference. Do not substitute the later Herald outfit.

The first matched batch contains Evan, Alex, Mira, Jon, Sana and the outside diner patron. Source boards are immutable; `tools/build_haven_illustrated.py` produces independent, four-density, feet- and hip-aligned atlases from `art/requests/haven_illustrated_cast.json`. Source-frame count and atlas slot count are distinct: hero idle aliases retain seven compatible semantic keys from four source idle frames.

`tools/preview_haven_illustrated.py` produces the matched-room video, still, and a self-contained interactive animation review using the existing room artwork, authored actor sizes and depth order. Scenery is held still; this is an animation review, not a recorded gameplay session. Required source-frame coverage is recorded in the lifecycle register. Finish the remaining hero action, run/jump, skateboard and scene/outfit families before atomically replacing production atlases.
