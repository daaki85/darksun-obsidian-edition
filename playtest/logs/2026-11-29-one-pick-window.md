# 2026-11-29: one pick window at a time after DONE

**Under test**: the owner's ask (2026-11-29): after the creation screen's DONE, PICK A PSIONIC POWER showed
inside what was left of the weapon window. Now both games ask a preserver's spells, then the psionic powers,
then the weapon specs (the powers moved before the weapon window, as the spells are), and each window is taken
away once closed: DSCLOG's and DSCLOG2's SCR_KEEP keep the screen shown (mode X, four planes) in a block of XMS
before a window and put it back after. Branch `claude/psionic-picks-after-weapon`.

**Builds**: DSCLOG.EXE and DSCLOG2.EXE of the branch (`buildcheck.py` OK for SL); GOG DOSBox 0.74 (the shared
kit's), the Loader's dice log attached (`start.sh`; in the sequel `ravdice.py`).

## Shattered Lands

1. `start.sh`, the title, CREATE CHARACTERS, NEW in slot 1, six portrait clicks to a half-elf, PRESERVER
   (250,45) beside FIGHTER: a half-elf fighter/preserver 2/2.
2. DONE (278,182): CHOOSE A SPELL over the creation screen.
3. **First try (the screen copied as one 64,000-byte block from A000:0)**: after the spells, the powers'
   window came up over a creation screen with its letters torn into stripes: the game's screens are mode X
   (four planes, A000h and A400h pages), so A000:0 read as bytes is one plane. ![](img/2026-11-29-pick-window-garbled.png)
4. **Second build (a plane at a time, the page the CRTC shows)**: CHOOSE A SPELL (INT 18: four picks at
   113,71), then PICK A PSIONIC POWER on the creation screen with no trace of the spell window, then the
   weapon window over it, then (a click on the long sword, 72,35) VIEW CHARACTER.
   ![](img/2026-11-29-sl-pick-windows.png)
   `powers.py`: Detonate, Disintegrate, Project Force, Ballistic Attack and Mind Blank; `sheetinfo.py`: the
   long sword spec; the dice log's gear lines ("starts with more gear: Sling") after the spec, as before.
5. A third build had the tail's routine run from AX after `VGA_SAVE` had changed it: DOSBox quit ("DynrecCore:
   illegal option"), and `test_creation_gear_held_rule_off` caught it in the emulator. Fixed (the routine's
   offset in SI over VGA_SAVE), played again as in 4: the same.
6. Slot 2, a human fighter 3: PICK A PSIONIC POWER (four picks at 123,62) on the clean creation screen, the
   weapon window, a club: the XMS block taken for the first character served the second.

## Wake of the Ravager

1. `ravstart.sh` (RAV_LOADER=1 RAV_MENU=1), CREATE CHARACTERS, NEW in slot 1; six portrait clicks to a
   half-elf, PRESERVER (255,45): a 6/6 fighter/preserver.
2. DONE (271,182): CHOOSE A SPELL; one spell (104,73), EXIT (205,147), EXIT (112,92).
3. **With the screen kept again by CR_WEAPONS** (as SL does): the powers' window came up with CHOOSE A SPELL's
   rollers at both sides and its top edge still there. The block was taken (handle 3) and both moves ran (the
   tail's SCR_TO and SCR_FROM read in memory): the sequel's DONE puts them back on the screen after the spell
   window's put back, before CR_WEAPONS. ![](img/2026-11-29-rav-rollers-left.png)
4. **Kept once, before the spells (SCR_ONCE)**: PICK A PSIONIC POWER on the creation screen whole.
   ![](img/2026-11-29-rav-spell-psi.png)
5. No weapon window came after the powers: `ravstart.sh` alone leaves DSCLOG2's rules 0. `ravdice.py` attached
   (rules 0xfbe5), slot 2 NEW, a human fighter 7: PICK A PSIONIC POWER (one pick, EXIT, EXIT) on the creation
   screen, the weapon window over it, the long sword (75,32), the creation screen whole for the moment before
   VIEW CHARACTER (only the game's pointer where the click was). ![](img/2026-11-29-rav-psi-weapons.png)

## After the rebase on the memory pass (#425)

`kitbegin.sh`'s steps by hand on the rebased DSCLOG (71,104 bytes), a human fighter: DONE, PICK A PSIONIC POWER
on the creation screen whole, four picks, the weapon window over the creation screen with no trace of the powers'
window, the long sword (72,35), VIEW CHARACTER. `buildcheck.py` said the tail DIFFERS: its comparison ran to
`tail_end`, past SCR_KEEP's move blocks, which the helper fills as it runs; it stops at `scr_to` now (OK).

**Water**: no new area.

**Learned** (into PLAYTESTING.md): the order of DONE's windows now; the sequel's screen grabbed from its window
(`shot.sh` finds no capture there); CHOOSE A SPELL's icons in the sequel from about 104,73.
