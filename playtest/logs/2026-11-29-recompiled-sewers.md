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
- **Corrected later the same day**: the left wheel does open the gate, with the look pointer on
  the wheel's rim (its spokes' gaps are see-through: the pointer shows "no" there), then Use in its
  box (the third icon), as the user said. The "no" and THE DOOR WON'T OPEN came from where the
  party stood: from (712,1240) the leader's figure covers part of the wheel, the game's
  thing-under-the-pointer routine (DSUN.EXE 28852h: the draw list from the last, each thing's box
  then its picture's pixel) finds the leader first, and the click goes on to the gate. One step back
  (the leader at 696,1272) and the same click opens the box. Same in the stock game, DOSBox with the
  mod and the program (the stock leader's smaller figure leaves that pixel clear from 712,1240).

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

## Mikquetzl

Save `temple-open` (made on the program: the gate up, the leader at 696,1272). `route.py 744 1192`
and Mikquetzl talks: "Finally, surface dwellers have come to seek my counsel..." 1 (I, too, revere
the mighty Tectuktitlay), 1, 1, 1, then 1 "Is there no way to avoid this bloodbath?": "Guards!" and
a fight, Mikquetzl and the worshippers. The talk the same line for line on both.

- **DOSBox**: the fight with `KEEP_HP=1 fightout.sh` (no memory edit), then a second wave of
  worshippers; Mikquetzl killed (192 XP each), the cahulaks' tangle rolled on two worshippers. Save
  `mikquetzl-dead` (a quick save after both waves).
- **The program quit in the fight** with "Stack overflow!" (exit 100/102) twice, both times just
  after Balthbeorn's cahulaks hit a worshipper that lived: the tangle's save and its dice-log line
  (DSCLOG cah_hit, then the record through rec_frame, whose `pop dx / ... / jmp dx` comes back by
  hand). The program's build of the mod had been made from an older DSCLOG (05:24 that morning)
  than the mod's now (08:15, md5 c195dd63): rebuilt (`tools/build_mod.sh`) and converged for it.
- **Still quit after the rebuild**, now at the load ("no function at BD51A", build_dark + 5):
  DSCLOG's `tail_go` / `tail_call` stubs and `call far_game` come back to addresses the lifter had
  never been told were entries. Added from the nasm listing to `build/ds1o/misses.txt` (each `call
  tail_go` + 5, `call tail_call` + 3, the `.back` labels, each `call far_game` + 4) and rebuilt.
- **Then the tangle again**: REC_FRAME ends `pop dx / ... / jmp dx`, a return by hand. The lifted
  `jmp dx` dispatched to the target without setting CS:IP first, so the caller's check of where the
  call came back (`if (cpu->ip != back)`) failed and it unwound until the stack ran out. Fixed in
  the lifter (recompiled #31, merged): an indirect `jmp reg` in a lifted helper sets CS:IP to the
  target before it dispatches, as a `ret` would. After it the fight ends on the program as in
  DOSBox, tangles and all (save `temple-open`, the same keys).

## The bone crank and the wheel room

From `mikquetzl-dead`, both engines, the same steps and results:

- The crank (object 2250, map thing at 618,977, northwest of the temple). A **look click on it puts
  it on the pointer** (pointer mode 3, DS:11B8h; it leaves the map). Don't change the pointer by
  memory then (`pointer.py walk` from mode 3 lost it: on no map and in no pack); I and a click on
  an empty pack cell puts it in the pack (Cromwell's slot 25).
- **Using it**: the wheel is thing 159 (object 1311, at 756,968), the door it opens thing 299
  (object 1131, 784,928: `doors.py` 10 doors before, 9 after). Region script MAS 40 at 659 sends
  "item 2250 on object 1311" to GPL 124 at 3565. What worked: from the pack, DROP (213,134) at the
  leader's feet beside the wheel (leader at 744,1000), a look click on the crank (mode 3, the crank
  on the pointer), then a click on the wheel's box: no message, the door is open. The crank stays on
  the pointer: I, a pack cell, to keep it (the walkthrough uses it again near Churrr). Clicking the
  wheel with the crank taken from the pack (inventory, click it, the bottom-right button 300,188 back
  to the map) did nothing; the wheel's own look box Use only says "The wheel is broken ... wear
  marks". A look click on the crank from too far, then the wheel: "Cromwell cannot reach the Bone
  Crank."
- The chest (758,880, under the throne): look click, Use (224,105 in its box), T: "Cromwell takes
  Metal Long Sword, Gem, Scroll (2)" (the Gem 250, a Color Spray scroll at power 5, the info scroll
  9999), as the walkthrough has it.
- The chief's daughter (832,800, a figure lying on the floor; walk the party aside first, it stands
  on her): look click, then 3 "I'll untie you now.", 4 "Let's go now.": "Each party member receives
  2000 experience points!" (+1,100 each shown with the prime bonus). Cromwell reaches 5th level
  Preserver: CHOOSE A SPELL (`levelup.sh`). The talk, the XP and the level the same on both.
  Saves `daughter-freed` (DOSBox).

## Back to the chief and the Skull Temple

- The guard's gate (936,968) is shut again, and "THE DOOR WON'T OPEN" from the south. The Tari
  guard's talk is a square trigger (MAS 40 at 1022: squares 57-59, row 61): the leader must stand
  on (936,984) (`walkto.py 936 984`; `route.py` stopped a square short, at 1000). "It is the
  chief's daughter! ... Hold on a minute and I'll open the gate.", Y, and `route.py 1544 1064`
  brings the chief's talk: 4 "I'll help save the temple." Save `skull-temple-attack` (DOSBox).
- The way to the temple: north from the chief's room (1560,808), then east along row 44
  (`route.py 1640 712`); the worshippers wait around 1700,850 and the fight starts as the party
  comes near.
- **The fight** (`KEEP_HP=1 fightout.sh`, no memory edit): eleven worshippers against the party, the
  chief, his daughter, two Tari and two Skull Guardians (the same round 1 line-up on both engines).
  Cenna hid in shadows and backstabbed on both ("BACKSTAB ... hits Worshipper for 23" in DOSBox, 17
  on the program: the dice differ, the rules don't). Recorded in DOSBox for the trailer
  (trailer/raw-playthrough/sl-skull-temple-backstab.mkv).
- **The chief's thanks**: in the first DOSBox fight "You have saved the Skull Temple and rescued my
  daughter!" came mid-fight, with two worshippers left, and ended it (7 kills). In a second DOSBox
  fight and the first on the program every worshipper was killed (11) and no thanks came; a second
  fight on the program had all 11 killed and the thanks. That is the fight's luck, not a
  difference between the engines. With no thanks, the walk arrow on the chief says NO PATH
  FROM HERE (even beside him); **his look box's first button (Talk, 148,166 with the box low)**
  opens the same talk. 2 "Can I have my reward now?": the Helm of Contemplation (Cromwell's pack,
  value 35,000) and 5,000 XP each (shown as +2,750 a class with the prime bonus); Balthbeorn 6th
  level Druid and Cenna 6th level Thief. Save `temple-saved` (DOSBox, after the first fight).


## Water

None seen in the sewers' entry rooms, Churrr's, Mikquetzl's temple, the wheel room or the chief's
rooms and the Skull Temple (ROUTE.md's water list has it).

## Next

The Skull Temple's guardians and skulls (permission for the Staff of Parting), the second broken
wheel near Churrr with the crank, and Churrr's drain (the 500 cp ring), in both.
