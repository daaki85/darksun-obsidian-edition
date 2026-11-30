# 2026-11-28: Wake of the Ravager's own item powers, a sample in play

**Under test:** what the sequel's item powers 140h-147h do (the "a power of its own" rows of ITEMS.md), read from
the program's ability routine (628h:39h, code 8007Bh: the switch at 802B6h), checked on a member.

**Set-up:** `ravload.sh ravager-after-ambush` (the Loader's copy, DSCLOG2 of `origin/obsidian-edition` at 12fe0eda),
`settings.json` autosave and quick save off, the DOSBox lock held by this session's holder, Xvfb started by hand.
Every edit was in memory on Ar'anda (combatant 0) and her items 0 (leather chest), 1 (dagger, left hand) and 2
(+1 longsword, right hand), with a scratch reader/writer; nothing was saved, DOSBox killed at the end.

## Steps

1. Before: Ar'anda movement 12 (creature +13h), STR DEX CON INT WIS CHA 18 21 17 18 18 18 (creature +19h on).
2. I (inventory), her portrait (25,25). Her chest item made Promere's chest piece (+0 = -802, power 147h,
   charges 1), taken to the pack (196,28) and worn again (173,70): **movement 12 -> 9**.
3. The same item as object 810 with power 147h, charges 6 (the Boots'): **movement 18**.
4. Power 142h, charges 3 (the Steadfast Ring's CON +3): **CON 20**, movement back to 12.
5. Power 140h, charges 24 (the Belt's): **STR 24**.
6. The chest put back as it was: STR 18 again.
7. The left hand's dagger at power 147h, 1 (the Stone Dagger +3's), out and back in the hand: movement stayed 12.
   The right hand's longsword at power 143h, 3 (the Wooden Longsword +1's INT +3), out and back (the item's +2 word
   became 323, so readied): **INT stayed 18**. A weapon in a hand doesn't count.
8. A try at the powerstone (the dagger made type 78, power 146h, PSP set to 50 of 98) went wrong: the item was
   edited while on the pointer and was lost. Not tried further; ITEMS.md says the powerstone is read from the
   program only.

## After the fix (held_scores, the same evening)

The Loader's `held_scores` (8548Fh: the ability routine counts an item in the hands, 11h, as well as worn, 10h)
in the working tree, `ravload.sh ravager-after-ambush` again, the same memory edits on Ar'anda, nothing saved:

9. The right hand's longsword at power 143h, 3: in the pack INT 18; back in the hand **INT 21**.
10. The left hand's dagger at power 145h, 1 (Dag's Dagger's CHA +1, as the transfer now gives it): in the pack
    CHA 18; back in the hand **CHA 19**.

## The powerstone and the lemon (later the same evening)

`ravload.sh ravager-after-ambush` again; Ar'anda's dagger taken to the pack's first cell, then the item made the
powerstone's record (object 30033, type 78, power 146h, 4 charges) in memory, her PSP (creature +2) set to 50
of 98. Its item box (right click, 196,28) reads "Psionic powerstone"; a slow click on its power icon (289,20):

11. **PSP 50 -> 98** (PSI 98/98 on the panel), charges 4 -> 3.
12. The same item made the lemon's record (object 31990, type 9 fruit, power 146h, 1), PSP set to 30. Its box
    reads "Fruit"; the click: **PSP 30 -> 98**, the lemon eaten (the item's object 0).

Nothing saved; DOSBox killed.

## Seen

Promere's -3, a movement +6, CON +3, STR at least 24 as the code reads; held weapons' scores never counted in the
sequel (SL's Draketooth and Dag's Dagger do); with `held_scores` they count, as in SL. The docs: ITEMS.md's sequel tables, RAVAGER.md's gap list.

**Water:** no new area.
