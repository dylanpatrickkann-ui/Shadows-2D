# Gamepad and keys

The first part describes the page (preview); the default layout is the same in the game, which adds the section "The game (Godot)".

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

## The game (Godot): moving keys and buttons (2027-01-01)

Menu, tab **Controls** (`main.gd` `_control_rows`, `controls.gd`). The list shows the keyboard, or the controller as soon as one is used.

- Use / A on a row asks for the new key or button for six seconds; Esc / Menu leaves it. Attack / X on a row puts that one back; "Reset all" puts
  the shown device back. Stored in `user://settings.cfg` (`[keys]`, `[buttons]`: only what differs from the usual).
- A key or button that is in use **changes places** with the one it replaces. Nothing can end up without a key or a button.
- "Arts (hold)" is a button like the others. An Art may sit on Arts + any button, Arts + D-pad, or on a button of its own.
- Always the same, so nobody can lock themselves out: arrows, Enter, Esc; in menus and talk A, B, X, Y, LB, D-pad, stick; Menu (Start) opens the
  menu and skips scenes; F10, F11.
- Also there: vibration, the stick's dead zone, and whose button names are shown (found by the controller's name, or chosen).

What the player reads follows the last device and the player's own keys: prompts, puzzles, talk, menus. Authored text writes `{key:<action>}`
(`engine/shared/key_names.json` holds the usual names for the page and the recordings); `controls.gd` `words()` resolves it when it is drawn.
**Never write a key's name into content.**

**Arts bar:** the equipped Arts stand along the bottom with the button that casts them and their cooldown; brighter in a fight and while the Arts
button is held. Hidden before the Awakening, in scenes, in talk, and where Arts are switched off. First version, without icons.

Tests: `engine/godot/tests/controls.gd` (the map, every way of moving a key) and `pad.gd` (the real scene with a controller alone: every active Art of
the three leads, toggles, every menu tab, moving an Art).

## Not done yet
Analog walking speed, right stick (camera lookahead is deferred), remapping from the title screen, icons for Arts and buttons, mouse buttons.
