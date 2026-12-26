# 2026-12-23: the mod's items and people on a map of the editor's

Under test: `areamade.py` (branch `claude/editor-mod-items`). One small map a game: Alhena (Danya in the sequel) with a
talk that gives an item if the party has none and takes it back if it has one, the same person again as a merchant, and
a chest. Reached with `startat.py 17 91 28` and `startat.py --rav 64 41 35`.

- **Shattered Lands**, save `pens-after-arena`: Headsman +2 given, then "You carry it", taken, and given again. The chest
  held the Boots of Speed, the Hooded Lantern and Glasshewer. The shop sold all four, and its keeper wielded Headsman.
- **Wake of the Ravager**, save `ravager-roost`: the same with the Cloud Helm +3; the chest and the shop held the Hooded
  Lantern and the Belt of Might.
- The first try used `selling-junk-celgor`: its packs are full, so a gift ends in "You can't carry any more!" and the
  party never has it. Use a save with room to test a gift.
- A chest that can be lifted: of the Look box's three signs the middle one takes the chest itself onto the pointer, the
  right one opens it.
- Water: none seen.
