# Magic gear that gives light (2026-12-24)

Under test: `gearlight.py` and the helpers' light kinds 7 and 8 (DSCLOG 8366fc9e, DSCLOG2 9afd901f), branch
`claude/fire-weapon-lights`. DOSBox and Dark Sun Recompiled, both games. Items were put in hands by memory edits or in a
copy of a save, autosave and quick saves off, nothing saved.

## Shattered Lands

`grate-user` at 01:00, indoors.

- Dark Flame, the Searing Blade and the Chatkcha +1 (missile slot) each light a torch's circle; packed, each goes dark; by
  day nothing is drawn. Three bearers side by side: the circles join.
- The Light of Dawn on a finger: blue-white, a lantern's size, beside two fire weapons.
- The same four items written into the save file on disk: all lit after the load.

## Wake of the Ravager

`ravager-after-ambush` (Tyr's street) with the clock at 01:00; indoors in `ravager-roost`.

- Crystal Sword blue-white and small, the Light of Dawn (14008) blue-white and wider, the Fire Ruby (30001) warm and wide,
  the Magma Blade's type warm and small. The right hand emptied: dark. The Crystal Sword on one member and Dark Flame on
  another: both circles, each its own colour.
- **Flame Blade cast** by Terrannus as a 7th-level fire cleric: the blade lit the street at 01:04 and was gone at 01:11 with
  its light, when the spell ended.
- **A party taken across** (the save above, with the crossing's fix of PR 1571 merged in): added from the roster, a new game
  started, 22:00 in Tyr. The Light of Dawn, the Searing Blade and the Chatkcha +1 are lit (kinds 8, 1, 1), each around
  its bearer as the party spread out in the street fight.

## Dark Sun Recompiled

Both games' lists converged in one round with no miss. In the wide view: the three fire weapons and the Light of Dawn in
Shattered Lands, the Crystal Sword, the Light of Dawn and the Fire Ruby in Tyr, the same circles as DOSBox's.

## The final helpers on Recompiled (evening)

DSCLOG d1ce379f and DSCLOG2 634df47f. A preserver made after a quick double click on DONE, `DS_WIDE=0`, both games: Escape, E, Return
and A and clicks on DONE, EXIT and STORE do nothing in the spells window, the picks come once, and the character is on VIEW CHARACTER.
No "no function" line. Shattered Lands' play added two lines to `inside.txt`, which the convergence runs hadn't: they never make a character.

## Not played

The Templar of the Hot Springs carrying the Searing Blade at night (`nighttint.bearers`, checked by the unit tests), and a
thief hiding with a lit weapon (`stealth.carried_light`, the same).

## Lessons

- `buildcheck.py` ends "NOT THE BUILD" on a good build with the Isles' and Draj's maps installed: it doesn't count the maps'
  own item types and names (3660 and 10900 bytes), and `kit_names` and `label_put` change as the game runs.
- To cast a spell nobody in the party has out of a fight: `ravlevel.py set 1 66000 1 3,0,0 7,0,0`, key 2, U, then LEVEL at
  (200,173). CLERIC, left of it at (150,173), changes to the psionics.
- To add a party from the sequel's roster: right-click a portrait, ADD (50 right of the portrait's centre and 10 to 17 below
  it), the name's row (y 46 + 11n), ADD (254,47). A name already added stays in the list, dimmed, so the rows don't move.
- After a play on Recompiled, compare `build/ds1o/inside.txt` and `misses.txt` with the saved lists: the program writes new entries there
  without a word in its log. Save them (`tools/entries.sh save`), build again and play the same thing.
- The title menu ignores a short first click on Recompiled. After loading the wrong thing, start again rather than click on blind.
