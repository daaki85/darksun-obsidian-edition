# 2026-12-16: Tyrian birthdays, both games on Dark Sun Recompiled

Branch `claude/tyrian-birthdays` (mod) with Recompiled's `claude/tyrian-birthdays`. Pictures (before on the left,
after on the right) in the project's files, `tyrian-date/before-after/`; none are committed (made from the game).

## Set-up

- Recompiled built from its branch (`cmake --build build/cmake`); the "before" shots on origin/main's runtime files
  checked out over it and built the same way (an incremental build, under a minute), then put back.
- Shattered Lands: `PT_TARGET=recomp PT_WIDE_SHEETS=1 sh loadsave.sh pens-after-arena`; window 1920x1080
  (`xdotool windowsize`), `i` with the window focused opens the inventory; portraits at (135,370/560/750) for the
  2nd-4th member at that size.
- Wake of the Ravager: `PT_WIDE_SHEETS=1 sh ravload_recomp.sh ravager-after-ambush`, then
  `python3 -u widedice.py $WORK/widesheet $(cat $WORK/dsun.pid) > $WORK/dice-rav.txt &` (the wide sheet file
  needs the Loader's dice log); the same window size, `i` and portraits.
- Creation (both): `DS_WIDE_CREATION=$WORK/creation.txt` (SL: start_recomp.sh; Ravager: `RAV_MENU=1` with
  ravload_recomp.sh, the dice log attached at the title menu so AGE shows), CREATE CHARACTERS (960,505),
  a right-click on slot 1 (510,320), NEW (760,328), all at 1920x1080.

## Seen

- Inventory, both games: `AC DEF REAC PSI` on the AC row, `THAC0 AGE Born <day>` on the next, the birth year under
  the day; Saving Throws, Skills and Weapons 8 px lower than before, weapon rows 36 apart. SL Gerakis (half-giant,
  34): Born 16 Fortuary, Friend's Defiance; Cilla: 1 Morrow, Guthay's Agitation. Ravager Thy'rokh (6): 8 Thaumast,
  Silt's Reverence; Gerakis (32): 16 Fortuary, Wind's Fury. Each the same as `tyrcalendar.born_text` by hand.
- Creation: `BORN: 14 SEDULOUS` (SL, Aticus) and `BORN: 22 HEXAMERON` (Ravager, Finster) under the alignment,
  the same days as `tyrcalendar.birthday` gives for those names (Recompiled works it out in C).
- A birthday: `clockset.py` to the birthday's clock less 300 s, then plus 60 s (with `--sequel` in Ravager). The dice
  log: `16 Fortuary is Gerakis's birthday: Gerakis is 35.` (SL) and `8 Thaumast is Thy'rokh's birthday: Thy'rokh is
  7.` (Ravager); Thy'rokh's sheet then AGE 7, the birth year unchanged. The first write (a jump of months) gave no
  birthday, as meant. With a talk box or the inventory up the clock stands, so two writes, not a wait.
- Characters tab (`/usr/bin/python3.12 -m dsloader view`, after `apt-get install python3-tk`): `Age: 34;
  middle-aged at 60; born 16 Fortuary, the Year of Friend's Defiance`, wrapped on the card.
- Four weapon rows (the prototype, kept): the SL thri-kreen takes psionicist weapons only, so for a test
  `setitem.py 15 17` (Cilla's sword to an obsidian dagger) and `setitem.py 18 18` (a club), moved to K'Ratchek's
  hands in the inventory; memory only, never saved.

## The combat log and its header (Daaki's choice, the same day)

- Out of fights the in-game log keeps only lines with a roll, so neither the old `A year has passed` line nor the
  birthday line showed there; birthday lines are now kept too (`combatlog.BIRTHDAY`). Ravager: the line in the
  panel under the starting ages after the clock writes. In Shattered Lands' pens the arena call's talk box comes up
  once the clock moves and covers the panel, so the SL check there is the header only.
- The header: `Day 258, 00:01` before, `8 Thaumast, 00:01` after (Ravager); SL `1 Dominary, 08:18`
  (`pens-thornwall-rack`, whose panel is clear at load).

## Not done

- The DOSBox (4:3) creation screen has no BORN line (the helpers' creation drawing); the birthday shows there in
  the Characters tab and the dice log.

## Water

No new area reached.
