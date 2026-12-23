# 2026-12-23: the new spells' effect names in memory of their own (Wake of the Ravager)

Found the day before ([the audit's fixes](2026-12-23-audit-fixes-played.md)): the names of effects 113 to 119 (Cat's Grace, Erdlu
Claw, Fogbolt, Friends, Iron Body, Undead Ward, In Pain) went to pieces as the game was played.

## What the game keeps there

The table of effects (selector 318h, load + 3C870h) has 113 records of 31 bytes. The next segment (selector 320h, load + 3D620h)
starts one byte into the place of record 113: **the monsters' special powers left to use**, 28 entries of 33 bytes, one filled in as a
creature first needs its own (62100h, 6237Fh), and past them the known spells (+39Ch).

- **Our names did the game no harm.** It counts the entries it has filled in (DS:654h) and reads no other. It clears an entry
  before it writes the numbers (62159h). After the fight below both builds had the same bytes there:
  `15 00 02 00 02 00 ...`, creature 21 with two uses of each of nine powers.
- **None of it goes into a save**: only the known spells past the entries do.
- **The game did our names harm**: the first creature's entry takes Cat's Grace's name and icon, the second's Erdlu Claw's, and so on.
- **No other patch does this**, in either game: none of the others writes across a segment's start in the program's data
  (`test_effect_names.py` keeps that so for Wake). Shattered Lands' new effects use numbers its table has.

## Before and after

Tyr's street fight, 16 party turns ended (about 5 minutes), then the seven effects given to Ar'Anda and Terrannus in memory and the EFFECTS screen
opened. Before is 3686829bc, after this branch. Memory edits, never saved.

| | Before | After |
|---|---|---|
| Cat's Grace's icon | none: the screen shows one effect fewer | the paw |
| the line under the portrait | "C" | "Cat's Grace" |
| the name bar on Erdlu Claw's icon | empty | "ERDLU CLAW" |

![EFFECTS before and after, DOSBox](img/2026-12-23-effect-names/effects-dosbox.png)
![Erdlu Claw's name before and after, DOSBox](img/2026-12-23-effect-names/erdlu-claw-dosbox.png)

## In Dark Sun Recompiled

The same fight in builds of both, made here (the entry lists carried from other helpers, not yet this one's own), 14 to 20 party turns.
Before, the names go to pieces in the same way.

**The first version of the fix showed no effect at all there**: no icon, and nothing under the portraits. Recompiled keeps
each segment as it was when the program was built, but for the words the helper lists from `WW_REFS` to `WW_REFS_END`, and
`FX_REFS` stood outside them: the game read the table it had just been emptied of. Listed there, both readers follow the copy with no change to
Recompiled. The final version (DSCLOG2 f28387b3) was played again in both, with every name whole and the same bytes in the game's entry.

![EFFECTS before and after, Dark Sun Recompiled](img/2026-12-23-effect-names/effects-recompiled.png)

## Learned

- **A word of the game's that DSCLOG2 rewrites at start-up must be between `WW_REFS` and `WW_REFS_END`**, and the change played in Recompiled:
  DOSBox is right either way.
- The miner's fight (`startat.py --rav 0x32 99 62`) never fills an entry: its people have no special powers. The opening street fight does, in its first rounds.
- Two of the generated files took over 25 minutes to compile at -O3 without the helper's own lists. For a test build, compile them at -O0 (seconds)
  and the rest at -O1 (under 2 minutes).
- Zeros after a table in the program's file aren't free room: look for the selector or segment that starts there first.
- `ravclick.py X Y none` on the EFFECTS screen: an icon's name needs the pointer on it, first icon at (172, 56).
