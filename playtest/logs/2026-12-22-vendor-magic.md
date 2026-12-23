# 2026-12-22: the vendors' six magic items

Under test: branch `claude/vendor-magic` (pull request 1372), both games in DOSBox 0.74. Saves `pens-after-arena`
(Shattered Lands) and `ravager-after-ambush` (the sequel). Items were given in memory; nothing was saved.

**Shattered Lands**

- **The relic trader's shop** (`startat.py merchants 58 41`): every icon and price, and a sale
  ([img](img/2026-12-22-vendor-magic/shop.png)). The Draj four were put in the shop's list for this play only.
- **Cloak of Protection +2**: AC 6 to 4, all five saves 2 better.
- **Cloak of Arachnida**: PPD 11 to 7 and no other save; Free Action on its wearer.
- **Ring of Fire Resistance**: "Prot Fire" on its wearer.
- **Manual of Quickness in Action**, read by the gladiator Gerakis: DEX 15 to 16, AC 6 to 5, the book gone
  ([img](img/2026-12-22-vendor-magic/manual-box.png)). Before the fix only a wizard could click a book's icon: the game asks
  for the class a scroll's spell belongs to. The Tome of Understanding had the same fault: he then read it too, WIS 15 to 16.
- **Smoking Mirror**: its shopkeeper stood Afraid of the one in his own stock. A weapon's power is for whoever it hits, so
  `wornpower.py` now leaves it out.
- The books' messages were cut off before the number: the inventory's line holds 29 letters. Both are shorter now.

**Wake of the Ravager** (a party transferred with all six; objects 24621 to 24625 and 21447)

- Names, prices and icons in the item boxes ([img](img/2026-12-22-vendor-magic/wake-boxes.png)).
- Arachnida: PPD 7 to 3 only, Free Action on. Protection +2: AC 5 to 3, all saves 2 better. The ring: "Protected vs Fire".
- **The manual in a fight** (Tyr's thieves, Ar'Anda's turn): DEX 21 to 22, her thief skills up with it, the book gone, and
  "Ar'Anda's DEX is now 22." ([img](img/2026-12-22-vendor-magic/wake-manual.png)). With no log attached (`ravdice.py`), the book
  has no name and its icon does nothing.

**The final icons** (2026-12-23, Codex's but the maca; [img](img/2026-12-22-vendor-magic/final-icons.png)). The first look in Wake
showed the manual's green cover gray: the transfer recoloured the Shattered Lands icon. It now takes our drawing for the
sequel where there is one (`ravitems.drawn`). Remove an old `RAVITEMS.GFF` from the transfer's DOS folder first, or an item
of an earlier transfer keeps its old picture.

No new area, no water noted.
