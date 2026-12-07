# Magick, the Beyond and the Mist

Tags: [C] canon, [A] approved adaptation, [P] proposal, [?] open. Mechanical values live in `content/` and `design/rules/`; this file is lore and presentation only.

## Developer-only framing [A-AB] — do not state in Book One
From the author bible (see [decision_log.md](../decision_log.md)). Use it to keep presentation consistent, not as in-game exposition.
- **The Beyond frees rather than simply corrupts.** It lies outside normal reality's constraints; exposure lets beings and phenomena transcend them, at the cost of coherent identity, stable physics and ordinary life. "Corruption" is a frightened character's word. Power use can feel ecstatic, clarifying or relieving; don't make every use villainous or miserable.
- **All magick accesses the Beyond.** Conventional mages channel limited effects through symbolic systems (runes, spells). Warlocks have a continuous connection: more direct power, plus voices, dreams and progressive destabilisation. Manufactured warlocks are especially vulnerable and don't understand the full truth.
- **Ichor is not the power source.** It is a red drug that enhances neuroplasticity, helping a human mind cope with exposure: it stabilises and suppresses intrusions, with psychoactive and dependence effects. Running out can mean withdrawal and reduced control. Present **intoxication, hangover, withdrawal, euphoria and surrender to the Beyond** as distinct states.
- **Reality destabilisation:** warlocks continuously disturb reality; Gates and concentrations of the Awakened intensify it. **Hallucinations can become real external phenomena.** Establish early uncertainty about what is real, then escalate. After Book One the Beyond spreads independently; Alex is not the sole cause of later incidents.
- **Heralds** exist as an archetypal court; Evan (Knight) and Alex (Wolf) are two of them. **Book One names only these two titles**; give no other Herald abilities to anyone.
- **The Chain** draws on human connection and collective will. Veraken's direct ability is rare and grows slowly. The Chain's deeper origin is **not explained in Book One**.

## The theory (Rainoc's lesson) [C Ch13]
- **Magick is learnable by anyone** (author clarification, December 7, 2026). Some individuals have a natural aptitude, but an innate gift is not a prerequisite for learning. Preserve the established training requirements for conventional magick; aptitude tests identify talent, not a binary ability to use magick. This does not imply automatic Awakening or access to every magical tradition.
- Magick = **power** (substance) + **will** (shape).
- The power is the **Aether**: raw and formless. It floods in and looks to the mage to shape it. The same principle drives Imperial wizards, Elysian mages and **Aethertech** machines.
- An invisible **barrier at the back of the mind**, a veil between self and "the baser fabric of reality", must be parted. Ordinarily this takes **years** of study; even prodigies cannot do it instinctively [C Ch4, Ch13].
- Sophetia's casting: builds a "circuit of symbols", sigils and glyphs in her head, then lets the power "at the back of her mind" flow through them into reality. She uses foci: rings, beads, bowl [C Ch9, Ch13].
- Aethertech: machines "taught to use simple magick" (drills that lift metal, levitators, Aether-drives, turrets). Decades of research [C Ch4]. Emera reads magic numerically ("decay rate of disruption is directly proportional to the Aetheric displacement") [C Ch21].

