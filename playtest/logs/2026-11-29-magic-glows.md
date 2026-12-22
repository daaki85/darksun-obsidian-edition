# Magic item glows alike in both games: the play check (2026-11-29)

**Under test:** PR #347 (merged, 23be51cd): the Loader's new step `shine_match` (dsloader/ravglow.py), the
transfer's new pair drops (`ravtransfer.loader_pairs`), `ravitems.picture` for the items the transfer makes,
`ravicons.in_sequel` (SL's still greys 16-31 no longer cycling fire), and the 12 weak SL glints added to
`icons.SHINE`. The ask: every magic item of Wake of the Ravager shining as Shattered Lands' do, and an item
both games have shining in the same colour in each.

## Wake of the Ravager, a transferred party

1. A party of heirlooms: `heirsave.py` (new) on `fountain-user`'s save, its four members' items replaced by
   SL magic items that cross into sequel objects (Bow +2, Tanelyv arm and legs, Silk Armor, Soulcrusher,
   Bloodwrath, Living Cloak, El's Shield, Mace +2, Chatchka, Quicksilver, Cahulaks +3, Dragonsbane, Arrow +3,
   Bracers +3, Hayneedle 2590 the Loader's own).
2. `python -m dsloader.ravtransfer OUT.SAV COPY $WORK/inst dos` on a copy of `$WORK/rav` (the copy needs
   `CHARSAVE.GFF`: taken from `saves/ravager-after-ambush`), then `RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh COPY`,
   ADD the four, the roster's inventory.
3. Bursts of grabs of each inventory, read with `cellshimmer.py` (new): which cells change and their mean colour.

Seen (`img/2026-11-29-glow-rav-1.png`, `-rav-2.png`): Bow +2 violet; Tanelyv arm and Hayneedle water blue;
Bloodwrath fire; the Living Cloak's cloak and Soulcrusher, Silk Armor green; El's Shield blue (it flickered fire
before: SL's greys 16-31 kept); Mace +2, Chatchka and Dragonsbane water blue (fire before); Quicksilver green;
Cahulaks +3 fire; Arrow +3 violet; Bracers +3 blue. Each the colour family the item has in Shattered Lands.
The shimmering cells' means: blue (109,162,199), violet (221,69,221), green (48,183,49), fire (247,155,17),
the sequel's blue (49,101,255).

## Shattered Lands

`fountain-user`, Jenna (the second portrait, 20,62), with the weak glints' items written (`setitem.py`): each
now has at least three cycled pixels and shimmers in its own run (`img/2026-11-29-glow-sl-jenna.png`).

## Result

Pass. Every item looked at shimmers, in the colour Shattered Lands gives it. Left open (asked for next by the
user): items Shattered Lands has from the sequel keep the sequel's colour; the Loader's own magic weapons in the
sequel shining all in fire; worn magic gear glinting on the figures in the sequel.
