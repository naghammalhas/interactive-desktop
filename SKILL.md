---
name: interactive-desktop
description: Turns the Windows 10/11 desktop into a living, interactive world (old stone neighbourhood with a kite, summer rooftop, poppy meadow, toy room whose toys talk, rainy desk, crayon drawing) with small matching icons, clock, tasks, timer and notes. Use when someone wants an interactive or live desktop or wallpaper, wants to install, change, stop or remove Interactive Desktop, or says things like "حوّل سطح المكتب لشاشة تفاعلية", "غيّر العالم", "وقّف الشاشة التفاعلية".
---

# Interactive Desktop

Everything goes through one script. No admin rights, and nothing is downloaded:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "<this folder>\scripts\interactive-desktop.ps1" <action> [options]
```

Windows 10 or 11 (64-bit) only. On another system, say so and stop.

## Install

1. Speak the person's language. Show them `docs/worlds.jpg` if you can show pictures.
2. Ask these in one go (with your question tool if you have one), then wait for the answers:
   - **World:** `hara` old neighbourhood with a kite · `roof` summer night rooftop · `meadow` poppies and dandelions · `toys` toys that walk and talk · `desk` rainy window and dear things · `crayon` a child's drawing that came alive
   - **Look of the characters**, only for `toys`: `toy` 3D · `pixel` old games · `flat` cartoon
   - **Language** of the words on the screen: `ar` or `en`
   - **Extras:** which of `clock,tasks,timer,notes`, and whether the world may react to the sound the computer is playing (`-Sound on`). It only measures loudness; nothing is recorded.
3. Tell them what will happen: a small program is built on their computer from the code in `host/`, their Windows icons are hidden (not moved or deleted) while it runs, and the wallpaper is not touched.
4. Run, for example: `install -World roof -Lang ar -Sound on -Tools clock,tasks,timer,notes`
5. It prints its status. `"running": true` means it is up. Tell them how to change and stop it (below).

Do not turn on starting with Windows (`-Startup on`) unless they ask for it.

## If it is refused

Antivirus software may block or question a program that was built a moment ago. That is the person's decision. Explain what the program is, let them read `host/`, and let them allow it or open it from the Start menu themselves. Never turn protection off, add exceptions, or try another way to start it.

## Afterwards

| They want | Action |
|---|---|
| Another world, look, language, time of day, sound or tools | `set -World toys -Look pixel` (any install option) |
| The normal Windows icons with the world behind them | `set -Icons windows` (back: `-Icons world`) |
| A fixed time of day | `set -Time night` (`morning`, `noon`, `golden`, `dusk`; `real` follows the clock) |
| Stop / start again | `stop` / `start` |
| Remove it | `uninstall`, or `uninstall -KeepNotes` to keep their tasks and note |

They can also do this without you: the buttons at the bottom of the desktop, or the icon beside the clock.

`uninstall` deletes their tasks and note, so ask first whether to keep them.

## Problems

- `status` shows whether it is running; the log is `%USERPROFILE%\.interactive-desktop\data\host.log`.
- Icons still hidden after a crash: run `start`, then `stop`.
- WebView2 missing: the script gives Microsoft's address. Let the person install it.
