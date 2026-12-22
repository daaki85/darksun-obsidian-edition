# 2026-12-09: the carried items' names on Recompiled, and the worn things that crossed as keepsakes

**Under test.** The trailer thread's report: a Shattered Lands party taken into Wake of the Ravager the Loader's way
showed most of its items with no name on Recompiled (Drake Armor, Shimmer Armor, Drake Shield, Storm Ring, Iron
Necklace blank; "BONE" for the Draketooth), and a Drake Armor +1 whose wide item box had only its value and the
fallback blurb.

**Build.** Recompiled `main` at 235eeec (#175), its ds2o built here (`tools/build_mod.sh ... ravager`) from the mod
at 2244c4e; the mod's Loader on `claude/nameless-items-check` (from `obsidian-edition` at cac1bf0d) with DSCLOG2 from
2244c4e in `dos/` while playing on that build (the program refuses another helper). Both games from the private
repository (`setup_game.sh`, `setup_ravager.sh`).

**The save.** A copy of `saves/trap-user` with Lex carrying the trailer's nine: items 243, 244, 242, 241, 293, 2,
8, 21, 104 made objects 2270, 30013, 30014, 30016, 31010, 31012, 31011, 30002, 30017 (`setitem.py N obj=M` each,
then `qsave.py 9`): Hornblade, Drake Armor, Shimmer Armor, Drake Shield, Storm Ring, Iron Necklace, a Necklace,
Draketooth, the Belt of Might. Carried with `python -m dsloader.ravtransfer SAVQ09.SAV $WORK/ravx $WORK/inst
obsidian-edition/dos` into a copy of `$WORK/rav` (big files linked, the roster reset from `__support/save`), then
`ravager.prepare` and `widen_files` on it as the Loader does.

## The names: no fault

1. Recompiled, the copy started as the Loader starts it (`dsun --game COPY --build build/ds2o --cd .../dos`), the
   dice log attached (`ravdice.py`, `$WORK/rav.pid` the program's pid). `ravtail.py` and a read of DSCLOG2's
   ITEM_NAMES (its header's +196 at the tail's segment): every name the transfer made in its place (317 Draketooth
   to 323 Iron Necklace, 412 Belt of Might).
2. CREATE CHARACTERS, the party added, START GAME, "Lead on" (3), Lex's inventory in the opening fight: every item
   named in the hover bar ([with the dice log](files/2026-12-09-rec-carried-names-dice-log.png)).
3. The control: ITEM_NAMES written with zeros in memory and the same hovers: blank bars and "BONE" for the
   Draketooth, Hornblade, Necklace and Dragonsbane named (the game's own names), as the trailer saw
   ([without](files/2026-12-09-rec-carried-names-no-dice-log.png)); the names written back.
4. DOSBox (`RAV_LOADER=1 RAV_MENU=1 ravstart.sh COPY`, `ravdice.py`): every item named, the same.

So the names past the game's 256 are the dice log's to write, on Recompiled as in DOSBox; the trailer's run had
none attached. The Loader attaches it to the program itself (`ravlog.make`, `_write_item_names`).

## The worn things: a real gap, fixed

5. The made objects in `dos/RAVITEMS.GFF`: the Drake Armor (14013), Shimmer Armor (14014), Drake Shield (14016),
   Storm Ring (15010) and Iron Necklace (15012) all of type 9, the keepsake's (no slot). ITEMS.BIN pairs them with
   806, 807, 809, 31217 and 31219, objects the sequel's OBJEX.GFF lacks, so `ravitems.type_map` had no type for SL
   types 79, 82, 34, 76 and 86 (and 105, the Serpent Boots, 31220). The sequel's own of those kinds and powers are
   833 and 834 (type 32, leather chest armour), 835 (91, leather shield), 31205-31208 (45, rings), 31209 (70,
   necklace), 1603 (44, boots).
6. DOSBox before the fix: the Drake Armor's box `8000 / Drake Armor+1`, no other line. After it (`SL_WORN_TYPES`,
   the transfer run again: the earlier keepsakes made anew as `stale`): `Leather / Drake Armor+1 / AC BONUS:2`; the
   Shimmer Armor's `Leather / AC BONUS:4`, the Drake Shield's `Leather / AC BONUS:2`, the Iron Necklace's
   `Charges: 12` ([before and after](files/2026-12-09-rav-drake-armor-box-before-after.png)).
7. Worn: Lex (Fighter/Preserver, Spellarcher) is refused it ("CANNOT USE THIS ITEM": the class list is the same
   bytes as Shattered Lands' type 79's); given to Jenna (Ranger, by dropping it on her portrait), put on her chest
   in place of her Leather Armor: AC 3 to 2, the bar "LEATHER DRAKE ARMOR"
   ([picture](files/2026-12-09-rav-jenna-wears-drake-armor.png)).
8. Recompiled, the same copy, with the wide sheets (`DS_WIDE_SHEETS`, `DS_WIDE_ITEMS`, `widedice.py`): the
   creation screen's box as DOSBox's; in the game's wide inventory the Drake Armor's box reads Value 8000, Material
   Leather, AC bonus 2 and the drake blurb ([picture](files/2026-12-09-rec-wide-drake-armor-box.png)); the Drake
   Shield's and Shimmer Armor's the same rows, the Storm Ring's and Iron Necklace's Value and Charges with the
   ring's and necklace's blurbs.

**Left as it is.** The wide box's title for the Iron Necklace reads "28 IRON NECKLACE" (its power, 28, is the
record's +10h; DOSBox's small box has no number): not looked into. "- Shimmer Armor" is SSI's own name (Shattered
Lands' GPLDATA NAME list).

**Tools.** `ravclick_recomp.py` (new): ravclick.py's click by absolute moves inside the program's window, read back
from the game's pointer; ravclick.py's relative moves walked the X pointer out of the window in the creation
screen. On Recompiled, the ADD option of a slot's menu is at the slot + (45, 14) in game pixels, as in DOSBox, and
the ADD list's ADD button at (252, 47). In DOSBox, Escape with no item box up leaves the inventory, then the View
Character screen, for the title menu: close a box with one Escape only after checking it is up.
