# Test log: moolite/darksun's rules claims and its debugger, checked (2026-12-09)

What was under test: three claims about Shattered Lands' rules in moolite/darksun (a C rewrite of the engine,
no licence: its findings are leads, nothing of its code is taken), read in DSUN.EXE and played; and what a
DOSBox-X debugger driven over a socket (their approach) adds to this kit.

Build: obsidian-edition 907cca76, the kit's DOSBox 0.74 with the Loader and the dice log; the stock game
(`$WORK/inst`, unpatched) for the program reads and the DOSBox-X run.

## 1. "A melee-and-thrown weapon (item type 84) loses 2 damage" (their fn_79bf9, 79C73h-79C86h): WRONG

- Stock DSUN.EXE: 79BF9h (the damage adjustments) tests `[bp+0Eh]` far pointer's byte bit 10h and takes 2
  off when `[bp+12h] & 38h` (crushing, edged or pointed damage). Its caller (78E3Ch) passes `ss:[bp-12h]`,
  which 78CC3h filled with `598:25h` (76944h) for DI, **the target**: 76944h clears 10 bytes and sets a bit per
  effect on the creature. Bit 4 is Biofeedback.
- So the 2 off is Biofeedback on the target, as DEVELOPMENT-RULES.md has it (`biofeedback_least`, 79C83h), not
  the attacker's weapon type. In play already: logs/2026-11-09-group-3.md (`-2 Biofeedback` only on the Guard
  given it). IT1R's byte 0 bit 10h (thrown) is set on types 48 and 84 only, but nothing in this path reads IT1R.

## 2. "THAC0 is 20 - (HD-1)/12 for everyone" (their fn_87666): WRONG

- Stock DSUN.EXE 87666h: for each of the four class groups, (level - 1) x a factor (byte +3 of the group's
  row in segment 420h) / 12, the best kept, THAC0 = 20 less it (876ABh, the site DSCLOG's PRIEST_THAC0 takes).
  They dropped the factor: warriors 12 (1 a level), rogues 6, wizards 4, priests 8.
- In play (`fountain-user`, the ambush): Arena Guards (fighters, 3rd level) `THAC0 18`, the 4th-level Templar
  `THAC0 18`, the Guard (gladiator) `THAC0 17`. Their formula gives 20 for every level up to 13th.

## 3. "No morale roll: only Fear makes a creature run": BORNE OUT

- In play: party HP 200 in memory, every foe's current HP 1 (its most kept: 30 for an Arena Guard, so ~3%
  left), every party turn passed (`passto.sh 99`, 60 passes, 16 rounds). The foes made **162 attacks** and
  none ran, broke off or did anything but attack or close in; the dice log has no fleeing line. Two party
  members went down to the arrows before the run ended. No save was made (memory edits).
- The game's fleeing is the Afraid effect (Cause Fear, Spook, Cloak of Fear, turned undead), as the mod's
  docs have it. Nothing to change; a morale rule would be new.

## 4. Their debugger approach, measured

- Upstream DOSBox-X (05b0cfa, 2026-12-08) already has it: `./configure --enable-sdl2 --enable-debug=heavy`
  (packages: libsdl2-dev, libsdl2-net-dev, libncurses-dev and the usual) built here in **5 min 19 s** (4
  cores). `mcp_server=PORT` in `[dosbox]`; **DOSBox-X dials out** to 127.0.0.1:PORT (a small Python
  listener), lines `REQ <id> PING|EXEC <debugger command>|BREAK`, answers `BEGIN <id> OK ... END <id>`.
- Traps met: it needs a terminal (run under `script -qfc`); with port 7777 its MIDI's TiMidity handler
  connected to the listener first and the emulator hung at start (gdb: `MidiHandler_timidity::Open`): use
  another port and `mididevice=none`, `[mixer] nosound=true`, `SDL_AUDIODRIVER=dummy`.
- Seen working on the stock game: `EXEC EV CS IP DS`, `EXEC BPINT 21 3D` + `RUN` (stopped at the open of
  `C:\DSUN.EXE`, AX 3D20h), `EXEC MEMDUMP 493F:8C 20` (the name, in MEMDUMP.TXT in DOSBox-X's folder).
- What it adds to the kit: code and interrupt breakpoints, break on a memory change (`BPM`), registers and
  single steps, all scripted: "who writes this byte" in one run instead of reading code. What upstream
  lacks (their patches add): a message when a breakpoint hits (poll `EV` instead), read watchpoints, key and
  mouse input (the kit has xdotool), screenshots (the kit grabs X). Our addresses are file offsets: an
  overlay's code must be found at its run-time segment first (search the bytes).
