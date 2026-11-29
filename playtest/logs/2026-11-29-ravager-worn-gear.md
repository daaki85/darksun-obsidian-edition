# 2026-11-29: worn gear on Wake of the Ravager's party figures

**Under test:** the branch `claude/ravager-worn-gear`. The sequel's dresser (`ravdress.RavDresser`) now draws over
each figure's class outfit what its first member wears. It uses Shattered Lands' Dresser's code (`spritegear.armed`),
which draws gear from each item's kind and material, so no new art is needed. The sequel's types are read as
Shattered Lands' (`ravdress.gear_types`), and a magic item glints in its icon's colour. The glint stays in the sequel's
cycled run of that colour (`ravdress.Colours`), so it shimmers.

**Setup:** `RAV_LOADER=1 sh ravload.sh ravager-after-ambush`, then `RAV_NO_SAVES=1 RAV=$WORK/rav python3 ravdice.py
1700 OUT` in the background for the dresser. Then `RAV_LOADER=1 sh ravhold.sh` for the Draxans' ambush (its Hold
Person memory edit, never saved), with the dice log attached the same way. The USE screen was closed with Escape.

## Steps

1. **Offline first** (`ravdress.Sources.pictures` with the gear `ravdress.worn` reads from sequel item records, in
   the sequel's palette). A human with the sequel's Dragonsbane, a shield, magic chain armour, a helm and boots:
   - the sword, shield, chain, helm and boots are drawn as on Shattered Lands' figures;
   - the glints are in the sequel's cycled colours: the chain and boots green, the helm fire.
2. **The street, before and after the dice log** (`img/2026-11-29-ravager-gear-map.png`: left before, right after).
   - Before: the copy's plain figures.
   - After, within seconds: Terrannus in his cream Priest robe with his shield; Ar'Anda in the purple robe with a bow
     on her back, its glint green; Gerakis in the Gladiator outfit, his weapons at his belt with glints.
3. **The ambush** (`img/2026-11-29-ravager-gear-fight.png`: four grabs 0.4 s apart). The party fights in outfits
   and gear, drawn from the fighting pictures. Ar'Anda's bow lies on her square beside her. The glints on
   Terrannus (green) and Ar'Anda (fire) change between the grabs, so they shimmer.
4. The dice log ran for both parts with no error. Nothing was saved.

## Result

Pass. The worn gear shows on the sequel's figures, as in Shattered Lands, and magic gear glints and shimmers.
Still not drawn: a second member with the same figure (they share the first's picture), as before.

## Learned

- While the dice log is attached, game.py's item fields (ITEM_SLOT, ITEM_PLUS, ITEM_POWER...) are rebound to the
  sequel's (`ravlog.apply_layout`), so `gd._worn` reads the sequel's records rightly. Offline, call
  `ravlog.apply_layout()` before `ravdress.worn` and `restore_layout()` after (as the test does).
- The sequel's armour types by the ITEMS.BIN pairs: 1-5 are Shattered Lands' arm pieces, 30-34 its chest pieces,
  and 62-66 its leg pieces.

**Water:** no new area.
