# 2026-11-28: docs pictures retaken in the docs audit (round four)

Under test: which docs pictures the inventory paintings (#285), the creation screen's full-length picture
(#294), the small party figures (#286) and the outfit colours (#305, #326) made out of date. Build:
`obsidian-edition` at a66e28ba, started by `start.sh` (dice log attached, so the party is dressed). Window
320x240; `buildcheck.py` OK.

## The creation screen (`start.sh`, the title's two clicks, CREATE CHARACTERS 165,92, a right-click on 64,52, NEW 110,57)
- `creation-store-recall.png`: the human fighter offered (94/94), STORE (113,191), the die (155,97), RECALL
  (175,191); the pointer parked at (228,62). The full-length picture is now the fighter's painting (it was the
  game's own picture before #294), the small figure in the fighter's outfit.
- `creation-weapons.png`: fighter clicked off (250,29), gladiator on (250,37), DONE (271,182): the weapon
  window now has the twenty-two weapon specs (the old picture showed sixteen) and 2 picks; the gladiator's
  painting behind it.

## The slave pens (`loadsave.sh pens-after-arena`)
- `default-party-gerakis.png`: I, the pointer on the painting (120,110): his half-giant painting and the
  party column's small figures in their outfits (the old picture had the game's own of both). The bar
  under the painting keeps GAME MENU from an earlier hover.
- `gear.png`: a click west (90,140), south-east (130,165), then (150,115) spread the party; a 76x88 crop at
  +100+74, 400%. Gerakis now wears the Fighter's dark leather (#326); before he looked bare.
- The Effects screen (245,186 from the inventory) shows the same new small figures; `effects-charges.png`
  was not retaken: it needs Armor on Cilla and this save's Cermak has Enlarge, Grease and Magic Missile
  memorised (a test cast of the first icon, 177,59, gave Cilla Enlarged; not saved).

Not retaken (the outfits' colour change is small at their size): the map pictures taken 2026-11-27 before
#305 and #326 (`magic-glint.gif`, `see-through.png`, `shadows.png`, `dust.png`, `rings.png`,
`default-party-armor.png`, the combat log's four, `whirlwind.gif`, `steady-pace.gif`) and the three Effects
pictures (`effects-charges.png`, `effects-weapons.png`, `new-spells-effects.png`), whose party column shows
the old small figures.

Also: the sequel's item icons in ITEMS.md were made again from the Loader's copy of `OBJEX.GFF`
(`ravager.write_objects` into a folder of links to the sequel, then `docicons.write_ravager` on it): 36 of
them change to the pictures #328 gave the sequel. `docicons.ravager_rows` now reads a picture in Shattered
Lands' form too (the swaps).

Water: no new area.
