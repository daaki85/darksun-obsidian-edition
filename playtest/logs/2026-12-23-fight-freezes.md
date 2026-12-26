# Fights that stopped, and questions in the middle of one

**Under test**: branch `claude/fight-freeze` beside `obsidian-edition` (e6138eb5), both games in DOSBox 0.74. Memory edits
throughout, nothing saved. The scripts are in [files/2026-12-23-fight-freezes](files/2026-12-23-fight-freezes/README.md).

## An archer under Computer Control with no arrows left

Seen three times in Draj's balance plays and once in the Isles'. The cause is ours: `AMMO_TURN` keeps a party member's turn when
the quiver cuts its shots short (2026-11-14), for the computer too. With nobody in reach the computer (57E67h) shoots the first
missile weapon it finds (5AE08h, no look at its arrows), is told "Out of ammo", still has the turn, and shoots again.

| Game | Setting | Before | After |
|---|---|---|---|
| Shattered Lands | `sh tofight.sh 1` (Ester, one arrow), `passuntil.sh 2` in the background, `cc_archer.py 2 20 45` | The last arrow shot, then 1,707 changes of her turn's bytes in 23 s with Move 0; the turn never passed | The last arrow shot, the turn passed. Next round `Message: Out of ammo` once, then Seneca's turn |
| Wake of the Ravager | `ravager-after-ambush`, the thieves' fight, Gerakis's sword a bow +15 and his left hand one arrow, `ravfight.py until 3`, `cc_archer_rav.py` | The arrow shot, then nothing for 35 s and more: Move 0, his turn, the clock ticking | The arrow shot, the next attack spent the round, the turn passed; the same next round |

With all four under `autoplay.py` and Ester near enough, she drew her sword and the fight ended in four rounds, before and after.

## The view scrolled in a foe's turn (Shattered Lands)

Found by the thread playing Draj: the pointer at the screen's left edge in a foe's turn, and the game stopped for good with the
clock ticking. `FREE_LOOK` kept the view's top in BP while it called the game's centring (191F:0281h). Borland's overlay manager
follows the saved BPs down the stack when it brings an overlay in, and that chain ran off into data and round for ever.
`bpaudit.py` went through both helpers' calls into the game: `FREE_LOOK`, and the last call of an attack of opportunity in both,
which had BP at a creature's number. The others that show there reach no game code, or only code always in memory (the colour
cycler, the text drawing).

Not seen again in play. `edge.py` in the trial fight below: the old helper scrolled 151 times in foes' turns in 400 s and didn't
stop (whether it does hangs on what the junk chain meets, and on an overlay being fetched just then). The proof is the stopped
game's own memory, whose chain leaves the stack at `FREE_LOOK`'s number, and `tests/test_overlay_frames.py`, which fails on the old
code. The new helper scrolls the same: 44 times in 100 s, no stop.

## A question in the middle of a fight

`trial_layout.py` makes a small map for each game: a step north starts a fight, a strip to the east asks "An old lamp stands
here. Do you light it?", a strip to the west says "A second raider shouts." and brings another foe in.
`startat.py trial` (`--rav`) from `pens-after-arena` and `ravager-after-ambush`.

| | Before, both games | After, both games |
|---|---|---|
| A member steps on the east strip in a fight | The question comes up in the member's turn | Nothing; the turn goes on, Move as it should be |
| A member steps on the west strip in a fight | The line, and the second foe joins | The same |
| The east strip once the fight is over | The question | The question, so the skipped step cost nothing |

The games' own maps are as they were: the rule is in the scripts the builder writes, and nothing of the games' own is touched.

## The same on Dark Sun Recompiled

Before: `obsidian-edition`'s helpers (lists `ds1o-93ae7226`, `ds2o-546a2a37`). After: the helpers with this fix, the creature spells
and the map numbers (lists `ds1o-49faeb11`, `ds2o-0d8823cc`), each game with the Loader's patched copies.

| | Before | After |
|---|---|---|
| Archer, Shattered Lands | "Out of ammo", then 4,091 changes of Ester's turn in 80 s, never passed | the last arrow, "Out of ammo", the turn passed; the same the round after |
| Archer, Wake | the arrow shot, then Gerakis's turn from 45 s to the end at 100 s | the turn passed, three rounds running |
| Question, both games | in the member's turn | none in the fight; asked on the same strip once it was won |

**Found on the way, not this fix's**: the creature spells' sites carry a second byte after the INT, which Recompiled's
`build_image.py` ran as code. In Wake any fight ended in "Stack overflow!" at the first foe's turn, with nothing wrong at the
title, the creation screen or in Tyr, so `converge_mod.sh` was clean. Fixed there (`claude/own-spells-sites`).

- **A site with bytes of its own after the number** needs its count in Recompiled's `mod_sites`. Play a fight on the program
  before trusting clean lists.
- **`loadsave.sh` on a busy machine** clicks before the title is up, and the intro plays instead. Four Escapes three seconds
  apart after `start_recomp.sh` get past it.
- **CHOOSE A SPELL and EXIT take a slow press** on the program (`mousedown`, 0.3 s, `mouseup`), with the window focused.
- **The layouts a trial adds** must be in `areas/` before the Loader's copies are made. `ravload_recomp.sh` keeps a `DSUNLOG2.EXE`
  that is there already: delete it first, or the jump lands on a black screen.

## Learned

- **A layout the Loader leaves out crashes `startat.py`** ("The game stopped with an error"), because the map isn't there. Ask why:
  `launch.prepare_patched_game(GAME)`, then `print(areas.LEFT_OUT)`. Here a saved number was another map's.
- **A creature a layout places needs its row in `objects` as well as in `actors`.**
- **Computer Control set in the middle of a member's own turn** only passes the turn: set it before.
- `ravfight.py` looked at the first 32 map objects alone, and said "foes standing 0" while a small map's people (34 and 35) stood.
  It looks at 64 now.

## Water

No new area in either game.
