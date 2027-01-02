# Development: Wake of the Ravager's look, items and clocks

Back to [Development](DEVELOPMENT.md).

## Contents

- [Shattered Lands' screens and icons in Wake](#shattered-lands-screens-and-icons-in-wake)
- [Wake's figures and furniture redrawn](#wakes-figures-and-furniture-redrawn)
- [Wake's lost items and the names of its keys](#wakes-lost-items-and-the-names-of-its-keys)
- [Wake's deadlines on the game's clock](#wakes-deadlines-on-the-games-clock)

## Shattered Lands' screens and icons in Wake

`ravui.py` and `ravportraits.py`, Wake of the Ravager
([for players](RAVAGER.md#shattered-lands-look-in-the-sequel)). The Loader reads the player's Shattered Lands
`RESOURCE.GFF` and puts the matching artwork in Wake's `RESOURC2.GFF`. It fits painted or reduced faces into Wake's frames.

- **Pictures.** `PICTURES` pairs 45 BMPs by number. The drawings, sizes and frame counts agree.
  11000 and 20029 are left out because one side is cut away, and 13005 because Wake has an extra frame.
  Wake uses different drawings for 20125 to 20134 and larger frames or figures for 12000 and 20000 to 20013.
- **Icons.** `ICONS` maps 221 Wake numbers to drawings matched by size, frame count and colour in advance.
  Of these, 130 change number because Wake renumbered spells.
  Wake keeps MORE and the scroll buttons (12100 to 12102). The dimmed buttons left a lavender shadow on Wake's talk box.
- **Colour.** PAL 1000 is matched by least squared RGB distance among colours every region keeps, since the map supplies
  the palette. Zero (clear), 1 to 31 (cycling) and 240 to 248 (system colours) are not used. Panel 13004 is dithered to keep
  its shading when sixteen greys become seven. Recompiled can also use the original colours recorded by `owncolors`.
- **Order.** Each maker in `ravager.resources_fixed` reads the previous one's result. `ravui.made` skips missing
  pairs and anything already different from stock, preserving the mod's icons. Save buttons, menu labels and the pick
  pointer then use the artwork actually on screen. Without Shattered Lands or usable palettes there are no imports.
- **Talk.** A painted 32-pixel square or a reduced original goes inside each face's own border (48 by 46 overall).
  WIND 12500 is cut from 72 to 58 pixels high, and EBOX 12400 moves to x = 58. The program draws the frame at (8, 6).
  If the window, empty frame or any face fails its checks, `prepare` skips `small_portraits` for both scripts and
  program so large faces cannot spill out of a small window.
- **Shop.** The smaller frame is drawn at (252, 11). SELL moves to (255, 59) and MORE to (255, 159), but only if both are
  in their expected places. A button mismatch leaves WIND 13500 alone without cancelling the smaller portraits.
- **Options.** Clearing `sl_interface` (on by default) omits the imports and the Shattered Lands emblem next start.
  Wake's grey wash replaces the emblem. The small faces and shop layout stay unless `small_portraits` is skipped.
  The figure redraws stay too. See `tests/test_ravui.py` and `tests/test_ravportraits.py`.

## Wake's figures and furniture redrawn

`ravfigures.py`, Wake of the Ravager ([for players](RAVAGER.md#shattered-lands-look-in-the-sequel)).
The Loader applies the redraws in `ravager-figures.zip` to copies of the player's files. See the
[comparisons](DEVELOPMENT-GRAPHICS.md#wake-portrait-animation-and-furniture-comparisons) for the result.

- **Catalogue.** `manifest.json` lists changed and added chunks by file. OBJEX.GFF supplies ordinary pictures
  (BMP), combat pictures (CBMP) and animation scripts (SCMD). RESOURCE.GFF has the Tarrasque, its scene, the drakes
  and the Elderbrain encounter. RGN03A.GFF has the Mines 3 dining room's placement table (ETAB 58).
  The archive contains neither whole game files nor object records.
- **Other releases.** `_for` checks chunk keys. If even one replacement is missing, it declines that file's catalogue.
  Keys listed in `added` need no original. This check cannot distinguish different drawings with the same key.
- **New pictures.** Each manifest triple gives an object, its old picture and its new one. `object_chunks` changes
  only the word at OJFF +12, and only if the record is long enough and still points to the old picture.
- **Drawing offsets.** A shorter pile can disappear behind a wall. A vacated seat must line up with its occupied
  drawing. `OFFSET_MENDS` changes offsets at +2 and +4 together for each group to keep related drawings aligned.
  One missing, short or already redirected record, unexpected picture or offset, or failed artwork check cancels the group.
- **Map positions.** `region_chunks` takes the catalogue's ETAB if present, otherwise the player's. It changes y
  only for a matching object at the recorded x and y with zero height. This check is independent of the catalogue check.
- **At start.** The Loader rebuilds campfire 648 from the player's stones, keeping the foot line. It flattens the volcano floor
  drawings about their centres. Each needs its original SHA-256 and no replacement in the catalogue. The four pieces
  of the engraved disc must all pass to preserve the joins.
- **Buildings.** The BMPs in `BUILDING_PARTS` stay as they are. Lowering the steps, chimney base, flower box or part
  of Kalak's statue breaks the join with the wall or the next drawing.
- **To rebuild the archive**, run `python3 -m dsloader.ravfigures pack IMPORTED STOCK [SOURCE]` from `obsidian-edition`.
  Give SOURCE a description for the manifest. Use the output of Recompiled's `tools/proto/import_catalogue.py`
  and the unchanged game folder it used.
  Check the file counts, added keys, object moves and animation frames with `tests/test_ravfigures.py`.
  Inspect joins, floor contact and both states of furniture in play. Use `RAV_SKIP=figures` to compare the originals.

## Wake's lost items and the names of its keys

`ravgear.py`, `ravager.py` and `ravobjects.py`, Wake of the Ravager
([for players](ITEMS-RAVAGER.md#wake-of-the-ravagers-items)). The Loader puts unused items in reachable inventories.
It also gives keys names that identify them when several are in the same pack.

- **Finding the items.** An item counts as lost when no OBJEX.GFF holder has it and no script gives it by MAKE, GIVE, DROP or
  a random choice. A template in Limbo alone gives the party nothing. SSI's transfer alone supplied 685 and 688. The Loader brings
  Draketooth and Dag's Dagger across as themselves, leaving those two substitutes free to place.
- **Exclusions.** The other transfer substitutes are left out, and so are the Belt and Helms (836, 844 and 837) that a transferred
  party can already bring. The Helm +3 has its own route through `nest_helm` in the air drakes' nest.
- **Counting.** `OWN` maps 20 items and seven psionic bracelets to distinct object numbers. The three scale
  pieces count separately. `item_record` applies `ioun_record` to the second Ioun Stone (30012) so Tantris's stone gives
  WIS +1 instead of adding zero movement.
- **Placing.** Each item in `OWN` occurs once in `WHERE`. The holders are foes normally defeated, bodies on the route or accessible
  shops such as Notaku's. Allies, rescued prisoners and people who flee, such as Zorani, get none. The seven bracelets
  have individually chosen holders, including three mind flayers. The exclusions for the other items do not apply to them.
- **Older saves.** The Loader adds items to RDFF inventories in the object copy. People and bodies already made keep
  their inventories. Those first made later use the new records. With `new_items` on, `shopstock.py` can also add
  missing stock to listed sellers with room, including Notaku but excluding Sureshot. Skipping `new_items` or
  `mod_types`, or starting without Shattered Lands, leaves the placements out of the copy.
- **Room for names.** `KEY_NAMES` reuses fourteen unused lines of TEXT 1000. The game allocates the list by size,
  so a longer name fits. Each entry gives the expected text, replacement and object numbers. `KEYS` reverses this
  for seventeen objects, including three Triangular Keys and two halves.
- **Keeping the copies together.** If any expected line differs, the whole name edit is dropped. Without it,
  `prepare` adds `key_names` to the skip set. Otherwise `ravobjects.key_names` visits readable RDFF records,
  including carried items. `key_named` uses the negative object number to replace just the name index.
  Pass `key_names` in both skip sets for a control. See `tests/test_ravgear.py`, `tests/test_shopstock.py` and
  `tests/test_small_leftovers.py`.

## Wake's deadlines on the game's clock

`ravscripts.py`, Wake of the Ravager ([limits by difficulty](RAVAGER.md#the-volcano)). The volcano, escape and
earth temple used to count runs of a handler for creatures without orders. Idling spent time and DOSBox speed
changed the deadlines. The Loader rewrites the scripts to read game seconds from `CLOCK` (89h 29h).

- **Volcano and escape.** Saved long numbers 12 and 13 hold time spent and the limit. GPL 200 subtracts the last
  reading (18) from the clock. It adds only positive differences below `CLOCK_JUMP` (7,200 seconds), then always
  replaces 18. An eight-hour rest or a backwards jump therefore spends nothing. Resting at the temple fire ring
  still triggers the eruption through its own script.
- **Limits.** GPL 200 takes `VOLCANO_LIMITS` and GPL 188 takes `ESCAPE_LIMITS`, both in seconds from Easy to Hideous.
  The other core start allows one hour. The temple's master script leaves thirty minutes on the return.
- **Experience.** GPL 199 awards four points per second left across both stages. The first remainder (11) is added
  to the escape's (13 minus 12) before `TIME_BONUS` multiplies them.
- **Temple.** GPL 197 divides the clock by 3,600 and compares whole hours with saved long 19. It advances one hour
  per call until it has caught up, without the rumble while still behind. Up to 720 hours away count towards crafts
  and the verini's days. A zero reading in 19, a backwards clock or a larger gap sets 19 to the current hour instead.
- **Rest and work.** GPL 218 advances the clock eight hours and drops the separate craft deductions to avoid
  counting a rest twice. A working day costs four hours. Kell and Elovan take four hours each, Zydeko and Xarax
  eight to thirty-six. GPL 162 allows fifteen minutes to rescue Romila after the Lord Warrior's men fall.
- **Loading.** The same comparisons apply on load. An old countdown keeps its saved numbers without converting
  runs to seconds. Unlike 19, a zero in 18 gets no special treatment. A clock below two hours can therefore count
  from zero on the first call.
- **Control.** The detours and limits have individual skip names, including `volcano_game_clock` and
  `temple_hours_game_clock`. To compare with the original scripts, pass all `script_fix_names()` in `skip` as
  `test_game_clock_timers` does in `tests/test_ravager.py`.
