# Both games needed: the start with one of them missing (2026-12-26)

Daaki's ask: Shattered Lands and Wake of the Ravager both needed to run the mod. The Loader's real window and Dark Sun
Recompiled's real picker, at 1920x1080 on a display of their own, with scratch copies of the mod, the program and both
games (never the shared `/tmp/playtest` ones). The Loader ran on Recompiled; DOSBox was not started.

| Start | What was there | Seen |
|---|---|---|
| Loader, Play Shattered Lands | only Shattered Lands | [the message](img/2026-12-26-both-games-loader.png). **No**: nothing started, the settings and every file of both games' folders as before (checksums) |
| the same, **Yes** | Shattered Lands' own folder chosen | "holds Shattered Lands. Choose the folder of Wake of the Ravager.", and asked again |
| the same, **Yes** | the right folder | remembered (`wotr_dir`), the game starts, and Recompiled's `dsun.ini` learns it (`ds2=`) |
| `play` (no Loader window) | only Shattered Lands | the same message by itself; **No** ends it with code 0 and a line in `play.log` |
| Recompiled's picker, row 2 | only Wake of the Ravager | [the row says what it needs](img/2026-12-26-both-games-picker.png); a click opens the Loader's message; **No** starts nothing at all; **Yes** with the folder above the game's starts Wake |
| Recompiled's picker, `PYTHON=/bin/false` | no Loader to be had | [its own message](img/2026-12-26-both-games-recompiled.png); OK starts nothing, a wrong folder is said and asked again, the right one starts the game |
| both `play` starts | side by side, an older settings file (`game_dir` only) | both games start, nothing asked |
| both `play` starts | Steam's folders (made up from its published layout, no real Steam install) | both start, nothing asked |
| `play` | only a stand-in for a disc copy of Wake (its DSUN.EXE one byte longer) | Shattered Lands starts; **Play Wake of the Ravager** says only GOG's version can be started, and the Options tab says the same |

Not tried: a real Steam or disc install, Windows, macOS.

Learned (now in the guide): a synthetic click in Recompiled's own message boxes needs the pointer moved first and the button
held for about 0.2 s; the Loader's `launch` must end with code 0 when it starts nothing, or Recompiled starts the mod without it.
