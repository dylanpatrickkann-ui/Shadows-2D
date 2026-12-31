# Asset inventory — Book One

Requirements derived from the manuscript and the chapter plan, compared with the repository's art records (`art/character_art_registry.json`, `art/atlases/prototype/atlas_meta.json`, `art/source/`, `art/sheets/`, `design/non_background_art_status.md`, TRACKER.csv) on 2026-12-05. **Pixels were not inspected.** "Existing" means a repo record says it exists, not that it was visually verified.

**Status codes**
- **E**: existing runtime asset (atlas or plate in the build).
- **S**: approved source art exists, but not extracted or activated.
- **R**: reusable from another asset with no new art (recolour, crop or retime at most).
- **V**: needs a variant of an existing approved design (new outfit, pose set, damage state).
- **M**: missing; needs new design and production.
- **PG**: can be generated procedurally or in-engine (shader, particles, code-drawn), with little or no painted art.

Standards [A]: illustrated character standard (density 4, 112-px cells, feet at 56,108; Evan 68 px, Alex 66, Rose 67, Emera 64, Chuck 70, Xeras 80; `design/rules/character-art-lifecycle.md`); crimson ichor convention; Sophetia's effects white; Xeras `no_mirror`.

---

## 1. Characters

### Leads
| Character | Required outfits / states | Required animation families | Status | Notes |
|---|---|---|---|---|
| **Evan** | Party clothes (Ch1); brown jacket outfit (Ch1–2, default); hospital whites, barefoot (Ch3); borrowed hoodie, jeans and big shoes (Ch4–5); wet (Ch6); shirtless training (Ch13); bloodied jeans (Ch24) | idle, walk, run, jump/land, talk, sketch/draw (seated, standing, in-air shadow drawing), cast (tendril, TK, telepathy focus), sabre combo (Rainoc's sabre, Ch13–17), shadow-weapon combo (sword, spear, shield), pistol aim/fire (Ch14, Ch24), precog dodge, hurt, collapse (Chain nausea), carry and support (Alex, Veraken), climb rope (Ch7), crawl (tunnel, Ch10), ride pillion (cinematic), kneel, embrace, kiss (cinematic), punch (Ch26), tackle | Illustrated master **E** for street, combat, diner, rooftop, study, hospital, dialogue (TRACKER). Run/jump/cast/sketch pending (`non_background_art_status.md` §2). Shirtless source **S** (`2026-11-28_evan_shirtless_v1.png`) | Priority: cast, sketch and the shadow-weapon set are central from Act II. |
| **Alex** | Party (hoodie and beanie); tank top [A]; hospital whites, no beanie; borrowed hoodie (Ch4–5); returned own clothes (Ch6+); hoodie, sleeves up (tattoos) | idle, walk, run, **skate set** (push, ride, ollie, brake, stumble, kick-up, carry), talk, cast (claws, barbs, jaws), Devour (grab and consume), shadow-step (dissolve/reform), time stop (cast pose), support Rose (arm over shoulder), drink, smoke, vomit, curl up (knees to chest), use board as a cane (Ch22), hurt, collapse, punch received, melt into shadow (Ch26) | Illustrated hoodie, tank top, hospital, study, scenes and additional sets **E**; skate set partial (Level 4); attack frames borrowed (TRACKER) | Boss version (Gate Alex) source **S** (`art/source/bosses/gate_alex/`: phase-1 attacks, barbed wave, time stop, dark hours, whispers, broken moment). |
| **Sophetia** | Grey hooded coat, white skirt, bun; torn and bloodied robes (Ch24) | idle, walk, run (old-woman gait), ride, cast suite (sun-ring beam, onyx-ring darkness, mirror images, bead toss, barrier, light orbs, flash bead), scry (kneel with bowl), recon-lens gesture, heal (threads of light), drag Evan by the wrist (paired), hostage hold on Emera (paired), talk, command | Base sheet **S** (`2026-11-28_sophetia_base_white_magick_v1.png`); no runtime atlas | **The largest missing lead package.** Needed in Act I (bar, finale). |

### Supporting cast
| Character | Requirements | Status | Notes |
|---|---|---|---|
| **Emera** | Work outfit; wet (Ch6); field gear with rifle and pack (Ch18+). Repair, throw (wrench), climb railing and rewire (fall), rope shimmy, rifle aim/fire, soldering, sensor handling, reading (journal), held hostage, support Evan | Illustrated package **E/S** (approved; activation pending; repair, deployment and rifle rows included) | Wet variant **V**. |
| **Veraken** | Ragged cloak; beaten face (Ch8–13); healed (Ch14+). Pickpocket bump, run and parkour (rocks, logs), knife play, hide behind Evan (paired), Chain raise (flare and steady torch), cower, sleep curled | **M** | High priority from Act II. Two face states. |
| **Rose** | Captain coat; lab-coat disguise (Ch3); injured and limping (Ch5–16); feverish in bed; pistol combat (Ch24) | Base, stealth, lockpick, interlude, investigation **S/E** (154 frames); hospital disguise **E** (78 cells); combat rows deferred | Injured-limp and bedridden **V**. Golden ring detail [?]. |
| **Tulio** | Purple gold-trimmed coat, feathered tricorne, rapier; hat off (indoor); broken rapier (Ch24+) | idle, flourish/bow, walk, run, fencing set, wind-blade slash, wind wall, air dash, ride, embrace (Rose), grief | **M** | Hair colour decision [?]. |
| **Gretta** | Outrider gear, runed axe; wounded on her back (Ch25–26) | heavy walk, axe stance, axe raise (ward flare), cleave, slide-gut, grab thief (lift), kneel (coach Veraken), polish axe, ride, collapse | **M** | Axe glow **PG**. |
| **Yarth (crow)** | Crow; "out of focus" glitch state | perch, fly, hop, peck, eat (teeth materialise), head tilt, flee shriek | **M** | Ambient crows for omen **R** from any bird art. |
| **Ellis Conant** | Human form (lab coat, rune chest, 7 fingers, jewellery); four-armed with curved swords; flayed (7 goat eyes) and regenerating; burning away | idle, walk barefoot, wave, time-stop smear, feather throw, crow-summon, four-arm sword combo, hostage hold, flayed recoil, regenerate, wax transform (crow ↔ man), embrace (cinematic) | **M** | His face must match the Level 4 hallway photo **E** (check). Rune tattoos animated **PG**. |
| **Chuck** | Approved detective look (author-confirmed); paired Skyrail/Steamworks sprites | Illustrated 52 poses **E**; corrected train sheet and Steamworks rear-facing railing composites approved per the author but **not in the repo** | Integrate the approved paired sheets. |
| **Sadem** | Lab coat | **E** illustrated (idle, walk, talk, glasses, clipboard, examine, sleep) | Needs: shadow bullet-catch, shadow coil aura, clap, hand on Alex's shoulder **V**. |
| **Xeras** | Uniform | **E** illustrated (idle, walk, talk, orders, terminal, eight views) | Needs: shadow tide cast (still body, moving shadows), hatch burst, seated or standing debrief **V**. |
| **Rainoc** | Black officer coat and cap, two sabres; sleeveless with bandoliers (Ch24) | blind walk (eyes closed), twin-sabre combo, parry flurry, knife throw, precog dodge (ghosted), leap strike, aura blades, kneel dying; ritual pose | **M** | Boss-grade package. Two outfits. |
| **Mays** | Black coat | stick-drawing in dirt (crouch loop), ritual kneel, finger cut, barb lash, stand on dais, die (devoured) | **M** | |
| **Case** | Open coat, ear studs | tinker crouch, drone control (eyes unfocused), snap-reassemble, ritual pose, lounge | **E** (`case_cast`; ritual in `case_ritual_cast`, no scene yet) | 2026-12-30, author's review of the staging pending. Drones separate. |
| Darcy | Dress | **E** | Done. |
| Tim | — | Code-drawn stand-in and `tim_atlas` **E** (TRACKER: "sheet needed, appearance to confirm") | Canon: greasy beard, glassy crimson eyes **V/M**. |
| Gretta's Outriders (Oswald and 3–4 Chainers) | Valeport; horses | **M** | Can share a base with recolours **R**. |

### NPC populations
| Group | Status |
|---|---|
| Party guests, commuters, study participants, medical staff, dockworkers (10), illustrated street civilians (4) | **E** |
| Skyway Bar bartender and waitress, a few patrons | **R** from commuters and party NPCs (approved: few patrons) |
| Airship Guild crew, HPD officers (Chuck's friends) | **R/V** |
| Mechanical soldiers (bronze skeletal, skull heads): 8 upstairs plus a dozen on the military airship | **M** (one design, many instances; damaged-arm variant **V**) |
| Red-eyed aide (Xeras's attendant), Huxley guards (Gerhardt plus the newspaper guard), red-eyed guards | **R/V** from medical staff and soldiers |
| Tulio's crew (dozen; drunk guard; Warren) | **M** (one base plus head and outfit swaps) |
| Imperial city guards (breastplates, spears/axes), soldiers, archers, Chainer priest, child scout, sergeant, Captain Monte, wall officer | **M** (modular Imperial kit) |
| Mardennian peasants, pilgrims in brown robes, refugees, tavern-keepers, apothecary staff, recruiter, huckster, women of pleasure, aristocrats with retinues | **M** (modular Empire civilian kit) |
| Bandits (7: chainmail leader, archer, knife-juggler, 4 generic) | **M** |
| Honeyed Ham patrons (old man with shovel, raving woman) | **R** from the Empire civilian kit |
| Haven warlock squads (black coats) | **R** from Rainoc's coat base |

## 2. Creatures (Mist)
| Creature | Scale | Required animation | Status | Build approach [P] |
|---|---|---|---|---|
| Many-limbed maw-head (Ch10) | Large | crawl down wall, whip-tongue lash, approach and recognise (head tilt), charge, bellow | **M** | Modular parts (maws, smoke-limbs) over a body rig. |
| Air-swimming "sharks" / living smoke (Ch10, Ch17) | Ambient | swim loop | **M/PG** | Silhouette sprites with shader distortion. |
| Rubbery three-hole flyer (Ch10) | Medium | flop, slither, arm lash, fall through floor | **M** | Couronne (Gretta) only. |
| Flayed hounds (Ch10, Ch19) | Medium | gallop, tug-of-war, leap, burn and immolate (Chain), flee | **M** | Pack enemy; reused in Kantsville. |
| Spider baby: ox-cart size (Ch10) and man-size (Ch19) | Large / medium | skitter, wall climb, grab with arms, cry (acid tears), eye burst (pus geyser), leg severed, death | **M** | One design, two scales. The roadmap's optional B11. "Beyond creatures test" sheet **S** (`2026-11-28_beyond_creatures_test_v1.png`): assess. |
| Four-armed milky serpent (Ch18) | Large | slither, arm grabs, strangled-laugh tell, severed arm (acid flamethrower), impaled, shot head | **M** | Boss [A B07]. |
| Crab ram (Ch18) | Very large | gallop, wall impact, rampage | **M** | Mostly cinematic; can be a moving hazard. |
| Claw-and-mouth horde (Ch18) | Small | swarm, flay on barbed wire | **M/R** | Reuse the maw-head parts at small scale. |
| Skeletal thing (Ch10) | Small | — | **R** | Flavour. |
| Beyond denizens (Ch17 twin-vision, Ch26) | Abstract | — | **S** partial (`level5_fx` Beyond pools: shared, Evan, Alex) | Expand into Gate-scale compositions. |

## 3. Machinery, vehicles, constructs
| Item | Status | Notes |
|---|---|---|
| Construct drone (Level 1) | **E** code-drawn | Drone variants needed (TRACKER). |
| **Security construct** (Haven boss) | **S** (`art/source/bosses/security_construct/` combat, breakdown) | Assess and extract. |
| Mechanical soldiers (bronze) | **M** | Military identity distinct from civilian security [A]. |
| Military airship (~100 ft, two turrets) | **M** | Fall sequence; can be a large painted set piece. |
| **Blue Rose** (six drives, boathouse, crates, rose emblem) | Exterior **E** (`haven_dock_kit`); deck close-ups deferred | Needs: deck plate, drive states (6 → 2 working), falling and inverted, ocean-impact and waterlogged deck, beached on sand, exploded wreck (Ch8). |
| Passenger airships (Airship Guild winged-gear livery), generic airships | **E** (`level5_kit` airships) | Livery decal **V**. |
| Air-train interior | **E** (`level5_kit` transport) | Reuse for the Blue Line and the Steamworks ride. |
| Mining drone and platform, lift | **E** (`machine_room_kit`) | Lift ascent and farms **M** (cinematic plate). |
| Steamworks machinery (forges, smelteries, Aether-arrays, workers and constructs) | **M** | Balcony plate. |
| Tulio's ship (deck, cells, hold with rum kegs, steering wheel and column, boathouse) | **M** | Interior stealth set plus exterior. |
| Rose's skiff airship (Ch7–8) | **M/R** | Reuse a generic small airship. |
| Case's bird-like drones (6) and suicide drones | **E** (`recon_drone_cast`, `case_drone_kit`; `attack_construct_cast` reserved) | 2026-12-30, author's review of the staging pending. Altitude, shadow, scans and sparks **PG**. |
| Aether-ray turrets and **fire turrets** (bunker) | **M** | |
| Warding engines (ring around the bunker) | **M** | |
| Wall phone (brass keys) | **E?** (`interior_kit` phone; suitability unverified) | |
| Emera's trail sensor (tubes and wire) | **M** small prop | |
| Horses (riding; distant) | **M** | Cinematic use; consider avoiding playable riding. |
| Drakes, griffons, wyverns, dragons (skies over Kantsville) | **M** | Distant silhouettes **PG/R**. |

## 4. Environments
| Location | Chapters | Status | Reuse plan |
|---|---|---|---|
| Walt's party (4 rooms, roof) | 1 | **E** | — |
| Haven streets, market, diner district, diner | 1, 26 | **E** (partially code-drawn) | Reuse for the epilogue walk (Ch26). |
| Blue Line air-train | 1 | **R** (`level5_kit`) | |
| **Skyrail (day and night), Steamworks station, industrial entrance, observation hallway, balcony over the factory floor** | 1 | **Approved per the author, not in the repo (D30)** | Locate the handoff and integrate; train room `steamworks_train` exists with a night sky (D29). |
| Pomni/Arkham Park outskirts, boulevard, crown tower, lobby, Tim's apartment | 2 | **E** | |
| Conant home, alley, ride streets | 2 | **E** (`level4_kit`) | |
| New Innsmouth station, plaza, campus, research building rooms | 2 | **E** (`level5_kit`) | |
| Airship bay alcove (interlude) | 2 | **E** (`haven_dock_kit`) | |
| Study hospital (Rose route; Evan escape) | 3 | **E** (Level 6, `hospital_escape_kit`) | Reuse for Huxley (Ch7). |
| **Valeport** (outskirts, the pristine house, church interior) | 3 | **M** | Mardenne village kit, reused for Avinci and Mouselles. |
| **Maintenance room** (moonlit window, coast) | 4 | **M** (partial props in `interior_kit`) | |
| Mining platform bay | 4 | **E** | |
| **Skyway Bar** | 4 | **M** | Small; reuse `interior_kit` furniture. |
| **Fang's Point**: corridor, machine/pipe room, upper window corridor, lower dock cavern, bars above, Blue Rose slip | 5 | **M** | One shared layout for both POVs [A]. Partly reuse `haven_dock_kit`. |
| Xeras debrief chamber (opulent, over the clouds) | 6 | **M** | |
| Alex's cell; Huxley ward | 7 | **M** / **R** | Cell: small. Huxley: reuse the hospital. |
| Skatepark (Rico's Plaza), night | 7, 26 | **M** | Also referenced in Ch5 and Ch16 (Evan's drawing). |
| **Ocean surface, beach, coast vista** | 6, 8 | **M** | Large painted vistas; parallax. |
| **Tulio's ship** | 6–7 | **M** | |
| **Couronne**: docks, crooked streets, balconies, cathedral exterior, guard gate, derelict shack, ruined courtyard, tunnel, wall ledge over forest; church interior (Gretta) | 7–10 | **M** | Big set. Make a modular "Empire town" kit (stone and timber), reused for Kantsville. |
| **Couronne overrun variant** | 10 | **V** | Mist transmutation overlays **PG** (see VFX). |
| Ritual ruin (burned temple, flagstones) | 9 | **M** | Reuse for the Kantsville ritual site (Ch17) with different dressing. |
| **Mardenne countryside**: plains, forest, river, bog, camps, hidden airship | 8, 11, 13–14 | **M** | Modular nature kit. |
| **Avinci** (tavern, inn room), second town inn, villages | 8–14 | **M** | Mardenne village kit. |
| Imperial army camp (Monte's tent and map table) | 13 | **M** | Reuse for Krieger's camp in the distance. |
| **Kantsville**: walls and gate, alleys, market, apothecary, recruiter post, Honeyed Ham (exterior, interior, upstairs room), clock tower, park with well and apple trees, leaning buildings meeting overhead | 15–19 | **M** | Empire town kit, plus a **Mist-transformed variant** **PG/V**. |
| Mouselles (tavern, general store, church, stable) | 21 | **R** | Village kit. |
| **Old Elysium Mist landscape** (artery grass, flesh hills, circuit-crystal trees, seven suns) | 22 | **M** | Painted plates plus shader; few rooms. |
| **Gate bunker**: clearing, triangular entrance, sodium-lit stairs, guard post with turrets, labs (servers, mummified doctors), lower level (bodies), tunnel | 22–23 | **M** | Elysian military-industrial style; reuse Haven tech materials. |
| **City of Shadows**: platform vista, walkway with green orb posts, black avenues, temples, obelisks, conical domes; the **Gate dais** | 23–26 | **M** | The flagship environment of Act V. |
| The Beyond (Gate opening), Evan's void, mirror labyrinth, ritual twin-vision | 11, 17, 24, 26 | **S** partial (`level5_fx`) | Mostly **PG** compositing over painted elements. |
| Ricos Plaza alley; district edge with steel rails; Mist below | 26 | **M/R** | Reuse Haven kits; the final vista is a key painting. |

## 5. Props (non-exhaustive, by first use)
- **Ch1:** mirror and razor, ichor baggie, beer, wristband, phone (text UI), napkin dispenser (reflection), menu, Speed Cola, Elysian flag (black star on red), bronze profession plates (×4), apprenticeship pamphlets. **E**: diner props. **M**: flag, plates.
- **Ch2:** pocket sketch pad, the brown jacket, the graffiti (**E** decal) and flyer (**E** decal; "Serve Your Country" seal **M**), Bayze stereo (**E** Level 4), Sword Bodyspray, burner phone (**E**), vials and metal box (**E** Level 5?), waiver clipboard.
- **Ch3–4:** IV bag (47%) (**E**), cabinet states (**E**), door plaques (**E**), multitool, hospital sketch (**M**), file cabinet upright and fallen (**M**), wall clock 4:12, brass-key phone, clothes bundle, lensing array (**E**), beer glasses, booth.
- **Ch5:** wrench, rubble, cut cables and panels, severed doorknob, gangplank, Rose's pistol and knife.
- **Ch6–8:** crates, a piece of wood, ropes, a board plank, rum kegs (Slaanesse), a sword through the steering wheel, lanterns, the silver levitator chain (**M**; key prop with glow states), the silver coin, ale mugs, skateboard (**E**).
- **Ch9–14:** glass beads, scrying bowl (wood with glyphs), sun ring and onyx ring, Gretta's axe (**M**; key), the Chain (priest's runed chain), ration bars, Rainoc's sabre, pistol, cigarette, drone parts, sigil drawn in soap (**M**; key design), bar of soap, keys, newspaper, whiskey bottle and glasses.
- **Ch15–19:** war posters ("Haven comes for your wives and children") **M**, recruitment desk, quack bottles, mercury vials, apothecary jars, the yellow tincture case, knotted rope, barbed wire (shadow, **PG**), shovel, poker, barstool, thieves' cant mark (two parallel lines cut by a third), apple trees and well.
- **Ch21–26:** trail sensor, rifle, grenades, flintlock, recon lenses (**PG**), lockers, the iron gate, security cameras and speakers, servers, lanyards (Forrest, Birch), razors, Ellis's journal (silver lettering; **M** key), photographs (city; Ellis at the Gate) **M**, ration boxes, Chains on the Gate (hundreds), the dais.

## 6. Visual effects (most are procedural candidates)
| Effect | Uses | Status | Approach |
|---|---|---|---|
| Crimson warlock eye glow | All warlocks, Tim | **E** (actor-local eye points for Sadem and Xeras) | Generalise to all warlocks **PG**. |
| Ichor glow (vials, IV, dust) | Throughout | **E** partial | **PG** particles. |
| **Red star** (UI/vignette pulse) | Every power use; unlocks | **M** | **PG** HUD element. |
| Shadow tendrils (Evan: charcoal lines; Alex: barbs, eyes, jaws; Xeras: tide; Rainoc: fractal chainsaw edges) | Throughout | `level5_fx` tendrils **S/E**, Alex combat sources **S** | **PG** spline renderer with per-character "stamp" decals (eyes, teeth, charcoal grain). |
| Sketch constructs (sword, spear, shield, barbed wire, footholds, vine, net, a flower, the skatepark picture) | Ch7–26 | **M** | **PG** line-drawing renderer (draw-on animation; ink bleed; dissolve). |
| **Precognition ghosts** (overlapping transparent future frames) | Ch7+ | **M** | **PG**: render future poses of actors and projectiles with alpha. |
| **Time stop** (desaturation; smoke and particles frozen; Ellis's "smear"; Alex "stacked images") | Ch16+ | **M** | **PG** post-process plus time-scale. |
| Shadow-step dissolve and reform | Ch7+ | **M** | **PG**. |
| Telepathy (mind-voice styling, mind-radar "night sky of minds", memory-dive flashes) | Ch5+ | **M** | **PG** UI plus overlay. |
| Hallucinations (shared, Evan sketched, Alex predatory) | Ch1+ | **S/E** (`level5_fx`, 39 frames) | Expand. |
| Voices / whisper text | Ch7+ | **M** | **PG** typographic system (engine E10). |
| Light magic: lance and beam, bead-web refraction, mirror images, darkness dome and light spears, barrier, orbs, flash-bead, threads of light, arrow of light, recon lenses | Sophetia | **M** (white per [A]) | **PG**: ray-bounce renderer; additive sprites. |
| Wind: vortex at the tip, crescent and invisible blades (distortion), wall of air, dash gust | Tulio | **M** | **PG** distortion shader plus debris particles. |
| Chain and axe light (gold or silver; flare vs steady torch; immolation of creatures; warlock nausea screen sway) | Ch3, Ch11, Ch18–26 | **M** | **PG** radial ward field. |
| **Mist** volume (prismatic, angle-bending, tentacles, finger pseudopods) | Ch10+ | Room fog system **E** (`design/rules/room-fog.md`) | Extend: prismatic tint, refraction distortion, animated edge tentacles **PG**. |
| Mist transmutation (blue crystal fur, tongues from windows, bone mounds, parchment glyph windows, teeth on a clock, flesh sheen) | Ch10, Ch19, Ch22 | **M** | Overlay decal sets per material plus masked spread **PG/V**. |
| Acid and pus (yellow; melts stone and floor; necrotic black spots) | Creatures | **M** | Decals plus particles. |
| Fire (turrets; the burning door at Fang's Point; Blue Rose explosion) | Ch5, Ch8, Ch22 | **M** | Particles. |
| Debris and collapse (ceiling cut, floor cut, wall breach, bridge explosion) | Ch5, Ch18, Ch23 | **M** | Physics-lite props plus particles. |
| Ocean, clouds, sky inversion (the fall) | Ch1, Ch4, Ch6 | parallax **E** | **PG** water shader. |
| Beyond rupture (Gate opening), wax transformation (Ellis), flaying and regeneration | Ch18, Ch20, Ch26 | **M** | Bespoke cinematic VFX. |

## 7. Portraits (dialogue)
| Character | Status |
|---|---|
| Evan, Alex, Emera, Rose (18), Sadem (4), Xeras (4), Chuck | **E** (portrait atlas packer exists) |
| Sophetia | **S** (base sheet; portrait board?) → **M** if not included |
| Case (8) | **E** (2026-12-30) |
| Tulio, Gretta, Veraken, Rainoc, Mays, Ellis/Yarth (crow and man), Tim, Darcy | **M** (Darcy: check) |
| Minor Imperial speakers | Use generic or no portraits. |

## 8. Key cinematic compositions (dedicated framing [A presentation rule])
1. Steamworks balcony two-shot over the factory floor; the flag passing overhead.
2. Maintenance room: two boys in moonlight with first shadows; the coast through a cloud hole.
3. Skyway Bar booth; Sophetia's arrival.
4. Xeras's ceiling tide splitting Evan from Alex (shared Fang's Point layout).
5. Sophetia's hostage hold at the gangplank; the military airship rising.
6. **The fall** (inversion; Emera at the engine; ocean impact).
7. First sight of the coast and mountains.
8. Yarth's soap-sigil summoning.
9. Rainoc vs Sophetia at the ritual ruin (bead-web).
10. The Couronne Mist pour seen from the slums; the kindred creature's face inches from Evan's.
11. The forest at night from the wall ledge.
12. Couronne as a corpse from the hill.
13. The bandit slaughter and memory flood (implied violence; eyes along the limbs).
14. The child scout's hood.
15. The **ritual twin-vision** of four Beyond-selves.
16. Kantsville skies with drakes and griffons; the Mist rolling in.
17. Ellis's first transformation (wax, runes, seven fingers).
18. The Honeyed Ham reunion kiss.
19. The clock tower growing teeth.
20. "D-dad?"
21. The Mist crossing in the Chain's light.
22. The City of Shadows reveal from the platform.
23. Alex skating the obsidian avenue to the Gate.
24. Evan's void: the chained door from horizon to horizon; the seven-armed hooded figure.
25. Ellis flayed: seven goat eyes.
26. **The Gate opening; the Beyond; the chorus.**
27. The Ricos Plaza alley; Alex melting into the wall.
28. **The rail and the Mist below Haven.** Final frame.

## 9. Audio (dependency, not inventoried)
No audio pipeline exists in the engine (2026-11-29 audit: no AudioContext). Canon relies on sound heavily: the intercom, phone buzzes, the voicemail, the burner call, machine hum, the Mist's barely-heard voices, the creature's steam-pipe bellow, the spider baby's cry, the bells of Kantsville, the Gate chorus. **Audio is a production dependency for Acts III–V horror.** See [production_roadmap.md](production_roadmap.md#risks).

## Counts (approximate, for scheduling)
- New character packages: **11** major (Sophetia, Veraken, Tulio, Gretta, Yarth crow, Ellis, Rainoc, Mays, Case, Tim redesign, Gate Alex activation) + **~10** NPC kits.
- New creatures: **8** designs (two shared across scales).
- New environment sets: **~14** (Steamworks, maintenance room, Skyway, Fang's Point, Huxley/cell/debrief, ocean and coast, Tulio's ship, Couronne kit, countryside kit, village kit, Kantsville and its Mist variant, Old Elysium, bunker, City of Shadows) plus key vistas.
- Procedural systems carrying most VFX: **~10** (see [engine_roadmap.md](engine_roadmap.md)).
