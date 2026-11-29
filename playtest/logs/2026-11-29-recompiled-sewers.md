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
- **"XP: Cromwell -400, Balthbeorn -400, Finster -400, Cenna -400"** on the program after the first
  question, twice in two runs: the prime requisite bonus really was lost. A poll of the sheets: the
  award 14,521 -> 18,521, the Loader's bonus 18,921 half a second later, then 18,521 again as the
  sewers loaded. A gdb watch on Cromwell's XP caught the game's region load (D6327 -> D55D2 -> 0B7D1,
  a byte copy) putting back the sheets it had copied out on leaving, before the bonus. A Loader race,
  not the program's: DOSBox happened to write the bonus before that copy. Fixed in the Loader
  (tracker.py `regrant`, both games): a bonus undone like that within a minute is given again. Run
  again: 18,921 back within 0.1 s, no loss line.
- Churrr (north, map 1864,1176): 1 (I'm a gladiator), 1 (your proposal), 3, No, then the
  worshippers and Mikquetzl (his temple west, keep to the south conduit past the double gates): the
  walkthrough's lines.
- The dry sewer drain on the entry room's north wall (the look pointer, then the third button):
  "Cromwell finds a shell." (random, the walkthrough says).

## West to Mikquetzl's temple (later on 2026-11-29)

Played on Dark Sun Recompiled; each stretch's quick save then loaded in DOSBox for the same views
and clicks (saves `sewers-worshipper`, `temple-gate`). A save made on the program loads in DOSBox.

- **Colours one shade off on the program**: two views from the same save differed in about 19,000
  pixels each, every one a single step (65 against 64, 166 against 165): the program turned the
  6-bit palette into 8 bits as v * 255 / 63, DOSBox as v << 2 | v >> 4. Fixed in the program
  (recompiled #30, merged): the views now differ only in the moving water and the pointer.
- The first gate's wheel (Use: the gate goes up) and the broken wheel north of it ("The wheel is
  broken. Cromwell notices wear marks on the inner edge, as if someone had used a lever on it."):
  the same box and words on both. A first look click on the broken wheel gave "no" on the program:
  the click was a pixel off its picture; a few pixels in opens the box there too.
- West past the double gates a worshipper stops the party ("Have you come to join us in the
  glorification of the Mighty and Omnipotent Tectuktitlay?"): 1, then each question in turn, the
  walkthrough's answers (the temple, the skulls are sacrifices, the grain is taken from unbelievers).
- Mikquetzl's temple gate at (744,1224): shut on both, its left wall wheel gives "no" on both, the
  right one (813,1265) opens the door at (856,1368) on both (`doors.py` before and after, the same
  squares reachable); three shots of it differ only in the walking worshippers (about 200 pixels).
- The walkthrough reaches Mikquetzl from the Tari guard's door east of the Warren Chief ("head
  southwest"), not through this gate: the next stretch.

## The Tari guard and the Warren Chief

- The guard's door north at (936,968): "Stop right there! Are you friend or enemy?", 1, 1, 1, then
  Yes to "Do you want me to take you to the chief?": the gate opens and the guard is at the chief's
  side; walking east, the chief stops the party and talks. The same lines on both (save
  `warren-gate`, then the same keys in DOSBox: the dice logs' talk compared line by line).
- "I would be glad to rescue your daughter" is not needed: "I'm not interested in your problems"
  brings "No, I beg you ... Will you help?", and Yes gives "Each party member receives 500
  experience points." (+275 each with the prime bonus) and "The low warrens are to the southeast".
- **The Loader's talk log lost answers on the program**: "> What is your problem?" and the like
  were missing, now and then, on recompiled only. The game flashes the chosen reply three times
  (DS:1F0Ah holds its row), each a redraw of the screen: 27-40 ms in DOSBox, about 7 ms on the
  program, and the log's passes, 20 ms and more apart, missed it. The stats thread, which looks
  every millisecond, now notes each reply flashed and the next pass tells it before the answer
  (both games). Checked live: every answer in order.
- Left as it is: the flash itself is that short on the program (the redraws run at the machine's
  speed, not an emulated 486's), so the player may not see the reply blink before the answer.

## Water

None seen in the sewers' entry rooms or Churrr's (ROUTE.md's water list unchanged).

## Next

Churrr's drain (the 500 cp ring), Mikquetzl (southwest of the guard's door) and the bone crank, in
both.
