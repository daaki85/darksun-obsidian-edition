# Quick saves: the order, a wrong clock, and another key right behind

**Under test**: branch `claude/plain-save-copies` (68ce5199d), both games in DOSBox 0.74 on copies of their own, 65 F5s in all.
Saves: `pens-after-arena`, `fountain-user` and `ravager-after-ambush`. No memory edits. A script sent the keys and compared every
`SAVQ` file's bytes, `quick-saves.json` and the log's lines after each.

## Shattered Lands

1. Seven F5s: slots 1, 2, 3, 4, 5, 1, 2, and the note ends with the slot just saved each time.
2. The oldest save dated some months ahead and the newest in 1995: F9 still picks the newest, the next F5 takes the oldest.
3. Slot 4 made unwritable (`chattr +i`), its turn: F5 takes slot 5, the next oldest.
4. F5, then F2 after 0 to 1 second: saved, or `not made, the game was busy`. Every "saved" had its new file, every "not made" none.
5. The same, and at once a load of the other save (the pens', or the fountain's, which stands in a fight): no save of the one game under
   the other's name. In the fight the answer is `not in a fight`.
6. F9 and F1 together: SAVE on PAGE 1, its first row.

## Wake of the Ravager

Six F5s, F9, F9 with F1, F5 with F2 at seven intervals, and F5, F2, Return (a load) at six: the same.

## Learned

- DOSBox keeps the list of a folder's files from its start: a `SAVE02.SAV` copied in while the game runs isn't in the LOAD window until
  DOSBox is started again.
- With other work on the machine the title comes up later than `loadsave.sh` clicks: look at a shot, then click by hand.
