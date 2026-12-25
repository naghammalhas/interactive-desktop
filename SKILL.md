---
name: interactive-desktop
description: Turns the Windows 10/11 desktop into a living, interactive world (old stone neighbourhood with a kite, summer rooftop, poppy meadow, dark blue sea whose waves glow at night, toy room whose toys talk, rainy desk, crayon drawing) with small matching icons, clock, tasks, timer, notes and a dated diary. Use when someone wants an interactive or live desktop or wallpaper, wants to install, change, stop or remove Interactive Desktop, or says things like "حوّل سطح المكتب لشاشة تفاعلية", "غيّر العالم", "وقّف الشاشة التفاعلية".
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
   - **World:** `hara` old neighbourhood with a kite · `roof` summer night rooftop · `meadow` poppies and dandelions · `sea` a quiet real-looking sea with the sound of its waves, glowing blue at night · `toys` toys that walk, talk and decide for themselves · `desk` rainy window and dear things · `crayon` a child's drawing that came alive
   - **Look of the characters**, only for `toys`: `toy` 3D · `pixel` old games · `flat` cartoon
   - **Language** of the words on the screen: `ar` or `en`
   - **Extras:** which of `clock,tasks,timer,notes,diary,radio`, and whether the world may react to the sound the computer is playing (`-Sound on`). It only measures loudness; nothing is recorded.
3. Tell them what will happen: a small program is built on their computer from the code in `host/`, their Windows icons are hidden (not moved or deleted) while it runs, and the wallpaper is not touched.
4. Run, for example: `install -World roof -Lang ar -Sound on -Tools clock,tasks,timer,notes,diary,radio`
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
| A different world every day | `set -Daily on` (off: `-Daily off`) |
| Stop / start again | `stop` / `start` |
| Remove it | `uninstall -KeepNotes` (saves a copy of the diary, tasks and note in their user folder) or `uninstall -DeleteNotes` |

They can also do this without you: the buttons at the bottom of the desktop, or the icon beside the clock.

Ask before removing: a diary cannot be written again. The script refuses to remove anything while there is a diary, task or note and neither option was given.

## The diary

The person writes on a sheet of paper (open book icon, or the pencil on the desk in `desk`). The words go into the notebook under today's date and leave the sheet blank. The notebook opens with a 4-digit code they choose the first time, and shows every page by month or by year.

- Everything stays in `%USERPROFILE%\.interactive-desktop\data\mine.json`, with a copy for each of the last 30 days of use in `data\copies`.
- **Do not open, read or quote these files** unless the person asks you to. They are private.
- The code keeps a guest out of the notebook on the screen. It does not encrypt the file: say so if they ask how safe it is. For real privacy, a guest should use a separate Windows account.
- Forgotten code: only when the owner asks, stop the program, set `lock` to `null` in `mine.json` (nothing else), and start it again. They then choose a new code.

## The sea

- Its sound is a real recording and plays by itself, softly, while the desktop is in view. The small button with three bars switches it: with the desktop, behind windows too, or off. The wheel changes how loud it is.
- "Write on the sand": what is written is drawn on the sand, and two waves take it away. It is **not saved anywhere**. For words to keep, there is the diary. Dragging on the sand draws on it.
- Everything on the screen fades out after a few seconds without the mouse, and comes back when it moves.

## The radio and dancing

- The radio is a small tab in every world, and the wooden radio in `desk` works too. It plays mp3, m4a, aac, ogg, opus, wav and flac files from the user's Music folder (and folders inside it). No songs come with it: do not download or add copyrighted songs, the user copies in their own.
- "Fairuz on YouTube" opens a YouTube search in the default browser, only when pressed.
- With `sound` on, the toys, the drawn family and the cats dance when a song plays from any program. It takes a few seconds to be sure it is a song, and plain talking should not start a dance. Very soft music may be missed.

## Problems

- `status` shows whether it is running; the log is `%USERPROFILE%\.interactive-desktop\data\host.log`.
- Icons still hidden after a crash: run `start`, then `stop`.
- WebView2 missing: the script gives Microsoft's address. Let the person install it.
