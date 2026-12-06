# Gamepad

Controllers work through the browser Gamepad API (Chrome, Edge, Firefox, Safari). Any pad the browser reports with the
**standard** mapping (Xbox, PlayStation, Switch Pro, most generic pads) is used; if none is standard, the first pad is
used as-is. The browser only reports a pad after a button on it has been pressed once on the page.

Code: `engine/prototype/index.code.html`, section `// ---------- gamepad`. Tests: `tests/regression/gamepad.js`.

## How it works
- `padPoll()` runs once per frame, before `step()`, and feeds the same logical actions as the keyboard (`press(k, down)`),
  so every system keeps reading `keys` / `pressed`.
- A button's action is **bound when it goes down** and kept until it is released. Opening the menu while B (dash) is
  held does not also close it.
- Left stick: 8-way, radial dead zone `PAD.dead` (0.35) with hysteresis. Stick flicks never trigger the double-tap dash;
  the d-pad double-tap dashes like the keys.
- Title and end screens: d-pad / stick highlights a button (first input only highlights), A presses it.
- Hints follow the last input: a key or pointer press switches them to keyboard text, any pad input to pad glyphs
  (`kp(kbText, padText)`, `G(buttonIndex)`). Glyph sets: Xbox (default), PlayStation (vendor 054c / DualSense /
  DualShock), Nintendo (vendor 057e / Pro Controller). Keyboard text is unchanged from before.
- Rumble (`padRumble`): when the hero is hit, and on a skateboard wipe-out. Only while the pad is the active input.

## Default layout (Xbox names; standard button index in brackets)
| Button | World | Menu / puzzles |
|---|---|---|
| Left stick / d-pad | move (↑↓ depth) | navigate |
| A [0] | jump; **use** when a prompt is showing (not on the board) | confirm |
| B [1] | dash | back / close |
| X [2] | attack | alternate (J) |
| Y [3] | use / interact | Space action |
| LB [4] | switch party member | party member |
| RB [5] held | Arts modifier: RB + A/B/X/Y = slots 1–4, RB + LT/RT = slots 5–6 | — |
| LT [6] | board | — |
| RT [7] | utility | utility |
| View [8] | toggle Art | — |
| Menu [9] | menu (hold to skip a cinematic) | close |
| L3 [10] / R3 [11] | quick-use slot 1 / 2 (keyboard R / G) | — |

## Not done yet
Remapping screen and dead-zone option (an Options menu tab), analog speed from the stick, right stick (camera
lookahead is deferred), and pad-specific art for the touch-pad buttons.
