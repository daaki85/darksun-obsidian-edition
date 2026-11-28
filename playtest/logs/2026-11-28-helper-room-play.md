# Room in the helpers: the play check (2026-11-28)

**Under test**: branch `claude/sl-helper-room`. The Loader writes a floating name's ink mask alone and
the helpers (DSCLOG, DSCLOG2) work out its dark edge themselves (`LP_VROW`, `LABEL_PUT`); DSCLOG's
table of the files with copies packed; the sites that put a frame back and IRET share one way back
(`T_BACK`, `CR_BACK`); DSCLOG2's `LABEL_PUT` moved to its tail. Old build: `origin/obsidian-edition`
at 71aa1cc6, in a `git worktree` with its own `playtest/` tools (they use the Loader beside them).

## Shattered Lands

1. `loadsave.sh pens-after-arena` with the old build, window 320x240; Alt held 2 s (`altflag.py`:
   `flags 08h (Alt held), rings marked 2, names up 1`), three window grabs; "Legcrusher" over him.
2. The same with the new build. `buildcheck.py`: 127 vectors at their handlers, the tail as built, the
   Loader's item types and names noted: OK.
3. Compared: the name's box (80x16 at 155,50) is the same in every pair of grabs (0 pixels differ). The
   whole grabs differ only in the two braziers' flames (animated): 27 to 151 pixels.
4. The creation screen with the new build (CREATE CHARACTERS, a right-click on the first slot, NEW,
   then the dice): the scores rolled again, the hit points, THAC0 (M18 R18) and AGE (19) drawn by the
   helper after each roll, no stall. These are `CR_BACK`'s sites.
5. The copies: the game ran from the Loader's copies of the files (the pens' region, the objects, the
   scripts), as `buildcheck.py`'s item tables show; the matching is also an emulator test now
   (`CopiesTests`, which passes on the old build too).

## Wake of the Ravager

1. `ravload.sh ravager-after-ambush` with the old build, then `ravdice.py 60` (the Loader's labels need
   the dice log: with `ravload.sh` alone Alt shows nothing), Alt held 3 s, three grabs: "Scroll",
   "Sandals" and "Body" over the street's things, with their rings.
2. The same with the new build; `ravtail.py`: the tail's tables as built, `lbl_slots` at +0A10h.
3. Compared: two of the old grabs are the same as all three new ones, pixel for pixel (0 differ); the
   third old one 902 pixels off all three (a frame of the street's animation).
4. Both dice logs: no error; 6 writes dropped by the read-only view in each.

No new area reached (Tyr's street and the slave pens, both noted before): no water to add.
