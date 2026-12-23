# The Terror Blade's damage in Wake of the Ravager (2026-12-22)

Under test: a type of its own for the Terror Blade in Wake, thought to need 2d4 (branch `claude/book-sizes`, not kept).

1. `sh ravload.sh ravager-roost`, `ravdice.py` attached, the inventory opened with I.
2. Ar'Anda's obsidian dagger (item 1, type 72) reads 1D4+3.
3. `ravitemset.py 1 154 10 -`: the dagger given a type with Shattered Lands' own record for the Terror Blade
   (`...01 02 04 01...`), her portrait clicked again: still 1D4+3.

So the record says 1d4. An item type holds the number of shots, the die's sides and the number of dice, in that order
(+0Bh, +0Ch, +0Dh in Shattered Lands, +7, +8, +9 in Wake). The Terror Blade's 2 is its shots, which a weapon in the hand
doesn't use. It does 1d4 in both games, and nothing was changed. Nothing saved, no new area reached.
