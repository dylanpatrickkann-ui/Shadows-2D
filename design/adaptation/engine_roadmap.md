# Engine capability roadmap — Book One

Goal: identify gameplay and cinematic needs that **recur** across the novel, and meet them with a small number of reusable, data-driven systems instead of one-off scene code. All systems below are **[P] proposals**. They do not change locked mechanics (`design/rules/spec/shadows2d_mechanics_v4.md`). Where they touch an OPEN item, the item stays open. Per repo rules, the engine is `engine/prototype/index.code.html` (single file); data lives in `content/`; every change needs `python tests/regression/harness.py run`.

## 1. What already exists (evaluated 2026-12-05)
Verified from code and docs, not playtested.

| Capability | Where | Fit for Book One |
|---|---|---|
| Level/room JSON, exits, spawns, props, triggers, conditions and effects, flags, items, marks | `design/rules/content-format.md` | Foundation for all levels. |
| Dialogue graph: speakers, choices with conditions and effects, narration `*italics*`, portraits | dialogue JSON; `design/rules/cinematics.md` | Good. Needs extra **channels** (mind-voice, phone, whisper) [E5, E10]. |
| **Cinematics**: shot/zoom/move, walk, move/place/pose/face actors, hold, letterbox, portraits, effects; skip handling | `cinematics.md` | Good base for most cutscenes. Lacks multi-actor simultaneous paths, camera shake, set-piece destruction [E18]. |
| Script steps: `camera_reveal`, `hide_hero`, `prop_move`, `prop_frame`, `npc_anim`, `walk_to`, `move_to`, `fade`, `tint`, `sparks`, `spawn_wave`, `start_encounter`, `checkpoint`, `objective`, `bark`, `intrusion`, `perception`, `sanity`, `board` | engine | Good. |
| **Perception controller** (hallucination layers, actor-local intrusion glow), animated background layers | `animated-backgrounds-and-perception.md` | The backbone for voices, visions and Beyond overlays [E10, E11]. |
| Room **fog** and **lighting** systems, render scale, room editor | `room-fog.md`, `room-lighting.md`, `tools/room_editor` | Fog → Mist volumes [E2]. |
| Combat: three-hit combo, dash, hit-based stagger, combat state, knockout; Shadow Strike, Claw and Blade; Devour and Precognition defined as toggles (draft numbers) | `combat.md`, v4 spec, `content/abilities/` | Precognition **presentation** missing [E3]. |
| **Enemy AI**: JSON state machines, tell/active/recover attacks, reactions, phases, modules, projectiles, zones, spawns, cover, encounter patches | `enemy-ai.md` | Strong. Extend with allegiance [E1b], precog hooks [E3], resolution types [E15]. |
| Utilities (Alpha): Telekinesis, Telepathy (authored thought targets), Strength, Charm, Repair, Arcane, Steal; lockpick provisional | `utilities-alpha.md` | TK and Telepathy are the Act I–II foundations. |
| Stealth: observer watch with suspicion meter (Level 6) | engine `suspicion` | Reuse for conspicuousness [E12]. |
| `player.roster` (separate inventory and marks per story party), `disabled: "offense"`, `player.hud: false` | Level 6 integration | Seed of the lead/route model [E19]. |
| `assist` primitive (no ability uses it) | v4 open-questions | Seed of authored ally actions [E7]. |
| Skateboard movement | `skateboard-movement.md` | Reuse for Ch24's skate to the Gate. |
| Drunk status (prologue) | prologue | Reuse for hangover and withdrawal presentation [E10]. |
| **Not present:** audio; time-scale control; ward fields; precog ghosts; follower/escort AI; two-lead handoffs; document reader; destruction | — | Below. |

## 2. Recurring needs → proposed systems

Each system lists the scenes it serves (chapter numbers) to justify building it generally.

