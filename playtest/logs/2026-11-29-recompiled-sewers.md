# 2026-11-29: Shattered Lands into the sewers on Dark Sun Recompiled

Daaki's ask: play both games on darksun-recompiled along the walkthrough, compare with DOSBox,
fix what differs. This stretch: SL from `grate-user` (the slave pens' grate) into the sewers, with
the Loader attached (the mod at obsidian-edition 10523ff2, the program with that day's helpers).

## Loading with the Loader attached

`loadsave.sh grate-user` with `PT_TARGET=recomp` stopped on "no function at B6BCD", then BCBBE and
BD4FE: helper routines the headless converge run never reaches. Three relift rounds cleared them
(recompiled #27, `entries/ds1o-5bed4834`).

## The grate

Y, 1 (rip it open): "Cromwell snaps the lock. The grate opens." in one try on the program, three in
DOSBox (the dice). Walk to it again, Y: "You have escaped from the slavepens without sounding the
alarm! Each party member receives 8000 experience points!", the level-ups, the same lines on both.

**Then the program hung on PLEASE WAIT**, every time, and the dice log said Cromwell's Wooden Shield,
Metal Axe and Wooden Bow were gone. DOSBox goes straight into the sewers. The plain game on the
program (`DS_GAME=ds1`, no mod) hung the same, so it was the translated game, not the helper.

What it was: leaving a region, the game removes every map object (2603:0909). For a party figure
whose flags have 20h it first plays the figure's animation to its last frame: frames of 8 bytes from
the animation's far pointer, until a frame's third byte has bit 1. The party's animation number at
that moment (FF52h) points at DS:5E35h, which holds 0000:0000, so the frames are the interrupt
table. Under DOS the walk stops at once (vector 8's segment, 3547h); on the program every unused
vector named F000h (low byte 00) and no frame in the first 2 KB ever had the bit: an endless loop.
The "gone" gear was the first figure's removal (it frees the creature's items, reloaded afterwards)
caught halfway. Found with gdb on the game thread (the loop in `ds1o_fn_26939`), the figure records
dumped from both at the same prompt (the same bytes), and DS:5E35h and the interrupt table read
from both.

Fix (recompiled #27, `runtime/ivt.h`): vectors 20h and up now name their stubs F002:FDE0+V, the same
bytes as F000:FE00+V. The first 32 keep F000h, because the Loader finds the guest's memory by them
(`dsloader/guestmem.py`, `_looks_like_ivt`). With it the party comes down, nothing is reported gone,
and the Tari ratmen ask for their toll as in DOSBox.

## The sewers

- The Tari ratmen: 2 (I'm not paying), 2 (Let us pass or die!): "Uh... we'll make an exception for
  you this time.", then their questions (who is Churrr, the high warren chief's daughter, the
  sewers, the flushing tunnels): the same text on both.
- **The dice log on the program, not DOSBox, printed "XP: Cromwell -400, Balthbeorn -400, Finster
  -400, Cenna -400"** after the first question, twice in two runs. The XP on the sheets did not
  move (Cromwell 18,521 before and after, the mod's +400 prime-requisite bonus kept; a gdb watch on
  it saw no write). It is the Loader's XP tracker misreading something on the program, a report
  only. Still to find: what it read.
- Churrr (north, map 1864,1176): 1 (I'm a gladiator), 1 (your proposal), 3, No, then the
  worshippers and Mikquetzl (his temple west, keep to the south conduit past the double gates): the
  walkthrough's lines.
- The dry sewer drain on the entry room's north wall (the look pointer, then the third button):
  "Cromwell finds a shell." (random, the walkthrough says).

## Water

None seen in the sewers' entry rooms or Churrr's (ROUTE.md's water list unchanged).

## Next

Churrr's drain (the 500 cp ring), the wheels and doors west, the Tari guard and the Warren Chief, in
both; the -400 report.
