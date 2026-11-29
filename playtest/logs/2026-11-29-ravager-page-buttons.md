# 2026-11-29: Wake of the Ravager's save and load pages as Shattered Lands'

**Under test.** The sequel's save and load window with Shattered Lands' PAGE 1 to PAGE 4 and QUICK buttons
(savepages.rav_chunks in the Loader's RESOURC2.GFF; DSCLOG2's PAGE_KEY at site 238 for keys and clicks, PAGE_BUTTONS,
Enter out of the key table, SAVE_TICK keeping the last page of 1 to 4). The user's report: a white "QUICK /
PGUP PGDN" label overlapping the window's edge under EXIT, half under the pointer.

**Build.** Branch `claude/ravager-page-buttons`, DSCLOG2.EXE rebuilt (80,400 bytes, 16 less). The sequel in DOSBox
0.74 by `ravload.sh ravager-roost` (the Loader's way, RAV_LOADER=1); Shattered Lands by `loadsave.sh
pens-after-arena`, both on :55 under the shared lock.

**Steps and what was seen.**

1. F2 in the Roost: LOAD with LOAD, EXIT, then PAGE 1 (greyed), PAGE 2, PAGE 3, PAGE 4, QUICK under it, in
   the window's carved stone, as Shattered Lands'.
2. QUICK clicked (no quick saves yet): an empty page, QUICK and LOAD greyed. Enter there: nothing.
3. PAGE 1 clicked: the save back, PAGE 1 greyed. PgDn: stays (no other page has a save: passed by, as SL).
4. Escape, F1: SAVE with the same buttons. PAGE 2 clicked, row 1, "PAGE TWO" typed, SAVE: GAME SAVED,
   `SAVB01.SAV` written.
5. F2: opens on PAGE 2 (the page shown last), "PAGE TWO" chosen. PgUp: PAGE 1. PgDn, Enter: loaded.
6. With `ravdice.py` attached, F5 twice: "Quick - Day 1, 00:41" and "00:42" on the QUICK page, slots 1 and 2.
   F9: LOAD on QUICK, the newest chosen, QUICK greyed. Escape, F1: back on PAGE 2. PgDn three times in the save
   window: on to QUICK (as Shattered Lands' save window).
7. Shattered Lands, F5 then F9: the same window, the same buttons (the comparison picture).

![Shattered Lands' F9 window (left) and the sequel's (right)](img/2026-11-29-ravager-page-buttons-load.png)

![The sequel: an empty QUICK page with LOAD greyed (left), the save window on PAGE 2 (right)](img/2026-11-29-ravager-page-buttons-empty-save.png)

**Learned.** The sequel's window is WIND 18500 (Shattered Lands' 3009 renumbered); its BUTN chunks name their
picture in a field of their own (EXIT 18302's is ICON 18109). The button branch leaves an unknown button at
7DD51h (`jmp 7E008h`); the key table at 7E048h is Esc, Enter, Up, Down. Details in
[RESEARCH-RAVAGER-RECORDS.md](../RESEARCH-RAVAGER-RECORDS.md). No new area, so no water note.
