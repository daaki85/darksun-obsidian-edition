# Leather bracers become Bracers of Defense (2026-11-29)

Branch `claude/leather-bracers`. Under test: Shattered Lands' Kalzith wears and sells Bracers of Defense AC 8
at the DMG's price (6,000); the sequel's side checked from the Loader's built copy, then played (the pair worn).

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

## Wake of the Ravager: the AC 8 pair worn (played)

The Armorer and the Salesperson are far from any save, so the shop's record was made by hand (a test edit,
never saved): `ravload.sh ravager-roost`, then Ar'Anda's item 1 and Thy'rokh's item 10 written as the shop's
(object -22736, price 6000, type 110, plus 2, name 263, pack cell 14:
`logs/files/2026-11-29-ravager-bracers-make.py ITEM CELL`). `ravdice.py` attached, so DSCLOG2 had the mod's names.

- **The item box**: 6000, "Bracers/Defns+2", "AC BONUS:2", the laced cuffs' picture. Without the dice log
  attached the name line is blank (DSCLOG2's ITEM_NAMES are written as the Loader attaches).

![The box](img/2026-11-29-ravager-bracers-box.png)

- **Ar'Anda (preserver/psionicist/thief)**: put on the ARM slot from the pack by hand (taken, no refusal).
  Leather armour on: AC 4 with and without the bracers. Leather off: AC 5 bare, **3** with the bracers.
- **Thy'rokh (fighter/druid)**: the arm slot refused them, "THRIKREEN CAN'T USE" (the game's own race rule for
  the arm slot). Made human for the test (`ravlevel.py set 2 40750 1 9,7,0 6,7,0`, never saved): AC 0 bare,
  **-2** with the bracers; with Ar'Anda's leather armour (given by holding it over his portrait) AC -1 with and
  without them.

So the pair is AC 8 (two better than bare), every class wears it, and armour turns it off, as in Shattered Lands.
Ended by killing DOSBox and the dice log by pid, unsaved.

**Opening a shop by probe didn't work here**: `ravprobe.py 24910098` (op 24h on -152, the Armorer) put the
command in Reyhan's talk, but the clicks on him ran his script's start (the part a fight runs: "You'll kindly
leave this inn"), not the talk: the eye's first press on him only put the orange ring under him, and the next
press ran from 0. Not chased: the hand-made record above did the job.

