# Three faults in the games' own code

**Under test**: branch `claude/use-button-and-queues`, both games in DOSBox 0.74. ElWardoLoco read all three while matching the
games' routines (the Preserver Decomp). Memory edits throughout, nothing saved. The patches: [Three limits in the game's
code](../../obsidian-edition/DEVELOPMENT-CONTENT.md#three-limits-in-the-games-code).

## A full list of timed effects

`fillevents.py fill 100 OWNER...` gives real Detect Invisibles, each with its end, until the list holds its 100. Then a spell cast by hand.

| Game | Setting | Before | After |
|---|---|---|---|
| Shattered Lands | `pens-after-arena`, Enlarge on Gerakis | In effect, "no end" | Ends in 1,800 s. One Detect Invisible ended early, and the dice log says so. Clock moved on 1,900 s: Enlarge over |
| Wake of the Ravager | `ravager-after-ambush`, Bless on the party | "No end" on all four | Ends in 358 s on all four. Clock moved on 400 s: over |

A first version ended whichever effect was due first. Bless then ended itself on the members it had just reached, so an event with the
new one's own time is passed over.

## Seven answering spells at once

Seven creatures side by side with a Cloak of Fear (effect 18; the sequel's 36) of one charge, as the real spell gives, and a Fireball on them.

| Game | Setting | Before | After |
|---|---|---|---|
| Shattered Lands | `fountain-user`, Lex's Fireball (`addeffect.py N 18 110 1`) | Frozen, its memory overwritten | Seven cloaks end, six Cause Fears are cast at Lex (three saves, three failures), Ester's turn |
| Wake of the Ravager | the thieves' fight, Ar'Anda's Fireball (`ravkeys.py effect N 36 168 1`); before: `RAV_SKIP=spell_queue_full` | DOSBox gone | The waiting spells count down 3, 2, 1, 0, FFh (none), Thy'Rokh's turn |

**A trap**: `ravkeys.py effect N 36` alone gives 0 charges, and such a cloak never wears out. Two wearers then frighten each other for ever,
which looks like a freeze after the fix. The tool now takes the spell and its charges.

## The spell sign on an item's box

None of either game's own items has a plus below 0, so this isn't expected in ordinary play. By memory edit: a -1 on the item
whose number is the shown item's type (item 36 in Shattered Lands, 46 in the sequel).

| | Before, both games | After, both games |
|---|---|---|
| -1 on that other item | The sign loses the raised border of one that can be pressed | The border stays: not a pixel of the sign differs from the one with no -1 |
| -1 on the item itself | Not tried | The border is gone, as the game means it |

`tests/test_original_faults.py` runs the patched routines of both programs in unicorn.
