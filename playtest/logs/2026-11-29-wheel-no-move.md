# The mouse wheel walked the party (2026-11-29)

**Under test**: the user's report that turning the mouse wheel up in Wake of the Ravager moves the
party up. Branch `claude/wheel-no-move`.

**Cause** (DOSBox-X's source, `src/gui/sdlmain.cpp`): `[sdl] mouse_wheel_key` defaults to -1, which
turns each wheel notch into an up or down arrow key whenever a DOS program runs (the minus sign only
spares a guest OS booted in DOSBox-X). The game walks the party on the arrow keys. The Loader's
DOSBox-X configuration didn't set it, so both games had it. GOG's DOSBox 0.74 passes nothing on for
the wheel, and the recompiled program reads no wheel events (no wheel handling in its source).

**How**: Ubuntu's DOSBox-X 2024.03.01 (`apt-get install dosbox-x`; the setting and its default are
the same in the current source) through a `dosbox` wrapper in `PATH`, so `ravload.sh ravager-arslan`
loaded the sequel save as the Loader starts it, in DOSBox-X, with `autolock=true`,
`middle_unlock=none`, `showmenu=false` as the Loader sets them. Six wheel notches up
(`xdotool click 4`), a grab before and 2 s after.

| Run | Six notches up | Middle drag down 80 px |
|---|---|---|
| default (`mouse_wheel_key` unset) | the party walked a few steps up the room (217,968 pixels changed) | not tried |
| `mouse_wheel_key=0` (the fix) | nothing moved (0 pixels changed) | the view scrolled up the house, the party left in place |

**Fix**: `dsloader/dosboxx.py` `display()` writes `mouse_wheel_key=0` in `[sdl]`, for both games
(one configuration writer). The combat log panel's wheel (Windows hook, `wheel.py`) is not DOSBox-X's
and is unaffected.

**Water**: no new area.
