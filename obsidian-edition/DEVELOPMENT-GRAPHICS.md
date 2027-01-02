# Development: graphics

*Part of the [development notes](DEVELOPMENT.md). For developers working on what the game draws: item icons, the party's
figures and their gear, shadows, dust, see-through figures, figures that move while they stand, and day and night with its
lights. Each section says where the patched game calls DSCLOG (DSCLOG2 in Wake of the Ravager), and what the Loader reads and
writes. The link under a heading is to the same thing on a player's page.*

*Figures disappearing in a busy area is a bug of the game's, so it is on
[the spells, items and people page](DEVELOPMENT-CONTENT.md#graphics-disappearing-in-a-busy-area).*

## Contents

- [Magic items' shine and item pictures](#magic-items-shine-and-item-pictures)
- [What the party wears](#what-the-party-wears)
- [Elves and half-elves](#elves-and-half-elves)
- [Shadows](#shadows)
- [Dust](#dust)
- [See-through figures](#see-through-figures)
- [Figures that move while they stand](#figures-that-move-while-they-stand)
- [Day and night, and lights](#day-and-night-and-lights)
- [Wake portrait, animation and furniture comparisons](#wake-portrait-animation-and-furniture-comparisons)
- [Shattered Lands icon colours and drawing credits](#shattered-lands-icon-colours-and-drawing-credits)
- [Wake item picture sources](#wake-item-picture-sources)
- [Legacy item substitutions in CHARTRAN](#legacy-item-substitutions-in-chartran)

## Magic items' shine and item pictures

How a magic item's icon shines in a shop and in the pack, and how the two games' item pictures are matched. For
players: [magic items' icons](FEATURES.md#magic-items-icons) and [icons and names](ITEMS.md#icons-and-names).

Both games animate a few colours of the palette by turning them round (*cycled* colours, in short *runs*). A pixel in such a
colour shimmers: that is all a glow is. The runs differ:

| | Green | Violet | Water's blue | Fire |
| --- | --- | --- | --- | --- |
| Shattered Lands | 1-5 | 6-10 | 11-15 | 240-248 |
| Wake of the Ravager | 11-15 | 6-10 | 1-5 and 24-31 | 16-23 |

`ravshine.sequel_colour` turns one game's into the other's. Shattered Lands' 16-31 are still greys, so its pictures can't be
copied as they are: El's Shield would flicker fire all over.

Where the pictures come from:

- **`namedicons.py`** has the mod's named weapons, shields and Bracers of Defense, drawn pixel by pixel (by Codex). Each character
  of a pattern is one pixel (`INK` has the shades), and `sprite` walks the marked edge in the same diagonal steps as
  `icons.glow`.
- **`itemart.py`** has the items with a picture for each game, `art/item-icons/sl/NAME.chunk` and `wr/NAME.chunk` (by Codex).
  `icons.py` gives a Shattered Lands item its own with `itemart.drawing`. An item taken into the sequel shows the `wr`
  picture (`itemart.sequel_pictures`), not the other one in the nearest colours. The sequel's gear with such a picture is in
  `ravgear.ART`.
- **`icons.py`** changes the game's pictures: `SHINE` lists the 33 that lay still or had too small a glint.
- **`ravshine.py`, `ravicons.py` and `ravglow.py`** do the same for the sequel's ([below](#the-sequels-item-pictures)).

### How much of an icon glows

A glow lights at most 15 in a hundred of an icon's drawn pixels, and at least four (`GLINT_SHARE`, `GLINT_LEAST`). The games' own
magic items were measured at 3 to 12 in a hundred, and a whole blade or head that glowed was too strong (Daaki's ask, 2026-11-30).

Every glow the Loader draws goes through `icons.glint`, so the limit holds in both games and for every builder (`icons.glow`,
`icons.shining`, `namedicons.sprite`, `ravicons.own`, `sequelicons.look`). One that asks for more gets sparks spread evenly along
the shape, by x + y, and the other pixels keep their colour. What the stock picture already cycles is left (the sequel's darts'
flights, the Flameblade). Tests: `tests/test_icons.py` (`test_glow_sparks`, and every Loader magic icon against its
`glint_budget`, with the game's files).

### Which colour an item shines in

- **A game's own picture keeps its colour.** An item both games have shines in Shattered Lands' colour in both; one that Shattered
  Lands has from the sequel keeps the sequel's (`icons.RAVAGER_SHINE`).
- **The mod's items are never in fire by default** (Daaki's ask, 2026-11-29: too many were). Each takes its story's colour: fire
  for the burning, the drakes' and gold. Without one it takes the colour the sequel gives its own of that kind, and failing that
  one of the four, spread among the kind's. The choices are in `icons.ICONS`, `icons.SHINE`, `ravgear.MAGIC` and
  `ravshine.SHINE`; [the list](#shattered-lands-icon-colours-and-drawing-credits).
- **The last ones without a shine** (`stillshine.py`) are the items nobody had drawn a glow for. Shattered Lands' are the spell
  scrolls, 15 fruits, six psionic rings and two Helms +1. The sequel's are the one-use scrolls, 15 fruits and a potion. Six of the
  areas' own items have it too (`areaitems.shining`). Scrolls shine blue at the ends of their rods, psionic rings violet, the
  rest in the colour nearest their own.
  - A picture that a plain item shows too isn't changed: the spell scrolls and the Helm +1 get copies (pictures 2970 and 2971).
  - Celgor's six scrolls have no record in the objects file, so `stillshine.CELGORS` names their objects.
  - An area's item shines only if it is magic, so the Old Metal Helm keeps its secret, though it is drawn as Grey's Scale's helm.
    Shattered Lands' ripple colours (224 to 239) don't count as a shine there, so a copy of the Living Cloak gets one too.
  - Doors, walls, traps and the Grappling hook stay still.

  Tests: `tests/test_stillshine.py`.

### A shop's magic items shine

The game turns its cycled colours only in the map's main loop. A shop, opened from a conversation, runs a loop of its own, so there the glow
stood still.

- **Shattered Lands.** The cycler is at 22F8h, its table at CS:6 (16 x 8 bytes, set up by the region's load at 1CECFh). The main
  loop calls it at 1A935h: DS:1194h is set by the timer every 8 ticks, then comes a far call to 22F8h:047Ch, then 1194h is cleared. The
  shop's loop is at 7DDE4h (while DS:11B2h is 1: a character's screen open), and as the pointer stands on some things it
  waits in the game's wait for an event (2531:083Ch). DSCLOG's `SHOP_LOOP` (7DE11h, the loop's "cmp word [11B2h],1") and
  `SHOP_SHINE` (2AFA6h, the wait's "or di,di / jz 084Fh") do as the main loop while 11B2h is 1, then the replaced test.
  `SHOP_LOOP` also stamps the BIOS tick in `shop_at` (header +1858), so S counts only on a shop's screen, and it shows the sell
  box for an S counted (`SELL_ASK`, [DEVELOPMENT-SCREENS](DEVELOPMENT-SCREENS.md#selling-plain-gear-s)).
- **Wake of the Ravager.** The cycler is at 2CFDCh and the map loop turns it at 1CF0Eh ("cmp byte [1424h],0 / jz / call far
  2796:047C / mov byte [1424h],0"). The shop's loop (88D52h, while byte [143Dh] is 1) and the game's wait (its test "or di,di / jz"
  at 2F7BEh) don't. DSCLOG2's SHOP_LOOP (site 82, already there for S) and SHOP_SHINE (site 163, `shop_shine`) call SHINE_TURN;
  the jump is made by moving the way back 4Ah, as the site's INT returns past its byte. The header's `shine_turns` (+1982) counts the
  turns.

Tests: `tests/test_ravshopshine.py`. Played: [log](../playtest/logs/2026-11-26-ravager-shine.md).

### The sequel's item pictures

The Loader's copy of OBJEX.GFF (`ravager.objects_fixed`) has its pictures changed in four steps, in this order. Each can be left
out for a control with `RAV_SKIP=STEP` (`playtest/ravstart.sh`). Saved games show the change too: icons are read from the copy.

1. **`pictureless_items`** and **`crystal_rod_picture`** (`ravobjects.OBJECT_MENDS`). Five items have a record and no OJFF, so a slot
   holding one looked empty: the Metal Dagger +1 and +2 (objects 731, 745), Darts +1 (732), the Net +1 (735) and the crystal rod
   (30046). Each gets a like object's OJFF; the first four have picture numbers of their own (3990 to 3993).
   [Played](../playtest/logs/2026-11-29-ravager-net.md).
2. **`item_shine`** (`ravshine.py`). Twelve magic items had fewer than three pixels in a run (eight had none). Every other pixel of their
   blade, metal or brightest shades is put in one: the water's blue for Dragonsbane and the Chatchka +1, as in Shattered Lands;
   green for the Toothed Club and the Boots; fire for the Amulet's gold; the water's blue-greys for the rest. An icon that another
   object shows too, as modified files may have it, is left alone.
3. **`item_icons`** (`ravicons.py`). The pictures that don't match Shattered Lands' are replaced, each its one item's (the One-use
   Scroll's 39). [Every verdict and the sheets](../reports/ravager-item-icons/README.md).
   - **62 swaps** (`SWAPS`, with step 1's three 65) take Shattered Lands' picture from the player's SEGOBJEX.GFF: body armour,
     boots, bracers, the plain bow and club, and so on. Each colour becomes the nearest stable one, and the cycled ones go to the run of
     the same colour. A magic item with fewer than three cycled pixels shines in the run its old picture had.
   - **11 redraws**, with the net 12, are the mod's own art in `dsloader/ravager-item-icons.txt`, in the sequel's palette numbers: Life
     Stealer, three pants, hats and sandals, the Stalker Cloak.
   - Darts +1 is made from the sequel alone (`ravicons.OWN`), so it and the redraws need no Shattered Lands.
4. **`shine_match`** (`ravglow.py`, its test with both games every paired item's colour). Magic items glow alike in both games:
   - The sequel's objects that Shattered Lands' magic items cross into are moved to Shattered Lands' colour (`ravshine.COLOUR`; the
     sequel's two blues count as one). Most are the sequel's items too, so they glow so wherever they are found.
   - Every other magic item of the sequel with a glint of one or two cycled pixels gets a whole one, in the same colour.

Two more parts of the match are in the transfer itself:

- `ravitems.picture` keeps the cycled colours cycled for the objects the transfer makes: what the sequel lacks, the mod's gear, the spell
  arrows.
- Where SSI's table turned a magic item into a plain or a different one, the Loader makes an object of its own
  (`ravtransfer.loader_pairs`, `PAIR_DROPS`), of the pair's type. The Helm of Contemplation, which ITEMS.BIN made a Brigandine
  chest piece, is the sequel's Helm of its power (837, `PAIR_FIXES`). The sequel's objects that such items used to become
  keep the colour given here, for parties that crossed earlier. [What SSI's table gave](#legacy-item-substitutions-in-chartran).

Tests: `tests/test_ravshine.py`, `tests/test_ravicons.py`, `tests/test_ravglow.py`, `tests/test_ravager.py`
(`test_pictureless_items`).

## What the party wears

([In the features page](FEATURES.md#what-the-party-wears).)

Much of the outfits' and paintings' art is Codex's ([which](OUTFITS.md#the-pictures-on-this-page)); this is the code that dresses
the figures.

The party's figures are objects 300 to 313 in `SEGOBJEX.GFF` (300 and the figure picked at character creation). The game draws a
figure's whole picture at every step, so gear can't be a layer of its own: the picture itself is drawn anew.

1. At the start the Loader's copy of the file (see [Icons and names](ITEMS.md#icons-and-names)) gives each figure its own walking and
   fighting pictures. They are the game's with room round them for gear, frame by frame, as much as the longest weapon needs there
   (`partyweapons.room`), and free space after each in the file.
2. While the game runs and someone's worn items change, `spritegear.py` draws their pictures anew. `spriteparts.py` finds the head,
   hair, hands and the rest in each frame.
3. `sprites.py` writes them into the copy ([how](#a-picture-changed-while-the-game-runs)) and empties the figure's slot on the map. The
   game draws the new pictures at once, in a few thousandths of a second.

When the Loader writes its copy anew (the next start, or a copy with more room), `Dresser._check_copy` forgets what it had shown and
built for the old one. Otherwise plain pictures chosen to fit the old copy's room would be kept and the outfit never drawn
(`tests/test_sprites.py`).

### A picture changed while the game runs

The game may be loading the very picture the Loader changes. To load one (DSUN.EXE 25FA6h, the sequel's 2A568h) it takes the
next free slot of its picture table (16 bytes: the number, the length at +2) and

1. makes the slot's length 0;
2. reads the picture's place and length in the file's index (29FABh, 2E7A5h: 8 bytes in one read), and puts the length in the slot;
3. makes room for that much (265FDh, 2AC02h);
4. reads the place and length **again** (29EA4h, 2E69Bh), and the picture there, as long as they say now.

So a longer picture that comes between 2 and 4 is read past the end of its room, and the slot has the old length: later the game keeps
only that much of it, and the drawing never finds the picture's end (#1710). No order of writing, and no wait between two writes, helps.

- **`gff.CopyIndex.write`** never writes over a picture the index names. The new one goes whole into another place, then the index's 8
  bytes are changed in one write. A reader stopped anywhere between the index and the picture finds the one it was told of. The places
  are at the end of the file, past its table of contents, each as big as the picture's room, with 12 bytes before it (`PLACE`) by
  which a Loader started again knows that room. A place is used again once it was left 5 seconds ago (`REST`) and another since: about three
  for each picture changed, some 300 KB for a party. The next start makes the copy anew.
- **`loadgate.LoadGate`** makes that last change with the game held still, and only if its table shows that it isn't between 1 and 4 with
  this picture: the picture is in the table already, or the free slot's length is another picture's. A free slot of length
  0 is given a mark that step 1 or 2 takes away; if it is still there after 0.2 seconds of the game running (the BIOS timer, or the game's own
  clock, 96 a second), no load was under way. Till then the dressers keep the outfit for their next pass, a quarter of a second later.

One case is left: the free slot, from an earlier area, holds just this picture's old length, has done for 0.2 seconds, and the game
begins to load the picture in the thousandth of a second in which the Loader looks. `tests/test_loadgate.py` runs both games' own loaders with the
write tried all through a load.

### The weapons in the hand

`partyweapons.py` draws them, from the drawings in `party-weapons.txt`. The games' own
armed people stand and strike in the party's poses, nearly to the pixel, so the party's weapons are
lifted from theirs, frame by frame: the sword of picture 246, the axe of 239, the club of 1742, the staff
of 1179, the gythka of the thri-kreen 2331. The kinds nobody carries (the mace, the pick, the polearm, the
sequel's) have their heads on those hafts. Each drawing is a grid of shades round the fist, the wood apart
from the blade or head, with what passes behind the body marked, and `paint_of` gives the shades their
material's colours; a magic weapon's light ones shimmer. Bone is as pale as the desert's sand, so `_edged`
keeps a bone blade light and unbroken from hand to tip, with bone's own dark shade along its lower right side and
on the handle. The half-giants' and the thri-kreen's swords are drawn solid, two pixels wide and a great sword three,
with one light edge and one grey: a one-pixel blade of the people's kind made larger breaks up into dashes.
Cahulaks hang low from the fists while walking. Rules a change here must keep:

- A weapon is held walking as well as fighting, in the hand the games' people use: the one to the right of
  the picture (`LEFT_HANDED` lists the poses where that is the figure's left). The other hand has the shield
  (`spriteshields.py`), the torch or a second weapon.
- **No weapon floats.** The stock swords' handles are a thin grey that goes unseen on the desert's ground, and most
  races' hands are smaller than the human man's (picture 246's body), so a fist placed at the fingertips leaves the
  bright blade in the air. What shows of a weapon has to touch the body in the finished picture, on every figure:
  `test_no_weapon_floats`. Judge a change on tan ground, not on white or black.
- **The arm on a shaft stays whole**, shoulder to fingers. The shaft goes behind the arm and through the closed hand, and
  shows above and below it; drawn over the elbow or the wrist, it leaves the hand loose in the air. The text file's
  "arms" lines trace that arm on every body in every pose: `draw` moves a long shaft into the hand and keeps it off the arm
  (`test_the_arm_on_a_shaft_is_whole`). [The people met](DEVELOPMENT-CONTENT.md#the-games-peoples-gear) follow the same rule.
- **A weapon looks the same in every step of the walk.** Toward the viewer and away, people and half-giants carry it one
  way (`TOWARD`, `AWAY`): a long one upright at one height over the ground however the hand swings (the text file's
  "slide" lines), any other in the swinging hand. Lifted from a picture of its own in each step, a staff hopped by up to six rows, and
  a sword was whole in one step and a dot or nothing in the next, as the game's own swordsman still has it. In the side walk's second
  step the half-giants' near arm is held out where the people's is back at the hip (`GIANTS_AS_NEXT`).
  Tests: `test_a_long_weapon_keeps_its_height`, `test_a_weapon_shows_in_every_step`,
  `test_the_half_giants_carry_theirs_in_the_forward_hand`. Look at every new drawing as a loop, not only frame by frame.
- **Each frame's room is fixed** (the text file's "room" lines), whatever is held: the games put a figure on
  its square by the frame's size (Shattered Lands the middle of its bottom edge, Wake of the Ravager the
  script's bytes 5 and 6, which `ravdress.standing` sets), so a frame that grew with its weapon would shift
  the figure as its gear changes.
- **Frame 0 is the small figure** of the inventory's party column and the creation screen, in a box 32 rows
  high that cuts a taller one's feet off. It keeps the rows above that the box has (the "small" lines), the half-giants, taller
  than the box, two. The figure standing toward the viewer has
  a frame of its own, the sixteenth (`STANDING`), which the party's script shows instead
  (`sprites.standing_script`).
- A save made with pictures of other sizes has its party standing by those: `sprites.stood_right` puts each
  where its next step would, outside fights.
- `sprites.padding` pads a drawing by 10 and whole twelves, so that the weave of cloth and the sparkle of
  magic, counted from the drawing's corner, stay where they were.

The wider pictures don't slow the walk in either game: measured with the longest weapon's room on four
members. The [DOSBox checks](../playtest/logs/2026-12-23-weapons-in-hand.md).

**Shooting and throwing.** Both games use the same fitted equipment for a party in class outfits, before Wake converts the palette.
`spriterelease.py` replaces the bow in the three shooting frames (9 to 11) for a javelin, dart, chatkcha, sling or staff sling; real bows
keep their original pictures. Its grip table uses the outfit layer, the two half-elf layers too. In the sequel the ordinary javelin
(type 59) also needs a close attack: `ravdress.Sources.pictures` supplies it to the combat drawing only if neither hand has gear, and
leaves the inventory alone.

### Bare skin

Bare skin under an outfit (the Gladiator's arms and chest, #1226) is drawn by `spriteskin.py`.
`spritegear` tags every skin pixel of the undressed figure with a `spriteskin.Skin`. The tag keeps the
old colour index for fitting gear and carries the new shade: the stroke and dark contour of the race's
own party model (`DARK`, the deep folds under L* 25). A bare Gladiator so looks like that race's default
figure. `sprites.py` writes the Shattered Lands shade and `ravdress.py` the sequel's (tan flesh in
Tyr); a weapon painted in the same colour replaces the tag. The half-giants keep their own skin, and
the halfling man keeps his. `tests/test_spriteskin.py`; the measurements and DOSBox comparison are in
the [play log](../playtest/logs/2026-12-21-skin.md).

### Outfits repaired by the pixel

`outfitrepairs.py` mends the class outfits after their layers are read:

- `SPOTS` is for every outfit of a figure: the game's own white dots, holes.
- `PATCHES` is for the outfits named: a piece one pose left out, a loose scrap. A patch joins its region, so armour covers it like the
  cloth round it. One marked `CLOTH` joins the outfit's own cape or hood, which a worn cloak dyes.

Points are in the game's own picture; `Frame.corner` says where that picture begins on the layer's wider image. An outfit's image and its
dye may be wider and taller than its masks, for a cape that reaches further than the body. To see one picture of an outfit in the running
game, use `playtest/outfitpose.py` ([play log](../playtest/logs/2026-12-22-outfit-pixels.md)).

When you draw a patch:

- Give it the light of the body under it and an uneven edge, and look at it in both games' colours.
- Wake of the Ravager shows 53 to 56 as teal and 188 and 189 as leaf green, so a fold needs 53 between them.
  (`ravdress.Colours.CLOTH` gives 53 to 56 four teals from dark to light: by distance alone 55 and 56 were one colour.)
- Where a figure of the game's own wears the garment on that body, recolour it rather than draw one.

**The Druids' cape**, in the outfit archives, comes from two such figures: the caped old man (pictures 2123 and 2124), who stands on the
human man's body, and the human woman's own green cape (2099 and 2100), which the two women keep from the side and from behind. To put the
old man's cape on another body, the human man's plain picture (2095 and 2096) was bent, pixel by pixel, until it lay on that body in the
same pose, the wristbands matched first; the same bend then carried the cape.

- Each of its colours became the green of about the same light, up to the palest.
- Each figure keeps the cloth it had over and under the cape: the human man's leafy collar lies on it, and the Mul's tunic leaves one
  shoulder bare.
- Its folds are the outfit's `cloak`, so a worn cloak dyes them; the black lining (254) is not dyed.
- A worn belt lies under it (the archive's `-belt` layers leave the cape out).

### Where a new picture goes in the game's memory

The game keeps every picture it loads in a table of 300 slots and a store of 741,376 bytes (1,789,952 with the mod). For each picture
number it hasn't got it appends a slot, and room after the last, and it gives neither back until an area loads. So the Loader puts each
new picture where the game already keeps one (`Dresser._in_store`). It finds a picture by its number, as the game does, and takes the
first of these that it can:

1. a slot it took out earlier that holds exactly this picture (an outfit changed back): the slot is given the number back;
2. the picture's own slot, when it isn't in memory (the inventory open lets every picture go): the new picture is written into the
   store at its place;
3. the smallest slot taken out earlier, not in memory, with room for it: it gets the picture and the number;
4. a new slot, into which the game loads the picture, only while the store and the table keep room for it and for the game's own
   (64 KB and 24 slots, `_room_for`).

If none will do, the figure stays as it was until the next area. A slot taken out of the table only has its number changed: the
game frees its memory itself, as any it no longer draws.

- **Finding the store** (`sprites.Store`). It is a handle of the game's paged memory manager whose pages are in XMS: the handle at
  DS:4C33h, the handle table at DS:47FAh, the page directory at DS:42D2h, backend 0's XMS move at 1187:04B0h. In DOSBox the XMS
  block is ordinary memory above 1 MB, found by an in-memory picture's bytes. Where the store isn't found (another memory backend,
  Dark Sun Recompiled), each new outfit takes a new slot, under the same room check.
- **Never write a picture that is in memory**, for the game moves it when it makes room, nor a slot's length, which is the memory the
  game frees with it. DOSBox is held still for the writes.
- DSCLOG then draws the view again (see [Shadows](#shadows)), so the shadows show the new outfit too. A picture the game loads later (in a
  fight, in another area) comes dressed, from the file.

### Colours that no area changes

Every pixel the outfits and the gear add is drawn in a palette entry no area
changes (`spritegear.steadied`, the last step of `Pictures.build`). The class
outfits were drawn and approved in the portraits' palette (GPLDATA's PAL 1), but
each area's palette (PAL 1-45) has its own entries 80-127 and 223-239, and a few
change 19, 21 and 29: drawn as they were, the outfits' browns turned grey, their
plums magenta and their teal red in the desert, and their pinks dark red in the
slave pens. So each such pixel becomes the nearest entry of 16-79 and 128-222
outside those (`STEADY`) in the portraits' palette; the game's own pixels keep
theirs (its figures use only 29 of them), and the colours the game cycles (0-15
and 240-248, the magic glows) are left as they are.

**Two members of one figure.** The copy also has a spare pair of pictures for each party place.
Each thing on the map names the picture it is drawn with and the slot in the
game's picture table it is drawn from; for a second member of the same figure
the Loader names their spare there and empties the slot, and the game loads
the picture and fills it.

### The creation screen, the small figures and the paintings

**The creation screen's figure** is drawn in the outfit of the class chosen
(`dsloader/creationfigure.py`). At start-up the game reads frame 0 of each
creation figure's walking picture (from the Loader's copy) into a handle of
its own (DS:4C2Fh, entries listed at DS:543Dh), and draws the figure from
there. The Loader writes the figure's entry anew, in the class's outfit or
plain with no class, moving the entries after it along. DSCLOG asks for it
and draws the figure again when the class or the figure changes (`FIG_WAIT`,
after every click on the screen), and when the screen opens: the game gives
a new character its class only after it first draws the figure.

**Each party member's small figure** (the inventory's party column) is drawn by a
routine of the game's (67964h) from the same handle's entry for the figure
(20h + the figure). That is read once at start-up, so it would keep the game's own clothes
and show two members of one figure the same. DSCLOG's `SMALL_FIGURE` hooks
the line that picks the entry: with the creature one of the party's (0-3), it
asks instead for the walking picture the Loader names for that member in
`SMALL_PICS` (+1893, `Dresser.write_small`: their figure's pair, or their
place's spare, once dressed), and `INVENTORY_LOAD` reads it from the Loader's
SEGOBJEX copy with the game's own chunk reader; the routine draws its frame 0,
so the small figure is the member's map figure, standing, in their class
outfit and what they wear. A 0 there (no Loader, not dressed yet, the creation
screen) or a failed read draws the handle's entry as before.

**The inventory's full-length painting** is dressed too (`dsloader/inventoryart.py`). Each figure's painting for each class combination is a
layer in `dsloader/inventory-garments.zip` (`{figure}/body{classes}`), laid over the game's stock painting from the player's RESOURCE.GFF. It
goes into the Loader's copy as a picture of its own (`inventoryart.picture_id`: `FIRST` + the figure x 256 + a bit for each class).

- In Shattered Lands, DSCLOG's `CREATION_PORTRAIT` shows the creation screen the painting for the classes being picked, and the inventory
  the selected member's (`INVENTORY_FIGURE`). `INVENTORY_LOAD` reads both from the copy.
- In Wake of the Ravager, DSCLOG2's `INV_FIGURE` and `INV_LOAD` read the same pictures (`inventoryart.rav_chunks`) in the sequel's stable
  colours. A painting takes the nearest by plain RGB distance (`ravitems.picture`), a map figure the nearest in Lab
  (`ravdress.Colours`), so one Shattered Lands colour can come out differently: the gold 181 is red-orange (178) in a painting and tan
  (205) on the map.
- With no class picked, the sequel's creation screen asks for the class-less key (`CR_KEY`): Shattered Lands' stock painting of the
  figure, as Shattered Lands shows. The thri-kreen's is its one painting in both games (`inventoryart.KREEN`), or the picture would
  change pose as a class was picked or dropped.

## Elves and half-elves

([In the features page](FEATURES.md#elves-and-half-elves).)

Elves (objects 304 and 305) get pointed ears (`dsloader/figures.py`): 2
pixels wide and 3 rows tall, a salmon inside, a rose rim and tip. Their place
is read from each frame's parts (beside the head, two rows above the eyes from
the front; at the eyes from behind; behind the face from the side), or set by
hand for the poses whose parts can't be read (`EAR_PLAN`: lunges, the bow,
hit, dead). They are drawn after the gear, only on pixels the gear left as
they were, so a shield or a weapon in front hides them.

Half-elves (objects 306 and 307) name the human pictures, as 300 and 301 do.
The Loader's copy of the file gives them figures of their own instead
(`figures.py`), made each time from the game's pictures:

- **The man** (`HalfElfMan`) is the elf man's figure, a column wider below
  the neck. Each part of him (hair, jerkin, sleeves, trousers, boots) has its
  colours spread by brightness over a ramp of the party's palette, so it needs
  the palette, read from `GPLDATA.GFF`. He also gets dark eyes, a linen V at
  the neck, a belt with a buckle, hair cut at the nape and small ears.
- **The woman** (`HalfElfWoman`) is the human woman in her colours
  (`halfelf.recolour`), a column slimmer below the neck. Her long hair is cut
  away and put up in a bun, with her neck and cloak drawn where it hung, and
  she gets the elves' ears. Her fight poses are set by hand (`WOMAN_FIGHTS`).

Gear is drawn on them by what their own colours can't tell `spritegear`
(`spritegear.Own`, made by `figures.own`):

- the parts of the game's frame they were made from (head, hair, shoulders,
  hands, feet), moved by the column added or taken out, since their hair and
  wristbands are no longer in the colours `spriteparts` finds them by;
- that frame itself: its wristbands place a shield in a fight, and a worn
  cloak is fitted on it before it is carried over to the man (fitted to him, a
  column broader, it would swing past his arms);
- the man's clothes: the ramps of his jerkin, shirt, trousers and boots, and
  where in each frame he wears them, so armour recolours them there;
- the woman's purple cloak: a worn cloak recolours it, shaded as the green at
  the same place in the human woman's frame, but not her purple wristbands,
  and a belt isn't drawn over it from behind.

If the palette or the pictures they are made from are missing, or making them
fails, a half-elf is the human figure recoloured (`halfelf.py`), as before (the
switch, `elf_looks`, went after 2.18 and with it `sprites.Pictures`' LOOKS: [the
switches always on](DEVELOPMENT-RULES.md#the-switches-always-on)). A spare is drawn as the figure
it stands for.

Cilla, in the game's own party, is an elf with the half-elf woman's figure (7)
in her record (object 32003's RDFF, its word +22h, the creature's +18h), and
her object (OJFF 32003) names the human woman's picture. In the Loader's copy
of SEGOBJEX she has the elf woman's figure (5) and picture (the game's, which
the Loader then swaps for its own as for anyone). In a game begun without the
copy, the Loader writes the figure into the running game's creature table, and
the game draws her as an elf from its next area or load
(`defaultparty.figure_chunks`, `defaultparty.elf_figure`), both only with the
`cilla_elf` setting on (always, now).

## Shadows

([In the features page](FEATURES.md#shadows).)

The Loader's copy of `DSUN.EXE` (see [How the dice log
works](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works)) calls DSCLOG when the game draws the floor of
the view or of a rectangle of it. DSCLOG then lays each casting figure's current
picture, flattened and stretched, onto the floor just drawn, darkening each
pixel to the closest clearly darker colour of the area's palette (a table it
makes from the palette when the Loader asks: after each area change, once its
fade-in is over, and now and then; the colours the game cycles, for water and
fire, are never picked as darker ones). The rectangles the game draws again when
a figure moves are widened by the length of a shadow, so none is left behind.

**The feet.** A shadow starts at the figure's feet: the lowest row its frame draws anything on (`FEET_ROW`,
in `dos/shared_routines.inc`, the frame's last listed row; DSCLOG runs it from its tail, `FEET_FAR`), not the
frame's bottom edge. Wake of the Ravager's redrawn figures have clear margins round their frames (10 rows under
the party's, up to 22 under the big creatures'): from the frame's edge their shadows would fall that far
below them, the figures seeming to float as they walked. DSCLOG2's `FIG_OF` and `FIG_RECORD` do the same.

**Big figures** (2026-11-28). A kept frame holds at most `SC_RUNS` runs (64 here, 48 in the sequel); a big
creature's frame has more (up to 108 in Shattered Lands, 129 in the sequel), and the runs were kept in
order from the top, so the part by the feet was the part lost and the shadow of a big figure whose picture
was out of memory floated above the ground. Past `SC_RUNS` the kept runs now go round again over the first
(`SC_PUT`; the sequel's `FIG_RECORD`), keeping those nearest the feet. In the sequel, frames up to 255 wide
cast a shadow (128 before: the Tarrasque's widest cast none), and the planar pictures of its biggest
creatures, the drakes and the Tarrasque, cast one too (`PLANAR FIGURES` in `dsclog2.asm`: such a frame is
unpacked as the game draws it, its feet found and its runs kept, and the floor pass casts from what was
kept). A creature drawn as two map things casts from both: the Tarrasque's front half (picture 11002)
is a thing of its own, not a creature, whose map record's +23h names the thing it is part of (the back
half, the creature); `FIG_ALIVE` asks after that one.

**Pictures out of memory.** The shadow is traced from the figure's picture in the game's picture cache. In a big fight (the arena, ten
monsters) the game lets go of most pictures between drawings: in one save there every figure but one had its picture out of memory as the
floor was drawn.

- **Never have the game load a missing picture** (1DF3:2A3Ah) in the middle of drawing the floor: it can push out or move another that the
  game is about to draw. A freeze report of 2026-10-21 shows where that leads: a figure's picture unpacked from garbage, the row
  decoder (0980:709Ch, into a 5,408-byte buffer at 0980:11BCh) never meeting its row's end and copying over the code after it, and the
  game's data segment overwritten by its stack.
- **DSCLOG keeps each frame's shadow as it draws it** (`SC_START`, `SC_PUT`, `SC_END`): the runs that cast one, three bytes each, at most
  64, under the picture's number from the cache slot's `+6` and the frame. They are in 80 slots of 208 bytes in the far block (`SC_SEG`, at
  `FAR_SC`: see [the far block](DEVELOPMENT-INTERNALS.md#the-far-block)), the oldest given up first. A figure whose picture is out casts
  its frame's kept shadow, or another frame's of the same picture (`SC_FIND`). In the arena 74 slots filled in a few rounds.
- **Who casts none** (`shadow_of`): a figure whose picture was never in memory at a floor drawing (it gets its shadow a frame later, when
  the game has loaded it to draw the figure), one the game leaves undrawn (its map thing's 80h bit), and one with no picture at all (FFFFh in
  its cache place).

The Loader keeps DSCLOG's list of who casts a shadow (`dsloader/shadows.py`) and has DSCLOG draw the view again when it changes, from the
game's main loop, as centring the view does. Don't mark the figures changed instead, as the game's own code does to draw one again: that can
set one in a fight walking again.

The list can be up to half a second old, so as it draws DSCLOG also checks the creature's status (`SHADOW_GONE`: the things table,
then the creature's `+1Ch`) and gives a dying (4) or dead (5) one no shadow.

**In Wake of the Ravager** (DSCLOG2's FIGURE SHADOWS, `dos/dsclog2.asm`) the shadows are the same, with these differences:

- **Where they are drawn**: in the floor pass that the walls' shadows already hook (sites 40 and 41 at 2B81Ch and 2B97Fh, FLOOR_POST), after
  the walls' and before the squares and rings, through the walls' DARK (WS_DARKEN, WS_FLUSH).
- **Who casts one**: DSCLOG2 picks them itself, with no table from the Loader. It goes through the draw list (DS:67B7h far, DS:264Eh
  entries of 8 bytes, as Shattered Lands') for each creature in the things table (load + 3F49h:0C33h, 3 bytes) whose status (+14h of its
  31h-byte record, DS:19C9h far) is not dying 4, dead 7 or gone 8. So a creature's death takes its shadow off at the next drawing.
- **The records**: the map thing is 25h bytes at DS:67BBh, its picture's slot at +10h and the frame at +12h (Shattered Lands' are at +0Fh and
  +11h); the placed entry's y less a word at +8 (there a byte). The picture cache's slot is as Shattered Lands' (+6 the number, +0Ah the
  picture, +0Eh bit 2 in memory), at load + 42A2h:0CA8h.
- **Which pictures**: the figures are runs as Shattered Lands' (every picture of 8 frames or more in OBJEX.GFF) or planar "PLNR" ones, as
  **Big figures** above has it. The "PLAN" ones cast none.
- **Kept shadows**: the sequel lets a picture go as soon as it wants the room (the slot's +0Eh bit 2 cleared), and in Tyr's street the
  leader's was out at nearly every floor drawing. So each living creature's frame is kept where its picture is sure to be in memory: as
  the thing drawer (2A28Fh) calls the picture routine for it (`call far 1D40:3BEC` at 2A347h; site 162, FIG_KEEP, on its first three bytes,
  makes the call itself and leaves the segment word for the load's relocation). There are 64 slots of 152 bytes in the far block
  (`FAR_SC`, 9,728 bytes: in the HMA in a GOG start). Each has the picture's key (the slot's number, +0, and the low word of its place
  in the store, +6), the frame, its width and bottom row, and up to 48 casting runs (how far up, x, pixels).
- **The redrawn rectangles** reach further right and down: that of what moved at its first push (2868Ch, "push word [bp+8] / push di", its
  rectangle at [BP-0Ch] to [BP-12h]: site 160, FIG_WIDE_ALL) and the other at 21E0:128C (2828Ch: site 161, FIG_WIDE).

The header's counters, which `playtest/ravfig.py` reads:

| Field | At | What it is |
| --- | --- | --- |
| `fig_shadows` | +1960 | 1 when on |
| `fig_passes`, `fig_drawn`, `fig_wides` | +1962, +1964, +1966 | passes, shadows drawn, rectangles widened |
| `fig_kept`, `fig_from_kept` | +1968, +1970 | frames kept, shadows cast from a kept one |
| `fig_other` | +1978 | cast from another frame of the picture |
| `fig_missed` | +1980 | none: the picture out and nothing of it kept |

A copy without the three sites (`RAV_SKIP=fig_wide_all,fig_wide,fig_keep`) draws no shadows: the control.
[Played](../playtest/logs/2026-11-26-ravager-figure-shadows.md). Tests: `tests/test_ravshadows.py`.

**On Dark Sun Recompiled** shade, dust and see-through figures are shown in full colour ([its
notes](https://github.com/daaki85/darksun-recompiled/blob/main/docs/SHATTERED-LANDS-WIDE.md#soft-shade-dust-and-see-through-figures)).
It knows them by how they are drawn: a dot read and written in place, one plane at a time, with DS:BX on DARK (`SPANS_FLUSH`, `WS_FLUSH`), FS
the far block and ES:BP the dot (`PUFF_DRAW`), or BL the colour under and BH the figure's (`GHOST_DRAW`, whose arguments it reads at [BP+6] on).
Change one of these and `soft_mark` or `see_through_dot` there needs the same change, or that effect falls back to the nearest of the 256.

## Dust

([In the features page](FEATURES.md#dust).)

DSCLOG notes, each time round the game's main loop, how far each figure that casts a shadow has walked. Every 6 pixels it raises a puff
a little behind and to one side of its feet, the feet in turn.

- **How many.** It keeps 24 puffs, each living a second (18 ticks of the clock). While the oldest is still in its life no puff is raised and
  every walker's step grows by a pixel; it shrinks back (to 6) with each puff raised (`PUFF_RAISE`, `d_step`). So a game that walks
  fast (Dark Sun Recompiled, a fast CPU in DOSBox) raises fewer puffs, from all its walkers alike. Taking over the oldest instead
  cuts each puff short before it spreads and fades, and leaves rows of pale dashes behind the party.
- **How they are drawn.** On the floor after the shadows, lightening it through a table of each colour's lighter one, which the Loader makes
  from the area's palette (`dsloader/dust.py`). Only warm, middling colours (sand, dirt) have a lighter one, so stone, water and the
  figures take none. Each puff is dithered thinner toward its edge and as it fades, by a pattern fixed to the map, so it looks the
  same however much of it the game draws again.
- **When.** While anyone walks, the rectangle the game draws again round what moved is made to take the puffs in. Once everyone stands,
  DSCLOG has the view drawn again a few times a second until the last puff is gone.

**In Wake of the Ravager** DSCLOG2's DUST (`dos/dsclog2.asm`) is the same code (DUST_TICK, DUST_NUDGE, DUST_UNION, DUST_PASS, PUFF_DRAW,
DUST_BUILD), on what the figures' shadows use:

- The walkers are the draw list's living creatures (FIG_ALIVE, no table of the Loader's) and the feet the list's entries.
- DUST_TICK runs in the main loop's PROBE_SCROLL. The puffs are drawn after the figures' shadows in the walls' floor pass (DUST_FLOOR), and
  DUST_UNION widens the rectangle of what moved at site 160 (FIG_WIDE_ALL).
- The far block holds the puffs (`FAR_PUFFS`), the dither table (`FAR_DUST`, 2,688 bytes) and each thing's last place and walk
  (`FAR_LAST_X`, `FAR_LAST_Y`, `FAR_WALKED`).
- LIGHT is the squares' (header +1926), made by the Loader from the palette whenever DSCLOG2 reads it again (`ravlog._dust_pass`), which then
  sets `dust_on` (+1972; `dust_puffs` +1974 counts the puffs, `dust_sig` +1976 marks a helper that has DUST).
- **The sequel's dirt is darker than Shattered Lands' sand** (Tyr's 56,44,28 to 85,73,52 of 255), so `dust.light_table` takes it with a
  least value of 0.2 (`ravlog.DUST_LEAST`; Shattered Lands' 0.4) and a step of 0.2 toward white (`DUST_LIGHTER`; there 0.45, which
  gave near-white puffs here). The squares' LIGHT is made the same way.

`RAV_NO_DUST=1` (`playtest/ravdice.py`) clears `dust_on`: the control. [Played](../playtest/logs/2026-11-26-ravager-dust.md). Tests:
`tests/test_ravshadows.py` (DustTests), `tests/test_dust.py`.

## See-through figures

([In the features page](FEATURES.md#see-through-figures).)

The game draws each thing on the map through one call, `call far 1A0A:3180` in its routine
at 25E0Ch (25EBEh; DI the thing, the call's arguments the page, x, y, mirrored, the picture and
the frame). Gamepatch's `ghost` puts DSCLOG's `INT 80h` (`PROBE_GHOST`) over it. A thing that is
neither a hidden party member (its `STEALTH` bit, which `PROBE_STEALTH` clears at the attack) nor
marked in `GHOST_TAB` goes on to the game's routine as ever. A see-through one DSCLOG draws itself
(`GHOST_DRAW`):
- it decodes the frame's runs, each pixel mapped to one of 32 colours (`REP`), into a buffer, and
  notes each run within the page (the page's bounds and memory found as the shadows find them,
  `PAGE_SETUP`); a mirrored frame's pixels are read from the run's other end. Room for 4,096
  pixels and 192 runs (`GH_PIX_MOST`, `GH_SPANS_MOST`): the party's figures have at most 78 runs a
  frame, but some of the game's pictures up to 563, so past either it draws what it has (it once
  wrote past its block instead: `test_ghost_draw_many_runs`);
- then, a plane at a time (the VGA's map mask and read map), it reads the pixel under each and
  writes `BLEND[rep][under]`, the colour nearest the halfway mix.
Every pass that draws figures draws the floor first (the routines `PROBE_FLOOR` hooks), so the
floor read is the fresh one, with the shadows and the figures behind already on it.

The game draws an invisible creature as any other. Its rules for it are numbers only (7BD4Bh,
"can't see": the attacker Blind, or the target Invisible, effect 23, or Invisible to Undead, 24,
against the undead, unless the attacker has Detect Invisibility, 15; its two callers give -4 to
hit, 7C6B8h, and +4 to the target's save against a spell, 79E99h). Among the game's foes only the
psurlons turn invisible: their psionic list (37F0:001Ch, list 8) has Superior Invisibility, which
puts on effect 23. No foe's spell list (3FB9:0110h) has an invisibility spell, and no script or
item makes a creature invisible.

`dsloader/ghost.py` keeps three tables in DSCLOG's block:

- **`GHOST_TAB`** (520 bits), from the game's effects: a party member with effect 23 always, anyone else only while no party member has
  effect 15.
- **`REP`**: the palette's colours 16-223, the ones the game doesn't animate, cut into 32 boxes by median cut.
- **`BLEND`** (32 x 256), made with it from DSCLOG's copy of the palette each time DSCLOG reads that again with `DARK` (0.2 s of Python, in a
  thread). The last eight are kept (`MADE_KEPT`), by the colours the game never cycles (`ghost.key`: every colour but 1-15 and 240-248, as
  224-239 differ between areas). Without that they would be made again every 30 s, where the game cycles fire's or water's colours and the
  whole palette changes, and figures would be solid meanwhile.

The block is 885 paragraphs of upper memory taken at `KEEP` (`GHOST_SEG`, header +1826; without it there are no see-through figures).
`GHOST_ON` (+1828) is 0 until the tables are written.

**When a figure turns see-through or solid** the view is drawn again (`TSR_VIEW_REDRAW`) from the map's main loop. That doesn't run in the
enemies' turns, so two things have the whole view drawn there too, at the enemies' first step (`GHOST_UNION`, in `PROBE_REDRAW_ALL`, the
game's drawing again of what moved):

- a hidden party member who is hidden no longer: `PROBE_GHOST` notes each it draws see-through (`GH_SHOWN`; `test_solid_at_turn_end`);
- a `GHOST_TAB` written anew, as when an invisibility ends: the Loader sets `GH_CHANGED`, the room's last byte
  (`test_whole_view_when_the_table_changes`; [log](../playtest/logs/2026-11-07-review-fixes.md)).

Played: [log](../playtest/logs/2026-11-05-fight-test.md).

**In Wake of the Ravager** DSCLOG2 has the same code (`GHOST_WANTED`, `GHOST_DRAW`, `GHOST_UNION`), with these differences:

- **Sites**: those of the figures' shadows. FIG_KEEP (site 162, the drawer's picture call at 2A347h) draws a see-through figure itself
  instead of calling the game, and `GHOST_UNION` follows `DUST_UNION` in the redraws widened at site 160 (the whole view: the sequel's
  rectangle at [bp-0Ch]..[bp-12h]).
- **The tables are in the far block**: `BLEND`, `REP` (256 bytes) and `GHOST_TAB` (80 bytes, `GH_CHANGED` its last) from `FAR_GH_BLEND`
  (8,528 bytes, in the HMA in a GOG start). So the upper memory block (`GHOST_SEG`, header +1984, `umb_alloc` at install; without it
  there are no see-through figures) holds only the figure's pixels and runs: 4,096 + 192 x 8 = 5,632 bytes.
- **Header**: `ghost_on` +1986, the tables' offsets in the far block +1988, +1990, +1992 (the Loader writes there), `ghost_draws` +1994
  (counted). The hidden bit is the STEALTH word DSCLOG2 already has (+204).
- **Colours and effects**: the sequel cycles 1-31, so REP is made of 32-255. Invisible is effect 53 and Detect Invisibility 25.
- **The Loader's part** is `RavGhosts` (`dsloader/ravlog.py`, on `ghost.Ghosts`); the dice log's `_ghost_pass` writes the tables after the
  dust's.

`RAV_NO_GHOST=1` (`playtest/ravdice.py`) leaves them unwritten: the control. [Played](../playtest/logs/2026-11-26-ravager-see-through.md).
Tests: `tests/test_ravghost.py`.

## Figures that move while they stand

([In Dark Sun Recompiled's page](RECOMPILED.md#figures-that-move-while-they-stand).)

People breathe, shift their weight and look about; beasts move in their own ways. **This is for Dark Sun Recompiled only** (`idle.held`). A
start in DOSBox or DOSBox-X gets neither the patches (`idle.PATCH_NAMES`) nor the frames and the moving scripts, so the game there is as it
would be without `idle.py`: Dark Sun Recompiled redraws a small part of its map for such a figure, where DOSBox draws its whole view again.

A figure is animated by a script (SCMD): 36 words, the step each animation starts at, then steps of 8 bytes (frame, wait, flags,
movement, foot, sound). One routine runs them all (Shattered Lands' at 256D9h, the sequel's at 29837h). In the games a stance is one
step with the end flag (2), and the routine passes over a figure at rest, so it can't move.

### What changes in the game's routines

Each is written again, shorter, in its own place; `playtest/idle/build.py` makes `idle.py`'s bytes from the `.asm` files there.

- **The step routine** (`stepper.asm`) has room for one more thing: a step with the flag 8 (`IDLE`) goes on to the next while the figure is at
  rest. Such a step has the end flag too, so to the rest of the game the figure rests all the while: a blow that waits for a figure's
  script to end, a save, a walk that begins.
  - Only a figure in view is moved, and only with animations on. Dark Sun Recompiled says how wide the view is in four words at
    0040:00F4h (its `runtime/wide_view.h`).
  - The game puts every script out of memory now and then (a new area, a big picture): a figure that moves has its own loaded again.
- **What stands the party** (`stance.asm`, #1722). At each pass of its main loop the game looks up the stance for the side a figure looks to, and
  starts it unless the figure is on that very step. It does so for each of the party walking about (Shattered Lands' 1C6E0h, the
  sequel's 1FC11h) and for the one whose turn it is in a fight (1C324h, 1F78Ah). That would cut a breath of four steps short at its second.
  Both places now go back from the figure's step while the steps have the flag 8, and leave alone one that comes to the stance's first.
- **What starts a script** (`start.asm`: 25690h, the sequel's 2971Eh, and 297A8h for what is tied to a figure). A figure keeps the wait of the step
  it was on, and both games count that wait again from the start of the next script. Their own figures rest on steps without a wait;
  ours rest on steps of up to a second, and a walk's last stride on one of 12 ticks (`idle.SETTLE`). Every square of a walk then waited 125 ms,
  and a blow up to a second. So a figure at rest whose wait is over 10 ticks begins with none. (The games' own people and
  beasts rest on 10 at most, a few of the sequel's doors on more.) Test: `tests/test_idlestart.py`.
- **Who is in front** (`order.asm`: 1AAE4h, the sequel's 1DD04h, the same bytes). Both games draw the figures from a list, back to front, in the order
  of the row of their feet, the column and the height (Shattered Lands' at DS:6690h, the sequel's at DS:67B7h, 8 bytes an entry). Each
  step took the figure out of the list and put it in again, so two on the very same spot, as the party often stands in a narrow
  place, changed places with every breath. Now a figure whose spot is the same is written over its old entry.
- **Leaving an area in mid-stride** (`leave_in_stride`, gamepatch.py). As the party leaves, the game takes each figure off the map and plays the
  walk of one in mid-stride to its end first (23FCCh). By then the figure's record holds its script's number below 0, for the save.
  Shattered Lands took that for a place in its table of loaded scripts and looked for the walk's end in some other part of memory. The
  game's own 256 numbers all lead to the interrupt table, where an end is always found; 23 of our 53 from 20000 on didn't, and the game
  stood still at PLEASE WAIT. Now a number below 0 is passed by, as the sequel's own test does (279FAh).
  [Played](../playtest/logs/2026-12-26-leave-in-stride.md).

### The scripts and the frames

- **The scripts**: each of the four stances becomes a loop of `IDLE` steps, added at the script's end (`idling`). Every walk and blow
  that ended in a stance goes on into the loop: the step it ended on becomes a jump with the flag 80h (`THERE`), which the
  routine follows for a figure that is on that very step too, as in a save made before.
  - Many figures of Shattered Lands share script 2, so there a picture that moves gets a script of its own, numbered 20000 and the
    picture's number. A saved game keeps that number, so it mustn't change with the other figures. The sequel's scripts are each one
    picture's already.
- **What comes next** as a figure stands is picked by chance (`idlerounds.py`): [below](#what-comes-next-is-left-to-chance).
- **People** get two new frames for each side they stand on, made from the standing one (`idlebreath.py`,
  [below](#a-persons-breath)), and three more for what else a person does. Each picture has a pace of its own. `people` finds them by
  their size and their walk; `LARGE` names those as big as a beast, `STILL` those that don't breathe. The maps' own people come into the
  copy later, so `areas.py` has it gone over again (`chunks` passes by what moves already).
- **The party's** new frames are made with the rest of its picture as it dresses (`sprites.Pictures.build`), and the room kept
  for each picture grows by them.
- **The mastyrial's** frames are its standing ones with parts moved; the jaguar has frames of its own (`idle` in its art folder).
- **The wyvern** goes round its own four with eight between them, twelve a beat. Those are bent from its own frames, root first and tip
  last. `wing-beats.zip` holds only where each dot comes from (frame, column, row), no colour: the Loader puts them together from
  the player's file. `playtest/idle/wings.py` makes the zip. Its steps have the flag 40h and a foot point each (in the zip). Both games
  stand a frame on its last row otherwise, and the wing tips reach the ground in one frame and not in the next, so the body jumped 12
  and 16 dots. A figure that should hang in the air does the same: `idling`'s `points`.
- **Other creatures** have a movement of their own, where a person's breath doesn't suit the body (`idlebeasts.py`):
  [below](#creatures-with-a-movement-of-their-own).
- **The glide**: Dark Sun Recompiled's wide view fades each dot that changed on a standing figure from the old frame to the new over the
  step's own wait, 0.06 to 0.3 seconds (its `runtime/wide_ease.h`), which moves a part by less than a dot at a time. Walks, blows and
  turns change at once. So a breath's two steps between rest and full (`idlepeople.Pace`'s `rise`) last as long as the longest glide.
  More drawings between them don't help people: over one dot there is nothing left between them, and mixed ones lose the eyes.

### A frame's place and a picture's size

- **The foot point**: both games stand a frame without the flag 40h on the middle of its last row, but only when its step names another
  foot point than the figure has. A frame that named the point its neighbour had been given hung five dots low for a moment (the jaguar's).
  So the steps name the true point (`grounded`).
- **With the flag** a frame stands on the step's own point. Facing west the picture is turned round and the point isn't: the step names it from
  the turned picture's left edge (its width less the point's column), as those with a spear or a staff do (`isles.PLACED`; `aside`
  here).
- **How large a picture may be** (`picturelimit.py`): Wake of the Ravager draws no picture over 37,600 bytes and Shattered Lands none over
  60,000. Neither says so: the figure can be talked to and can't be seen. Each compares the chunk's length as it loads it (`LIMIT`).
  `within` goes over all that is written to either game's copy, the maps' own people too:
  1. Of a picture of the sequel's over the limit, the frames its script never comes to are emptied (`lean`). A figure redrawn with its weapon
     in hand has the game's own frames before the new ones, a third of the picture or more.
  2. One that is still over it gets fewer new frames, or none, and stands still (`idle.tries`, the one with the most first). A person gives up
     two of the three poses, then the third, then the breath.
  - The sequel's half-giants in the party have one pose (`idlepeople.party_poses`): with a great weapon in each hand, as they may have,
    three were too many. The wyvern and the jaguar have fewer drawings in the sequel for this (`SPARE`; the jaguar's `idle` in
    `wr`), in a round as long.
  - If you give anybody more frames, see that `tests/test_idle.py`'s `test_none_is_too_large_to_be_drawn` passes, and look at them in the game.

### Beasts' shapes, old saves and DOSBox

- **A druid's beast** needs the script and the steps the copy has for it: `beastforms.shown` reads them there, and
  `Shape._stance` finds which way a druid looks whose own stance is a loop.
- **A game saved before 3.0.0** keeps its people on a step of the game's own script, at rest: once a second `Waker`, which the party's
  dressers run, puts each on our step for the same stance and has the script run.
- **A game saved with this and opened in DOSBox**: DOSBox's copy has Shattered Lands' scripts of ours too, each the game's own there. A step
  past the script's end does no harm (the routine takes the script's first), but a figure showing a new frame would be drawn as nobody
  until it moved. Within a second of the load `Waker.settle` puts it on the game's own stance for the side it looks to. Don't put
  the new frames in DOSBox's pictures as places that point back at the standing one: tried, and the next fight stopped Shattered Lands.

What it costs on Dark Sun Recompiled is in that program's `docs/SHATTERED-LANDS-WIDE.md`. Played: [log](../playtest/logs/2026-12-26-idle-figures.md). Tests: `tests/test_idle.py`,
`tests/test_idlebreath.py`, `tests/test_shapeshift.py`. With the games' files `test_idle.py` looks through every figure of both for a part that came loose.

### A person's breath

`idlebreath.py` makes it from the standing picture. The chest rises a dot, the head after it, and the feet stay: in the first
new frame a dot of each column is left out at the neck and one is drawn twice at the waist, in the second only the waist's.

- **The seams** (`seam`): with one straight row for all columns, an eye, a row of teeth, a buckle or a feeler went or came twice
  as the row ran through it (#1739, #1740, #1741, #1743). So each column has a place of its own, and the way from column to column that costs least is
  found. A dot is dear where its colour stands alone (`detail`) or where its neighbours would no longer fit (`apart`), and a little dearer
  the farther it is from the neck or the waist (`HOME`). Over both games' figures, 5,933 thin dots were lost
  before and 147 are now, none of them a face's by eye.
- **Where the head starts** (`stands`): a raised weapon beside the head doesn't count, or the neck's seam would run through the eyes.
- **Where it ends** (`chin`): the first 29 in a hundred of a standing figure. Neither the neck's seam nor the turn of the head cuts above
  that row, except where a fist is held up beside the face. Less runs through many faces: the forehead goes aside and the mouth stays. Rather a row of the chest too many than a row of the
  face too few.
- **What the party carries** is moved whole. `Pictures.build` draws the member without it (`Load`: the bare figure, and with what hangs
  on it), the seams bend only that, and each thing is put back on: a weapon or shield up with the hand (`held`), one that stands on
  the ground not at all, a bow, quiver or lantern as the body beside it (`hung`).
- **Nothing comes loose** (`idlewhole.py`, for the looks and the shift below too): a line a dot thick that crosses the edge of a part
  that moves came apart there, a feeler in most cases (#1739). The new frames are made of dots that know where they stood, so `whole` finds each
  part that hangs on nothing now and did in the standing picture, and puts it where it stands beside the same dots again. If those were left
  out by the seam, they come back. The fire elementals' sparks and the greater water elemental's drops fly on purpose (`idlebeasts.py`).
- **A new figure** needs nothing for this. Look at it with its frames side by side all the same, for a thin line that crosses
  the whole body has no way round.

### What comes next is left to chance

Everyone comes to rest at the same moment as a place is entered, so two with one picture went round their loop in step as long as
both stood. The game has no chance in a script, so the step routine got one:

- **The choice** (`stepper.asm`'s `chosen`): a jump's last byte is 0 in every script of both games. In ours it says which bits of the goal are
  left open: the routine takes the high byte of (the game's clock times the address of the figure's record), keeps those bits and adds them to the
  goal. The goal must be a step that is drawn: a jump it lands on isn't followed. As even as true chance in a simulation, with such addresses.
- **The room** for it came from the routine's end, which finds whether the figure is in view: written shorter, with one check called
  twice. `tests/test_idlestepper.py` runs the games' and ours on the same random figures.
- **A stance** (`laid`) is a stand of half a second, a jump, and four rooms of eight steps: a round of up to seven and a jump to any of the
  four. The first jump also goes partway into a round (its first four steps), so that those who arrive together begin at one of sixteen
  places; the later ones to a round's first or second step (`Rounds.late`). A loop with one rest is played with four lengths of
  it (`varied`); one with none (a flight, flames), or of many steps (the beetle's), only begins at another place. The jumps in a stance have the flag 8 too, all but its last
  (`onward`): the two places that stand the party go back over it to the stance's first. So a record with the flag 8 is a step only
  without the flag 1; `turn` and `beats` give a round's steps.
- **A step is one byte**: a script has 256 of them at most. One without the room gets two rounds, and one with less still a plain loop
  (`TooLong`). Without that, Wake's giants stood still.
- **What a person does** (`idlepeople.py`): a breath and a smaller one; a look one way and the other; the weight shifted one way
  and the other; a long rest. No round ends and the next begins with a deep breath. A person has `POSES` (6) new poses a side, or
  `SUDDEN` (4) or `FEWER` (3) where the picture has no room for them. All are made from the standing frame:
  - **The head** goes a dot aside whole, down to its `chin` and without the shoulders beside it. `build` follows the body up from the belly
    to find it. Who has a head outside what `build` measured (a slaad's snout, a thri-kreen from the side) doesn't turn it.
  - **The shift** takes everything over the hips, with whatever hangs or is held there (`leaning`): a hand, a cloth, a shaft with its
    blade, also where it crosses a leg. `shafts` finds it beside the body, and `lower` follows it down to its foot a row at a time.
  - **The party** needs no such guess: its frames are made from the member without gear, and what they carry is put on whole (`carrying`).
  - `EMPTY_HANDED` rest longer, `GIANTS` are slower, `ONLY_BREATHE` have no head to turn. A new map's people belong in one of the first two
    if they are peaceful or huge.
- **A head that turns** (`facing.py`): a person looks about by turning the head halfway, by a smaller step, hair, hood and helmet with it. The
  games drew everybody from the front, the side and behind, and a turned head is made of two of those: the front's head with every dot two
  columns over, and the side view's hair behind it, or the back's hair with a little of the side view's cheek.
  - Never turn it further: a whole side view on shoulders seen from the front looks wrong (Daaki, 2026-12-30). All of a face goes equally
    far, a column at a time, or an eye seems to stay behind, and the light stays on its side (`turned`): a mirrored head puts the eyes
    back where they had been.
  - `facing.json` has the 35 head shapes, measured by hand: the first and last column of head and face in each row, no dot of the games.
    What hangs under the head between the shoulders, a chin or a beard, goes with it: `c` for all heads of a shape, `beards` for one head,
    known by the digest of its rows (`facing.digest`).
  - A shape is known by the front view's top five rows, and the side and the back must fit too (`unlike`): the lizard people have a man's
    outline from the front and a snout from the side. Who has no such shape moves the head aside as above. For a new figure's head, add
    its shape, and look at every figure that has the same outline.
- **Nobody looks about in a fight**: the head turns in the second half of a stance's rounds (`Rounds.looks`), and a jump's second byte says which bits of its goal
  are left to chance in a fight (`chosen` in `stepper.asm`). A round begun before the fight is played to its end, so the head turns back and doesn't jump. A walk starts at once, as from any pose.
  The routine reads the fight's state, not `IN_COMBAT`, which stays up after a load until the party has walked together.
- **Creatures that come in numbers** (`idlecrowds.py`): as those below, with four rounds each. `bent` bends a soft limb: each dot goes
  by how far along the limb it is. Limbs a dot thick (a spider's legs) break into notches however they are bent: leave them.
- **Look at them as silhouettes first, and have somebody look who doesn't know which version is which**: that found the bent spears,
  a seam through the Sand Howler's teeth and the giants that stood still. Played: [log](../playtest/logs/2026-12-26-varied-idle-movements.md).
  Tests: `tests/test_idlerounds.py`, `tests/test_idlecrowds.py`, `tests/test_idlestepper.py`,
  `tests/test_idleorder.py`.

### Creatures with a movement of their own

`idlebeasts.py` has the beetle, the floater, the erdlu, the braxat, the giant snake and the sequel's two like it, Rybochka, the greater water
elemental, both games' fire elemental, and the yuan-ti (whose breath leaves the lower coils alone). Every new frame is the player's own standing
frame with parts of it moved a dot or two, so nothing of the games is in the code.

- **A creature** is `own({side: Side(size, poses, round)})`: the standing frame's size (another size is refused: the picture isn't
  the one the poses were made for), a function that gives the new poses, and the round they are shown in. `figures` finds the games'
  creatures by their picture's number and ours by their drawing, for each map gives ours another number.
- **Moving a part**: `moved` takes a rigid part (a shell, a claw, an eye) whole. Where a gap would open to a neighbour that stays,
  the dot's colour is drawn from the old place to the new; `drawn_out=False` for a drop or an end that still touches what it hangs from.
  Cut a part where the outline has no step yet, or the step becomes two dots high.
- **The lowest row stays**: the game starts the shadow at the lowest dot, so a raised lowest foot makes the shadow jump.
- **A wait is 96ths of a second up to 99.** A higher number counts ten times as long, the whole of it (112 is 11.7 seconds, not
  1.2), so `seconds` makes a longer pause of several steps with the same frame.
- **Colours the game itself has run** (Shattered Lands' fire, 240 to 248; the sequel's foam) shimmer in the game and not on a sheet.

- **Creatures with drawings for it** (`idledrawn.py`): the eight drawn after the books (`isles.BLOWS`) have six or seven pictures a side, once round a
  movement that comes back to the standing frame. Each picture stands on its step's foot point (flag 40h). In Shattered Lands all are shown; Wake's
  picture has room for two to seven of them (`idle.tries`), picked evenly round the movement (`picked`). They move whatever their name is: `STILL_NAMES` holds the other
  golems still. `balanced` gives a picture room on one side, so that the step's point is right when the picture is turned round to the west.
- **A blow in six pictures**: the games' own monsters strike in three, each shown for one pass of the main loop. Those eight gather, swing and draw back in six,
  each for its own time (`isles.BLOWS`, 96ths of a second; the fourth is the shortest: the arm comes down). The fight waits for the blow's end as it does for a short one.

Played: [log](../playtest/logs/2026-12-26-creature-idle-movements.md). Tests: `tests/test_idledrawn.py`; `tests/test_idlebeasts.py` (the parts that should stay still do, the original
frames are unchanged, no wait over 99).

## Day and night, and lights

([In the features page](FEATURES.md#day-and-night); the lights to carry: [ITEMS](ITEMS.md#carried-lights); the
hour's rules: [DEVELOPMENT-CHARACTERS](DEVELOPMENT-CHARACTERS.md#day-and-night-rules).) Both games, with the Options tab's
**Day and night** (`night_tint` in the settings, on by default; the dice log's `night_tint` property sets
`stealth.CLOCK` with it).

### The hour's colours

`nighttint.py` colours the map for the time of day. The game's clock has none, so the Loader reads it from `game_time` (0 is 08:00 of the
game's opening day, `game.CLOCK_START`, as the combat log's header and the save names count it too). Every quarter of an hour of the
game's time (`STEP`) it makes a table of 256 colours: each palette colour's nearest, among the palette's own, to itself in the
hour's light (`night_table`).

- `WEIGHTS` and `HUE` keep grey streets from going violet. A colour with next to no blue of its own gets some first, by its brightness and by
  how blue the hour's light is (`MOONLIT`). The light only takes colours down, so without that orange sand and green leaves stay bright
  all night among blue ground.
- The palette itself is never changed, so the interface, portraits and screens keep their colours. The cycled colours (0-15 water and
  glints, 240-248 fire, `CYCLED`) are kept, so fires and magic still glow.
- DSCLOG's `NIGHT_PASS` puts each pixel of the map the game has just drawn through the table, before its boxes and the pointer go on
  (Shattered Lands: `NIGHT_SITE`, `NS_IMAGE` + 147, at six `add sp,8` after the game's map drawing calls, `gamepatch.NIGHT_SITES`; the
  sequel's site 128).
- The table is in the helper's tail after the mark `NIGHT` (the header's `NIGHT_OFF`, +1901, gives its offset). The Loader rewrites it as the hour
  or the palette changes, and has the view drawn again 0.3 s after a new one (`REDRAW_AFTER`).
- Open sky follows the clock (`OPEN_SKY`: the region maps read from the RGN files; the slave pens, the Gemfields and the serfs' field
  count as open). Roofed rooms and caves take the fixed warm `INDOOR_NIGHT` from 18:00 to 06:00 and the plain palette by day. The leader's
  square decides for the whole view.

**Going to another area** (`areapalette.py`). The helper reads the palette off the screen, so its copy is the last area's until the new one
has been drawn, and its main loop stands still through the load. Without more, the new area's first pictures go through the last area's
table, and Draj's sand flashes pink. The game writes the new region's number some 5 to 7 seconds before it draws, so the Loader makes the
table from the region's own palette meanwhile: `PAL ` of the region's number, in GPLDATA.GFF in Shattered Lands (the Loader's copy has the
added areas') and in the region's RGN file in the sequel.

- Once the helper's copy has the same colours, in any order, it is used again, since an area may cycle colours beyond `CYCLED` (the sequel's
  mosaic museum: 32-36).
- The combat log's picture is drawn anew in that palette too, the panel hidden or not (`Panel.stale`): DSCLOG puts the picture it has back on
  the new area's first view.
- In a fade inside an area (the sequel's mine cars), a copy darker than `FADED` of the area's own is a step of the fade, and the
  file's is used.

### Lights that are carried

Five new items are drawn once for both games, as 8-bit indexed PNGs beside `lightart.py`: objects 2750 torch, 2752 lantern, 2754 Eternal Light
Coin, 2758 and 2760 the Lanterns of Continual Light and Continual Darkness (the sequel's own numbers through `ravitems.own_object`).
`lightslot.SLOTS` says where each counts: a torch in either hand, a lantern in its own square or, in an older save, the girdle, the coin at the
neck.

`nighttint.carriers` gives each of the four party figures its strongest light, by kind, and the helpers draw a pool round each through brighter
tables that the Loader writes after the hour's (`light_tables`: two warm bands for a flame, two cool ones for the coin, the outer edge the
hour's own hue).

| Kind | Light | Radius in pixels |
| --- | --- | --- |
| 1 | a torch, a weapon with a fire spell | 30 |
| 2 | a lantern, the sequel's Fire Ruby | 44 |
| 3 | the Eternal Light Coin, the Lantern of Continual Light | 60 |
| 4 | the map's wicks | 18 |
| 5 | the map's banked coals | 24 |
| 6 | continual darkness | 60 |
| 7, 8 | the coin's light at a torch's and a lantern's size (`COOL_TORCH`, `COOL_LANTERN`): the Crystal Sword, the Light of Dawn | 30, 44 |

- The drawing is `dos/carrier_light.inc` in Shattered Lands and `dos/rav_light_row.inc` in the sequel, which finds a party figure's draw-list
  entry by its map thing's +1. The sequel's one-light stamp covers the torch and the lantern (`STAMP_KINDS`, sized by the lantern's
  radius); a lone coin goes the way of two lights, `light_row`.
- The sizes are in `dos/light_sizes.inc`, right after `WORLD_PROFILES` in both tails. Recompiled's wide view (`runtime/wide.c`,
  `light_world`) reads them there, to draw the same pools over the whole wider map.

**Gear that gives light** (`gearlight.py`): `SL_FIRE` and `RAV_FIRE` list the weapons with a fire spell; the spells' blades count as one too.
`light_row` takes kinds 7 and 8's radius from the kind less 6; a helper without the mark `COOL` in `light_sizes.inc` gets the warm kinds
in their place. `carriers` asks for the party, `bearers` for a foe, `stealth.carried_light` for a hider.

**Continual darkness** takes the coin's radii (`dark_radius`, after the mark `DARK` in `light_sizes.inc`; a helper without the mark gets no
dark). Its tables are the ninth to eleventh pages (`DARK_PAGE`; `nighttint.DARK_BANDS`: 0.6, 0.46 and 0.36 of the hour's colour, edge to
core).

- `dark_row` runs after `light_row` has put the row's lights in. It marks continual light's pixels, darkens the rest, and puts a pixel in both
  back to the hour's own table. The pass runs by day too while anyone wears the dark.
- Outside the party, `nighttint.bearers` gives the light to every living foe that wears one (`people.py` puts it on in Shattered Lands; the
  sequel's people aren't dressed by the Loader, so there a foe that carries one counts). It never does to a neutral, who may be a merchant with
  one the party sold.
- `worldlights.dark_things` marks who stands in it with 40h (`IN_DARK`) in the thing's kind byte
  ([the rules](DEVELOPMENT-CHARACTERS.md#day-and-night-rules)).
- The night pass keeps bit 40h of the graphics controller's mode register set while it reads and writes the planes (`4005h`, not `0005h`).
  With it off the VGA isn't in 256 colours, and a pass as long as the dark's now and then shows a frame of stripes in DOSBox.

**Torch fuel** (`torchfuel.py`). A torch's minutes left are its record's charges byte (+0Eh), 60 when new (`fresh`). As the game's minutes
pass, with Day and night on, `burn` takes them off each torch held in a hand (the item gate held), and a spent torch is unlinked ("Dag's
torch burns out."). A completed rest refills every party torch, worn or packed (`relight`); a rest broken by a fight does not. A
jump of the clock of more than 10 minutes (a rest, a wait, a trip) burns none.

### The lantern's square

The inventory (`WIND` 13500) gets a 15th worn square (`lightslot.py`, `dos/inventory_light.inc`), for lanterns only: form `APFM` 11271 at (57,141)
below the waist, a copy of the girdle's form (11221), item slot 55 (`game.LIGHT_SLOT`), the inventory's square 59. The save format is unchanged.

- Its empty picture is frame 23, added to `BMP` 13007: the lantern's outline in the colour of an empty worn square. It isn't painted into the
  stone picture 13001, which the creation screen shares (#591).
- The game's code knows 14 worn squares, so twelve patch sites send it to the new one (`gamepatch.LIGHT_SITE`, 244-255, and
  `light_empty_frame`, `light_bind`, `light_hover_next`, `light_hover_name` and the rest; `gamepatch.light_hover_jumps` mends the stock
  labels' jumps that the hover patch moved).
- The site numbers are at the top of the byte so that a new `NS_IMAGE` site can never take one, and DSCLOG's build fails if its table reaches
  them. (A number shared with the psionic defence once had the inventory run the psionic defence: #590.) The sequel's sites were never
  shared with another rule's.

### The map's lights

Each pass `worldlights.py` reads the area's map things in one go and gives each a light profile by the picture the game is drawing (`SL`, `RAV`: a
kind from the table above and the flame's height below the picture's top). An empty wall bracket, a cold tripod or a candle put out stays dark
(`DARK`), and a fire elemental (`ELEMENTALS`) gives light only while alive.

- Only things on the game's draw list (`listed`) and with their picture loaded count, as the helpers' `WORLD_COLLECT` draws them. The list
  holds the whole area in both games, so the view panning changes nothing (#1162).
- The helpers draw them as the carried ones, from the block after the mark `WLD1` in the tail (a helper without it gets no world lights).
- At night the top bit of a thing's kind byte (`LIT`) says it stands in a light, for the shot rule `NIGHT_HIT`
  ([CHARACTERS](DEVELOPMENT-CHARACTERS.md#day-and-night-rules)). `lit_things` sets it and the light code masks it off.

**In Dark Sun Recompiled** the light reaches further, walls stop it and shadows move. The program and the Loader tell each other so through a
few marks in the game's memory. Without them, as in DOSBox, the helper's `light_sizes.inc` holds.

- **The books' reaches.** While its wide map draws the *Player's Handbook*'s (p. 118, Table 63) the program writes `BOOK` at FFFE4h
  (`nighttint.BOOK_AT`). `lit_things` and `dark_things` then take `worldlights.BOOK` for the radii, with campfires and bonfires told by picture
  (`BOOK_FIRES`; keep it the same as `fire_kind` in Recompiled's `runtime/wide_glow.h`).
- **Walls.** While they stop light, the program writes `WALL` at FFFD4h (`nighttint.WALLS_AT`), and `lit_things` gets the game's map of ways
  (`squares.walk_map`). A light then counts for a combatant only if at least two of five places in their square have a clear line to it
  (`worldlights.sees`): a wall or a shut door is C0h there, and a window open to sight is not. A flame on a wall counts from the ground before
  it, as the program draws it (`runtime/wide_walls.c`); keep the two the same. The shadows of things and people change no rule.
- **Moving shadows** (`sunshade.py`). Each start writes `SUNSHADE.DAT` (the sequel's `SUNSHAD2.DAT`) beside the copies, and `_tell_hour` puts the
  hour at FFFE8h where the program has put `SUN1`. For each map under the open sky the file says where its sky is, what ground its walls
  stand on, and which colours are the shade painted beside them (`LIFTS`, for Shattered Lands' seven walled maps). For all maps it says which
  pictures cast a shadow (`CASTS`). A new map's things cast by themselves, and a new picture casts once it is listed there. If shade is drawn in the
  picture itself, list the shade's colours in `SHADES` too: the program takes those dots out.

### People's lights

`npclights.py` lights 49 placements (30 in Shattered Lands, 19 in the sequel), keyed by the region, the placement's number in the region's `ETAB` and
its stock object, with the light's profile and its square. They are read from the region copy the game opens (`region_homes`), and matched to
the living creature by its slot (`_CREATURE_ROSTERS` for the scripted reinforcements). A guard's light follows the guard.

- **A friendly bearer's** light is drawn only. **A foe's** is a real item: while it fights, `give_loot` stages a torch or lantern (from
  `SEGOBJEX.GFF`, the sequel's `OBJEX2.GFF`), so the game's own death pass leaves it in the body's pack, with an hour of fuel.
- **Bands** (`SL_BANDS`, `RAV_BANDS`: object to profile) light one in `BAND_SHARE` (3) of a kind's people in the area, script-made ones
  too, keyed `(BAND, map thing)`: the lowest creature numbers first, kept while any of the band is left (a dead bearer stays dark). A band with
  none of the old left is a new one. A kind whose object has a placement in the area gets no band there.
- **`SL_SHOW`** lights the arena's opening show's Defiler (area 2Ah, object 296) with a torch, keyed as a band, only while the party's leader
  stands on the neutral side (the show's spectators). 296 is also the champions' Defiler's and the pens' defiler's object, fought with the
  party on its side.

Tests: `tests/test_nighttint.py`, `test_daynight.py`, `test_lightart.py`, `test_npc_lights.py`,
`test_torch_rest.py`, `test_stealth.py` (the switch reaching the clock).

## Wake portrait, animation and furniture comparisons

The Loader draws the sequel's talk boxes, figures and furniture at Shattered Lands' size. These pictures show the two side by side.

**Talk portraits.** The sequel's faces in its talk and message boxes are 72 by 72 in a box 72 high, the text starting a quarter of the
way across. The Loader's copy draws them as Shattered Lands does: a 32 by 32 face in a 48-pixel stone frame at the box's top left, the
box 58 high, with five lines of text from the same place. The empty frame at the end of a fight ("Each party member receives ...
experience points!") and the merchant's face in a shop are the smaller size too. The faces are the sequel's own made smaller
([side by side](docs/developers/ravager-portrait-resample.png)), the eyes, nose and mouth touched up so they read at that size.

![Uhubito's talk box: the sequel's own, with its 72 by 72 face (left), and the Loader's, with the face at Shattered Lands' size (right)](docs/developers/ravager-small-portraits.png)

With no speaker the frame holds Shattered Lands' stone dark-sun emblem, or the sequel's grey wash when the box for Shattered Lands'
screens and icons is unticked. The shop's right-hand panel is laid out as Shattered Lands': the merchant's face at the top, SELL under
it, MORE alone at the bottom.

![The no-speaker frame: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/developers/ravager-no-speaker.png)

![The shop's right-hand panel: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/developers/ravager-shop-panel.png)

**The monsters redrawn.** The sequel's figure is above, the redraw below.

![Eight of the sequel's monsters, the sequel's figure above and the redraw below: the Umber Hulk, the Mind Flayer, the Yuan-ti, the Giant Snake, the Shambling Mound, the Revenant, the Skeleton Warrior and the Magma Golem, each smaller, darker and more outlined when redrawn](docs/developers/ravager-redraws-1.png)

![Eight more: the Intellect Devourer, the Fire Elemental, the Jann, the Ptar, the Snappersaw, the Sundew, the Shadow and the Obsidian Golem, the sequel's figure above and the redraw below](docs/developers/ravager-redraws-2.png)

**Rising.** In the Crypt the Giant Skeletons lie as piles of bones until the scene wakes them, and
each rises from the floor. Recorded in the game, the sequel on the left and the Loader's redraw on the
right, slowed down so the rise can be seen:

![The Crypt in the game, the party by the stone portal: on the left the sequel's piles of bones rise into tall white skeletons with glowing yellow ribcages; on the right the same piles rise into the redraw, smaller grey skeletons with a sword and a round shield at Shattered Lands' size](docs/developers/ravager-skeleton-rising.gif)

The rise up close, at the game's size, from the design study made before the redraw went in: the
sequel's skeleton and the redraw in the Crypt, and the redraw beside a Shattered Lands creature (the
Outcast) for scale:

![A pile of bones rising, frame by frame: on the left the sequel's tall white skeleton in the Crypt ("Ravager in the Crypt"); in the middle the redraw in the same place ("Obsidian Edition in the Crypt"); on the right the redraw alone ("The redraw") beside Shattered Lands' Outcast, the two the same size](docs/developers/ravager-skeleton-rising-close.gif)

**Moving.** The sequel's figure above and the redraw below, in each facing, standing, walking and
attacking:

![The Skeleton Warrior, a skeleton in a red cloak with a curved sword: above, the sequel's figure; below, the redraw at Shattered Lands' size, walking and striking in each facing](docs/developers/ravager-skeleton-warrior.gif)

![The Umber Hulk, a horned grey beast with green eyes: above, the sequel's big smooth figure; below, the redraw, smaller and outlined, walking and striking in each facing](docs/developers/ravager-umber-hulk.gif)

**In their fights.** The same moment in each game, the sequel's figure on the left and the redraw on
the right:

![The sequel's air drakes in their fight at the Cloud, the same moment of the fight in each game: on the left the sequel's own figures, long cyan and white serpents; on the right the Loader's redraw, winged grey drakes with teal wings at Shattered Lands' scale around the party](docs/developers/ravager-air-drakes.gif)

![The Aurumvorax prowling the room behind the Templars' offices in Limbo: on the left the sequel's own figure, a spiky golden blob; on the right the Loader's redraw, a golden badger-like beast with legs, head and tail at Shattered Lands' scale](docs/developers/ravager-aurumvorax.gif)

**The Tarrasque.** The cinematic of the Tarrasque rising before its fight, the sequel's on the left
and the redraw on the right, frame by frame:

![The Tarrasque's cinematic: on the left the sequel's pale, rounded beast with a curled tail; on the right the redraw, a darker, more muscled Tarrasque with tusks, its tail sweeping and its head lunging toward the viewer](docs/developers/ravager-tarrasque-cinematic.gif)

**The rest.** The people who lie or sit in its scenes are redrawn too, a mul or an elf on the same body as Shattered Lands'. Its
elementals are Shattered Lands' own. The redrawn Elderbrain appears in its tank and when the glass breaks, and freeing Kovar leaves his
shackles on the wall.

**The furniture.** The sequel's tables, beds, chests, jars and thrones were drawn for its bigger
people, so beside the redrawn party they stood too tall. The Loader lowers them for Shattered Lands'
steeper view in all twenty of the sequel's areas, keeping each one's place on the floor (Tyr's to
two-thirds of its height), with what stands on them kept at its size and pieces drawn in two still
meeting; the Mines' dining room is laid out again for its smaller furniture, five soup bowls in front of
the seated mind flayers. The sequel's room before, the same room after, and a Shattered Lands room for
scale:

![Three rooms of the sequel before and after, with a Shattered Lands room beside each: the Forest dining room, its table, chairs and pot lowered; the Veiled Alliance's crate and vase, smaller; the throne in the third mine, shorter and narrower; and beside them Gedron's table, the upper castle's chest and Gedron's throne from Shattered Lands](docs/developers/ravager-furniture-squash.png)

Every room checked in play: [the furniture review](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-furniture/README.md).

## Shattered Lands icon colours and drawing credits

The [item tables](ITEMS.md#every-magic-item) show each magic item's inventory icon. Many adapt the
plain item's picture. The named weapons, shields and each tier of Bracers of Defense are
drawn pixel by pixel (Codex drew the named weapons, the worn items and the bracers; Claude drew Last Word). Each shimmers in the colour of its
story ([the rules](#which-colour-an-item-shines-in)):

| Colour | Items |
| --- | --- |
| Fire | the Searing Blade, Emberlash, Ironwhirl, Nightsliver, Drakejaw, Headsman, Arrowbane, the Obsidian Lotulis +1, the Drake Armor, the Warden's pieces, the Sunking Crown, the Ashen Robe, the stone of the Ring of Fire Resistance (Bloodwrath is the game's own) |
| Green | Kreenfang, Spellthorn, Gutterknot, Deepbiter, Inixhide, Hornblade, Blackmace, the Chitinward pieces, the Boots of Speed, the Sling +1, the Silk Armor, the Living Cloak, the cloak and boots of Elvenkind, and three from the Green Age: Greenbright, Ironbulwark and Last Word |
| Violet | Glasshewer, the Terror Blade, Dag's Dagger, Mindshard |
| Water's blue | Linebreaker, Gutterward, Dunesong, Light of Dawn, Stillwater, Hayneedle, the rings and the Cloak of Protection +1, the Veiled Robe, both magic girdles, the Amulet of Magic Resistance, the Cloak of Displacement, the Manual of Quickness in Action |
| Blue and the white of air | Windlash, Galefang, Skycutter |
| The sequel's two for its bracers | Bracers of Defense AC 9, 8, 6 and 5 green; AC 4 and 2 water's blue |

Shadowseeker keeps its dark night-steel blade, with a glint of the water's blue.

The imported weapon kinds follow the sequel's colours. The Lotulis +1, Double Spear +1,
Darts +1 and Javelin +1 shine green. The Lotulis +2, Trikals and Great Swords shine water
blue, and the Double Spear +2 shines fire. The Cahulaks +2 shimmer blue; the Cahulaks +1,
Emberlash and Ironwhirl carry fire. Spell arrows' heads, not the quiver, take their spell's colours, with icy blues for
Chill Touch, gold and white for Shocking Grasp, and violet for Vampiric Touch.

**The game's own magic items.** The game makes most of its magic items' icons shine in the
inventory, a shop and on the ground, but left some still. The Loader gives 20 of them the shine of
the others: the Parting Staff, the Chameleon Gloves, the Hornblade, the Cahulaks +1 (now
Arant's), Dag's Dagger, the Terror Blade, Blackmace, the Shimmer, Drake and Silk Armor,
Tanelyv's three pieces, Grey's arm and leg pieces, the Living Cloak, the Golden Torque, Light of
Dawn, El's Ring and the Orb of Knowledge. The three that shared a plain item's picture get one of
their own, and the Silk Armor and the Living Cloak shimmer green. Twelve more had a glint of a pixel
or two, too small to see; they get a shine as the rest, in the same colour: the Helm of Might,
Soulcrusher, the magic arrows, El's Drinker, Balk's Staff, El's Shield, the Helm of Contemplation, the
Quicksilver Glove, the Wand of Missiles, the Wildwynd Wand and two necklaces.

## Wake item picture sources

**Icons.** Five of the sequel's items have no picture in its data, and showed as an empty slot. With
the mod each has one: the Metal Dagger +1 and +2 (Shattered Lands' metal dagger, shining as the
sequel's stone Dagger +1 and +2 do), Darts +1 (the sequel's own darts, their points and flights shining
green, as Shattered Lands shows its Darts +1), the Net +1 (a rope mesh drawn for the mod, its knots
violet) and the Crystal Rod (a rod picture of the sequel's own). The other icons are the sequel's own,
but for 62 that are Shattered Lands' picture of the same item and 11 redrawn in Shattered Lands' style by
Claude and Codex ([the comparison](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-item-icons/README.md)).

## Legacy item substitutions in CHARTRAN

CHARTRAN is SSI's program that takes a Shattered Lands party into Wake of the Ravager. Its table turned these items into something else or
took their power away. The Loader makes them again as they were (`ravtransfer.PAIR_DROPS`), so this is what the game does without it.

| Shattered Lands' item | What SSI's transfer made of it |
| --- | --- |
| Light of Dawn (a ring of Dismissal) | a Rod, for wizards alone, not worn |
| Dagolar's Wand (Control Body) | a thrown Chatchka of Focus Heat |
| Cahulaks +1 (Cause Light Wounds) | Cahulaks of Poison |
| Chatkcha +1 (Produce Fire) | a Chatchka +1 with no power |
| Lime (Dispel Magic), Banana (Strength), one bunch of Grapes (Prayer) | Fruit of Cure Critical Wounds, Cure Disease and Bless |
| the other fruit | "Fruit", the Starfruit a "Potion" |
| Tynan's Heart, Tristram-heart, A'poss's Heart (worn at the neck) | Gems, not worn |
| Rope, Shovel | a Grappling hook, a stone Pick |
| Seeker, Phrain's Bow; Blackmace; Balk's Staff, Parting Staff | "Bow", "Mace", "Quarterstaff" |
| Serpent Ring; Talisman Venom, Silver Necklace, Golden Pendant, Golden Torque | "Ring", "Necklace" |
| Dapartea's Helm; Chameleon Gloves, Quicksilver Glove; Living Cloak | "Helm", "Gloves", "Cloak" |
| Dreaming Eye, Degula's Tear, Mirlon's Gem | "Gem" |
