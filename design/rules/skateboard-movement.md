# Skateboard movement — Alpha design

Status: proposed movement design for Level 4 playtesting. Related: design/levels/level4_sneaking_out.md, design/rules/camera-and-interior-scale.md.

## Goals and existing assets
Alex's board should be faster and more fluid than ordinary running once moving, but slower to accelerate, stop and turn. Favor accessible arcade physics, not realistic trick simulation. Use the existing input conventions and inspect the current implementation before changing controls. The current Alex character definition lists push0–6, ride0–6, ollie0–5 and ordinary jump/land/hurt frames. Mount, brake and recovery can initially reuse appropriate poses; do not replace canonical atlas. Frame names do not prove the corresponding engine mechanics are implemented.

## Core behavior
- On foot -> mount -> ride; dismount in safe grounded state. Preserve board ownership. If a collision dismounts Alex, he can remount without finding a lost board.
- Holding forward movement produces repeated pushes with an appropriate cadence. Do not require repeated button mashing; manual timed pushes may be explored later. When released, coast with gradual drag. Opposite input brakes before reversing; stop promptly enough for navigation.
- Steering along floor depth remains available while riding. Limit lateral speed relative to forward speed if necessary to preserve weight, but allow clear bypasses. Keep facing and board orientation coherent with existing engine axes.
- Ollie while grounded; preserve horizontal momentum and allow modest air steering. No double jump, no automatic tricks, no grinding required. Jump uses logical z height, not ground-depth y. Land returns to ride when the board is present.
- Collisions can reduce speed or dismount with short recovery. No HP loss, dropped/lost board, score penalty, forced restart, or Sanity effects for ordinary tutorial mistakes. Stop at solid obstacle edge; don't tunnel through props. No collision on purely decorative props.
- Pause/dialogue/room transition/scripted narrative stop should cleanly suspend movement and prevent unintended input carryover. When control resumes, follow existing movement reset rules. No forced auto-run.

## Tuning approach
All numbers provisional, not locked content data. Let run speed R denote measured current Alex running speed. Initial board cap test at 1.4–1.7 R; reach cap after roughly 1–2 seconds of continuous pushes; stopping after release should feel gradual, explicit braking much quicker. Choose acceleration and drag with elapsed time, not per-frame constants. Match animation cadence to movement, not the other way around. Tune grounded/airborne steering and friction via playtest. Do not tie board tuning to Agility or Dexterity yet; revisit progression once base feel is validated.

For a ballistic ollie, if current engine uses constant gravity g and initial vertical speed u, peak height = u^2/(2g), total same-height airtime = 2u/g. Distance at constant horizontal speed v = v*airtime. Use measured engine trajectory instead when physics differs. Clearance requires the board/character collision footprint to pass the entire obstacle while z exceeds its collision height, including an appropriate margin. Avoid assuming that peak height alone establishes clearability. Test from ordinary riding speed and low speed, with clear takeoff/landing space and readable camera visibility.

## Obstacles and route
Collision bounds use ground footprint (x/y) and vertical extent (z). Draw order uses feet/wheels depth and separate height projection. Keep full dumpsters and tall barriers as steer-around obstacles. Trash bags, pallets, curbs and small boxes should be jumpable; medium crates and tipped cans only when verified. Provide viable open route throughout; no mandatory ramps or jumps until reliable. Ramp launch and terrain elevation may be follow-ups if already supported; no required rail grind/trick. Decorative puddles do not change friction.

Level 4: quiet residential tutorial, service-alley flow, then open street with safe grounded stop for Alex's guilt beat. Preserve control after scene. No scoring, timed course, repair, combat or supernatural abilities.

## Acceptance
- Board can mount, push, coast, brake, steer, jump, land, dismount and remount; on-foot controls still work.
- Hold input yields a steady push cycle, release visibly coasts, brake works in both facing directions.
- Jump maintains momentum; landing and obstacle clearance are consistent at different frame rates and camera zooms.
- Ground footprint, height and rendering agree; no obstacle tunneling at maximum speed.
- Every segment can be completed by slower novice route and clean fast route. Collision recovery never traps or strands player.
- Safe narrative pause, transitions, save/reload and input lock/unlock work. No damage, score, sanity loss or ability unlock.
- Test against existing validation/regression suite; report actual controls, measured run and ride speeds, jump apex/airtime, and adjustments before locking numeric values in content.

Deferred: tricks, grind balance, combo scoring, board customization physics, stat scaling, advanced slopes/traction, cinematic camera lookahead, individual sprite assessment tool. Design only; no engine files changed.
