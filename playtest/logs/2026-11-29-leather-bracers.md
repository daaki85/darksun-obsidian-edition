# Leather bracers become Bracers of Defense (2026-11-29)

Branch `claude/leather-bracers`. Under test: Shattered Lands' Kalzith wears and sells Bracers of Defense AC 8
at the DMG's price (6,000); the sequel's side checked from the Loader's built copy.

## Shattered Lands: Kalzith's AC 8 pair

- `loadsave.sh selling-junk-user`, window 320x240. Kalzith was stocked in that save (flags 763 and 776 set), so
  for the test his STOCKED flag (763) was cleared in memory (never saved): the dice log stocked him again
  within a few seconds, and his items in memory held a `game.BRACERS_TYPE` record, +2, that `icons.which`
  names "Bracers of Defense AC 8".
- `openshop.sh`: his shop shows the laced leather cuffs at **6000** (with Gerakis, CHA 14, leading).
- `gd.add_money(10000)` (a test edit, never saved), a click on them: **SOLD!**, money 10,085 to 4,085 (6,000
  exactly). Put on Gerakis's arms they swapped out his Leather Arm Armor (the arm slot is theirs).
- A save Kalzith already stocked keeps his gear as it was (no free flag for a second stocking: the Loader's
  flags run to 807): new games only.

## Wake of the Ravager (the built copy, not played)

`ravager.prepare` on the GOG files with Shattered Lands beside it, OBJEX2.GFF read back:

| Holder | Item | Type | Plus | Price |
|---|---|---|---|---|
| Armorer (152), Salesperson (154) | Bracers of Defense AC 8 (object 22736, its own picture) | 110 | 2 | 6000 |
| Fermin (160), Matthias (172), object 30007 | Bracers of Defense AC 4 | 110 | 6 | 18000 |
| Raenika (496), object 30008 | Bracers of Defense AC 2 | 110 | 8 | 24000 |
| the Runner (7), a Guard (125), VA Members (164, 167-170), object 825 | the leather Bracer, unchanged | 20 | 0 | 24 |

Type 110 is the mod's Bracers of Defense (no material, every class), which DSCLOG2's ARMOUR_TYPE and PROT_AC
already treat as bracers. A saved sequel game's Armorer and Salesperson get the AC 8 pair beside their leather
one (shopstock.SELLERS, 154 added). The docs' pictures (`docicons --ravager` on that copy) show the tiers.
No water noted: no new area reached.
