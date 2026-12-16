# 2026-12-16: starting ages kept steady across loads, both games

Under test: `aging.give_ages` (branch `claude/steady-starting-ages`). The Tyrian date thread saw Wake of the
Ravager's `ravager-after-ambush` (a save with no ages) give other ages at each load on Recompiled (Ar'Anda
24/22/20, Terrannus 18/21/20, Gerakis 32/33/31): `give_ages` rolled with an unseeded `random.Random()`.
DOSBox 0.74 (the kit's `ravload.sh`, `loadsave.sh`), the Loader's patched copies, the branch's dice log.

## Does a real player see it?

1. Old code, `ravload.sh ravager-after-ambush`, `ravdice.py 15`: Ar'Anda 23, Terrannus 20, Thy'rokh 6, Gerakis 33
   given (the dice log's "is 23 (an elf: 15 + 3d4 = ...)" lines).
2. Saved over slot 1 (Tab, the disk 141,100, SAVE 145,105, SAVE 252,47: the slot list's first row chosen,
   AFTER AMBUSH, saves at once), the three files copied to a scratch save, DOSBox stopped, that save loaded.
3. The sheets read before any pass (a `RavDiceLog` attached, `aging.age_of` per member): 23, 20, 6, 33, the
   SHEET_AGE bytes (+41h) 9, 6, 1, 14 and the rolls kept. **A save keeps the ages**: only a save that has none
   (the game's own party before its first save with the Loader, a save from before ages) is re-rolled at each
   load, until the player saves.

## The fix, in play

- Wake of the Ravager: `ravager-after-ambush` loaded twice with the branch's Loader: both times Ar'Anda 23
  ([2 + 3 + 3]), Terrannus 18 ([3]), Thy'rokh 6, Gerakis 32 ([3 + 2 + 3 + 2 + 2]). The inventory shows AGE: 23
  for Ar'Anda.
- Shattered Lands: `pens-after-arena` has ages already (34, 6, 22, 25). With the start.sh dice log stopped, the
  age byte (+17h) cleared in memory for the four (a test edit, never saved; the game stopped after) and the
  branch's `give_ages` run three times, clearing between: 32, 6, 22, 24 each time; the inventory (I) showed
  AGE: 32 for Gerakis.

## The creation screen's AGE in Wake of the Ravager

Reported missing; it is there. `ravstart.sh` to the menu with `ravdice.py` attached first, CREATE CHARACTERS,
NEW: "AGE: 18" right of the hit points under THAC0; after the die (145,92) "AGE: 23". The Tyrian date thread's
own Recompiled shots (wide creation) show "AGE: 6" in both games too. The line needs DSCLOG2's aging rule, which
the dice log sets as it attaches: a creation screen opened before the dice log attached shows no AGE until the
next roll (as the kits' panel: RESEARCH-RAVAGER.md's creation screen).

## Learned

- Reading a party's ages without a pass: attach a `RavDiceLog` (or `DiceLog`) and read `aging.age_of(gd.sheet(m))`;
  attach alone writes nothing.
- `start_dice` (env.sh) must run from `obsidian-edition/` (it runs `python3 -m dsloader`); from `playtest/` it
  starts nothing and `dice.txt` keeps the last run's lines.