<a id="e1"></a>
### E1 — Ward fields (Chain, ancestral axe, warding engines, Chainer priests)
- **Serves:** Ch3 (Valeport communion), Ch11 (priest drops Evan), Ch18 (Veraken vs serpent), Ch19 (axe calms madness; hounds immolated; escape inside the axe radius), Ch22 (Mist crossing; bunker warding engines), Ch25 (Gate seals), Ch26 (Yarth flayed). **8+ scenes.**
- **Model:** a radial field attached to an actor or prop: `ward {radius, intensity, mode: flare|steady, sources: chain|axe|engine}`. Effects by target tag: **warlock** → Sanity drain, power output reduced or disabled, screen sway (reuse the drunk status), slowed; **Mist creature** → damage over time, immolation at high intensity, fear and flee reaction (AI reaction hook); **Mist volume** → pushed back (E2). Gold for flare, silver for steady.
- **Data:** level props, NPC attachments, authored ally actions (Veraken, Gretta).

<a id="e1b"></a>
### E1b — Allegiance and "kindred" targeting
- **Serves:** every Mist encounter (Ch10, Ch18–19, Ch22–26), Rainoc's camp (Act II), Imperial vs Sophetia [A rules].
- **Model:** faction tags plus story-conditioned overrides, as the roadmap proposes: `targets_exclude: ["warlock"]` on Mist enemies; an "ignores but follows" state when a warlock is near; a **command** reaction (`warlock_command` succeeds with a chance, or by authored flag: Ch10 succeeds, Ch18 fails). Non-warlock companions become eligible targets (E7).
- Extends `AI_CONDS` with `target_is_warlock` and similar; adds an "eligible target" selection step.

<a id="e2"></a>
### E2 — Mist volumes and transmutation
- **Serves:** Ch10 (Couronne pour and chase), Ch17–19 (Kantsville), Ch22 (Old Elysium), Ch26 (final vista). Also any Act II game-original Mist incidents.
- **Model:** extends room fog: an animated **front** (advancing edge with tentacle sprites and finger pseudopods), prismatic tint, refraction distortion, voices ambience (E10). Damage or Sanity loss for non-warlocks inside; none for warlocks [C]. **Transmutation**: a masked decal layer per material (stone → flesh sheen, wood → bone, windows → glyph-parchment, a crystal-fur overlay, teeth on clocks), spreading over time or by trigger. Lets one painted town (Couronne, Kantsville) serve both its normal and its overrun state.
- **Data:** room `mist {front_path, speed, tint, transmute_sets}`.