## Warlocks — "manufactured mages" [C]
- **Awakening** (Project Seven): the boundary between self and cosmos is *forced* open all at once. It "shatters the psyche". **Most subjects die** [C Ch9, Ch13]. Subjects are labelled with codes (Alex **C-49**, Evan **B-52**) [C Ch3, Ch5].
- **Ichor addicts are chosen deliberately.** Officially because "ichor helps you survive" [C Ch9, Ch13]; Xeras's real answer is that they are disposable: "if something had gone wrong, no one would have batted an eye" [C Ch6].
- **The red star:** every warlock perceives a burning **scarlet star at the back of the mind**. Thinking of it opens the flow; the power feels like lava, then like warmth or "a drink after a rough week" when accepted. It "sings" and "whispers" [C Ch4, Ch14, Ch16]. Warlocks sense each other's stars [C Ch6, Ch11].
- **Glowing eyes:** irises like hot coals or embers; visible in the dark; the Elysians must hide them in the Empire ("Stay close to the lanterns") [C Ch3, Ch8]. [A] The crimson ichor and warlock convention is mandatory (`design/general_design_notes.md`).
- **Shadow** is the common manifestation: black tendrils and "unlight" with smoky edges. Alex's form barbs, claws, jaws, eyes and mouths along its length; Evan's form lines like charcoal, ink, sketches. Xeras's is a "tide" [C passim].
- **Universal warlock gifts:** telekinesis and telepathy (including two-way speech, sensing minds, reading surface thoughts, and — dangerously — memories). **Individual gifts** differ: Rainoc foresight, Case technopathy, Mays summoning/geometry, Alex time and space plus Devour, Evan foresight plus sketch [C Ch13].
- **Costs:** voices, hallucinations, "the visions cutting his mind like glass", madness ("Magick that's going to eat you from the inside out" [C Ch4]). **Ichor** stabilises: it "reduces the harm… helps to stabilize the self", quiets the voices, anchors warlocks "on this side of the veil" for rituals [C Ch7, Ch13, Ch17]. Withdrawal brings headaches, cloudy thoughts, nausea, shaking, insomnia and, for warlocks, **voices growing stronger** [C Ch9, Ch23].
- [A] Mechanics: Sanity resource; **no ichor withdrawal mechanic**; ichor restores Sanity (`design/rules/spec/shadows2d_mechanics_v4.md` §6). [P] Present canonical withdrawal through scripted narrative states and perception effects, not a timer. See [engine_roadmap.md](../engine_roadmap.md#e10).
- **Allegiance with the Mist:** "They are like us. We're like Them." The Beyond sees warlocks as kin; the Mist will not harm them [C Ch17, Ch19].

## Ichor [C]
Red flakes or dust, "fine grain, vibrant color… ruby rust", inhaled from a mirror or vial. Glows. Street-grade versus medical-grade (glowing vials, bags at 47% by volume in the IV). Users see visions ("cold cities resting beneath black waters", "stars that clawed at the velvet blackness"). Users' eyes glow crimson (Tim). Haven does little about the epidemic, suspiciously [C Ch1–3, Ch9]. Never explained chemically. **Do not explain its origin or mechanism** in Book One. Developer note [A-AB]: a neuroplasticity drug, not a power source (see above).

## Power ledger — first canonical appearance (gate these in the game)

| Power | Who | First appearance [C] | Notes |
|---|---|---|---|
| Lights respond before touch | Evan | Ch3, hospital mirror and lights | Unconscious TK. [A] implemented as "fluorescents on near the switch". |
| Shadow aura seen | Evan/Alex | Ch3, leaving the hospital | "Umbral outline… like shifting smoke". |
| Sensing minds | Alex | Ch3, "There's others in there. I can feel them." | Alex is the more sensitive. |
| Telekinesis / shadow tendril | Alex then Evan | Ch4, maintenance room | Alex teaches: "think of the star". Evan draws the hospital first to calm down. |
| Feeling a crowd's stares | Alex | Ch4, Skyway Bar | Psychic sensitivity plus headache. |
| Telepathic send | Alex → Evan | Ch5, "I'll find you, man!" | First mind-voice. |
| Two-way telepathy | Evan ↔ Emera | Ch6, Tulio's ship | Emera can reply although she is not a mage. |
| Uncontrolled shadow strike | Alex | Ch5, strikes Rose ("Maim. Consume. Devour—No!") | Devour foreshadowed. |
| Mind-sweep "night sky of minds" | Alex | Ch6 | Repelled by Xeras. |
| Shadow drawing ("painting with smoke") | Evan | Ch7, ship cell | The origin of Sketch. |
| TK lockpicking | Evan | Ch7 | |
| Precognition (flickers) | Evan | Ch7, sneaking on the ship | Sees a board break and a lantern hit before they happen. |
| Cutting shadow blades | Evan | Ch7, cuts the tow rope | |
| Summoning Yarth (sigil + blood + name) | Alex | Ch7 | First Beyond pact. |
| Shadow-step through the Beyond | Alex | Ch7, "Lesson one" | Needs a well-known destination. |
| Precognition in combat | Evan | Ch8, the guard's axe | "a dozen transparent photos". |
| Memory reading (too sharp) | Evan | Ch10, Veraken | Traumatic for both. |
| Mist calls him "Knight… Herald… Kindred" | Evan | Ch10 | Mist creature obeys once. |
| **Devour** (kill + absorb memories and skills) | Alex | Ch11, bandits | Eyes and mouths on shadow limbs; tastes blood; inherits knife-throwing and trap knowledge. |
| Chain sickness | Evan | Ch11, Chainer priest | |
| Precog drills (≈0.5 s), sword training | Evan | Ch13 | Rainoc: 5 s maximum. |
| Beyond "pull" tracking | Alex | Ch14 | After "giving in". |
| Carrying another through the Beyond | Alex | Ch15, with Rose | Rose shaken. |
| **Time stop** (~1 s) | Alex | Ch16, apothecary | Voices: "Second… Pause… Freedom… Yours…". |
| Shadow drawing as memory art | Evan | Ch16 | The skatepark picture. |
| Ritual participation and sabotage | Evan | Ch17 | Beyond-selves visible. |
| Shadow sword and spear (redraw) | Evan | Ch18, the serpent | Also a shadow force shield. |
| **Chain manifestation** | Veraken | Ch18, the serpent | Golden light from the silver levitator chain. |
| Shadow barbed wire, footholds | Evan | Ch18, Kantsville wall | "But he was an artist." |
| Precog vs precog duel | Evan vs Rainoc | Ch18 | "gallery of mirrors". |
| Chain ward zone, steady | Veraken | Ch22 | Gretta's coaching. |
| Shadow shield wider than a man | Evan | Ch22, turrets | |
| Time stop to save Evan | Alex | Ch22 | Evan sees the images "stacked perfectly". |
| Bullet ricochet via precog | Evan | Ch24, kills Rainoc | Plus a shadow vine pull. |
| Devour for knowledge | Alex | Ch25, eats Mays for the Gate key | |
| Gate unsealing | Alex | Ch25–26 | |
| **Precognition sees through time stop** | Evan | Ch26 | "I think I can see further than you can stop." |

[A] Mapping to Art trees (v4): Alex Shadow/Time/Eldritch; Evan Shadow/Sketch/Eldritch; foundational toggles Devour and Precognition. Canon supports this mapping well. Note that canon Devour **absorbs memories and skills**, while v4 has it **restore HP**. Keep the mechanic and add the canonical memory-flash presentation [P].

## Wizards and other magic [C]
- **Bright Order wizardry** (Sophetia): light lances and beams; mirror-image illusions; light-devouring darkness, then crystallised light spears; refracting bead webs ("constellation"); barriers and walls of light; light orbs; flash-beads; **light-thread healing** (stitching Gretta's wound); **scrying** with water, then **mercury** (needs a target signature); an **arrow of light** compass; **recon lenses** (a floating camera and screen pair); warded jewellery that blocks psychic intrusion [C Ch5, Ch9, Ch13, Ch17, Ch22, Ch26].
- **Air mage-swordsmanship** (Tulio): see characters.md.
- **Sealords** (water and light) [C Ch15]; hedgemages; alchemists (Fane) [C Ch13, Ch15].
- **The Chain** (Church): runed chains of "perfect geometric shapes", anointed with holy water; silvery or golden light; fuelled by community and faith; **stills the Aether** (Sophetia's jewellery sputters; the world feels "more real, more solid"); sickens warlocks; burns and immolates Mist creatures; pushes back the Mist [C Ch7, Ch11, Ch19, Ch22]. **The Gate is sealed by hundreds of Chains** "glowing with the sickly purity of containment" [C Ch25].
- **Ancestral faith** (Arlfjord): an axe warded by every ancestor who carried it, kindred to the Chain [C Ch3, Ch7, Ch10].
- Veraken: not a priest, untrained; the power answers his wish to protect [C Ch19, Ch22]. **Why a stolen Elysian machine part works as a Chain is unexplained** [?]. Do not explain it.

## The Beyond [C]
- Names: the Beyond, the Abyss, the Outside, "We Beyond the Veil", the void. "That sea of possibilities. Beyond matter. Beyond reason. Beyond time or space." "Time is an ocean, not a river." [C Ch18, Ch25–26].
- It is the **source of the red star** [C Ch18, Ch26]. Its denizens, "Those from Beyond", are vast minds whose physical manifestations are "paltry" fragments ("fingers thrust through a hole in existence") [C Ch17, Ch26].
- They want **to exist**: "the unfleshed seek the cloak of skin" [C Ch7, Ch17]. The world **rejects** them and heals tears "like a closing wound", returning them [C Ch15, Ch18]. Places of old worship and summoning are "thin" [C Ch9, Ch17].
- Every warlock has a **Beyond-self**, seen in ritual twin-vision (see characters.md). [P] This gives a consistent visual vocabulary for the four squad members plus Evan.
- **Prophecy vocabulary** (never explained in Book One; keep it oblique): **Heralds** (the chosen), **the Crow** ("The Crow has found our Heralds"), **Knight** (Evan; "Knight of the Beyond", "Artist of the void"), **Wolf** (Alex), **larva/larvae** ("The larvae dream"; Alex as "sweet, little larva"; "Metamorphosis is madness to those who cannot hatch"), the **cocoon** ("Cracking cocoon… Shatter, shatter, shatter"), "**glass towers for the red moon**", "**We are I**", "**Death does not walk beyond the wall**" [C Ch3, Ch10, Ch15, Ch23–26].
- **Temptation pattern:** the voices offer what each person lacks. To Alex: to be someone, to save Evan. To Evan: to redraw a world without pain, to bring back his mother, to be understood ("The world is painted wrong… You just need to clear the canvas…"). To Emera, through Yarth: home and her father. To Veraken: protecting Evan. To Case: circuits ("Let wattage flow through the dead wires of the Empire"). The voices speak each listener's idiom [C Ch22, Ch24–26]. [P] Use this as a rule for all whisper writing.

## The Mist [C]
- **Look:** prismatic fog that bends angles and lines (verticals curve "toward and away"), glimmers like oil on water, moves on tentacles and pseudopods with facsimile fingers, sings with barely-heard voices, colours the moon [C Ch10, Ch17, Ch26].
- **Effects on matter:** transmutes stone to flesh and wood to bone; a fur of blue crystals; tongue-like protrusions from windows; bone mounds replacing brick; glass bubbling and human teeth growing from a clock face; tower windows become living glyph-parchment; grass liquefies into green puddles or becomes arteries; hills of rolling flesh; trees of "circuitry and crystal"; **seven suns** in the sky; hearth fires that do not consume their logs; warm abandoned breakfasts over grey puddles; townsfolk melted into church carvings [C Ch3, Ch10, Ch19, Ch22].
- **Effects on minds:** madness ("The blood of the world is rotting. The moon is watching us."); bloodlust temptation from creatures ("splash in the crimson waters"); prophetic graffiti (headless figure with a shepherd's crook, bodies in door frames, a crucified spider, eyes) [C Ch3, Ch10, Ch19].
- **Origin:** opening a Gate (Innsmouth → Old Elysium). Warlock rituals make small temporary tears that "depart" with time [C Ch15, Ch19, Ch25].
- **Containment:** Chain, ancestral axe, warding engines at the Gate bunker, "designed to keep something in, not out" [C Ch22].

## Mist creatures in Book One [C]
| Creature | Where | Canon description | Behaviour |
|---|---|---|---|
| Many-limbed maw-head | Couronne (Ch10) | Mess of limbs and teeth; smoke-like clawed arms over fleshy body; head of pulped viscera and gnashing maws speaking a guttural tongue; eyes inside mouths; steel-whip tongues | Tears men in half; calls Evan "Kindred"; obeys "Don't let them follow us!"; steam-through-pipes bellow |
| Air-swimmers | Couronne skies (Ch10) | Things that "swam through the air the way a shark swam through the sea", coils of living smoke | Ambient threat |
| Rubbery flyer | Couronne (Ch10) | Bloated rubbery body; face of three bleeding holes; rotting arm; necrotic pus that blackens flesh and boards | Floor collapses under it |
| Flayed hounds | Couronne, Kantsville (Ch10, Ch19) | Dog-like, open ribs, flayed musculature, lantern eyes | Packs; bloodlust telepathy; flee the Chain |
| Spider baby (large) | Couronne (Ch10) | Ox-cart-sized spider with an infant's face, black empty eyes, arms where fangs should be | Yellow acid tears melt people; milky corrosive blood; pus geysers from burst eyes; squeals happily |
| Spider baby (man-sized) | Honeyed Ham (Ch19) | Same type, smaller | Acid blood dissolves floors; recognises Alex |
| Four-armed serpent | Kantsville outskirts (Ch18) | Gigantic milky-white worm/serpent crowned with four long arms | Strangled laugh; acidic pus "flamethrower" from a severed limb; ignores Evan's command; wants Veraken |
| Crab ram | Kantsville wall (Ch18) | Crab-like, too many limbs, armour like corroded copper, pointed legs | Gallops through the town wall "like a great bell tolling" |
| Claw-and-mouth horde | Kantsville breach (Ch18) | Tangles of claws and slavering mouths | Swarm |
| Skeletal thing | Couronne (Ch10) | "skeletal creature" | Kicked aside by Tulio |
| Melting dead | Valeport (Ch3) | Townspeople fused to the church base; a disembowelled priest still standing | Environmental horror |

[A] Game-original creatures (roadmap): none specific beyond reuse of these. [P] Build creatures as modular "parts": maws, limbs, eyes, infant faces, pus. See asset inventory.

## Gates [C Ch22–26]
- Gates are built by an ancient pre-human civilisation that "built doors to other places, to other worlds. And then they built a door to somewhere… Beyond". It changed them; "their kindred rejected them… and sealed the Gates" [C Ch26].
- **More than one exists**, "a node in some kind of network". The **Innsmouth Gate** was opened fifteen years ago; the **City of Shadows Gate** is opened by Alex at the end of Book One [C Ch23, Ch25–26].
- The bunker Gate: a black-stone arch "rising like a skyscraper", chained with hundreds of seals, at the hub of a city whose streets radiate like spokes. To warlocks it feels like "a caged star", "an unhealing ulcer" with "some bandage over the canker" [C Ch22–23].
- Opening tears reality "in half like wet paper". The Beyond is "a scarlet nightmare". Its denizens' chorus: "**The Crow has found our heralds!**" Yarth's embrace transports the party to Haven [C Ch26].
- Consequence: Haven (now near the coast) sits over a mainland drowned in Mist [C Ch26].
