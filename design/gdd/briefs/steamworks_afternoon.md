# Brief — Steamworks afternoon (dialogue staging pass)

**Status: [P] brief, 2026-12-06.** Unit 1.4 in the [campaign map](../campaign_map.md). Chapter 1 [C], pp. 2–9.

## What exists [A]
The full cutscene chain is **built** inside `level1_errand`: diner → `steamworks_train` (Skyrail) → `steamworks_station` →
`steamworks_entrance` → `steamworks_hallway` → `steamworks_balcony` → Level 3, about two minutes, skippable, with the
approved Evan/Chuck composites, day Skyrail layers with runtime night tint, and factory animation
(`design/levels/haven_art_2026-12-04/INTEGRATION.md`). This resolves D29 and D30.

**What is missing:** every cinematic says "Timed key poses: no authored dialogue exists for this scene yet." The
author's direction is to integrate the manuscript dialogue rather than leave timed silent poses. That is this pass.

## 1. Canon anchor, entry and exit state
- Entry: after the diner plate slide. Evan hungover, Chuck determined to spend the afternoon together.
- Exit: Evan has read Emera's "We need to talk." and has said "Sometimes I don't want to be anyone." Flag on exit
  (skipped or watched): `l1_steamworks_seen` [P name]. Nothing else changes state.

## 2. Party and powers
Cutscene only. No control, no powers. Skip sets the same exit state.

## 3. Beat map onto the existing poses
Every line below is a **beat**, not a script: take the exact wording from the manuscript (Ch1, pp. 2–9). Lines quoted
here are the keep-lines from the adaptation plan.

| Cinematic | Poses available | Beats (canon order) | Staging notes |
|---|---|---|---|
| `steamworks_skyrail` | quiet_hangover, chuck_explains, evan_headache, evan_responds, evan_withdraws, shared_silence | Chuck explains the layered city; foundry glow below; mining platforms docking (Evan's thought: is Emera on one?); Ortega and her daughter; the window | Chuck talks on `chuck_explains`; Evan's thought about Emera plays as italic internal narration over `evan_withdraws`. Hangover through posture, not screen sway. |
| `steamworks_station` | walk, stand | The bronze profession plates (scientist, mage, engineer, soldier); the Elysian flag, a single black star on red, "once more stars" | Two short exchanges on `stand` in front of the reliefs. The plates set up Ellis, Sophetia, Emera and Rainoc; give them one held beat each in the camera, no commentary. |
| `steamworks_entrance` | walk, stand | "Think you'd ever shoulder a rifle?" / "Like a good soldier? Die for the cause?"; Mom; the security gate | The soldier exchange on the walk; the mother's mention lands on `stand` at the gate, then silence through the push-in. |
| `steamworks_hallway` | walk, stand | Art school, the pamphlets, "a future?", HPD; the apprenticeship with New Innsmouth College | Lines spaced along the tracking shot so text never covers the constructs. Let one stretch of the hallway play with no text at all. |
| `steamworks_balcony` | Sheet A (gestures, explains, listens, responds, hand on shoulder, outward gaze), Sheet B (contemplation, vulnerability, concern, reassurance, strained smile, shared silence), rear 0–5 | Chuck's enthusiasm about the floor (Sheet A) → the phone buzz: Emera's text at 10:24 AM, "We need to talk." → "decide what kind of person you want to be." / **"Sometimes I don't want to be anyone."** → "It's not a punishment, son." / *Then why does it feel like it?* (thought) → "I love you, son." / "I know, Dad." → rear pair at the railing, slow pullback | Sheet A for the first half; the text message is the hinge to Sheet B. The thought plays as a held silence on `vulnerability` with the italic line, or no text if the pose carries it (author prefers gesture). "I love you, son" on `hand_on_shoulder` or `reassurance`; "I know, Dad" on `strained_smile`; then `shared_silence` into the rear poses. |

## 4. Needs
- **Phone text overlay** (engine E5): a reusable phone-screen panel with timestamp. The cinematic `reels` already have a
  `phone` step (`design/rules/cinematics.md`); check whether it fits a text message or needs a variant.
- **Internal narration style** for thoughts (italic, no portrait). Check `design/rules/cinematics.md` dialogue cues.
- Audio (E20): train hum, foundry, the buzz. Silent until the audio bus exists.

## 5. Acceptance tests
- Watching and skipping both end in Level 3 with the same flags.
- Every line on screen is verbatim manuscript text or is marked as a paraphrase in the dialogue file's notes.
- "Sometimes I don't want to be anyone." plays in every run.
- Text never covers Chuck's or Evan's faces at the balcony; the pullback has no text.
- Regression: `tests/regression/cinematic.js` passes; total runtime stays under 3 minutes.
