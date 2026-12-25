# Emera lift — Codex implementation handoff

## Start here
The user reports Claude has finished the previous hospital escape / machine room task. This package has not inspected or verified that work. Start from the actual current repository and inspect Claude's changes before adding the lift. Preserve existing completed scenes. Read repository AGENTS.md and current engine schemas first.

This is an approved art/design package. Runtime integration is pending. No runtime code is included. Approved previews are staging targets, not pixel-exact assemblies of extracted source layers.

## Approved assets
- Reusable lift carriage/hardware, shaft structure, industrial processing midground and far panorama.
- Farm background and separate artificial sun states.
- Emera's eight approved phone key poses and original identity atlas.
- Three approved staging previews: industrial phone, farm listening/concern, industrial-to-farm transition.

The original farm tapping-phone scene and old two-panel review image are intentionally omitted to avoid competing staging targets. Original source bytes are preserved. manifest.json records image dimensions, role and SHA-256.

## Locked narrative sequence
1. During machine room repairs, Evan calls. Emera ignores it, irritated. Exact line: "No call for three days. And now he calls at work. Damn it. You know what, Brewer? You can wait."
2. She completes scripted repairs with contact sparks and the scrap test. These belong to Claude's prior task: verify and reuse, do not duplicate them. No repair minigame.
3. She enters the lift and begins ascending. During the industrial portion, she takes out her phone and starts Evan's voicemail.
4. Her irritation turns to concern as she listens. Reuse the approved poses and proportions; no character redesign.
5. Industrial backgrounds move downward as the farm level enters from above. A structural floor divider physically separates the levels. It passes BEHIND Emera and the carriage. Warm farm light gradually replaces the cooler industrial ambience.
6. Hold the farm listening moment; finish with existing look-ahead/lower-phone poses as appropriate to the authoritative script.
7. Transition to the existing Skyway Bar scene with Evan, Alex and Rose. Skip street-arrival and breakfast scenes. Do not add a new bar design in this task.

Exact voicemail dialogue/audio and final beat timing were NOT supplied in this handoff. Find the authoritative repository script first. Do not invent an approved message or record synthetic dialogue. If absent, implement the scene flow with an explicitly documented replaceable timing/text hook and report the missing script; do not claim narrative completion.

## Integration requirements
- Keep the carriage and Emera fixed in screen space during ascent. Background and shaft environment travel downward. Do not scroll the whole image with Emera baked into it.
- Reuse separate foreground carriage, shaft, scenery and light layers. Match the approved previews at the project's game resolution. Preserve feet placement and scale across beats; use consistent pixel scaling.
- Preview lighting/shadows and some objects are baked into staging composites. Avoid double-rendering characters, boxes, suns or glows. Use source assets where possible; previews guide staging only.
- Clean stray background pixels / alpha fringes on extracted phone poses and kit pieces. This authorizes cleanup, not changing character anatomy, head size, clothes or expression design. Validate transparency before import.
- Phone sheet is a 4-by-2 key-pose sheet, not a verified atlas. Reading order: reach for phone, withdraw, raise/read, tap playback, listen, concern begins, look ahead, lower phone. Determine real frame bounds, feet pivots, timing and holds. Do not evenly crop blindly or invent smooth-animation readiness.
- Keep artificial sun fixture art separate from external glow. Sun state changes must follow visual approval; do not introduce an alarm or dramatic flicker event. Use mild warm illumination and controlled ambient blending.
- Determine actual vertical alignment, non-repeating background boundaries and masking. Assets are not proven seamless tiles. Hide seams with the structural divider or deliberate occlusion rather than stretching architecture.
- Preserve existing dialogue, input, save/checkpoint and transition conventions. Prevent ordinary movement from breaking scripted staging using the engine's existing cutscene mechanism; restore control at its normal endpoint.
- Keep the lift kit reusable without building an unrelated generic framework.

## Completion checks
Confirm machine room completion enters this sequence once; pose progression and voicemail start occur on the lift; backgrounds move in the correct direction; structural divider stays behind actors; no scale/pivot jumps, visible sheet residue or duplicated objects; existing dialogue controls behave; normal completion reaches the existing bar entry. Test replay/checkpoint behavior where supported. Capture actual runtime screenshots of industrial, transition and farm stages. Report deviations and missing script/audio.

## Delivery / Git
Make concrete repository changes, run relevant checks, and report changed files, branch and commit SHA. Verify any remote push before claiming it succeeded. This ZIP itself neither commits nor updates the game. If credentials prevent a push, provide a patch/commit for the user's established Codex/GitHub workflow. Do not overwrite Claude's completed hospital/machine-room work.
