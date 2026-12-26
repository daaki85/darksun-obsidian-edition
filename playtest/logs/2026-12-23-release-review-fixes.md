# The 2.22.0 review's fixes, played (2026-12-23)

Under test: branch `claude/release-review-fixes` (issues #1469 to #1477), each step on the old code (b37305d5
or its parent) and on the new.

## A party moved to Wake of the Ravager (#1470, #1472)

`trap-user`'s save, edited in a copy ([the script](files/2026-12-23-party-to-wake-save.py)): Lex a preserver 10 who knows Minor
Malison, Lower Resistance and Dispel Magic, Jenna a preserver 10 who knows Monster Summoning I and III and Armor; in Lex's pack
Moonlight, the three Moonscale pieces, the Wildwynd Wand and a scroll each of Monster Summoning III and Minor Malison. Moved by
`ravtransfer.transfer` from a fresh `git archive` of the Loader whose `dos` folder had never seen Shattered Lands, then both
characters added in the game (CREATE CHARACTERS, ADD) and START GAME.

| | Old | New |
|---|---|---|
| Moonlight, Moonscale | four money bags | the sword and the three pieces |
| Lex's book | Dispel Magic alone at level 3, no level 5 | Minor Malison beside it, Lower Resistance to Magic at level 5 |
| Jenna's book | Minor Malison and Lower Resistance to Magic | level 1 only (the sequel has no Monster Summoning I or III) |
| Scroll of Minor Malison | a plain Scroll that does nothing | a One-use Scroll of it |
| Scroll of Monster Summoning III | a One-use Scroll of Lower Resistance | a plain Scroll (none in the sequel) |
| Wildwynd Wand | the priest's Confusion | the wizard's |

With the party's wizard knowing all four spells the old code looks right: the two faults hide each other. The wand is the only
charged item of the game with a wizard's spell of a name the priests or psionicists share.
The new transfer took 26 s the first time (Shattered Lands' objects made), the old under 1 s.

## Spiritual Hammer (#1473)

Thy'rokh made a human Cleric (fire) 6, Fighter 7 before it (`ravlevel.py set 2 5500000 1 3,9,0 6,7,0`) in the Tyr ambush.
New: `THAC0 15, +3 STR`, `1d4 = [3] +1 weapon +7 STR 19`; at Cleric 7, Fighter 6 `+1 Spiritual Hammer (level 7)`.
Old, with the hammer put in hand by `ravitemset.py 9 95 2 -` on a +1 item: `THAC0 15 base, +5 in bonuses` at Cleric 6 (3 STR, 1
the item, 1 too many). No hit of the old run was logged before the party fell.

## An area test cut short (#1469)

`dsloader play --area-test` with `DOSBOX/DOSBox.exe` a script that runs Linux's dosbox; SAVE01 written over and SAVE02 added as
the test's; the Loader and DOSBox killed; the Loader started again. Old: the test's files stay. New: SAVE01 back with its date,
the test's two in `area-test-saves/made-in-test`.

## Learned

- The sequel's USE screen shows another member's spells only on that member's turn in a fight ("ONLY ACTIVE CHAR CAN CAST").
- The mod's item names in the sequel come from the dice log: without one the box shows "Obsidian +2" and no name.
- A chatkcha and a gythka out of the hands for the hammer: `ravitemset.py 9 52 30 - 10 25 31 -`.
- `ravfight.py attack` can miss a neighbour; Tab, then Return, attacks the nearest every time.
