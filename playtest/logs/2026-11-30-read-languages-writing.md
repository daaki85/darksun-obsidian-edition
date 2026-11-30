# Thieves read old writing (PR #483), 2026-11-30

Under test: branch `claude/read-languages-writing` (DSCLOG and DSCLOG2 rebuilt, the script detours in the Loader's
copies). The user asked to "make sure it won't break something in the game to be able to read something earlier
than intended", and the coordinator asked for a play with a thief and a non-thief at each spot. DOSBox 0.74 from
`apt-get` (the container's network allowed the Ubuntu archive this time), the games from `setup_game.sh` and
`setup_ravager.sh`. No save was made after any edit.

## How each spot was reached

None was walked to. Each spot's script part was run where it stands, from a talk the tools can replace:

- **The sequel** (`ravload.sh ravager-roost`): `ravprobe.py 1405a30026` (call GPL 38 from 1443, the Pay Schedule's
  USE: MAS 99's 6Dh on item 1708, a carried paper) and `ravprobe.py 14042d00dc` (GPL 220 from 1069, Zydeko's shelf:
  MAS 61's 6Dh on object 5027, region 3Dh square 7,15), then the eye on Reyhan. **The game keeps a talk once run**: a
  second `ravprobe.py` in the same session changed nothing (the first probe's call ran again); reload for a new one.
  The number keys 1-4 pick the one talking (the leader); after a talk the pointer comes back as the sword, one
  right-click gives the box (look) again. INT edited with `ravmem.py int=M:V` (added for this).
- **Shattered Lands** (`loadsave.sh selling-junk-user`, by Kalzith): the new `kalprobe.py 1400c000381531` (call GPL 56
  from C0h, the slime book's USE: MAS 39's 6Dh on object 2021, region 27h at 839,590) in Kalzith's talk, then the
  eye on him (openshop.sh's first lines: his place from memory) and the Look box's Talk. In a 320x240 window the
  box's Talk button was at game 183,117 when the box stood at screen 171-263, 63-150 (screen y over 1.2). SL reads the
  talk afresh each time. Gerakis (member 0) talks; `thief.py 0 5`, `sheetscore.py 0 int=N`, and for a preserver
  `sheetbyte.py 0 0x22 11` plus `sheetedit.py 0 flags|=0x80` (the class byte alone didn't pass the game's test:
  it reads the class flags).

## What was seen

| Spot | Who | Dice log | Text |
|---|---|---|---|
| Pay Schedule | Thy'rokh, druid, INT 16 | roll needs 0, failure | "can't read the strange dialect" (as before) |
| Pay Schedule | Ar'Anda, thief, INT 18 | no roll | the schedule, as before |
| Pay Schedule | Ar'Anda, INT 12 | 15, needs 35 (thief 7) -> success | "Ar'Anda pieces out the old dialect, as thieves learn to read what others write." then the schedule; the user had the line taken off (it broke the parchment), played again: the schedule alone |
| Pay Schedule | Ar'Anda, INT 8 | 64, 21, 23, needs 20 (35 - 15 INT 8) -> failures | "can't read the strange dialect" |
| Zydeko's shelf, flag 489 clear | Thy'rokh | none | the first pull ("pulls a scroll ... along with all the others!"), the game's |
| Zydeko's shelf | Thy'rokh | roll needs 0, failure | the game's "better spent looking through the piles" |
| Zydeko's shelf | Ar'Anda, INT 22 | 29, needs 52 (35 + 17) -> success | the quake records, "Congratulations! Ar'Anda earns 500 Exp!" (XP +182 a class), item 214: a scroll, power 53 = Stone Skin + 1 |
| Zydeko's shelf, again | Ar'Anda | no roll | the game's text: once a game (number 163) holds |
| Slime book | Gerakis, gladiator, INT 13 and 22 | roll needs 0, failure | "having no magical training, is unable to understand", then "Read the book anyway?" (as before) |
| Slime book | Gerakis made thief 5, INT 22 | 22, needs 42 (25 + 17) -> success | "and, with a thief's knowledge of old scripts and strange tongues, is able to decipher the writing on the page!", the passage, "Read the book?" as for a reader |
| Slime book | thief 5, INT 3 | 15, 84, 98, needs 10 (25 - 15) -> failures | "having no magical training" |
| Slime book | Gerakis made a preserver | no roll | "with his magical training is able to decipher", as before |

So in both games: the story's own readers read as before with no roll, a thief rolls the game's own check with
INT's adjustment (SL's DSCLOG `RL_INT` in `PROBE_BELT`, the sequel's in `BELT_SITE`), a success reads and a failure
gives the game's text, and the shelf pays once. A non-thief's INT never adds: the game's thief skill routine gives
a non-thief 0 before the helper's end (INT 22 gladiator: needs 0).

Small things seen, left as they are: a non-thief's try shows in the dice log as a roll needing 0; after the shelf pays, the game's later text still
says most scrolls are "in a language she doesn't understand".

Pictures: [the Pay Schedule](img/2026-11-30-pay-schedule-thief.png), [Zydeko's shelf](img/2026-11-30-zydeko-shelf-thief.png),
[the slime book](img/2026-11-30-slime-book-thief.png).

No new area reached (water: nothing to note).

## The Pay Schedule's INT roll (later the same day)

The user's change: a thief's read languages first, then for anyone it fails an INT roll in place of INT 17 reading
at once (a d20 no higher than INT less 16, GPL 69's `random(19) + 1` form). Played the same way (`ravprobe.py
1405a30026` from `ravager-roost`): Thy'rokh (druid, INT 16) can't read it; at INT 25 (`ravmem.py int=2:25`, a d20 of 9
or less) she read it on the sixth look, the clean schedule, each look a read languages roll needing 0 in the dice log
first. The INT roll itself isn't in the sequel's dice log.
