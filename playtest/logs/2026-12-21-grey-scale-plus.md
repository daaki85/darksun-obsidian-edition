# 2026-12-21: Grey's Scale +2, both games

**Under test**: branch `claude/grey-scale-plus`. Grey's Scale's types (SL 54 arms, 24 legs) at scale's AC 1, the
pieces +2 (`dsloader/greyscale.py`), a saved game's pieces given the plus as it plays (`worldgear.mend_items`), and
the party transfer's pieces in Wake of the Ravager (the arms on the new type `ravager.GREY_ARMS_OWN`, 153).

**The data first** (no play): SEGOBJEX objects 2518 (arms, type 54) and 2531 (legs, type 24), both name 72
"Grey's Scale", value 27,000, plus 0, also on Arant (object 22). Stock types: AC 2 each, metal. The cluebook (p. 121)
says "Scale, +2 to AC"; the Campaign Setting's piecemeal table (original p. 72, revised the same) gives scale mail's
two arms 1 and two legs 1. Wake of the Ravager has no Grey's Scale (none in OBJEX, its cluebook says nothing);
ITEMS.BIN pairs 2518 with 819 (metal arm, type 2, AC 2) and 2531 with 824 (metal legs, type 63, AC 1).

## Shattered Lands (DOSBox 0.74, `loadsave.sh pens-after-arena`, autosave and quick save off)

1. Types in memory: 24 and 54 AC 1 (25 and 26, chain, 2 and 1 as before).
2. As an old save holds them: `setitem.py 25 rec=2af6...480000` and `setitem.py 24 rec=1df6...480000` (the stock
   records, plus 0) on Gerakis's worn leather arm and leg pieces. Within six seconds the dice log's pass had made
   both +2 (`carried.py Gerakis`: "Metal Grey's Scale +2", plus 2); `party.py`: Gerakis's AC 6 to 2.
3. Inventory (I): AC 2; right-click on the arm piece (66,70): "Metal Grey's Scale+2, AC BONUS:3"; the legs (173,128)
   the same. The name bar at the bottom shows "METAL GREY'S SCALE" (the game's hover name has no plus).

## The transfer (no play)

`pens-after-arena`'s SAVE01.SAV with items 25 and 24 made the pieces +2 (a scratch copy, SAVE 7 written back with
`icons.with_chunks`), then `python -m dsloader.ravtransfer SAVE /tmp/xfer/rav /tmp/playtest/inst /tmp/xfer/dos 0`
(a copy of the sequel with `__support/save`'s GFFs at its top, a copy of the dos folder): 2518 -> 22518 and 2531 ->
22531, the Loader's own; Gerakis's CHAR records type 153 and 63, plus 2. Before the new type the arms were type 2:
AC 2 + 2 = 4.

## Wake of the Ravager (`ravload.sh ravager-roost`, the transfer's RAVITEMS.GFF in dos/)

1. `ravsetitem.py 6 22518:2 5 22531:2` on Terrannus's worn arm and leg pieces (a test edit, never saved).
2. USE (22,17), inventory (75,171), Terrannus's portrait (25,69). The arm piece's box (65,69 right): first
   "Metal +2, AC BONUS:3" with no name (no dice log yet: names past 256 need it), then with `ravdice.py 100`
   attached "Metal Grey's Scale+2, AC BONUS:3"; the legs (172,125 right) the same.
3. `shot.sh` doesn't grab the sequel (it looks for SL's capture folder): `import -window` on the DOSBox window
   (640x480) did.

Pictures: project files `grey-scale-plus/` (sl-arms-box, sl-legs-box, ravager-arms-box, ravager-legs-box).
Water: no new area.
