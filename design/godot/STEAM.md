# Desktop builds and Steam

```
python tools/godot/export.py                 # windows, linux, macos -> build/godot/export/<platform>/
python tools/godot/export.py linux --smoke   # + start it and draw every campaign level
```

Needs Godot 4.7.2 with its export templates. A build is the program, a small `.pck`, and `content.pck` (312 MB): the campaign's levels, fonts
and artwork. **Act II drafts, test levels and quests are left out.**

| Steam needs | State |
|---|---|
| 64-bit Windows program that starts from any folder | Built. Not started on Windows yet |
| Linux / Steam Deck | Built and started here. The Deck's 1280 × 800 screen gets thin bars; text size on it is untested |
| macOS | Universal app, signed ad hoc. Steam needs an Apple Developer ID signature and notarization for macOS |
| Full controller support | Xbox-style layout from `design/rules/gamepad.md`, menus included. On-screen hints in the world still name keyboard keys |
| Full screen, windowed, quit from inside the game | F11 or Alt+Enter; System tab; title screen |
| Steam Cloud | Works without code: Steamworks > Cloud > Auto-Cloud on the folder below, pattern `*.json` |
| Overlay | Uses OpenGL, which the overlay supports; to be checked inside Steam |
| Achievements, rich presence | Needs the Steamworks library (GodotSteam) and an App ID. Not started |

Saves and settings: `%APPDATA%\Shadows2D` on Windows, `~/.local/share/Shadows2D` on Linux, `~/Library/Application Support/Shadows2D` on macOS.
A save is written to a second file first and then moved in place, so a crash cannot leave half a save.

Upload: put the App ID and depot numbers into `engine/godot/packaging/steam/app_build.vdf` and run it with `steamcmd`. Do not commit account names.

Before release: an icon and version details for the Windows program, code signing for Windows (optional on Steam), store art, and the title
screen.