<a id="e3"></a>
### E3 — Precognition presentation ("ghosts")
- **Serves:** Ch7 (hazards on the ship), Ch8 (axe), Ch10 (air blade), Ch11 (arrows), Ch13 (pebble drill), Ch14 (deer, scout), Ch18 (serpent 4–5 s, Rainoc duel), Ch22 (turrets), Ch24 (ricochet), Ch26 (seeing through the pause; Yarth's plan). **The most-used system for Evan.**
- **Model:** when the Precognition toggle is on (or story-forced), render **future frames** of eligible actors and projectiles as translucent overlapping ghosts at t+Δ (Δ grows with story progression: ~0.5 s in Ch13, 4–5 s in Ch18). Source data: the AI's **tell** phase already knows the coming attack and its path; projectiles extrapolate. Hazards (breaking boards) are authored "future events" on props.
- **Two-precog fights (Rainoc):** Rainoc's AI gets `player_committed_attack` (input buffered) conditions so it reads the player; Evan's ghosts of Rainoc show multiple branches (the "gallery of mirrors").
- **Ricochet:** a parry window against an ally's projectile redirects it (Ch24).
- **Inside time stop:** Evan's ghosts of a time-stopped enemy show the post-pause position (Ch26). **Must be designed jointly with E4.**
- [A] Precognition reveals attacks; it is not automatic evasion (v4 §6). Consistent.

<a id="e4"></a>
### E4 — Time stop (and time-scale)
- **Serves:** Ch16 (medicine), Ch17 (coin theft), Ch18–19 (Ellis vs Rainoc), Ch22 (Alex saves Evan), Ch25 (Mays; the axe theft; disarming), Ch26 (the boss's "Pause."; Ellis). Also the future Time tree [A].
- **Model:** a global time-scale with per-actor exemption. `pause` freezes the world (particles, projectiles, AI, animation); exempt actors move; post-process desaturation ("the color faded"). Enemies with time-stop use the same system (the player is frozen while their ghost path, from E3, is shown to Evan). Requires an engine-wide time-scale variable; **none exists today**, so this is a core refactor and should be done early.
- [A] Time Stop cost, duration and scheduling remain OPEN (v4). The system only provides the mechanism.
- [A-AB] Time manipulation must preserve quest flags, dialogue, scripted events and progression. Book One needs **only pause and freeze**; any rewind is out of scope until its design is approved.

<a id="e5"></a>
### E5 — Communication channels (mind-voice, phone, voicemail, text, radio, speakers)
- **Serves:** Ch1 (Emera's text), Ch2 (burner call, Evan's call), Ch4 (voicemail), Ch5 ("I'll find you, man!"), Ch6–8 (Evan–Emera telepathy), Ch7 (Yarth's voice), Ch10 ("You can't lie to me"), Ch14 (broadcast warning), Ch22 (Case over speakers), Ch26 ("Wait for it").
- **Model:** dialogue speaker *channels* with distinct styling: `mind` (italic, glow, no mouth animation), `phone` (handset UI and timestamp), `voicemail`, `text` (phone screen overlay), `speaker` (PA crackle), `whisper` (E10). Mostly UI, so cheap and high-value.

<a id="e5b"></a>
### E5b — Memory dives
- **Serves:** Ch10 (Veraken), Ch11 (bandit memories), Ch25 (Mays's knowledge), Ch12 (Rose's dreams, referenced).
- **Model:** a perception sequence (E11) of short image/text fragments triggered by Telepathy-read or Devour; non-interactive or lightly interactive; skippable.

<a id="e6"></a>
### E6 — Mind-sensing radar
- **Serves:** Ch3 ("others in there"), Ch6 (the night sky of minds; repelled by Xeras), Ch11 (sensing the patrol), Ch14 (the fearful mind of the deer), Ch17 (sensing thousands), Ch18 (warlocks sense each other), Ch19 (patrons as candles), Ch23 (drowned out by the Gate).
- **Model:** a hold-to-sense overlay showing minds as glowing points (warlocks with red stars, humans as candles, Mist as static), attenuated by "noise" (the Gate, the Mist). Reuses Telepathy's authored thought targets.

<a id="e7"></a>
### E7 — Followers, escorts, protect targets, and authored ally actions
- **Serves:** almost every route: Alex supporting Evan (Ch3), Rose limping (Ch8–16), Veraken leading or following (Ch10–19), Emera and Veraken behind Evan (Ch11–22), the group (Ch19–26); protect fights (bandits vs Rose Ch11; serpent vs Veraken Ch18; the tavern Ch19); ally actions (Emera's rifle Ch18; Veraken's Chain Ch18–26; Gretta's axe Ch19–22; Tulio's wind blades Ch22–26; Rose's shots Ch24; Sophetia's flash-bead Ch26; Alex's time-stop save Ch22).
- **Why it matters:** the 2026-12-02 decision makes Evan, Alex and Sophetia the only playable leads. **Every other character's canon heroics must happen as authored ally actions.** This system is the bridge between the novel's ensemble climaxes and the one-lead rule.
- **Model:** (1) follower actors with simple path-following, waiting and "lead the way" modes, support-walk paired animation (`evan_alex_hospital` precedent) and targetability (E1b); (2) **ally actions**: data entries `{actor, trigger: cue|cooldown|player_prompt, effect: projectile|ward|hit|cinematic}` that run inside combat without switching control (builds on the `assist` primitive; consistent with v4's "assists don't constitute switching").

<a id="e8"></a>
### E8 — Shadow-step travel and tracking compasses
- **Serves:** Ch7 (to the skatepark), Ch7 (Huxley stealth), Ch15 (teleport into Kantsville with Rose), Ch19 (Alex shadow-steps), Ch24 (instinctive escape), Ch26 (melting into the wall); the tracking "pull" (Ch9 torch, Ch14 pull), Ellis's flare (Ch15).
- **Model:** short-range blink between dark spots (lighting system knows the dark areas) plus long-range "known location" travel as a scripted transition; a compass HUD fed by story targets (Evan for Alex; later reused for Sophetia's arrow and Emera's sensor via E14).

<a id="e9"></a>
### E9 — Sketch constructs
- **Serves:** Ch7 (smoke drawing), Ch13 (shadow flower), Ch16 (the skatepark picture), Ch17 (ritual drawing), Ch18 (sword, spear, shield, footholds, barbed wire), Ch19 (spear throw), Ch22 (shield), Ch23 (shadow knife), Ch24 (sword, vine), Ch26 (spear redraw). Also the [A] Sketch tree ("objects, barriers, platforms, weapons and constructs… authored and story-safe").
- **Model:** a line-art construct renderer (draw-on animation, charcoal or ink texture, dissolve on loss of focus) plus a small set of **construct types**: weapon (sword ↔ spear redraw), shield/barrier (blocks projectiles and flame), wire (damaging barrier), platform/foothold (traversal at authored anchors), tether/vine (pull an ally or object), free-draw (cosmetic). Construct upkeep uses Sanity per the existing resource [A]. **Free-draw** is an optional creative toy that reinforces character (Ch13, Ch16).

<a id="e10"></a>
### E10 — Voices, whispers and narrative states
- **Serves:** nearly every chapter from Ch3: Tim's "voices in the mist", Ch7 (cell), Ch10 (Mist call), Ch14 ("Not broken…"), Ch16 ("Second… Pause…"), Ch17–26; the Devour voice (Ch5, Ch11); withdrawal (Ch9–26); madness of non-warlocks (Ch19).
- **Model:** a typographic overlay that stacks the manuscript's broken italic lines with timing, drift and per-speaker idioms (the Beyond voice; Yarth's pidgin). Intensity scales with Sanity, Mist proximity or authored script. **Narrative states** (hangover, withdrawal, Chain nausea) are presentation bundles (sway, vignette, slowed gait, voice density) toggled by script or flags, **not timers**, in line with [A] "no withdrawal mechanic".

<a id="e11"></a>
### E11 — Perception rooms and twin-vision
- **Serves:** dreams (Ch3 canvas, Ch11 mirror labyrinth, Ch11 wolf and crow, Ch24 the void), the ritual twin-vision with Beyond-selves (Ch17), visions (Ch7 mirror; Ch26 the Beyond), the Gate opening.
- **Model:** a room mode where the perception controller renders the "true" layer: alternate sprites for actors (Beyond-selves), infinite-mirror parallax, inverted gravity (the ceiling is the floor), and guided trace inputs (the ritual "draw" minigame; the "No!" press).

<a id="e12"></a>
### E12 — Crowds, panic and conspicuousness
- **Serves:** Ch1 (Sunday crowds), Ch8 (pilgrims; the eye glow in Couronne), Ch8 (Avinci tavern), Ch16 (recruiters; witnesses prevent shadow theft), Ch17 (Kantsville panic by class), Ch19 (patrons), Ch26 (Haven crowd at the rail).
- **Model:** reuse the Level 6 **suspicion** observer system as "conspicuousness" for warlocks in the Empire: light hides the eye glow, visible power use raises suspicion, and suspicion triggers barks or guard responses. Crowd agents with simple flee and flow behaviour for panic scenes.

<a id="e13"></a>
### E13 — Light, rays and spell VFX library
- **Serves:** Sophetia everywhere (beam, bead-web refraction, mirror images, darkness dome, barriers, flash-bead, healing threads, arrow, recon lenses), Tulio's wind (distortion), turrets (flame), Chain light.
- **Model:** a ray-bounce renderer (beads as reflectors), additive light sprites tied to the room lighting system, distortion for wind. One library serves cinematics and combat.

<a id="e14"></a>
### E14 — Tracking and investigation devices
- **Serves:** Sophetia's scrying (water bowl, then mercury, then arrow of light; Ch13, Ch15, Ch17, Ch21); Emera's trail sensor (Ch21–22); Alex's pull (Ch14); recon lenses (Ch22); Arcane-utility reads (Ch8 trap, Ch15 huckster).
- **Model:** a device yields a bearing plus confidence plus noise (warlock proximity drowns the signal, as in canon Ch21), shown on the compass (E8). Fits the [A] note that Sophetia's investigations are discovery-specific, not a recurring minigame: the *device* is reusable; the puzzle per scene is authored.

<a id="e15"></a>
### E15 — Encounter resolution types
- **Serves:** Tulio (survive; Ch10), bandits (unlock mid-fight; Ch11), serpent (protect; ally kill; Ch18), Rainoc at Kantsville (scripted loss; Ch18), the tavern defence (Ch19), turrets (puzzle; Ch22), Rainoc finale (ally-damage only; Ch24), Mays (story finisher; Ch25), Alex (race against a seal meter; mercy resolution; Ch26), Yarth (damage windows; scripted non-kill; Ch26).
- **Model:** encounter `resolution {type: defeat|survive_time|protect|race_meter|scripted_loss|story_finisher, conditions, on_resolve}` with retry and checkpoint rules. The roadmap already asks for "explicit completion conditions distinct from ordinary defeat". This is that.

<a id="e16"></a>
### E16 — Lead handoffs within a scene
- **Serves:** the Honeyed Ham (Alex → Evan for the spear), Kantsville (three leads converge), the Fang's Point finale (Evan/Sophetia and Alex/Rose overlap), Ch25–26 (Emera vignettes inside Evan's climax).
- **Model:** a cinematic step `lead: <character>` that swaps the controlled hero mid-level, preserving each lead's state; plus "selective replay" markers for overlapping timelines [A note: "Use consistent positions and selective replay"].

<a id="e17"></a>
### E17 — Document and photo reader
- **Serves:** the flyer (Ch2), patient manifest (Ch3), hospital sketch (Ch4), war posters (Ch16), Ellis's journal (Ch23, Ch25), photographs (Ch23, Ch25), Mays's maps (Ch13).
- **Model:** a book or page UI with typed text and optional handwriting font; photo zoom; a reveal-gated page list (June entries locked until Ch25).

<a id="e18"></a>
### E18 — Destruction and set-piece toolkit
- **Serves:** the Xeras ceiling cut and floor cut (Ch5), the drive failure and fall (Ch5–6), the steering column (Ch7), the Blue Rose explosion (Ch8), the collapsing buildings (Ch10), the wall breach (Ch18), the door punched in (Ch19), the iron gate torn off (Ch22), the bridge explosion (Ch23), the Gate opening (Ch26).
- **Model:** prop state sequences (intact → damaged → debris) driven by cinematic steps, plus camera shake and particle presets. Most of this extends `prop_frame` and `prop_move`.

<a id="e19"></a>
### E19 — Story state: leads, routes, story-granted powers, departures
- **Serves:** the whole campaign: three leads with separate XP [A], author-chosen route order [A], story-granted power unlocks (TK Ch4; telepathy Ch5–6; precog Ch7; shadow-step Ch7; Devour Ch11; time stop Ch16; Sketch weapons Ch18), the "once you leave an area you cannot return" rule [A], persistent props (board, chain, pistol, axe), wounds and costumes per act.
- **Model:** a campaign-state layer above levels: `story.powers` grants independent of Art spending [A v4 recommends this]; per-lead snapshots (extends `player.roster`); an area-departure confirmation; costume state per lead.

<a id="e20"></a>
### E20 — Audio
- **Serves:** every horror beat, the phone calls, the bells, the Mist's song, the Gate chorus.
- **Model:** an engine audio layer (none today): ambience beds per room, cue sounds from cinematic steps, voice-processing presets (mind, phone, Beyond).

## 3. Suggested build order (feeds the production roadmap)
1. **E19** story state and **E5** channels (cheap; needed by the Haven slice).
2. **E4** time-scale refactor (engine-wide; do it before many systems depend on frame timing), then **E3** precog ghosts, designed together for the Ch26 payoff.
3. **E7** followers and ally actions; **E1b** allegiance.
4. **E1** wards; **E2** Mist volumes and transmutation.
5. **E9** Sketch constructs; **E8** shadow-step and compass; **E6** mind radar; **E10** voices; **E11** perception rooms.
6. **E12** crowds and conspicuousness; **E13** light and VFX library; **E14** trackers; **E15** resolution types; **E16** handoffs; **E17** documents; **E18** destruction; **E20** audio (start in parallel as early as possible; it is a separate track).

## 4. Explicitly not recommended
- A general physics engine (authored destruction suffices).
- Free-form party combat or AI squads (contradicts the one-lead rule [A]).
- A withdrawal timer (contradicts [A]).
- Bespoke per-boss code paths (use AI JSON plus E15 resolution types).
- Playable riding (cinematic travel is enough in canon; horses appear only as transport).
