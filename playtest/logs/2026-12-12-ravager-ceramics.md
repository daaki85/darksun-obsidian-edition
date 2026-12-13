# 2026-12-12: the party's ceramic pieces into Wake of the Ravager

Under test: branch `claude/ravager-carry-ceramics` (Daaki's ask: "When a party is transferred over from Shattered
Lands to Ravager, let's also ensure their ceramics are transferred over, too"). The transfer writes each member's
share of the save's money (SAVE 38) into its roster place's CERA chunk; the dice log adds it once the new game has
started (`RavDiceLog._ceramics_pass`).

## Shattered Lands

- `loadsave.sh trap-user`, I: the inventory's bar shows **1,810** ceramic pieces
  ([picture](files/2026-12-12-sl-ceramics-1810.png)). SAVE 38 of the save is 1810 (SAVE 39 the clock); the
  sequel's save keeps its money in SAVE 39 (5000 in `ravager-after-ambush`), its clock in SAVE 40.

## The transfer

- `python -m dsloader.ravtransfer trap-user/SAVE01.SAV ravc inst dos` on a copy of `$WORK/rav` (roster reset from
  `__support/save`): Lex 454, Jenna, Ester and Seneca 452 each (1810 shared, the odd 2 to the first member).
- First try: no CERA chunk in the roster. `icons.with_chunks` only placed chunks of types the file already had;
  it now adds a missing type. Second try: the four CERA chunks there.

## Wake of the Ravager

- `RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh ravc`, `ravdice.py` attached with `RAV=ravc`.
- The game's DELETE (Zontorra, on the ADD list) rewrote CHARSAVE.GFF: the CERA chunks were still there after it
  (and after the Loader's widening at the start).
- First play: nothing paid. The pass waited for DS:15F6h (`ravlog.RAV_NUMBERS_PTR`), which stays 0 in a new game:
  it is written only at 70B95h, by the routine that fills the save table (copied from 2E8h:347h). The live
  pointers are the money's segment: 2E8h:343h, 347h (the numbers), 34Bh (the flags), the money at 357h.
- At the title menu and on CREATE CHARACTERS with the party ADDed: the live numbers, the clock (42 to 212) and
  Tyr's region are already there, **the money 0**; START GAME makes it 5000. So the pass now waits for the money
  to be more than 0 for 3 s (and the creation screen down, the clock under a day).
- Third play: ADD the four, Escape, S. Within the cinematic the dice log says
  `Seneca brings 452 ceramic pieces from Shattered Lands (the party's money: 5,452)` ... `Lex brings 454 ...
  (the party's money: 6,810)`; nothing before START GAME. In the opening ambush, I: 6,810. The game's number
  164 is 15 (places 32-35 paid).
- A new DOSBox, the same flow: paid again (a new game, as the items come again).
- The dice log killed and attached again to the running game: no line, the money still 6,810 (the number's bits).
- The game menu's EXIT GAME?, QUIT closes DOSBox (not the title menu). F5 in the sequel is SOUND EFFECTS: pressed
  twice to put it back.

Tools: [2026-12-12-ravager-money-numbers.py](files/2026-12-12-ravager-money-numbers.py) reads the money, the live
pointers, the region, the clock and the creation flag.

Not looked into: `ravdice.py` printed `Borzak is 19 (a mul: 15 + 1d6 = [4])` and his saving throws again and again
while the roster's ADD list was up (the aging pass on the install's characters).

## Daaki: "Don't add Ravager's 5000"

- The pass now sets the new game's 5,000 to 0 before the first share (only while the money is still exactly
  5,000; a party with no one taken across keeps it). Played again, the same four ADDed, START GAME: `The new
  game's 5,000 ceramic pieces left out: the party brings its own`, then the four shares to `(the party's money:
  1,810)`. In the opening ambush, I: **1,810** ([picture](files/2026-12-12-rav-ceramics-1810.png)).
