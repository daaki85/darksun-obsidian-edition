# Defilers left behind and their scrolls (#1550), 2026-12-24

**Under test**: `defilerscrolls.py` before (933b6ea2) and after (2d308d44) the fix, in DOSBox, both games, every defiler's chance of a scroll
100%. Moves by `startat.py`, which uses the game's own move, so each area is left and loaded as a door does it. Memory edits were test edits:
nothing was saved.

## What the games leave behind

After a move the records past the new area's own people stay, with their hit points and list numbers, but the game sets their object number
(+6) to 0. Seen in Shattered Lands (the spiders of area 1Eh and others, in area 7) and in Wake of the Ravager (the Pyramid's and its
neighbours' people, in areas 3Dh and 37h). The list numbers are used again: in 37h two Yuan-ti got lists 453 and 456, which records left
behind still named.

A defiler is known by the object number, so none of the real ones left behind was taken for a defiler, before the fix either. The fault the
issue describes needs a record that keeps its number. No way to one was found in these moves.

## Shattered Lands (`selling-junk-celgor`)

1. Before: 1Eh (14 defilers), then area 7 and a fight with its sand howlers. Eight of 1Eh's defilers' records left behind: no scroll to anybody.
2. Before, with spider 13 given its object (147) and Demothi's list 461 by a test edit, as the issue models it: a scroll in Demothi's pack.
3. After, the same fight, spider 14 given 147 and Notaku's list 487: nothing in Notaku's pack.
4. After, a fight in 1Eh itself: all 14 defilers on the map got a scroll each.

## Wake of the Ravager (`ravager-roost`)

1. Before: 34h (six defilers), 3Dh, then 37h, whose Yuan-ti attack on sight: both Yuan-ti on the map got a book, nobody else.
2. Before, with record 35 given object 363 and Terrannus's list 457: a book in Terrannus's pack.
3. After, a fresh start and the same moves and edit (his list 461 this time): nothing in his pack, and both Yuan-ti got a book.

**Learned**: a running dice log keeps its answer (defiler or not) for the fight, so start it again after an edit. The leader of the Troop
Leader's camp (21h) talks to the party as it arrives: keys 5 then 3 end it, and a jump waits for that.

**Water**: nothing new looked at.
