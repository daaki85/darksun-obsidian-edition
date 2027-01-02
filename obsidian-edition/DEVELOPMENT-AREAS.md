# Development: areas

*Part of the [development notes](DEVELOPMENT.md). For developers working on the area editor and
its layouts. It covers the Grey Isles' and Draj's layouts, the JSON a layout records, the script compiler and the GPL it
writes, the creature and item records, and the DOS limits a built area must fit. The player's steps
(painting, placing, the doorway, the first talk) are on [Make your own area](AREA-EDITOR.md); this
page links there rather than repeating them.*

An area layout describes changes to a stock map. It names the game, the map to start
from and the area number to use in the game. This lets two people work on a map by
sharing a small JSON file. Each player supplies the pictures from their own game.

Keep the original game folder intact. The Loader builds the map and any doorways in
its working copy at start-up. Keep game files, pictures extracted from them and
saved games out of your layout.

## Contents

- [Pieces of the games' own maps](#pieces-of-the-games-own-maps)
- [Does it look like the game?](#does-it-look-like-the-game)
- [Terrain brushes](#terrain-brushes) and [floor shadows](#floor-shadows)
- [The Grey Isles](#the-grey-isles): where the layouts are, trying a staged map, the skimmer's crossing
- [The City of Draj](#the-city-of-draj): the chapter after the last battle
- [The editor and its files](#the-editor-and-its-files): launching, numbers, blocking bytes, the free areas, saves
- [What's here](#whats-here): the marks over the game's own maps, and its scripts in plain words
- [Example layouts](#example-layouts)
- [Borrow pictures from the other game](#borrow-pictures-from-the-other-game) and [unused SSI art](#unused-ssi-art)
- [Grey Isles creatures](#grey-isles-creatures)
- [What the layout records](#what-the-layout-records)
- [Area scripts](#area-scripts): the layout's fields, the instructions, saved numbers, tests and counters, the compiled GPL
- [Linked maps, visits and rewards](#linked-maps-visits-and-rewards): maps that need each other, additions to the games'
  scripts, the clock, music, encounters, and finds that fit in the pack
- [Named items and placement sheets](#named-items-and-placement-sheets)
- [Check area and DOS limits](#check-area-and-dos-limits): the limits, use scripts, the overhead map, doors, water, shops and rest, NPC spells, room for worn gear

## Pieces of the games' own maps

`areapiece.py` lifts a rectangle of a stock area and sets it down on a layout. It has no Tk and works from a script:

```python
stock = areas.Stock(SL_FOLDER, "sl", RAVAGER_FOLDER)
piece = areapiece.lift(stock, 3, (22, 20, 18, 18)).trimmed()   # area, (column, row, width, height)
put = areapiece.place(stock, layout, piece, 40, 40)            # a new layout, LAYOUT is untouched
put.squares, put.tiles, put.left, put.notes                    # changed squares, new pictures, numbers left
```

- A negative area is one of the other game's. To count tile numbers before deciding, call `place` and drop the
  result.
- The layout gets references only: `tiles`, `grid`, `walls` and `objects` rows. Shattered Lands' wall pictures (the
  grid's low five bits) take free numbers from 1 to 31.
- `trimmed` drops the open ground that three squares abreast can walk to from the rectangle's edge, and the cut ends
  of other things. Wake's walls are pictures two squares high on open ground: those that reach the piece stay, with
  the ground that shows in their windows.
- When the palettes differ, `place` turns on `"remap tiles"`, which now covers wall pictures and Wake's own areas too.
  A map that already imports tiles of another palette without it keeps its colours, and `notes` says so.
- **`"recolour": {"33": [9013]}`** names the objects drawn for another area's palette. The build gives each a private
  copy in the map's colours (`Imports.shaded`). A negative area is the other game's. Doors are left out: the engine
  knows them by number (`areastory.DOOR_NUMBERS`).
- **Colours that move** (Shattered Lands). Besides 1 to 15 and 240 to 248 the game cycles 224 to 231 and 232 to 239,
  each area's own: the ripple in grass and silt, or lava. An area's RDAT record in RESOURCE.GFF opens with each run's
  first number, length and pace. The game's ground shares a run out over a square, so light seems to travel. A still
  colour mapped to one of these numbers makes the whole patch brighten and dim at once, so `areaart.colours`, the
  Isles tiles and the shade never pick one (`ravshine.SL_CYCLED`). A ripple keeps its numbers where the two areas'
  runs are all but the same (`areaart.ALIKE`: area 2's mauve silt glittered in the beaches' run) and stands still
  elsewhere. `test_areacolours.py` looks for such patches on every map of ours; the game's own areas have none. The
  light of the hour keeps a still colour still in the same way, and a run whole (`nighttint.RIPPLES`).
- `areacheck.fixture` tells a torch, a well or a door from a loose item: the item type's flag 20h.

### The mod's own figures

`Stock.objects` holds the game's objects as the mod's copy of the file has them (`areaart.modded`): the sequel's
redrawn figures, the weapons people carry, Tyr's small feyrs (7000), the thri-kreen's body (2666), the braxat's (5796), the evening's
elves (7010 to 7014) and Celgor (3150, the show's Defiler under his own name and picture). So the editor lists and
draws them, and a map of the other game borrows them. An addition that the player has switched off is put in the copy
when an area needs it.

### Fixtures from the other game

A torch, a well, a chest, shutters or a fire ring of the other game does here what it does at home
(`areaart.standing`, `Imports.fixture`). An item's record would make it a gem to pick up, so it takes one of this
game's plain fixtures (`FIXTURES`), by the type's second flag byte (`areacheck.USES`, +0Fh in Shattered Lands'
types and +0Bh in Wake's):

- **Bit 1, `WORKS`**: Use plays the object's `SCMD` from slot 34, then slot 0 again. Torches, candles, wardrobes,
  shutters.
- **Bit 8, `OPENS`**: Use shows the contents. A chest comes empty, as pieces leave loot behind.
- **Neither**: Look names it. Doors stay pictures.

The name comes from this game's list, or `NAMED`. Shattered Lands' Look box reads it from the record's `NAME`
attribute, not from the item.

- **Wells and fire rings** work by a script or by their number. `areaart.at_home` gives each a `water` or `rest`
  use, unless the layout has its own. A game's own wells get theirs too. A map that forbids rest keeps its rings cold.
- **Lights.** `worldlights` knows a light by its picture, and a copy's number is new. `worldlights.copied` gives it one
  from 23000, 70 for each light, plus the area, so the Loader can tell what it is.
- **Colours.** With no `recolour` entry, a borrowed object is taken from the colours of the area that holds the most
  of it (`Stock.homes`). Area 1's palette has bright pink where others have their shade.
- **Trap**: Wake gives no use to a thing with a number from 12000 on, the range other borrowed scenery takes. Its
  fixtures start at 25000. 8790 and 24990 worked too.

`areaeditpiece.py` is the window and the piece on the pointer. `tests/test_areapiece.py` compares a copied house with the
original pixel by pixel.

## Does it look like the game?

`arealook.py` measures a map's layout and holds it against every map the game shipped. **Check area** shows its warnings
for a layout with `fill`. The figures, for some layouts or for all the game's own maps:

```
python -m dsloader.arealook "C:/Games/Shattered Lands" my-map.json --other "C:/Games/Wake of the Ravager"
```

| Figure | What it is | The games' own maps |
|---|---|---|
| borders | how deep each side is with only plain ground nobody can walk on. The black outside a building doesn't count | 5 squares at most |
| mirror | how far the open ground matches its mirror image: 1 is wholly, 0 is chance | 0.60 at most |
| rows (a warning only) | people, creatures or beds, four or more in a line the same step apart within 4 pixels. Groups an `ambush` calls in are left out | one line in each game |
| repeats | the share of open ground in 11 by 11 stretches of a shape found three times or more | 0.16 at most |
| even | how far apart pieces stand, against as many thrown at random | 0.39 to 1.08 (SL), 0.54 to 1.41 (Wake) |
| over walls | plants, stones and bones whose picture is a tenth over a wall | 4% at most (SL's area 30 has 1 of its 16) |
| halves (a warning only) | a piece without the one the game always sets with it, at the same place to 3 pixels | one piece each on three maps |
| mirrored (a warning only) | a mirrored piece that the game uses eight times or more and never mirrors | none |

Shattered Lands areas 42 and 44 go past the first two: small places in a corner of a map. The pieces that count for the
last three are learned from the game (`customs`): the objects its maps keep off walls, those it draws in two halves, and
those it never mirrors.

The game often draws a thing and its shadow, or a pillar and its foot, as two objects. It never leaves one of them out:

| Thing | Its other half | From the thing's spot, in pixels |
|---|---|---|
| tall cacti 9379, 9381, 9382, 9383 on pale sand | 9380 | 4 to 7 left, 1 down |
| cacti 9010, 9013, 9021, 9039 on orange sand | 9009 | 5 to 7 left, 1 to 3 down |
| cacti 9382, 9383, 10179, 10180 on the ground of areas 33 to 35 | 10178 | 4 to 6 left, 1 down |
| pillar 10158 (area 31), 9203 (area 3), 9364 (area 9) | 10159, 9202, 9365 | 9 left, 1 down (9202: level with it; 9365: 6 right) |
| pillar 10195 (areas 34 and 35) | its foot, 10196 | 1 left, 1 down |
| crystals 10181 and 10183 | the rest of their shadow, 10182 and 10184 | 9 left, 8 down and 15 left, 18 down |

The game also draws one rock, broken pillar or cactus again for each ground it stands on, with only the shade in other
colours. Choose the one from a map with your ground, or give the shade your map's colours (`drawn shade`, below).

## Terrain brushes

In both games, Ctrl-drag paints a rectangle on Ground or Blocking.
Under Ground → Isles tiles the [brush guide](art/grey-isles/tiles/README.md)
covers shorelines, tunnel edges and four-tile details. The editor shares
each painted corner with the other squares that touch it. Only the
finished tile references or grid bytes enter the layout. Release commits
the stroke in one step, so the normal build checks can roll back a
stroke that exhausts the area's tile numbers.

## Floor shadows

See the [brush guide](art/grey-isles/tiles/README.md#floor-shadows).
An optional layout field records a wall switch, fixed scenery anchors
in pixels (the same references as an actor), and floor overrides in
squares. For example, with a totem at 80,100 in Shattered Lands,

```json
"shadows": {
  "walls": true,
  "scenery": [[80, 100, {"art": "grey-isles/totem"}]],
  "paint": [[6, 7, "west"], [7, 7, "erase"]]
}
```

The builder combines the silhouettes and wall masks before applying
the last override per square (`full`, `west`, `north` or `erase`).
It recolours the underlying tile once, preserving texture and palette
cycling. Identical results share a TILE. Ground 0 stays empty. These
shadows are static in play and leave GMAP and ETAB unchanged.

Shade in Shattered Lands follows the game's own maps. Each lit colour
has one shade: the palette's nearest to 60% of the colour plus 40% of a
dark tint. `TINTS` in `areashadows.py` holds a tint for each palette
with shaded ground in the game. Other palettes take an even darkening,
or the layout's own `"tint"` in `shadows` (three numbers from 0 to 63).

Shade falls southeast at 45 degrees from a wall's foot, and its length
follows the wall's height: 16 pixels under a front two squares tall, 32 under
one three squares tall (`TALL`, areas 28, 29, 42 and 43). The tunnels' rock
(area 30) leans over its foot, so its shade reaches 24 pixels east and 16 south.
The foot is the ground the wall stands on. In most sets a wall ends in the middle
of a square, in areas 28, 29, 41, 42 and 43 at its edge (`WHOLE`). Our tunnel
rock stands on a rim of dirt (tiles 63-76), and the rim casts the shade, so it
follows a diagonal edge in one straight strip. The rock shades the rim too. The
far end of a wall is its height, so that square casts none. Floor blocked for
something standing on it casts none either.
Against the shade painted on ten of the game's own maps this rule matches 72 to 95%
of the shaded ground.
When a map runs out of tile numbers, the least noticed shade pattern takes
the nearest one its tile already has.

Some stock scenery has its own shade drawn in, in its home region's ground
colours. On another palette that shade can come out green or pink.
`DRAWN_SHADE` in `areaart.py` lists the pillars, rocks and plants that get
a copy in the map's colours when it's built. The layout keeps the stock number.
A map with a ground of its own says it in the layout: each row of
`"drawn shade"` has the objects, the first colour of their shade, and what
that colour and the ones after it become. `[[10158, 10159], 80, [84, 84, 85]]`
turns colours 80, 81 and 82 of the two into 84, 84 and 85.
The game's drawn shade has about .72 of the lightness of the ground beside it,
in the same hue.

Our own tents, huts and market stalls carry their shade in the picture too,
in Shattered Lands. `SHADED` in `islesart.py` lists them with the size of the
piece alone, which places it and blocks its squares. The files draw the shade
in colours 88 to 91. The builder moves those four to the shade of the map's
ground: `SHADE_FROM` holds the first of the four for sources 7 and 9. A map
with any other source gets these pieces without shade until it has a line there.
Don't add them to `scenery` in `shadows`, which would shade the ground twice.

In Wake, DSCLOG2 WALL_PASS already casts wall shadows on a map made in the editor. The editor
previews that pass and the builder leaves its pixels for the helper
regardless of the player's display setting. The wall switch above
only applies to Shattered Lands. Neither DOS helper changes.

### Wake of the Ravager's own areas

Fifteen of the game's areas have their shade painted into the floor tiles, or have nothing a wall could shade (the
clouds, the lava, the void). In the tents (3Bh) carpets cover most of the floor. A carpet is an
object drawn over the floor, and Shattered Lands leaves it lit where it lies in shade (area 2Bh at 21 50, 0Eh at 9 5,
1Ch at 10 22). So shade in the tents would show only in the gaps between carpets. `wallshade.OWN` lists these sixteen
and the Limbo (FFh), and DSCLOG2 draws no wall shade there.

Three areas get shade from us: the forest ruins (01h), Tyr (32h) and the ruined keep (37h). It is in a table,
`dos/wall_shade.inc`, which DSCLOG2 and the editor's picture (`dsloader/wallshade.py`) both read.
`playtest/wallshade.py` makes it from the game's files:

    python3 playtest/wallshade.py /path/to/the/sequel          (--check only compares)

It follows the shade the artists of Shattered Lands painted:

- Shade starts at the ground a wall stands on, not at the edge of its picture. That foot slides down and to the
  right, a pixel each way at a time, and what it passes over is shade. So every end is a slant.
- It goes as far as the wall is tall: 32 pixels for these walls, less where one is broken down.
- Bushes, stalls, barrels and furniture cast none. The ground in a doorway gets none either.
- Shade has about three quarters of the ground's lightness and keeps its hue. Each colour of the ground has its own
  shade in the table. Where the palette has no fitting colour, two near ones take turns, pixel by pixel, counted from
  the map's corner so that they stay put as the view scrolls. The sequel's artists did the same (area 33h).
- Some floors in Tyr and the keep have a thin line of shade painted along the walls, 4 to 6 pixels wide, in tiles of
  their own. `Area.painted` lists those tiles. Our shade stops at that line and goes on from its edge in the same
  tones, which come from comparing each such tile with the lit one. Shade laid over the line gave two darknesses side
  by side.

An area's walls are lists of object numbers in `AREAS`: faces (seen from the front) and sides (seen from above). To
change one, edit it there, run the script and assemble DSCLOG2. `test_wallshade.py` runs DSCLOG2's pass and compares
it with the editor's picture.

A game map edited in place keeps its number, and its walls may no longer be the table's. Each row of the table has the
mark of the walls it was made for (`wallshade.marks`, from the walk map's C0h squares). `wallshade.own_walls` compares
them: with other walls the editor's picture shades by the walk map, and the Loader takes the area out of DSCLOG2's table
when the game starts (`wallshade.Table`, header word +2146).

## The Grey Isles

All four acts of the Grey Isles play in every Shattered Lands game. Their twelve
layouts are in `obsidian-edition/areas/sl/`, the folder the Loader reads for the selected
game (`areas/wotr/` for Wake of the Ravager). They ship in the release zip. Their route
notes (`areas/sl/README.md`) and `trial.py` stay out of the zip, and so does the staging
folder `obsidian-edition/grey-isles/areas/sl/`, where a later map is built until it is
ready for play (it holds none now). The editor's `art/grey-isles/` ships too.

`areas.STAGES` lists the staging folders. The Loader and the release zip have none of what is in them, and the editor
keeps their area numbers.

Keep the area 20 east exit, Laussa's extra answer, the sage's answer and
any later changes to stock maps or scripts with the layouts that need
them. If a hook needs code, run it only for the active layout that asks
for it, never for a player setting.

To try a staged map before it ships:

1. Close the game and Loader. Use a private checkout and a disposable
   save made before visiting the affected maps. Start in `obsidian-edition/`.
2. Copy its JSON files from `grey-isles/areas/sl/` into `areas/sl/`,
   beside the others. Start Shattered Lands with the Loader.
3. Close the game and Loader. Remove the copies from `areas/sl/` and start
   the Loader again to refresh its working files. Leave the staged originals
   in place. Resume the pre-test save because saves can retain doors,
   objects and script references.

For an automated round trip, run the following from `obsidian-edition/`.
The command copies the required SL files and the Isles into a temporary
directory. It builds a clean game, adds the campaign, then removes it and
checks area 20’s map override and every script chunk against the clean build. It discards the temporary
directory even if a check fails. It never launches the game or opens a save.

```
python areas/sl/trial.py "C:/Games/Shattered Lands"
```

It leaves Draj's layouts out.

The [Act 1 route](areas/sl/README.md) starts west of the ridge
in area 20. `elven-pass.json` edits the existing area in place in the
working copy. It moves scenery by index so existing references still
point to the same records. The east doorway and both stock questions
live in `far-sands.json`. The arch in `cliff.json` leads north into
`collapsed-tunnel.json`. The south entrance is also the way out.

### The skimmer's crossing

`skimmer-crossing.json` (area 49) is the ride every skimmer's trip between the isles goes by, both ways. The craft stands
still and the silt runs past it. The pilot walks to the bow and back
([`arrive`](#creatures-that-see-are-attacked-catch-a-thief-or-are-killed)) and the last actions move the party on, so
nothing waits for the player. It takes about 9 seconds and a second map load. The leader stands at (66,49) and the open
squares are chosen so that each of the four gets one of their own whichever way the leader faced at the shore.

- **Where it is bound**: a trip sets one of the merchants' isle's four `Skimmer to ...` flags and
  moves the party to (66,49) on area 49. The ride clears the flag and lands there. With none set it lands at the
  merchants' isle. A new trip needs a flag, a branch in the pilot's `arrive` and this map in its `requires`.
- **The look** follows the books: a wagon with one tall sail on solid wheels up to the deck, which sink about to the hub,
  and a closed cabin for the helmsman (*Dragon Kings* p. 33-34, *City by the Silt Sea* p. 21-22, *Dragon Magazine* 237
  p. 23-28). It is slow: six to eight miles a day. The deck's middle is 16 tiles of the market's set (262 to 277), its
  planks narrower to the far rail, because the game draws a figure's shadow on ground only.
- **The silt** is long pictures (`islesart.SILT`) that repeat every 96 pixels and slide that far over and over. All
  stretches have the same number of steps, so they keep together. A last step with flag 1 is never shown: it goes on at
  the step its first byte names. All stretches of one file share one picture, as the game has 60,000 bytes for them.
- **Signed bytes**: a step's anchor and a picture's height are read as signed bytes, so neither goes past 127. A
  stretch hung 176 pixels to the west was drawn 80 to the east, over the deck.
- **Reach**: the game moves only things whose anchor is within 65 pixels of its view (64 above and below), and Dark Sun
  Recompiled's wide view shows 160 more on each side. What is anchored further out is drawn there but stands still. So
  each row starts with `silt-edge`, the same crests in three frames that slide 32 each: a picture that slides 96 can't
  reach that far west from an anchor the game keeps. `SkimmerRide` in the tests measures the cover.
- **The first drawing** comes before a script's first step, from the object's own anchor, so both are the same.
- **Saves**: a save made on the way goes on with the ride when loaded. The autosave waits for the isle
  (`quicksave.Layout.passing`).
- **The party stays on the map** for the whole ride. With all four taken off it, the game says the party is defeated.

The same craft stands at the shores at full size with its sail rolled up: the `skimmer-parked-` pieces of
`islesart.PARKED`, cut so that none reaches more than 64 pixels from its anchor. The game leaves out what is anchored
further than that from its view, and Dark Sun Recompiled joins its wide view from several such views: a deck in one piece
160 wide lost a strip where two of them met. They block no squares of their own.

The Loader cuts any other scenery that is too large by itself (`islesart.cut`): a piece over 64 pixels to either side of
its anchor into columns, one with its anchor over 127 pixels down into an upper and a lower half as well. The giants' three
huts and the merchants' warehouse are laid so. The anchor's rows are a signed byte when a save loads, and before the cut
the chief's hut then stood 256 pixels too far south. A piece with a script can't be cut, and the build stops there. Each
part has its own number in `sl-numbers.json` ("scenery chief-hut from 98 90": the part that starts 98 pixels across and 90 down).

## The City of Draj

A last chapter, open once the last battle is won. Its nine layouts are `draj-*.json` in `obsidian-edition/areas/sl/` and ship
in the release zip. [Their page](areas/sl/DRAJ.md) stays out of it: who stands where, the endings, the saved numbers, and how
hard the fights are.

| Layout | Map | What it is |
| --- | --- | --- |
| `draj-market.json` | 46 | New: the market, by day and by night |
| `draj-villa.json` | 47 | New: House Tsalaxa's villa and Balint's grain stores |
| `draj-pyramid.json` | 48 | New: Tectuktitlay's pyramid |
| `draj-hemp.json` | 50 | New: the hemp fields outside the wall |
| `draj-sewers.json`, `draj-pens.json`, `draj-arena.json`, `draj-fields.json`, `draj-teaquetzl.json` | 40, 41, 42, 38, 11 | The game's own maps, edited in place |

- **All nine or none.** Each `requires` the other eight, so if one can't be built all nine are left out and named under
  **Started without**. None borrows from Wake of the Ravager: the jaguar, the golem and the braxat are ours (`grey-isles/jaguar`,
  `grey-isles/obsidian-golem`, `grey-isles/braxat`), so the chapter is in a game without the sequel's files too.
  `draj-villa.json` requires the Isles' `merchants-isle.json` as well, whose patriarch is Ydris's brother, and `fear-maze.json`, where his
  bones lie.
- **After the war.** Saved number 138 opens it: `if` on the sewers' trigger, `shifts` for the old pens' people, and `hooks` on GPL 2
  and 3 (the arena) and 137 (the pens). The arena's own map keeps its bouts until then: every one of its hooks asks for 138.
- **By the hour.** `encounter` groups with `every` and an `hour` put the day's and the night's people out on each arrival,
  and `dusk` lanes change them over when the hour turns with the party in the market.
- **Its items**: seven from the pyramid and the smith, four that the market sells, the arena's Braxat Shield, and one from each side story
  ([the list](areas/sl/DRAJ.md#the-new-things)). Moonlight is an item type of its own (`moonlight.py`): the Loader keeps the
  hour's plus in its item records and the hour's dice in its type's record, so the game's own item box, rolls and log have them,
  in both games.

## The editor and its files

The player's steps are on [Make your own area](AREA-EDITOR.md): [choosing a free
number](AREA-EDITOR.md#choose-a-free-number), [painting and placing](AREA-EDITOR.md#paint-and-place-things)
and [connecting the two maps](AREA-EDITOR.md#connect-the-two-maps). What a developer needs beside them:

- **Launching.** `Area Editor.bat` beside the Loader, or `python -m dsloader.editor [game folder]`
  from `obsidian-edition/`. The editor uses the Loader's Python and Tk, plus Pillow for pictures; the
  launcher installs Pillow or shows the command. It reads the original folder with the game's `RGN`
  files and shows that game's own menu frames, buttons and font.
- **Numbers.** Every number in the editor is decimal: Wake of the Ravager's area 50 is `RGN032.GFF`.
  Placement positions are pixels; squares count from (0, 0) at the top left.
- **Blocking** edits one grid byte per square. Red marks walls (192 and up), yellow obstacles (64 to
  95), blue edges and doorways (1 to 31). In Shattered Lands the low five bits also select the wall
  picture. Choosing a wall from another area changes that picture number everywhere on the map.
  Wake of the Ravager uses placed scenery and has no wall pictures in its stock files.
- **Placements.** The editor shows the initial placements; story scripts can move or remove them in
  play. In an existing area, deleting an object shifts the later object numbers in the placement
  list, which can break the area's stock scripts. Use a free slot, or move the object out of the way.
  **Edit** changes height, flags and the signed object number.
- **Name and colours.** `name` goes into the region in Wake of the Ravager (15 characters). In both games the Journal
  and the quests use it. Only Wake's layouts can change palette entries: a Shattered Lands map keeps its source's colours.
- **Menus.** `areaeditmenus.commands()` lists every menu line once: its name, action, tip, key, tick and when it can be
  used. The menus, the button bar (`BAR`), the keys and Help's list all come from it, so a new tool is one line there.
- **What to click next.** A tool that waits for the map calls `Editor.ask(text)`, which also shows the line above the
  map. The status line alone won't do: the square under the pointer takes its place at the first move.
- **A door being drawn** (`areaeditplace.DrawDoor`) keeps its marks in `found` and changes the layout once, after the
  fourth. Meanwhile `abroad()` names the other map, which `Editor.draw()` shows without a door in the layout.
- **A trigger just drawn** goes to its Scripts page (`StoryDialog`'s `drawn`), whose Apply puts it on the map.
- **Squares.** A box for a square, a box of squares or lanes is an `areaeditsquares.Squares`, whose **On the map** shows the map it is on.
- **A new script instruction** also needs a row in `areaeditadd.STEPS`, which **Add** lists. `anew`, `reveal-ruler` and `reveal-bound` are left out of it on purpose.
- **Flags.** `StoryDialog.switch` and **Apply** offer to make each flag or counter a page names and the map lacks (`areaeditflags.offer`). One that is made for a
  visit, a person's hours or the night is taken from `areaeditflags.idle`, or is new.
- **A map whose numbers another has taken since** (`arearenumber.py`): opening it offers it a free area number, and free
  places for the flags and counters that clash. The moves and sends inside it follow.
- **Map names** are in `areaeditmaps.py` (Shattered Lands' by hand, the sequel's from `ravlog.REGIONS`, an added map's from its layout).
- **Undo and Redo** keep whole layouts, packed (`areaeditsteps.py`). Call `before()` ahead of a change and `commit()`
  after it. `commit()` takes back what can't be drawn and drops a step that changed nothing.
- **The recovery copy** (`areaeditrecovery.py`) is `area-recovery-PID-TIME.json` beside the Loader: the layout, its
  path and what was last saved, written a moment after each change, and at least every ten seconds while they go on. One
  that can't be written is tried again, and the status line says so. A save, another map or a normal close deletes it.
  One whose editor no longer holds its lock (`area-editor-PID-TIME.lock`) is offered at the next start. It lacks what is still open in the Scripts window.
- **Saving and building.** **Save** writes the layout to `areas/sl/` or `areas/wotr/` beside the
  Loader. The Loader builds it at the next start (with Recompiled, a build made with the current DOS
  helpers). A layout it can't build is left out, with its file and reason under **Started without**,
  and the game still starts. Two layouts for one area: the mod's own map is built, or else the first in
  filename order, and the other is left out ("it repeats area N", `areas.install`).

The free areas (`areas.FREE`) are 1, 12, 16, 17, 19, 21, 22, 23, 24, 25, 32, 36, 37 and 46 to 98 in
Shattered Lands, and 53, 64, 70 to 73 and 75 to 91 in Wake of the Ravager. [Numbers past the games'
own](#numbers-past-the-games-own) says where those ends come from. The Grey Isles take eleven of the
Shattered Lands' numbers (1, 12, 16, 19, 21, 22, 24, 25, 36, 37 and 49) and edit area 20 in place
(`elven-pass.json`). The City of Draj takes four (46, 47, 48 and 50) and edits areas 11, 38, 40, 41 and 42 in place. That
leaves 17, 23, 32 and 51 to 98.

Remove a layout from the active folder and restart to stop building it. The game stores trigger
numbers and kept objects in saves. Each part of a map keeps its own from start to start ([how](#game-commands-and-saves)), so
another layout, person or trigger added later moves nothing in a save. Keep a save made outside a new map all the
same, and keep a layout installed while a save made inside it is in use. The Loader adds doors in filename order. A save made
before a door was added has the old triggers for the area where it was made: **leave and re-enter
that area** to see the door.

## What's here

The switch over one of the game's own maps ([the player's
steps](AREA-EDITOR.md#see-how-one-of-the-games-own-maps-works)) is three modules:

- **`areaexplain.Reader(stock)`** turns a part of a script into `Line`s (depth, text, whether every
  command in it is known). A part starts at an offset and ends at 15h, 19h or 31h outside its tests.
  Parts called by 13h and 14h, and a menu's replies, are written out where they are called, each once in an
  explanation, to `DEEPEST` calls and `LONGEST` lines. `unexplained()` counts what is left.
- **`areaview.Atlas(stock)`** finds what is on a map. It walks the area's master script (`MAS`) and the
  parts it calls with the tests on the way: 68h and 6Ah boxes become `Place`s, an exit when a part they can
  reach moves the party (5Eh, 7FFEh) to another area; a `Thing` takes the events of its object number. Events
  that only a GPL script sets up are listed too, with the numbers of all such scripts, whichever area it is for. Events
  are told apart by `Event.key`, which holds the other thing of a use (70h): one part can serve many pairs, as Wake's
  Pot and Scale do. A setup for an object a script picks as it runs (`the one just made`) is not under any object.
  Boxes a script works out as it runs, and those a GPL script adds later, are not on the map.
- **`areaeditview.View(editor)`** draws the marks (canvas tag `here`) and the panel. While it is on, the
  editor's clicks go to it and nothing else. It never writes to the layout.

A command left out of `KNOWN`, or an action of 22h left out of `ACTIONS`, shows as "Step 62h (meaning not
known)". Add one only when the program or a play shows what it does. `tests/test_areaexplain.py` holds the
counts, so a new meaning lowers a number there:

| Game | Commands in all scripts | Not known | Which |
| --- | --- | --- | --- |
| Shattered Lands | 67,566 | 100 | 62h (99), 32h (1) |
| Wake of the Ravager | 108,215 | 263 | 62h (76), 22h's actions 39 (40), 52 (37), 25 (36), 31 (25), 22 (23), 36 (11), 51 (6), 35, 53 and one set by a number (1 each), 32h (5), 07h (1) |

Fields without a name in `FIELDS` show by number, and changing one shows "(meaning not known)" too (these are
not in the counts). 62h gives a creature order 17, whatever that is.

Most meanings come from the programs' own handlers or from commands the Loader already writes. These come
from how the stock scripts use them, not from the program: special number 36 as the area, 38 as the one a
script runs for, 51h as a new line, 6Ch as picking up, 1Ch as losing sight, and the sequel's actions 21
(the party's size) and 27 (shaking the screen).

## Example layouts

Two optional [example layouts](../playtest/areas/) are in the source checkout (not in the release
zip). Each is a copy of a stock map with a patch of different ground by the return door. Copy the JSON
for one game into its active folder. **In Shattered Lands, `desert.json` (and its `flags/`, `imports/`,
`isles/` and `stories/` versions) use area 1, which the Grey Isles' `cliff.json` takes.** The Loader builds
`cliff.json` first and leaves the example out ("it repeats area 1"). While trying an example, move
all twelve Grey Isles layouts out of `areas/sl/` together (each requires another, and the seven later ones
need Act 1's four), and put them back together once the example is gone. Draj's nine are then left out too: its
villa needs the merchants' isle.

| Layout | Walk in from | Door in both maps | Arrival in both maps |
| --- | --- | --- | --- |
| `desert.json` | SL area 2 to 1 | columns 59–63, row 57 | (61, 60) |
| `tyr.json` | WotR area 50 to 53 | columns 74–78, row 83 | (76, 86) |

## Borrow pictures from the other game

The player's steps are under [Borrow pictures from the other game](AREA-EDITOR.md#borrow-pictures-from-the-other-game).
The editor looks for the second game where the Loader does and keeps its folder in the Loader's
settings. The game opened first decides the map format and rules. **Map numbers** marks saved layouts
that need both games. With either source missing, the Loader names the layout under **Started
without** and carries on with the rest.

Try the two layouts in `playtest/areas/imports/` in place of the examples
above. A borrowed tile entry looks like `[61,60,{"game":"wotr","area":50,"tile":2}]`.
A placement can end with `{"game":"sl","object":43}` instead of a local
number. These references stay in the JSON even after a move or a mirror.
Each player supplies both games. The Loader assigns local picture and object
numbers and maps colours to the new area's palette, including cycling colours.
Objects use the donor game's default palette (SL 1 or Ravager 50).

Treating zero-bit PLAN frames as clear on import is a consistency choice.
It keeps the imported mask identical to the picker's. The twelve Wake
BMPs with zero-bit first frames referenced by stock OJFF records are
956, 1111, 1126, 1314–1318, 1359, 1360, 1615 and 1616.
In [area 68 under DOSBox](../playtest/logs/2026-12-20-wake-ground.md),
objects 2958, 3109 and 3258 left the ground visible.

Ravager has no separate WALL pictures to lend to SL. Place its scenery
in Objects, then paint the impassable squares in Blocking.

A borrowed creature keeps its appearance, name and, for normal creatures,
its starting hit points. It starts peaceful with a local humanoid's combat
rules. A borrowed item uses the games' transfer table, then a local item
with the same name. If neither exists it behaves like a plain gem with the
borrowed picture. Inventory names follow the local item. Foreign spells,
special abilities, contents, conversations, quests and game scripts do
not travel with the picture. Keep the same layouts and their order when
returning to an existing save.

## Unused SSI art

**Objects → Unused SSI art** builds the previews and placements from
the same references. A map stores only the reference in the object
field and in the actor's `at` entry. Both installations are needed when
the reference comes from the other game.

| Reference | Installed source |
| --- | --- |
| `{"art":"ssi/cold-campfire"}` | SL BMP 989 frame 0 |
| `{"art":"ssi/lit-campfire"}` | SL BMP 989 frame 1 |
| `{"art":"ssi/magic-circle"}` | SL BMP 1235 frame 0 |
| `{"art":"ssi/giant","stats":{"hp":100}}` | Wake BMP, CBMP and SCMD 2900 |
| `{"art":"ssi/dragon","stats":{"hp":100}}` | Crimson Sands BMP 4856, and its CBMP (below) |

The scenery uses SL PAL 10 as its source. Remapping to the destination
keeps the fire cycle. Lit fires use picture 8103 plus the destination
area, so two palettes can coexist in the working object file.
`worldlights` puts a warm light 20 pixels below the top. These are
walkable props. Paint any barriers separately. All SL rows get ETAB
flag 08h, including the scenery.

The giant uses the same editable stats and local base as the Isles
giant (SL 308 or Wake 370). His own walking and combat banks share
a private picture number in Wake. SL uses adjacent pictures. SSI's
SCMD ends at the east attack. The Loader keeps the original sequences,
mirrors side steps, and adds the missing walks, stances and attacks
using the remaining walking frames. West has its own swing. Only the
private copy changes.

### The Dragon of Crimson Sands

`crimsonsands.py` reads the Dragon from the player's copy of Dark Sun Online: Crimson Sands. Nothing of that game is in the
repository or in a release. `crimson_dir` in the settings is the folder chosen in the editor. Without it the Loader looks in
the folders beside either game's whose names say Crimson Sands or Dark Sun Online. `OBJEX.GFF` counts when BMP 4856
has the Dragon's 24 or 15 frames and its side views' sizes.

- Version 1.0 has all 24 frames in one BMP: three standing, nine striking, twelve walking. The last version has the walk after
  the standing frames and the blows in CBMP 4856. Its front and back are 1.0's made taller, so 1.0's are stretched to the
  same sizes and both versions give one figure.
- The Loader makes the two frames neither version has, hit and fallen, from the side views.
- The colours go to numbers that every map shares (`WAKE`, `SHATTERED_LANDS`). Wake has the Dragon's olive greens, Shattered Lands
  hasn't.
- The foot points, the script and the record are the Isles figures' (`isles.BROUGHT`), on the braxat's base objects. The
  default numbers are the original *Wanderer's Journal*'s, p. 89, without the breath, the spells and the psionics.
- Without the file `isles.build` takes the braxat's pictures (`STAND_IN`). The map, its numbers and its saves stay the same.
- `launch.prepare_patched_game` keys Shattered Lands' copies by the file (`crimsonsands.stamp`), so a copy added later
  shows at the next start. Wake's maps are built at each start.

## Grey Isles creatures

**Objects** → **Isles art** offers the mod's own figures, in `art/grey-isles`. The player's steps are under
[Place a Grey Isles creature](AREA-EDITOR.md#place-a-grey-isles-creature). A placement and its actor anchor name the
figure by the same reference, in place of a signed object number:
`{"art":"grey-isles/dirssa","base":84,"stats":{"name":"Dirssa","hp":39}}`.

**The stock record under a figure.** `base` is the game's creature whose record it takes:

- The two columns of `isles.BASES` are those numbers in SL and Ravager, for 19 figures with a book profile.
  `isles.ART_BASES` holds the other 40 (listed in the [art README](art/grey-isles/README.md#act-1-additions)).
  Twenty-four of them, such as the silt runner, the captain and the jaguar, have a profile too (`islesrules.PROFILES`).
  The rest, such as the shaman and the relic trader, are art alone. They take the stock record's rules, so give them
  `stats`.
- People use people of the same game and the giant a half-giant. The ssurran forms use object 84 in SL (it wears
  picture 280) and the yuan-ti (432) in Ravager. The wall-walker uses the Dark Spider (53) or the Umber Hulk (403). Its
  pictures show eight legs and a stinger, and its attack uses claws and fangs. See the [book
  conversion](../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).
- The stock creature's equipment and plot scripts stay behind.

**Stats.** A reference can omit them or give just some. The Loader and the editor both keep the values to the ranges
beside the fields (`isles.LIMITS`).

- `side` is the combat faction: 4 in SL and 1 in Ravager for a friendly creature. A fight switches it to 2 or 7.
- `"abilities"` are STR, DEX, CON, INT, WIS and CHA, six numbers from 3 to 25 (JSON only). They work as on any sheet.
  Monsters stay at 12s when the book's attack already holds their strength (the giants' 2d8+8). People who fight get
  scores (the house's soldiers, 17/18/18/12/16/12).
- A profile may have three sets of blows, as the jaguar's front claws, hind claws and bite. One marked `armed` (the
  spearmen and leaders) strikes once with its weapon, the second set (the bite) beside it.
- A kank has the thri-kreen's race, so from the 5th level its bite can paralyse, as that race's does in both games.
  `sizes.borrowed` keeps it a large monster everywhere else. Give a kank no goods: a dead creature of that race that
  carries something leaves a thri-kreen's body.
- A layout `sheet` whose `hp` is below its `max hp` puts somebody down hurt (Draj's drained templar, 24 of 100). Both
  games fill everyone they put down to the most (SL 6836Ch, Wake 22996h), so the map's script writes the fewer points
  afterwards (command 40h, `areastory.HIT_POINTS`). Wake's field is worked out from its tables, and no map uses it yet.

**Pictures.** The Loader makes private OJFF and RDFF records and shares the pictures between placements of the same
figure. SCMD uses the anchor of each frame. In SL the adjacent picture holds the attacks, hit and death; in Ravager the
combat bank is the CBMP of the same number. In the [DOSBox tests](../playtest/logs/2026-12-17-area-creatures.md), with 16
figures on one map, the highest counts were 47 of 300 picture slots in SL and 23 of 300 in Ravager. Other pictures on
the map and spell effects count too.

**Faces.** An actor's optional `face` takes an Isles face by name or one of the game's portraits by number
(`ssiart.FACES`): 34, 89, 90 and 111 in SL, and 9, 13, 38, 53, 78, 85, 114, 148, 171, 172 and 174 in Wake. The compiler
checks that the destination's GPLDATA has the PORT and emits command 54h with that number. Our faces are in `isles.FACES`
(Dirssa, the merchant family, the druid, Kivssan), `EXTRA_FACES`, `MORE_FACES`, `DRAJ_FACES`, `KIND_FACES` and
`LATE_FACES` (the two optional fights').

### Disguises that fall

Nine figures have a second set of pictures, for the change into a doppelganger: Dirssa, warrior, female, chief,
patriarch, matriarch, daughter, guard and agent.

| Action | Editor | What it does |
| --- | --- | --- |
| `{"reveal":"self"}` | `reveal self` | The speaker changes. |
| `{"reveal":"Masks"}` | `reveal Masks` | A group changes. |
| `{"reveal":["self","Hall masks"]}` | `reveal self, Hall masks` | Both together. |
| `reveal-ruler` | `reveal-ruler self` | The same, ending in the ruler's figure. In a list only the first name gets it: the others are his court and turn into doppelgangers. |
| `reveal-bound` | `reveal-bound self` | As `reveal-ruler`, with the actor's `"bound"` stats laid over the `"unmasked"` ones (`{"ac":2}` while the face-binder holds him). |

- **One reveal to a script.** A second leaves the first only half changed, as the game keeps one arrival routine.
- **The true form's stats** are the actor's `"unmasked"`, for example `{"level":9,"hp":65,"ac":0,"thac0":11,"xp":3000}`
  for the greater doppelgangers behind the patriarch and Dirssa. Each form is built once, however many reveals name it.
- **The true form's goods.** The `loot` of an actor with `unmasked` belongs to the true form. The disguise carries
  nothing, so nobody can pick its pocket, and the body has it after the fight (Dirssa's ring).
- **In a talk or a trigger** the change plays as a short walk one square south. That square must be open and the game
  running (the look pointer pauses it). The last walk's no-orders routine removes the temporary figures and starts the
  fight at the original squares.
- **In `attacked` and `killed`** there is no walk: each true form takes its disguise's place at once and the fight goes
  on. Give a disguise both, or one struck before its talk dies as the figure it wears, without the true form's goods.

### Ssurran combat limits

The three natural attack sets on the sheet give a rate and damage for
every round. A second set would bite every round. Neither game's stock
on-hit properties or encounter script events expose an extra physical
strike conditioned on desperation. Tari bites and the damage riders in
the [record survey](../reports/round-7-records.md#special-properties)
are fixed effects. The editor retains the 1d8+4 claw. The conditional
1d4+4 bite in *Terrors Beyond Tyr*, AD&D 2e p. 103, remains open.

SL kind 19 halves fire. Wake's damage routine at 85052h selects shared
immunity and half-damage masks at DS:2588h and DS:25ACh. The Magic panel
already offers those classes. Class 1 adds poison immunity to half fire.
Class 6 halves cold and electricity as well as fire. Neither gives a
ssurran's exact protection, so the Wake default remains class 0 (normal
fire damage). Changing a shared mask would affect stock creatures too.

## What the layout records

One version 1 JSON file per map. An edit left out keeps the template's.

| Key | What it holds |
| --- | --- |
| `game`, `source`, `area` | `sl` or `wotr`, the stock map it starts from, and the number it is built under. |
| `tiles` | `[column, row, stock area, tile number]` for each square changed. The Loader reuses unused tile numbers for tiles of other maps. |
| `grid` | `[column, row, byte]`: what a square blocks. |
| `walls` | `[local wall number, stock area, stock wall number]`, both wall numbers from 1. |
| `objects` | `[index, [x, y, height, flags, object]]`, the index a stock placement's, from 0. A null index adds a placement and a null record deletes one. |
| `name`, `palette` | Wake only takes palette entries of `[index, red, green, blue]`, each colour from 0 to 63. |

- New maps use drawing order. Existing maps keep the original order and put additions at the end.
- In Shattered Lands the Loader sets flag 08h on every placement it writes. The game stops reading an area's things at
  the first row without it.
- A thing's record (OJFF, byte 10) can hold a height too, which the game takes off on the first visit only. So a thing
  laid at another height moved between the first visit and the second. The Loader lays such a thing as a copy without a
  height, at the place the layout gives (`areaart.Imports.level`).

The optional `grounds` lets a map use the game's own plain ground under our
tiles, so none of its pixels sit in our files. An Isles set names one or
two `clear` colour numbers. Wherever a tile holds one, the builder puts the
stock ground there. For each set used, `grounds` gives an area and four tiles
per clear colour, in reading order: `"grounds":{"maze":[[27,19,18,7,6]]}`. The
four repeat in twos both ways, as the game lays them, so one of our tiles
may take four numbers on the map. The set lists designs that show only a little
ground under `still`. Those keep to the first of the four and take one number.
A ground that is one tile four times over takes one number for every design.
A map using a set with `clear` colours needs this entry, or the bare
colour shows. The editor keeps it when it saves.

The optional `recast` borrows a set of the game's own cliffs for a map with other
ground and colours. Shattered Lands builds the coasts and crags of areas 2 to 5 from
one set, and area 5's numbers are the ones to use:

```json
"recast": {"5": {"kit": "cliffs", "ramp": [96, 97, 98, 99, 100],
                 "land": [[33, 166], [33, 167], [33, 175], [33, 176]],
                 "low": [[33, 151], [33, 152], [33, 173], [33, 159]]}}
```

`ramp` gives colours of the map's palette for the rock, dark to light. `land` and `low`
are the four tiles of the ground above and below the cliff, each `[area, tile]` or
`{"art": "grey-isles/druid", "tile": 103}`. After that `tiles` entries name area 5's
rock faces, and `walls` entries its wall pictures 1 to 12, which are the rims
along the north side. A rock tile showing at least 48 pixels of ground follows the ground's four
tiles, so it may take four numbers. A map short of numbers can raise that with `"open": 80`,
to 256 at most. `art/grey-isles/recast/cliffs.json` holds our own stencils of
where the ground shows and none of the game's pixels.

The game only ends this rock against a rim, so it has no piece for a cliff that ends in open
ground, and the top of such an end shows a straight cut. Wall pictures 101 and 102 are our own
crown for it, drawn in letters under `edges` in the same file: put `[13, 5, 101]` and `[14, 5, 102]` in `walls`
and lay 13 and 14 on the row above the end's two squares.

`areacliffs.py` lays them. The game's cliffs go up or down one row at most over each
pair of columns, and `Terrain.slab(north, south)` keeps to that. Give it the corners of
a piece of high ground, west to east. It works out the tiles, the rims, the ends and the
squares the rock closes. Lay the pieces from north to south, so each covers the
face behind it, and pass `crag=True` for a rock that stands on the ground.

The kit `ruins` borrows area 31's broken brick walls, for the key `"31"`. They stand on one ground
all round, so `land` is that ground and `low` is the same ground in a wall's shade. Give one tile
four times where the numbers are short: each piece then takes one number. A layout with this kit
can't use area 31's plain sand under its own name, as the kit would colour it: use a set with `clear`.

- A wall across the map is two rows of face: tiles 67 to 72 over 80 to 85. Wall picture 22 is its
  top course, on the row above, and tile 95 its shade, on the row below.
- Where it has fallen only the lower row is left, 87 to 89 with pictures 27 to 29 above. Picture 23 over
  tile 86 steps down from the full height and 24 steps up to it. It ends in tile 104 with picture 25 in the
  west, tile 90 with picture 26 in the east.
- A wall down the map is 56, 53, 57 and the shade 60. Rubble on it is 100, then 109 and 119 in turn, then 127.
  It ends in 129, 96, 97 over 130, 105, 106. Its north end is picture 22 with 19 and 20 beside it.
- Corners: 92, 101 and 111 down the west side where a wall across comes in from the west, and 53
  in place of 56 or 57 on the row above the face where one goes out.
- Walls take grid 192. Ground with rubble or shade on it is open.
- `arearuins.py` lays all this from a list of walls, and leaves out `low`: without it the builder darkens
  the land itself.

The kit `dungeon` borrows area 28's stone walls and its floor, for the key `"28"`:

```json
"recast": {"28": {"kit": "dungeon", "ramp": [80, 80, 81, 96, 80, 17, 18, 19, 58, 101, 20, 21, 102, 24, 25, 103, 26, 26, 27],
                  "floor": [83, 84, 84, 85, 86, 87, 88]}},
"walls": [[1, 28, 1], [2, 28, 2], ...]
```

`floor` is a second ramp for the floor, dark to light, so this kit takes no `land` or `low`. With one colour for
each step of the kit, every colour goes where you put it. `areadungeon.py` lays the set. Start from solid
rock, take the holes out with `dig(west, north, east, south)`, and `lay()` gives the `tile`, `wall` and `grid` of
every square, shade included. Its rules lay area 28 itself again from nothing but its rock, with 99.5% of the
squares the same (`test_areadungeon.py` checks it):

- The wall north of a hole shows three rows of face, and the walls beside it take a column each. So a passage
  across the map three squares wide is dug six rows high, and one down the map five columns wide.
- The floor runs one row on, under the top of the wall to the south: a wall picture, 1 to 8, over open ground.
- Two walls side by side end on the same row or at least three rows apart. The set has no pieces for one or
  two rows, and `faults()` lists where that happens.
- A wall that ends beside an opening slopes there, and its end shuts one column more.
- Shade falls two squares to the south-east, from the foot of a face and from walls that run down the map.

Shattered Lands keeps walls and creatures in one store of pictures, by number alone, and loads the walls first. Wall
`n` of area 12 is picture 1200 + `n` - 1, so walls 5 and 6 took the numbers of the wyvern's two pictures (1204 and
1205), and the wyverns fought unseen (played, 2026-12-25). `[5, 0, 0]` in `walls` leaves a number empty; lay the
wall under a free one. **Check area** counts such clashes.

The kit `houses` borrows area 11's cut-away houses, with the sand, trodden earth and paving they stand on, for the
key `"11"`:

```json
"recast": {"11": {"kit": "houses", "ramp": [204, 203, 134, 136, 138, 137, 139, 140, 142, 141, 143, 150],
                  "floor": [195, 196, 130, 103, 104, 105, 107, 106, 108, 109, 110, 111]}},
"walls": [[1, 11, 1], [2, 11, 2], ...]
```

`ramp` colours the brick and `floor` the grounds. Area 11 draws both with the same colours, so the kit's `stone` gives
the columns of each tile that show wall, and all else takes `floor`. Without `recast` the brick turns bright red on
the arena's palette, for its darkest colours are other things there. Draj's market is built this way.

The editor's town (`areahouses.py`) gives the kit a `land` as well: the four tiles of the map's own ground. The kit's
`land` and `shade` stencils then show that ground beside the walls, lit and shaded, and `floor` colours only the paving
and the trodden earth. A map made from area 11 leaves `ramp` and `floor` out and keeps its colours.

Wake's own cliffs are the same pictures, but it has no wall pictures. A Wake layout names the
kit `"-5"`, its rock tiles `{"game": "sl", "area": 5, "tile": 19}`, and its rims by square:
`"rims": [[40, 22, 5], ...]`. The build makes them scenery with the flag 20h, as Wake's own
rims have, and the editor leaves them out of **Objects**. The crowns 101 and 102 work there too.

`areacoast.py` draws on a layout, and the editor's **Cliffs** (`areaeditcliff.py`) is its window:

```python
grounds = areacoast.Grounds(land, low, ramp)     # as in "recast", or None for the map's own
drawn = areacoast.draw(stock, layout, "ground", squares, grounds)   # or "crag", "front", "back"
drawn.layout, drawn.squares, drawn.left          # a new layout, what changed, tile numbers left
```

- `squares` are those inside an outline, or along a line.
- `slabs` turns an outline into slabs. Each has a point in the west and one in the east, where the
  outline reaches out furthest, then every 6 to 12 rows. The two sides are chosen apart, so they don't mirror.
- When the outline meets an island closed by cliffs all round, `draw` takes the island up and lays both together.
  Rocks standing on it go back in place. Without closed cliffs, `join` drops the new face where
  the old ground goes on.
- `grounds` reads the map's cliffs, or the commonest open and blocked ground on each of the four squares of a block.

`areawalls.py` draws the kits `dungeon` and `ruins` on a layout, and the editor's **Walls** (`areaeditwalls.py`) is
its window:

```python
drawn = areawalls.draw(stock, layout, "room", points, use, worn)   # or passage, rock, wall, house, breach
```

- `use` is `Colours(ramp, ground)`, or None for the map's own. `worn` goes from 0 to 2 and is for brick alone.
- A dungeon is read back from its tiles, so rooms join whatever stands on the map. Only the squares whose
  picture changes are written. `carve` moves an edge up to two squares where the set has no piece for the drawn one.
- The dungeon's south wall is open ground in the games, and the rock behind it stops the party. Where open
  ground lies behind instead, `close` blocks those squares.
- Brick is kept as a list, `"ruins": [["across", 10, 5, 29, 1], ...]`: the direction, the row or column, the two
  ends and how worn it is. Each drawing lays the list again and writes the squares whose piece changed,
  so one painted by hand stays until its own piece does.
- A town is kept as its strokes, `"town": [["house", 1, 10, 10, 24, 22], ["door", 1, 15, 22, 17, 24], ...]`: what was
  drawn, the floor (0 the map's ground, 1 paving, 2 trodden earth) and the box, or a street's squares. `Town(strokes)`
  replays them, so a doorway opens only the walls drawn before it.
- In Wake a rim takes a fourth number, its kit's area: `[40, 22, 5, 31]`. Those hide who stands behind them
  and have no flag. Walls take 64 there, as Wake shades the ground beside a 192 by itself.

`areascatter.py` puts loose pieces on open ground (**Scatter**, `areaeditscatter.py`). `loose(stock, area)` gives the
small scenery of a map that stands on open ground by itself, and `scatter(stock, layout, squares, picks,
thick, seed)` places it in clumps by the foot of its picture, nearer to walls as in the games (`habits`).
`areaeditcompare.py` is **Compare**; its figures come from `arealook.py`. `areastory.memory` counts the saved numbers for
the bar in **Scripts**.

The optional `door` joins the map to another. It is one such entry or a list of them (`areas.doors` reads both), with
`from`, `outside`, `enter`, `inside` and `leave` in the order the window shows.

- The Loader registers the two rectangles in the area scripts and adds the party's moves to an existing GPL script. Each
  gets a GPLI entry, so that the return trip still works after loading.
- A save knows a door by that entry. So each door past the first has an `id` of its own that stays as others go
  (`areas.with_door`).
- `from` can be an added map. It then counts as required, whichever of the two is built first, and its encounters' visit
  flags are cleared on the way out as this map's are. The editor shows an added map as its file was saved
  (`areapiece.shown`).
- No door may bring the party onto a door another map has there (`areas.apart`). The Loader leaves out the map built
  later, and the editor refuses the door and tells of one in **Check area**.
- In Wake a map of rooms (the Mines) starts with its first room's view limits, and the game's own doors set the right
  room's after the move. For a party from an added map the Loader opens the limits to the whole map (`ravview.py`).

A new area doesn't inherit the source's story scripts. Only commit layouts you made yourself.

**Save** writes one format (`layoutfile.text`): short values on one line, long
tables packed. A tool that writes layouts should use it too, or run
`python -m dsloader.layoutfile FILE...` on them, so a change reads as a few lines.

The editor shares the play kit's renderer, ported from John Glassmyer's
[region-tool in dsun_music](https://github.com/JohnGlassmyer/dsun_music)
(MIT, copyright 2018 John Glassmyer).

## Area scripts

Try the [player guide](AREA-EDITOR.md#bring-the-area-to-life) for the first conversation.
There are two [working examples](../playtest/areas/stories/), one per game. Use
the story version of desert.json or tyr.json in place of the plain example.
Start from a save outside the map and enter through the door. A save from an
earlier visit can still have the old people, chests and triggers.

For a stock example, open any area, then **Scripts** and **Read scripts**.
Pick an area number, a named object event or a script number on the left.
The numbers before the steps are positions in the script. An object's event
opens at its entry point. Scroll to follow a call or an answer. Commands without
a known description show their hexadecimal command number and decoded values.
The view reads the installed game and cannot change it.

### What goes in a layout

- **Quest flags** adds a name to `flags`. The editor picks the first free
  bit and shows which bits other layouts use. Stick with the same spelling
  and capitalisation in instructions.
- **Placement** applies to the selected creature or container in Objects mode.
  Each entry in `actors` has `at` equal to the feet's pixel x, pixel y and
  positive stock object number in a three-element array. Moving the placement
  moves its script. Deleting it removes the script. A pair of identical
  objects on the same pixel must be separated first.
- A creature has `mood` set to `peaceful`, `talk`, `hostile` or `merchant` and can have
  a `group` name. A talking creature has a `talk` list, and [a merchant can have
  one](#merchants) too. Each element has
  `text` and can have `answers`. Each answer has `text` and optionally
  `next`, the line number starting at 1. Omit `next` to end. A line without
  answers waits for a click and ends. Use printable English keyboard characters,
  up to 240 characters in a line and 50 in an answer, or 48 in one that leads to another
  line: the games cut the rest. Use up to 128 lines. A line
  can hold 20 answers, of which eight can show at once: the builder tries the `if` and `unless` of all of them. With more than
  12 different flags and facts among them it doesn't try, and counts every answer as showing.
  When every answer has a condition, the builder adds "Goodbye.", which is one of the eight.
  Answers can return to earlier lines.
- A chest, body or other container has a `loot` list of stock item numbers.
  This replaces its contents. Use the search field above the item list to
  find an item by name or number. When both games are installed, the list
  includes the other game's items too. Use **Add SL items** or **Add WOTR items**
  to locate a missing installation. A borrowed entry such as `sl/1011`
  stands for `{"game":"sl","object":1011}` in loot, give and take actions.
  A borrowed actor uses the same reference as its placement for the last
  part of `at`. Give it conversation or orders just like a local creature.
  Only the rules described under **Borrow pictures from the other game** apply.
  **Restore stock** removes this placement's
  changes.
- **Furniture and bones that are only pictures can hold things too** (`islesart.holds`): crates, jars, cupboards,
  shelves, junk, bone heaps and the like, in both games. The build gives the piece a container's record (1330 in
  Shattered Lands, 2201 in Wake) and keeps its picture and its Look name. That record is *fixed*: a click with the eye opens
  the contents at once, and nobody can carry the cupboard off. The games' loose chests and bags (1063, 1060) are
  *liftable*: they show their Look box first, whose third button opens them, and go into a pack like any item. Any other
  picture says "Choose an openable chest or a hostile creature". An empty `loot`, `[]`, is an empty one, as about
  half the games' own are in the places people live.
- **How much to put there**: the games leave [one to four plain things](#small-finds) in a piece.
- A creature who starts peaceful or talking may carry `loot` once a `fight` or an `ambush` names its group, or its own
  talk or reactions fight. The items are added to those it already has, so don't list what the game's own creature
  carries (`playtest/npcgear.py` lists it). An empty `gear`, `{}`, takes that away: a townsman with empty hands. With
  no weapon in the `loot` either, somebody on one of the game's armed bodies is drawn with empty hands too, where there is such a picture
  ([the bodies](DEVELOPMENT-CONTENT.md#the-games-peoples-gear)).
- `"light":"torch"` or `"light":"lantern"` on a creature with a `mood` puts that light in its hand, in both games
  (`arealights.py`). The build keeps the person's own object number with the light in the fifth place of the area's row
  in `dos/<game>-areas.json`, and the running Loader lights whoever has the number (`npclights.live_rules`), on
  another map too after a `send`. It behaves as the approved people's lights do
  ([GRAPHICS](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights)): drawn at night, and by day where the sky is roofed;
  out when they die; a foe's is a real item on the body. A new map with no `sky` counts as roofed. A
  disguise's light goes out at its `reveal`. A layout with no `light` leaves the marker as it was.
- `"spells":[8, 200]` on a creature with a `mood` gives it [spells of its own](#a-creatures-own-spells) by number, up
  to 7 in Shattered Lands and 15 in Wake.
- **Triggers** adds entries to `triggers`. Each has a `rect` array giving
  column, row, width and height in squares and an `actions` list. Drag the
  orange marker in the area to move it. Shift-click to work underneath.
- **Undo** and **Redo** in the window go through its own steps: a new page, a button that changes something, or what
  was typed on a page. In a text box the keys take back the typing first.
- **Apply** checks the scripts and returns to the map, where the whole visit is one step for **Undo**. **Save** writes
  the layout. If the Loader leaves a file out, check **Started without** for the filename and reason.

### Small finds

What the games' own maps hold for a party that looks around, counted over both games (2026-12-23), and what the Isles and
Draj follow:

- **Lived-in places** have many containers and leave about half of them empty: SL's area 14 has 27 (16 empty), the slave
  pens (41) 12, the cave of area 39 about 22; Wake's 69 about 48, its 51 22. **Caves** have 5 to 12. **Open desert** has none or one;
  SL's area 5 is the exception, with six skeletons.
- **In them**: one to four plain things. A knife, a club, a belt, boots, a cloak, arrows, a torch, food, 5 to 25 ceramic pieces.
  A ring, a gem or a scroll is rare, and lies in the harder spots.
- **Whose they are**: people at home don't mind an ordinary chest being opened. Only some of the story's things have an owner
  who speaks up (SL's scripts 122, 124 and 203; Wake's 63 and 185).
- **Never put there**: the gems of Llod's obelisks (1347 to 1352), Dinos's necklace (1107), the poisoned guava (31031),
  the quest's grain, rope and water (1213, 1254, 30106, 1095) and the story's items from 30000 up.
- **Where the party can see it**: the eye finds a piece only where nothing drawn after it covers it, so not behind a
  tree or on a cliff's edge, and within a square of open floor. The square under the piece's top left corner counts: if that
  one blocks sight (80h in the grid), as at a wall's side, the eye stays red wherever the party stands.

`tests/test_areafinds.py` holds both games to it. The Isles' finds are listed in [their page](areas/sl/README.md#small-finds), Draj's in
[its own](areas/sl/DRAJ.md#small-finds).

### Writing lines, replies and actions

Write the words themselves in the games' own voice: [the Grey Isles writing
style guide](grey-isles/WRITING-STYLE.md) has the sentence lengths, words,
punctuation, tone for each kind of speaker, box limits and a checklist.

Start a line with `Line` and its text. Use `Answer 2` followed by the reply to
go to the second line, or `Answer end` and the reply to finish. Put each
instruction on its own row under the line or answer it belongs to. A trigger
uses the same instructions without a speaker. Conditions check before the
line or trigger runs, or before the answer is offered. The editor supplies
a way out when all answers are conditional.

| Instruction | Effect |
| --- | --- |
| `if The watch` or `unless The watch` | Run when the flag is set or clear, respectively. All conditions must hold. |
| `set The watch`, `clear The watch` | Turn just this flag on or off. |
| `give 1011`, `take 1011` | Give one item to the character talking, or take one from the party. Use a local number or a reference such as `give sl/1011` in Ravager. |
| `money 10`, `xp 50` | Give ceramic pieces or party experience. |
| `fight self`, `fight Raiders`, `fight Camp, Guards` | Fight the speaker or everyone in the named group. Name all the groups in one `fight` (`{"fight":["self","Camp","Guards"]}`): the later groups' living, those on the map, join the same fight, and a second `fight` in the same script brings nobody. A trigger needs a group. |
| `reveal self`, `reveal Masks` | Change a disguised speaker or group into doppelgangers and fight. |
| `remove 39 85` | Take away the usable scenery at that square for good. Its picture goes, but not its shut squares: `unblock` those too. |
| `leave` | Remove the speaker from the map. `leave Young` removes everyone in the named group (the ssurran young freed from the pens). |
| `if purse 100`, `pay 100` | Offer a reply only when the party has 100 ceramic pieces, and take them (a bribe or a fee). Without the money `pay` takes nothing and says so. |
| `if fact 138` | True when the game's own yes/no number 138 is on (1 to 755, read with variable 8Dh). Shattered Lands turns 138 on once the war is won. A layout can only read these. |
| `if here 29` | True when one of the game's own people or creatures, by object, is alive on this map (`{"here":29}`). For the layout's own, use `gone`. |
| `if letter 3` | True when the party stopped letter 1 to 4 of the [four messengers](DEVELOPMENT-CONTENT.md#the-four-messengers) (`{"letter":3}`). False means that it arrived. Shattered Lands only. |
| `if has brought 30063`, `take brought 60/letter` | An item by what it was in Shattered Lands, for `has`, `quantity` and `take` in Wake of the Ravager: a stock object, or a layout's own item by its area and name (`{"has":{"brought":30063}}`, `{"take":{"brought":{"area":60,"item":"letter"}}}`). `carried.brought` finds its object after the transfer. |
| `if past won the last battle` | A deed the party [brought from Shattered Lands](DEVELOPMENT-CONTENT.md#what-a-party-brings-into-the-sequel) (`{"past":"won the last battle"}`, a name of `carried.FACTS`). Wake of the Ravager only. |
| `message The path is clear.` | Show a message and wait for a click. A message of an award ("The party gains 3,000 experience points!") plays the game's own fanfare: sound 53 in Shattered Lands (GPL 74), 221 in Wake of the Ravager. |
| `sound 72` | Play one of the game's sounds, 1 to 255 (command 5Dh). |
| `say Who goes there?` | The creature's own words outside its talk, under its portrait. Only in a creature's scripts. |
| `voice tectuktitlay Visitors! Come in.` | Someone who isn't on the map speaks, under a face of ours (`isles.FACES`) or the game's, by its number: `voice 32`. In JSON `{"voice":{"face":"tectuktitlay","text":"..."}}`. |
| `hurt 12` | Each member of the party loses 1 to 12 hit points, a roll each, with the sound of a blow. Shattered Lands only. |
| `graze 3` | `hurt` that nobody falls to: whoever has no more than 3 hit points left is missed (the stones in Draj's arena). |
| `scatter 1385, 1386` | Set each of these items down within five squares of the party's leader, for anyone to pick up, as the arena's crowd throws its money (SL GPL 2 at 1EDh). Up to 20. Name one as often as there are of it. Use it in the open, away from the map's edge. Shattered Lands only. |
| `talk` | Open the creature's talk. Only in the scripts of a creature that has one, as the last instruction (inside a `when` too): nothing after it would run. |
| `talk Judge` | Open the talk of somebody else: the first of that group who has one. In a search (right after a `spawn` has brought them in), in a walked-on trigger, or in a `hooks` entry in place of one of the game's own talks. The last instruction too. |
| `anew 2059` | One of the game's own things on this map, by its object, stands as the map first had it, whatever was done to it since: the arena's gate, open again. Played in Shattered Lands only so far. |
| `heal 25` | In a talk: take a healer's fee and heal the party. Without the money it takes nothing and says so. |
| `walk 61 60` | The creature walks to that square. Only in its own talk or scripts. |
| `if quantity 1011 >= 3` | True when the party carries that many of the item. `count` is for the layout's own counters. |
| `move 2 61 60` | Move the party to area 2, column 61, row 60. Make sure the destination exists. |
| `toggle 108 23` | Show the other frame of the usable scenery at that square: the closed and open pictures of a seal, a glyph door or barred hold. A second toggle shows the first again. The game keeps the frame shown, and squares unblocked, across other maps and through a save and load. Toggle once when the thing opens, never again on arrival: a second toggle shuts a door the party opened. |
| `show Crowd`, `hide Crowd` | Bring in a [group of pictures](#a-crowd), or take it off the map. Nobody is there until the first `show`. The save keeps which it was. |
| `unblock 96 66`, `block 96 66` | Open or shut a square of this map for walking and sight. |
| `when if Promised` ... `else` ... `end` | Run the rows inside only when the tests hold, and the rows after `else` when they don't. Indent the rows inside. Stack `if` and `unless` rows right under `when` for more tests. Blocks can nest. Give and take items outside a block. |
| `offer 1500, 1500` ... `else` ... `end` | Only in a talk. Give all these items (up to 4) and run the rows inside, or, if the speaker's pack can't hold them all, give none and run the rows after `else`. The `else` must be there. |

`toggle` and `unblock` use the game's own commands for the Sewers' secret
door (SL GPL 137 at 19C7h: 22h with 5 for the picture, 11 and 13 to open the
square, 10 and 12 to shut it; at 1A8Ch the same door shuts again) and the plank
bridge (SL GPL 96 at 94Ch). Neither stock area repeats them on a return.

The picture change needs an animation script on the object: 22h 5 plays the
object's SCMD (OJFF +0Eh) from slot 34, and a second 22h 5 plays slot 0 again.
The Sewers' wall and grate have SCMD 153 and 147 for this. Imported Grey Isles
scenery named in `islesart.TOGGLES` gets a two-step SCMD of its own (slot 34
shows frame 1); any other scenery has none, so `toggle` on it changes nothing.
The game draws an object with an SCMD from the step's own offset (bytes 5 and 6)
and ignores the OJFF's, so each step repeats the anchor. Steps of 0 would stand
the scenery half its width to the right and its height too low.
A `switch` is built on the lever (SL 2243), which plays its object's SCMD at
every Use. On such scenery the builder starts the switch's script with one more
22h 5 to cancel that, so the picture changes only on a `toggle`.

`when ask Do you climb down?` puts a yes-or-no question to the player, as the
game does at a way out (SL GPL 60 at 0A0Eh: the words, then command 38h). The
rows inside run on yes, and those after `else` on no. In JSON the question is
the branch's `"ask"`, in place of `if` and `unless`.

On a walked place, the game runs the script at **every square** the leader steps on inside its box (SL caller 20087h), so a No was followed by the same
question a step later (issue 2007). For a question with no `else`, `areastory.py` lays the box out empty once it is asked (command 6Ah with size 0) and
puts boxes of one square around it, whose script lays the whole box again: the question comes once a visit (`asks_again`, `Story.round`).
Of two boxes on a square, the first found wins. A save keeps the boxes as they stand. Each such question takes up to 4 more boxes (`arealimits.py`).

In JSON, a flag condition uses its name as the value of `if` or `unless`.
Actions run in order. Each is an object with one key, such as
`{"set":"The watch"}`, `{"leave":true}` or `{"move":[2,61,60]}`.
A branch is `{"when":{"if":"Promised","actions":[...],"else":[...]}}`, with
`unless` beside or instead of `if`. The build refuses more than 28 tests inside one another (`areastory.DEEPEST`): at 32
both games stop.

A `message` in a talk shows as narration, with no face, and the speaker's face comes back for the next line. Put it on a
reply, before the next line. Between a line and its replies it runs into the line's box, and a `say` after it is gone when
the replies come up. For a gift, put the flag and the XP inside `{"when": {"if": {"has": {"item": "relic"}}, ...}}`, so
that the line is offered again to a character whose pack was full ([when a pack is full](#when-a-pack-is-full)).

### Every key in JSON

The Loader refuses a key it doesn't know in most of these places.

| Where | Keys |
| --- | --- |
| An action | `set`, `clear`, `add`, `sub`, `setcount`, `give`, `take`, `money`, `pay`, `heal`, `xp`, `sound`, `message`, `say`, `voice`, `hurt`, `graze`, `scatter`, `talk`, `fight`, `ambush`, `reveal`, `reveal-ruler`, `reveal-bound`, `leave`, `send`, `spawn`, `show`, `hide`, `anew`, `walk`, `move`, `open`, `close`, `remove`, `toggle`, `block`, `unblock`, `rest`, `shop` ([a merchant's own](#merchants)), `when`, `offer`. Up to 64 actions in a list. |
| A test | A flag's name, `has`, `quantity` (`[item, ">=", 3]`), `count`, `dead`, `gone`, `here`, `purse`, `fact`, `letter`, `past`, `check`, `skill`, `chance`, `hour`, `festival`, `class`, `race`, `member` (up to two in one condition). |
| A `when` | `if` and `unless`, or `ask`; then `actions` and `else`. |
| An `offer` | `give` (a list of 1 to 4 items), `actions` and `else`. |
| A creature in `actors` | `at`, `mood`, `face`, `talk`, `group`, `sheet`, `gear` (slot to item), `loot`, `shop`, `prices`, `sight`, `attacked`, `caught`, `killed`, `arrive`, `spells`, `light`, `unmasked`, `bound`. A `loot` or `shop` list holds up to 40 items. |
| A thing in `actors` | `at` with `loot`, `lock` (a test) and `trap` (true) for a chest; `use` for a Search, or `switch` (a lever), `door`, `water` or `rest`. |
| A `use` | `if` and `unless`, `actions`, `flag`, `closed`, `shut` (`if` or `unless`, and a `message`: another line in place of the closed one while it holds), `empty`, `trap`, `pick`, `skill_xp`, `key_xp`, and `again` (`{"actions":[...]}`): what every later search does once the find is made, in place of the closed line. It can't stand beside `empty` or in a `switch` or `door`. It gives no items and does nothing during a fight. `shut` can't stand beside `pick`. Both are JSON only: the editor keeps them when the search is edited. |
| A creature's `stats` | `level`, `hp`, `ac`, `thac0`, `attacks`, `dice`, `sides`, `bonus`, `xp`, `side` (`isles.LIMITS` has their ranges) and `abilities`. |
| `sheet` | `name` and the fields of `areasheet.FIELDS`, which has their ranges. The editor's words for them are `areaeditsheet.WORDS`. |
| An entry in `items` | `base`, `name` (15 characters in Wake, 24 in Shattered Lands), `edit`, `icon`, `worn`, `quest`, `shared`, `of`, `weight`, `material`, `slot`, `dice`, `sides`, `damage`, `classes`, `ac`, `value`, `charges`, `bonus`, `power` (the spell's number plus one), `shine` (a magic item's color: `fire`, `green`, `violet`, `blue`, `none`, or on Recompiled `gold`, `red` or `silver`, which DOSBox shows as `fire`, `fire` and `blue`; the picture's without it), `moves` (how Recompiled moves it: `glint` or `color`; by the kind of item without it), and `type` for [one of the Loader's own Shattered Lands types](#the-loaders-own-item-types). |

### Creatures that see, are attacked, catch a thief or are killed

A creature can act without a click. **Placement** has a page for each of
these, and in JSON each is a key beside `mood` with its own `if`, `unless`
and `actions`.

| Page | JSON | When it runs |
| --- | --- | --- |
| **First sight** | `"sight":{"range":7,"unless":"Hailed","actions":[...]}` | Once a visit, when the party comes within `range` squares (1 to 20, 5 if omitted). Not during a fight. A creature that attacks on sight cannot have it. |
| **When attacked** | `"attacked":{...}` | At each blow aimed at the creature, a miss too, that leaves it standing. |
| **Catching a thief** | `"caught":{...}` | When a pick of its pockets fails, in place of `attacked`. The fight starts by itself. Without this key, `attacked` runs. |
| **When killed** | `"killed":{...}` | When a blow or a spell aimed at it takes it out of the fight. |

The game runs the script at the end of an attack (Shattered Lands' file 58550h) and after each target of a hostile spell or
power (755A2h). Nothing else runs it: not a cloud, a wall of fire or poison. A blow of a weapon that casts a spell on a hit
(the Obsidian Chatkcha +1's Produce Fire) counts in both games, because the helpers keep the dead until the attack is over
(`DEAD_HELD` in `dos/shared_routines.inc`): the game's own spell clears them away before the script's turn.

A `fight` in `killed` calls everybody else in its groups who is still here, never the one killed, and starts nothing when
nobody is left. A creature that falls at the first blow never runs `attacked`, so give a group that should fight for its weakest
both (Draj's sick wizards). `killed` with nobody else named to fight is refused.

For somebody who gets away instead of dying, end `killed` with `"leave": true` and start nothing in it. The leaving takes the body away, but
it also ends the fight if nobody else is in it, and a group spawned by the same script is gone. A `fight` before the leaving keeps
the fight on and leaves the body lying. Bring in what comes next by a trigger where the party stands (Ular Lael's cat in
`draj-hemp.json`).

An `every` encounter puts back the dead as well. To keep somebody dead, set a flag in `killed` and name it in the
encounter's `unless`.

`{"unless":"Hailed","actions":[{"set":"Hailed"},{"say":"You there!"},{"talk":true}]}`
on `sight` makes a guard call the party over once and for all.
`{"unless":"Roused","actions":[{"set":"Roused"},{"say":"To arms!"},{"fight":"Villagers"}]}`
on `attacked` brings the neighbours into the fight: set a flag so that the cry
comes once. An ambush group isn't on the map until its trigger runs: `spawn` it as
`foe` first to bring it into such a fight, as the giants' chief does.
Give the same creature a `caught` with the same flag and `fight`, and its own words for a thief.

A line with no answers waits for a click before its instructions run: a fight's start, someone leaving, narration
and an award's level-up each wipe the box. With answers it can't wait, so put `xp` on the answers.

The game keeps one character sheet for each own word (sheet offset 16, Wake 14), and only so many: past them a creature
is not made at all (a slave of Draj's market went missing). `share_sheet` gives placements of one creature with the same
sheet changes one word, as the game's own guards have, so give a group one set of changes. There is room for 16 at once, the
party's four among them, so a map can have 12 kinds of people on it at any hour. `"like": 190` in `sheet` takes the
character sheet of the game's creature 190 before the other changes, whatever the figure, so a whole street can share
one. `hp`, the abilities without "base" and the other current values are the creature's own and don't split it.

`"arrive":{"walk":[[68,50],[61,50]],"actions":[...]}` sends a peaceful creature from square to square as soon as the
party is here, then runs its actions (Shattered Lands only, JSON only). Each part waits until the creature has nothing
to do (6Fh), so a square it can't reach ends that walk and the next part still comes. The first walk waits too: an
order given while the map loads is lost.

Sight is command 1Bh, as the caravan's guards use it (SL MAS 26). Both
blows come from 65h, one script a creature, so the builder joins them and
the group's death counter in one. The creature's status tells them apart
(above 2 is out of the fight: SL GPL 154 at C9h reads field 73, Ravager GPL
29 at 59Eh field 22). Ravager GPL 29 at 289h is the game's own call to arms:
22h 18 and 08h for each neighbour, then 35h.

### Merchants

A creature with the `mood` `merchant` has a `shop`, a list of up to 40 items for sale, and can have `prices`, a number
or `null` for each of them. Speaking to the merchant opens the shop at once. `face` is the portrait in the shop, and
without one the shop shows whoever spoke last.

A merchant with a `talk` as well has a conversation first, and the shop opens only where the talk says so, with the
action `{"shop": true}` on an answer or a line. Draj's Obsidian Smith asks about the Golem's Heart in the party's pack
and offers his goods as another answer (his talk is cut short here):

```json
"mood": "merchant", "face": 20, "shop": [1013, 1184],
"talk": [
  {"text": "Something's humming in your pack. That's obsidian, isn't it? Let me see!",
   "if": {"has": {"item": "golem-heart"}},
   "answers": [{"text": "  Show me your goods.", "next": "goods"}, {"text": "Goodbye."}]},
  {"id": "goods", "actions": [{"shop": true}]}
]
```

- The `text` of a merchant's line can be left out, as in `goods` above: nothing is said and the shop opens. Anyone
  else's line must have its words.
- The first line has a test and `goods` has none, so a party without the heart starts at `goods` and gets the shop at
  once, as with any other merchant.
- A talk that never uses `shop` leaves the party no way to buy. **Check area** warns about it.
- `shop` is refused for anyone who isn't a merchant and in a trigger, a Search or a lever. Keep it out of the
  merchant's `sight` too, and out of a talk that `sight` opens: the command opens the shop of the one spoken to, and at
  a first sight the game puts whoever was seen in that place.
- The editor's **Merchant** page has the goods, the prices and the `face`. **Talk before the shop** there opens a page for
  the `talk` (`areaeditpages.counter_talk`).

A picture can talk too, in Shattered Lands: somebody painted into a place nobody walks. Papan stands in the arena's box
that way, as the game's own old Announcer does (`areastory.speaking`):

```json
{"at": [488, 168, {"art": "grey-isles/papan-box"}], "group": "Papan", "face": "papan",
 "attacked": {"actions": [{"message": "Your attack is blocked by a magical ward."}]},
 "talk": [{"text": "Don't look at me! Look at them!", "answers": [{"text": "Goodbye."}]}]}
```

- It has a `talk` and no `mood`. Only `group`, `face` and `attacked` go with it: it has no sheet, no hit points and no pack.
- An `encounter` can bring it in, on every visit (`"every": true`).
- Write the placement in the file. The editor then shows its talk like any other's.

#### A crowd

People who only watch are pictures as well, in Shattered Lands: Draj's market in the arena's gallery. As creatures each kind would take one of
a map's dozen sheets, and they would join the fight. A placement with a `group` and nothing else is such a picture. It is off
the map until a script says `show` with the group's name, and `hide` sends the whole group home (`areastory.Story.showing`: 25h sets
each down on its own square and 5Eh takes it off).

```json
{"at": [568, 88, {"art": "grey-isles/crowd-rail-2"}], "group": "Crowd"}
```

- It is a strip with a whole group in it ([the crowd's pictures](art/grey-isles/README.md#the-crowd-in-drajs-arena)). The game sets a thing down in
  the middle of a square, so put it on one (8 past a multiple of 16).
- They block no square and nobody can speak to them. A shut square, as the gallery's are, is opened for as long as it takes to set one down.
  Keep them off the ways people walk. **Check area** asks for no path to them.
- `show` leaves a picture that is in as it is. A hook on a script that the game runs again and again may hold one: the arena's
  waits for the party that way, and set down anew on each pass the groups took turns vanishing and never moved.
- Keep whether they are in with a flag of your own beside each `show` and `hide`, and send them home on a later visit: a map
  that was left with them in still has them.

### Game commands and saves

The Loader makes private OJFF and RDFF records for scripted placements in
its working copy, starting at unused object 20000. The map's ETAB points to
those copies. The original objects and every other placement retain their
own inventory and behaviour. New routines get separate GPL chunks and GPLI
entries at offset 1. The area script registers the events before its final
end command, or before its first command when the Loader or a shift has added to that
script, which then runs on past its last command (`areahooks.register`). Existing code keeps its offsets.

A save names a talk or trigger by its row number in GPLI, a person by an object
number, a door by its pair of numbers and a search by a bit, so each part of a
map keeps its numbers from one
start to the next, whatever is added before it (`areanumbers.py`). The games
look a row up by its number and gaps do no harm (SL 69BA7h, Wake 71660h).
The numbers of the maps that ship are in `areas/sl-numbers.json`, with their file names. **After a
change to a shipped map**, bring them up to date and commit the file:

```
python -m dsloader.areanumbers GAMEFOLDER --other OTHERFOLDER
```

**A player's own maps** have theirs in `dos/sl-area-numbers.json` (`wotr` for Wake of the Ravager), in ranges of their
own, so neither side's numbers move when the other grows:

- People and things take `areanumbers.OWN_OBJECTS`, which no map that ships may use. Doors pair up from the far end.
  Items without a type of their own go up from slot 200, after `OWN_LAST`.
- **Two maps on one area.** The book keeps each map's `file`. The one that has the area's numbers stays in the game
  (`settle`), and a map saved under a new name or number takes its items' slots along (`inherit`).
- **Which map had the numbers.** A friend's map can say that it had the same area, so the maps whose numbers are known are
  built first (`Book.turn`), and others get only what those leave. A map that says nothing of the kind gets no slot of an
  area that another says it had (`Book.was`).
- **A file's name can be another map's by now**, and 2.21.7's list names no files. So where several maps are or were on one
  area, the items' names as last built (`names` in `dos/sl-area-items.json`) tell whose the numbers are
  (`Book.recognise`): the one map that has such an item, unless a trigger or person of it is in another of them too, as in
  a copy put aside.

**Where the book is kept.** Each start copies the file beside the game's saves (`areanumbers.leave`), and first takes in
the copy it finds there (`fetch`), so a new version in a new folder gives the maps the numbers the saves know. Where the
two differ, the copy beside the saves wins. Where the saves have a folder of their own (RecompLauncher), the game folder's
copy is taken in after it. A second copy, for 2.21.7, lists the slots that ship as taken (`reserved`), for a player who
goes back. A numbers file that can't be read is never taken for an empty one: the start stops and says so, or goes on
without the new maps, and gives no new numbers.

**A number is never given to another part.** A talk or trigger taken away leaves a row that runs nothing. Someone moved
keeps their number. Someone taken away leaves no object, and a save made beside them may show a gap or worse: hide a
person of a shipped map with a flag instead of taking them out.

### Sharing saved numbers

All 808 Shattered Lands bit flags (the game's and the Loader's, 0–807) are spoken for. In both games
the editor uses the bits of two kinds of numbers that a save keeps: the 200 global numbers of 16 bits
(words, variables 07h and 87h) and the scripts' 20 long numbers of 32 (0Ah and 8Ah). The editor scans
reads and writes in every installed MAS and GPL script, including tests in answers. It also excludes the
Loader's numbers: the four haysneak words 190–193, say, and the long numbers 17 (a druid's changes of shape, `shapeshift.LONG`), 18 (the Trustee's) and 19 (the messengers') in Shattered Lands, and Ravager's 17 to 19
and its words 188–195, the story a party brings (`carried.WORDS`)
(`areastory.LOADER_WORDS`, `LOADER_LONGS`). With stock files and no layouts installed the places are:

| | Words | Long numbers | Flags in all |
| --- | --- | --- | --- |
| Shattered Lands | 147–189 and 194 (`SAVE` 30), 704 flags | 7–16 (`SAVE` 31), 320 | 1,024 |
| Wake of the Ravager | 151–159 and 168–185 (`SAVE` 31), 432 flags | 16 (`SAVE` 32), 32 | 464 |

**Who has which.** The maps that ship take the long numbers first, then the words from the last (194, 189 and down), and
leave 147 to 163 to a player's own: 2.21.7's editor gave those out from 147, and a save made on such a map would have its
flags read as ours (`tests/test_areanumbers.py` keeps them free). A new flag of a shipped map goes in a word that map has, else in the last free word, not the first. 2.21.7 also gave
out words that the Loader has a use for now (195 to 197 in Shattered Lands, 188 to 197 in Wake of the Ravager): the editor
counts them as taken when it opens such a map, and offers free ones (`areastory.outside`).

**The hour** (`areastory.CLOCK_WORDS`): Shattered Lands' words 197 (`night flag`) and 195 (`starlight flag`) belong to every
map, a player's too, as the Loader writes the same hour for each. A flag that is a clock takes one of them, whole.

**A long number in a layout.** From 200 up, a number is half of a long one: 200 + 2n is the low 16 bits of long
number n and 201 + 2n the high 16. So `{"number": 214, "bit": 15}` is bit 15 of Shattered Lands' long number 7,
and `{"number": 215, "bit": 0}` its bit 16. New flags fill the long numbers from the first, then the words, which
counters need more. A counter, or a flag without a bit, takes a word while there is one, then a long number to
itself, from the last: its number is the low half's (even), and the other half is taken with it. A `Finds` word
(below) is one half. The quests read both kinds (`quests.State`: numbers 0 to 239).
An older save has zeros in the long numbers, and a new game clears them with the flags and the words.

None of these flags goes from Shattered Lands to Ravager with a party. The Loader's transfer carries 47 deeds of the story instead,
which a Ravager map asks for with `past` ([what a party brings](DEVELOPMENT-CONTENT.md#what-a-party-brings-into-the-sequel)); SSI's carries none.

Here is part of the [SL test layout](../playtest/areas/flags/desert.json).

```json
{"flags": {"The watch": 147, "Beacon": {"number": 148, "bit": 0}, "Gate": {"number": 148, "bit": 15}}}
```

An integer keeps the original whole word and the same GPL assignments
and comparisons to 1 and 0. New flags use bits 0 through 15. Command 16h writes `word | mask` to set
a bit or `word & ~mask` to clear it (in a long number with 32-bit literals, 8Bh). Conditions compare `(word & mask)`
to zero, using inequality for `if` and equality for `unless`. The top bit
uses the signed literal −32768. Its clear mask is 32767. See SL GPL 80
at 79Ch and 81Ch (word 51 AND 8 and OR 512) and Ravager GPL 1 at 415h
and 48Fh (word 9 AND 8 and OR 8).

A layout owns the entire word as soon as it uses one bit. Only flags in
the same layout can share it. The editor checks again on save. At start-up the first
layout that builds in filename order keeps its places. The Loader names
any conflicting file in **Started without**. If two authors picked the
same word, give the new flag a free place before starting a campaign.
Keep the original assignments and files for existing saves.

### Quest tests and counters

Stack `if` and `unless` rows to require every test. In JSON each key accepts
one test or a list. A string still names a flag. For example, an answer
can have `"if": [{"has":1011},{"count":["Blades","<",3]}], "unless":"Ready"`.
A borrowed item works in a test too, as in
`{"has":{"game":"sl","object":1011}}`. The inventory query uses the same
private object number as `give` and `take`.

| Editor | JSON test or action | Shattered Lands example | Ravager example |
| --- | --- | --- | --- |
| if has 1011 | `{"has":1011}` | GPL 71 at 14Fh, party query 33h with 77, 80, field 72 | GPL 10 at D2Dh with 16, 18, field 0 |
| if count Blades >= 3 | `{"count":["Blades",">=",3]}` | GPL 17 at 6CDh | GPL 101 at 353h |
| add Blades 1 | `{"add":["Blades",1]}` | GPL 2 at 21A3h adds to a global value | GPL 45 at 2E8h |
| if dead Raiders | `{"dead":"Raiders"}` | GPL 2 at 1708h calls GPL 3 | GPL 8 at 1Eh registers a death handler |
| if check STR 15 +2 | `{"check":["STR",15,2]}` | GPL 69 at 11D5h, random(19) + 1 against INT minus 10 | GPL 137 at 7A4h, random(19) + 3 against INT |
| if chance 25 | `{"chance":25}` | GPL 17 at A5Eh, random(99) below 70 | GPL 9 at 197h, below 50 |
| if hour 6 18 | `{"hour":[6,18]}` | the clock, variable 89h 41 (seconds, 0 at 08:00 of day 1) | the same variable |
| if festival Dessalia | `{"festival":"Dessalia"}`, or `"any"` | word 140, which the Loader sets each day (`festivals.NUMBER`): the festival's `KINDS` value, `LATER` more after the first year | word 165 |
| if class Ranger | `{"class":"Ranger"}` | GPL 69 at 115Fh, field 71 then 17 for class bits | GPL 11 at E6Fh, fields 15 and 40 |
| if race Elf | `{"race":"Elf"}` | GPL 44 at 2F9h, fields 71 and 20 | GPL 89 at 84Eh, fields 15 and 41 |

**Counters.** Declare `"counters":{"Blades":148,"Deaths: Raiders":149}` alongside `flags`. Each owns a whole word, or a
whole long number.

- Use `add`, `sub` and `setcount` with a name and an amount from 0 to 32767. Arithmetic stops at either limit. Compare
  with `==`, `!=`, `>=`, `<=`, `>` or `<`.
- Never put a counter (a `Deaths: X` name above all) under `flags`. The builder refuses it: a flag of that name beside the
  automatic counter crashed the game on entering the map.

**`dead`.** The editor reserves the group's death counter on **Apply**. Each member gets a 65h handler that adds one at the
killing blow. 65h runs at every blow, a miss too, so the handler reads the status of the one struck, as the game's own
counts do (SL GPL 154 at 94h).

- **Check area** counts those additions wherever a `dead` test names the group, so a `count` test on `Deaths: <group>` is
  reachable. Keep group names and members stable while using a save.
- A death that neither a blow nor an aimed spell brings [goes uncounted](#creatures-that-see-are-attacked-catch-a-thief-or-are-killed),
  so end a story fight with `gone`.
- For a fight that should start once, set a flag on the walk trigger before `fight` and guard the trigger with `unless`
  that flag.

**Searches.** A **Search once** object without a `flag` of its own marks itself with a bit of the layout's `Finds 0` word
(`Finds 1` past sixteen searches, and so on), which it keeps from start to start (`areanumbers.py`). A layout that names a
search's word under `counters` (`Used <x> <y>`, or `Used <x> <y> <object>` for searches sharing an anchor) keeps that
word, for saves made with it.

The number after STR, DEX, CON, INT, WIS or CHA is the minimum score
before any modifier. A d20 must then come up at or below the score plus
the signed modifier (zero if omitted). The character is the speaker in a
talk and the first party member in a trigger. `chance` takes 0 to 100.
`hour` is true from the first hour up to the second, 0 to 23: `[6,18]`
is 06:00 to 17:59 and `[18,6]` the night. It goes wherever `if` and
`unless` do, a stock scene's hook too.

### Talks and checks

**Try the talk** (`areatry.py`, its window in `areaedittry.py`) runs a talk without the game. `Trial` follows
`Story.talk` step by step: the greeting, a line's words, its actions, and only then the tests of its replies. A flag, a counter,
an item, the money and the hour are kept as the actions change them. Any other test (a roll, a class, a death) is a tick.
A change to `Story.talk` or `Story.actions` that a player would notice belongs in `areatry.py` too.

A line can have a name, `"id":"thanks"`, and an answer can lead to it with
`"next":"thanks"` in place of a number (`areastory.numbered`). Names are one
word. The editor writes them `Line @thanks` and `Answer @thanks`.

The opening lines are tried in order through the first unconditional
line. The first passing greeting runs. A direct answer link to a line with
a failed test ends the talk. The outline lists destinations in answer
order. Revisit an earlier line with `Answer 2`, for example.

**The compiled talk.** SL GPL 1 at 113h and Ravager GPL 2 at 424h put a menu (48h) between a 63h exit and a 64h jump back.
The editor uses that shape for the outer loop too. A reply leaves the next line in numeric local 2, then returns. Local 3
selects the line this turn. Kind 14 is for yes/no locals only. No reply calls the next line recursively.

**A talk over 8,192 bytes** is compiled as groups of complete lines in separate scripts, called with 14h. Each call has
locals of its own, so the editor reserves two whole numbers in `counters`, named `Talk: next line` and `Talk: current
line`. All long talks of every map use the same pair, as the numbers only count while a talk is open. The shipped maps'
pair is kept under area 0 of `areas/sl-numbers.json`. 2.21.7 gave each map a pair of its own: what a layout says of them
is not used now, and one of those pairs is kept free (`reservations`).

Leave the automatic death counters in place when editing a saved layout. When typing a flag name that begins with a test
word, use `if flag Has a blade` to keep the word "Has" as part of the name.

The Shattered Lands log recognises an acting character's random ability
check at an unambiguous script offset. The Ravager log lacks that probe.
A menu can test an answer more than once, so put a roll on the line the
answer leads to if you want one throw per attempt.

`areatalk.py` looks at a talk's shape: more replies than the box's five, lines with one reply, and questions that close
two or more others. `Shape` keeps, for each line, the facts that every road to it has settled (`known`), so two replies
whose tests can't both hold are never counted together. It knows nothing of other maps or of what a story can't bring
about, so its counts are the most that can show, never fewer. Each kind is told once for a talk. It is a hint,
not an error: several talks of the maps that ship have one. [A comparison with the games'
own](https://github.com/daaki85/darksun-obsidian-edition/issues/1580) shows what the games do.

**Check area** starts at the entry square, stops at exit squares and
checks placements, triggers and both arrivals. Two triggers on the same
rectangle can hide one another. Combine their conditions and actions or
move one of them. The checker follows answer links
when looking for promised rewards. For counters it tries repeatable
actions, so a reachable total can still be impossible in play if a quest
only allows an action once. Mark externally supplied flags with
`"external":["Orders"]`, and flags this map sets that only other maps read
(the isle's `Two guards`). This only suppresses a warning. It never
shares a number or writes anything to another layout.

**Scenes the party can miss** (`areaways.py`): a trigger with a scene (a message, a fight, a reward) that spans a
way is shut, and the party walks from each arrival. If it still reaches both sides, the finding names the square of
the shortest way round that lies farthest from the trigger. A long thin trigger's two sides are its long ones. Any
other spans a way when the ground within two squares of it falls apart without it. Triggers that share the flag that
stops them (`unless Seen` and `set Seen`) are one scene. Ground that a script opens counts once the party can reach
that script. A creature's `sight` is tried too, when another script waits for a flag only it sets. `"missable": true`
on a trigger or a `sight` leaves it out. The engine ignores the key.

It also warns of three script mistakes found in play: two reveals on one
path (only the last changes), `class` or `race` in a walk trigger (they read
the first party member) and `dead` in a stock scene. Ground that a script
unblocks counts as open.

**Check all maps** (`areaset.py`) builds the shipped and staged layouts
together in a temporary folder, a staged copy in place of its shipped one. It
lists what a start would leave out, each map's own findings, flags no map sets
or none tests (left out of the map's own findings here, as another map may use them. **Check area** asks
`areaset.abroad` which), moves onto blocked ground or to a missing map, and how many
saved numbers are free. From `obsidian-edition/`:

```
python -m dsloader.areaset "C:/Games/Shattered Lands" --other "C:/Games/Wake of the Ravager"
```

**Test from here** (`areatest.py`) starts `python -m dsloader play --area-test PLAN`. The plan is a folder in the system's
temporary folder with every layout (the open one as it stands) and `test.json` (area, square, hour, flags).

1. `areas.install` reads the layouts from it and adds a script to the Loader's copy that writes the map's saved numbers
   (16h) and moves the party (5Eh).
2. Once a save is loaded, the dice log moves the clock on to the hour. It puts a box trigger that runs the script on the
   eight squares round the leader, once for each load. Only the leader's own step sets off such a box (its byte +0Ah is
   0), and any member can lead, so the boxes stand round `leader_square()` and follow it.
3. A move to another map drops the boxes, but one within the same map leaves them. So the script also sets a saved number
   that nothing else uses (`Test.ran`, chosen from the finished copy) to 1. Once it is set, the log takes the boxes off
   and makes it 2. A save made after that has the 2 in it, so the party stays where it was saved. With no number free, a
   load is a clock that goes back, and a party already on the map stays.

The records' addresses are `playtest/startat.py`'s. **The saves** are copied to `area-test-saves` just before the game's
program starts, or the test doesn't start. They are put back with their dates when it closes, or at the Loader's next start
if the test was cut short (`areatest.recover`). What the test left in the slots goes to `made-in-test` there. Which folders
it may write in, and what it does with a game moved, replaced or in use since, is in [whose a save
is](DEVELOPMENT-INTERNALS.md#whose-a-save-is-and-who-may-change-it).

**A flag of two maps.** Keep it in one layout's `flags` and
name it in the other's `shared`, with the owning file:
`"shared":{"Hired":"tsalaxa-outpost.json"}`. The second map reads and sets
the owner's word and bit, and Check area treats the flag as set
elsewhere. The owner must be in `requires`, so the two maps are built or
left out together. The name can't also be one of the map's own flags.
The builder reads the owner from `areas/<game>`, or from the staging
folder `grey-isles/areas/<game>` while a later act is staged. The Isles'
dock raid works this way: the isle reads the outpost's `Hired`, and the
outpost reads the isle's `Raid fought`.

A walk trigger also fires during a fight, when a party member steps on
it in combat. One that asks the player something (`when ask`, at any
depth) or rests does nothing at all while a fight is on, and works again
once it is over: the builder puts the games' own test (variable 89h, 32)
round the whole script (`Story.walk`), as Wake's GPL 4 has it at 109h.
So does one that starts a fight only once (an `ambush`, a reveal, or a `fight` with a `set` beside it). Run in
a fight it would spend its flag and place its foes mid-fight. Everything else runs, so a trigger can bring people already there into a fight (Draj's villa
door guards, tested by `gone`, come again at the next step). For words that belong after a fight (the Isles' dying
raider), test `dead` for the group as well, and put the rectangle behind
the party, where it walks only once the fight is over.

| GPL command in hex | Use |
| --- | --- |
| 19, 31 | Begin and end a routine. |
| 14, 19 | Call another chunk of a long talk and return. |
| 15 | Return from a reply. |
| 33 | Look for an item carried by the party. |
| 52 | Draw a random number from zero through the argument. |
| 65 | Run an action at every blow aimed at a creature, a miss too. The creature's status tells a death. |
| 16 | Set a saved number (variable 7, read as 87h) or a local menu variable. |
| 18, 3E, 3F, 67 | Test a condition, skip a branch, handle an alternative and end the test. |
| 48, 63, 64 | Offer replies and run the reply loop until an answer ends it. |
| 4F | Display dialogue (115) or narration (98), wait for a click and clear the window. |
| 54 | Set the portrait for this conversation. |
| 25, 40, 3C, 6F | Create a creature, set SL movement field 75 to 8, walk and register or clear the no-orders callback. |
| 6E | Register conversation on a specific creature. |
| 6A | Register a rectangle for travel or a walk-in trigger. |
| 1B | Register a sight event with its range in squares: 5 for a foe, 1 to 20 for **First sight**. |
| 22 | Action 18 changes sides for a fight. Ravager map setup also uses 33, 34 and 37 for view bounds and transition. |
| 08, 35 | Give hunt orders and start the fight. The game starts none unless a foe within 24 squares is in sight of the party's side: a cloud between them leaves an ambush standing, so each ambush has a trigger over the ground between the party and its foes that calls their `fight` again (`if` the ambush's flag, `unless` they are `gone`; it sets the flag once more, so that it waits while a fight is on). No such rectangle may cover the ambush's own: a step runs only the first in the game's list that holds its square, and the list puts one ahead of any whose column and row are both the same or higher, whatever the layout's order. Lay them beside it, or put both in one trigger (the cliff). `test_ambushes.py` holds every layout to both. |
| 39, 5C | Give or take one item, using the negative stock number and 9999. |
| 0C, 21 | Award money or party experience. |
| 5E | Move the party (7FFEh) or send a departing creature to area 255. |

Container contents use the game's item records in RDFF. The layout holds
only their numbers. Never distribute the generated GFFs.

## Linked maps, visits and rewards

The keys a campaign of several maps uses, as the Grey Isles and Draj do. Most are JSON only, or have a page of the
editor named beside them. Each can stand in any layout.

### Linked maps and the clock

| Key of the layout | What it does |
| --- | --- |
| `"requires":["cliff.json"]` | The sibling files this map can't do without. Names must match exactly. One missing or rejected file leaves out every map tied to it, with their doorways and questions: see **Started without** after a start. The Grey Isles' twelve are all tied together. |
| `"fill":1` | Starts the map with that one tile of the source map everywhere, on blocked ground. Tiles, placements and blocking then apply as usual. Remove the template's placements that you don't want. |
| `"fill":[[7,5],[9,8]], "open":true` | The same with rows of tiles to repeat from the top left, here a block of 2 by 2, and with `open` on ground the party can walk on. **Start blank** in **New map** writes both and removes every placement (`dsloader/areablank.py`). |
| `"arrivals":[[x, y], ...]` | Where other maps' moves land, so that **Check area** can trace paths on a map reached only by a script. |
| `"remap tiles":true` | Shattered Lands: a ground tile from a map with another palette has its colours translated into the template's. The Far Sands uses it for the ochre crossing, the tunnel at its mouth. |
| `"sky":"open"` or `"roofed"` | A new map's sky, in both games. It decides tint and sun. Time passes under a roof too. |
| `"night flag"`, `"starlight flag"` | Two different whole-word flags, named under `external`. The Loader sets the first to 1 from 18:00 to 06:00 and the second from 00:00 to 03:00, and to 0 at other hours. |
| `"music":18` | The map's song (1 to 23) in Shattered Lands, or its CD track in Wake, which also takes `"fight music":21`: [the maps' music](#the-maps-music). |
| `quests` | The map's rows of the Loader's Journal tab, in both games (`areaquests.py`). |
| `speakers` | Who speaks under a face: see below. |

- **`quests`** rows are `{"name", "place", "told", "ended", "given", "done", "steps"}`. The last three are lists of
  flags, or `["Hides", 3]` for a counter at 3 or more. `quests.table` reads them after its own table, and nothing goes
  in the game's files. When one quest of a layout can't be shown, none of that layout's are, and **Check area** says
  why. The map still loads.
- **`speakers`** names who speaks under a face that no person on the map has (`voice`): one of ours by its name, the
  game's by its number, as in `{"tectuktitlay":"Tectuktitlay"}`. The talk log and the Journal already name the layout's
  own talkers by their `face` and sheet name, as long as the party is on that map (`speakers.new_maps`). Where the
  game's own people on the map use the face too, name both: `{"82":"Captive / Bowyer"}`.

### Additions to the games' own scripts

`questions`, `hooks`, `shifts` and `obelisk` write into the stock scripts of the Loader's copy. Three rules hold for all:

- Questions and hooks go into the stock script itself, never into a routine it calls. The game clears every local when
  it loads another script, and again when it comes back (DSUN.EXE file offset D0BEh, called from 9BC8h, once any yes/no
  local has been set). A 14h call from inside Laussa's talk made her forget which questions she still offers.
- An addition that would change a local the script uses is refused. A `member` test and a talk's item gift use locals.
- Nobody is acting in a stock scene, so `class`, `race`, `check` and `skill` are refused there. Use `member`.

**`questions`** add replies to a stock menu:

- A question names the menu's script by its GPL number and one existing answer by its words (`beside`), which must
  match exactly once. The menu jumps to an extended copy, all existing replies keep their destinations, and each new
  reply returns with 15h. The script must fit the stock buffer.
- For the sage both menus are in 211, which calls the new part of 212 with 14h.
- With any of `if`, `unless`, `actions`, `ends` and `all`, a question can read and change the layout's flags
  (`areahooks.ask`):
  `{"menu":78,"beside":"Who are you?","question":"...","answer":"...","if":"Pact","unless":"Told","actions":[{"set":"Told"}]}`.
  `"ends":true` closes the menu by its last reply's way out, past the farewell. `"all":true` adds the question to every
  menu with those words.
- Wake's menu command is SL's (48h: file offset F1B8h, SL's CB5Bh), but its scripts have no GPLX table. So every
  question there is built by `areahooks.ask`, and `script` is refused.
- Both windows show ten answers at most and cut one of over 50 characters. A Wake question can be 48 long, plus its two
  spaces. Avoid a menu that can already show ten: its last answer would be lost.

**`hooks`** run actions before a command of a stock script, in both games:
`{"script":62,"before":2647,"if":"Pact","actions":[...]}`.

- `before` is the offset **Read scripts** shows, or a line's exact words when the script says it once.
- `"instead":true` ends the stock scene after the actions, and must end it as the part it stands in for does
  (`areahooks.ending`): 31h ends everything, the area's arrival too, 19h goes back to the script that called it (14h),
  and 15h to a call within the script (13h). A part called from another script that ends with 15h leaves its caller
  unfinished, silently.
- A scene that doesn't fit in the stock script goes in a script of its own. The engine's limit is 11,376 bytes, and the
  Loader's own patches already fill the arena's GPL 2 to 11,349.
- Two hooks before the same command run newest map first, and an `instead` in that one shuts the other out. Put both
  in one hook.

**`spawn` and `send`** are actions for such a scene. `{"spawn":{"group":"War band","at":[[87,20],[88,21]],"side":"ally"}}`
creates a group's custom figures on the map the party is on (25h), one square each, and sets their side (22h 18).
`{"send":{"group":"War band","to":[10,85,22]}}` moves them. A death handler sits in the layout's own map, so in a stock
scene test `gone`, never `dead`.

**`shifts`** keep some of the game's own people to hours, in both games (`areahooks.shift`):
`{"object":267,"area":4,"hours":[6,18],"flag":"Lazy away"}`.

- From 06:00 up to 18:00 they stand where they do now. At other hours they are off the map, or on another square with
  `"away":[[91,28]]`. `area` is the layout's own if left out, and `at` gives other daytime squares.
- The map's own script sees to it as the party arrives. Nobody moves while the party stands on the map.
- Each shift needs a flag of its own. It remembers whom we took off, so someone dead or gone in the story is never made
  again.
- Everyone with the object number goes together: number 82 is twelve of Arant's guards. `at` and `away` then need one
  square each. `"left":"Guards left"`, a counter, keeps how many went, so those the party has killed stay dead and the
  rest take the first squares of the list. Without it the dead come back too. One person alone needs no counter.
- With no `hours` but an `if` or `unless`, a shift takes them away for good once the test holds:
  `{"object":[29,37],"if":{"fact":138}}` empties Draj's slave pens after the war. That needs no flag, and `object` can
  be a list. SL's creature table has 42 rows, and those of the people sent away come free only once the party is there,
  so a full map has room for few new people on that one arrival.
- The count is 22h action 20 (`20, area, 0, 0`): how many people are alive on the map, read before and after they are
  taken off. Hostile ones count too, and the dead don't.
- They are made again with 25h before the rest of the map's script, which then gives them their orders and talk. 5Eh
  doesn't bring back someone sent to area 255. To a square of the same map it only sets them walking straight at it, and
  a wall stops them.

**`obelisk`** (Shattered Lands) gives Llod's Rod a stop on the layout's map (`areahooks.obelisk`):
`{"flag":"Obelisk lit","reply":"Market of Draj.","name":"the market of Draj","at":[13,85]}`. Script 82 is the Rod's.
Once the flag is set, its menu has the reply beside the game's six, the stones it senses are one more, and the party can
be sent to `at`. `name` goes in "You are already in ...". The stone and the gem that lights it are a `use` of the
layout's own (Draj's market).

### The maps' music

`areamusic.py` puts the choice in a copy of the file each game reads. The addresses are file offsets in DSUN.EXE.

**Shattered Lands: `RESOURCE.GFF`'s `RDAT` chunk, by area number.** The game reads it at 62A71h as the party arrives
and starts the song at 62363h. The free numbers have chunks too.

- +6: up to 10 words, the region's foes by object number. +26: a byte for each, how far it stirs the song up in a
  fight. +46: the same for any other foe. +47: the song.
- A song has its own number of steps (1 to 8). The game ignores a step the song lacks, and the fight stays calm. So the
  copy takes +6 to +47 together from the first of the game's own maps that plays the song.
- The start makes `RESOURCE.GFF`'s copy anew after this (`prepcache.forget`), so a map taken away leaves nothing.

**Our own maps' songs** each come from a map of the game that is the same kind of place. The
other seven keep theirs: the Cliff 18, the Elven Slavers 5, the Fields 9, Teaquetzl 7, the Sewers 3, the Slave Pens 1 and
the Arena 2.

| Song | From | On |
|---|---|---|
| 5 | Messenger route, White sands | Far Sands |
| 6 | Elven caravan | Merchants' Isle |
| 8 | Gem fields, Lava rift | Giants' Isle |
| 9 | Fields of Draj | Market of Draj |
| 10 | Ssurran ruins | The Tribe's Village |
| 13 | Undermountain | Collapsed Tunnel |
| 14 | Upper and Lower castle | Tsalaxa Outpost, House Tsalaxa in Draj |
| 16 | Korbnor | Curse Ruins |
| 18 | Silt Sea | The Skimmer |
| 20 | Wyrm temple, Temple ruins | The Pyramid |
| 21 | Wyrm's belly | Fear Maze |
| 23 | Salt oasis | Druid's Isle |

- Give a new map a song of its own. The chunks of the free numbers 12, 16, 17, 19, 21 to 24, 32 and 36 ask for a step their song
  lacks, so a fight there stays calm. `test_our_maps_fights_have_their_music` watches this on our maps.
- Song 17 is the start menu's (17 seconds), and 7 has no steps for a fight.

**Wake: `DJ.DAT`.** Read once as the game starts (1D97Bh), a track is chosen at 1D54Ch. A count byte (127 at most), the
word 1000 (passes to wait after a failed chance), then rows of 6 bytes:

| Byte | What it is |
|---|---|
| +0 | the area, or 255 for any. Areas 56 to 58 look for 56 |
| +1 | the chance: 10 always, 9 always too, and N below that N + 1 in 10. Unused for kind 1 |
| +2 | how hurt the party is, for kind 3 alone: 1, 2 or 3 |
| +3 (a word) | the kind: 1 as the party arrives, 3 in a fight, 2 for walking once the area's own is over. The game's first test sent kind 2 away, so its 18 rows never played; the Loader's `quiet_tunes` (1D583h) lets them |
| +5 | the track. The CD's own number is one more: track 1 is `Track02.ogg` |

- The party's state is 10, less nine times its hit points over their full number (21784h): 1 to 3 reads the rows with
  1, 4 to 7 those with 2, 8 to 10 those with 3. (At 8 the game took the first row with 1, whatever the area: the Loader's `fight_track_step`, 1D7D7h.)
- An area's own row wins. With none, the game draws one of the others, but never the last (`dec ax` at 1D6BEh and
  1D7E0h, then a remainder by it). So it never draws tracks 5, 9, 10 and 20.
- For kind 3 that draw takes other areas' rows too. `areamusic.fights` puts a map's rows in the last place, where
  the draw never comes. With two such maps the game's rows stand there ten times over, so the other map's track comes
  up in about 1 fight in 30.
- Every map with tracks of its own takes one row to walk to and three for fights. When 127 can't hold them all, the maps with the
  highest numbers do without their fights' tracks, and the Loader names them under **Started without**.
- DSCLOG2 opens `D:\DJ.DAT` for the game's own, if a map with music put it there.

What plays now, in memory: in Shattered Lands the byte at DS:3D75h (the driver's song, FFh for none). In Wake the word
at 0C3Bh in the segment 96Fh below DS (the CD's own number, FFFFh for none).

### Encounters and nightfall

An `encounter` decides, each time the party comes onto the map, whether a group is there. The game places people only
then, so night falling with the party on the map changes nobody by itself. The editor's **Visits** page writes these
fields, except `ready` and `repeat_after`, which it keeps. The [Act 1 notes](../reports/grey-isles-act-1-concepts/encounters.md)
list the Isles' squares and optional checks. Test with a save made before visiting the map.

- **Once for good.** `"encounter":{"visit":"On watch","appeared":"Seen","chance":35,"group":"Soldiers"}` keeps one flag
  for the visit and a separate permanent one. The visit flag can be a bit of a word the layout owns. The area master
  calls a new routine with 14h. It sets the visit flag before rolling and the permanent one before creating the group
  with 25h, and ends with 19h, so that the master goes on to register sight orders and triggers. Hostile custom
  placements supply the positions. The home doorway and outgoing moves clear the visit flag. The
  [stock survey](../reports/grey-isles-act-1-concepts/stock-encounters.md) explains why the area 20 doorway opts into
  `"cleanup":true`.
- **Every visit.** `"every":true` is for those who come back: no permanent flag, and the roll runs on each visit. Only
  the dead or gone are placed, and one left alive last time stays. The group may be friendly, with `"chance":100`, or
  the game's own creatures. To keep somebody dead, see [the killed script](#creatures-that-see-are-attacked-catch-a-thief-or-are-killed).
- **Several.** `"encounter"` can be a list, each with a visit flag of its own. The rolls run in the list's order.
  `"group":["Traders","Folk"]` brings several groups in by one flag and one roll.
- **Tests.** `"if"` and `"unless"` take a flag the roll needs. A visit that fails the test takes away anyone of the
  group who is still there, so the day's people don't stand among the night's. Three from the Isles:
  - `{"visit":"Raid roll","every":true,"unless":"Night","chance":50,"group":"Runners"}` sends the Far Sands' silt
    runners out on half the days. `"if":{"gone":"Reapers"}` beside it keeps them away while the dune reapers of an
    earlier roll are there.
  - `{"visit":"Sister roll","every":true,"if":"Told Hadra","unless":"Toma dead",...}` puts Hadra by Toma on the Cliff on
    every visit, once she knows where he is.
  - `"unless":[{"hour":[8,17]},{"hour":[20,5]}]` leaves the hours between the two: dusk and dawn.
- **On the game's own maps** an `"every"` encounter is tried each time the map's script runs, and its visit flag stays
  untouched, as the game's own ways out never clear it. A saved game doesn't run that script when it loads.

**Wandering foes.** `"pack":[[70,22],[45,33],...]` on an `"every"` encounter makes the group hunt as the game's own
wandering foes do (Shattered Lands' GPL 98):

- One of the places is picked at random on each visit, and everyone is put on that one square. The game stands each on
  the nearest free one, so they are in a tight knot. Those left from the last visit go first.
- They see the party from 18 squares away and run at it by the game's own script 74. The fight starts when one is 5
  squares away.
- `"more":{"Third reaper":25}` is a group that comes with the pack that often in a hundred.
- Give six to eight places over the whole map, each with two squares of open ground about it (**Check area** looks).
  Most should be more than 18 squares from every arrival: a nearer pack runs in as soon as the party lands.
- Without `pack`, each foe stands where the layout put it and waits until the party is 5 squares away. That suits a
  guard, or a foe that belongs to one place.

**Nightfall.** `"dusk":{"flag":"Night rolled","night":"Night","lanes":[[36,37,72,1],...]}` makes the day's people leave
and the night's come while the party is there. The editor's page is **Nightfall**. The tribe's village and Draj's market
use it.

- Every encounter with an `if` or `unless` is rolled again at the party's next step on a lane (a walk-in strip), out of
  a fight.
- `flag`, a free bit, keeps which half of the day the map was last rolled for. `night` is the test, a flag or
  `{"hour":[18,6]}`.
- Put the lanes where the party passes, apart from other triggers, and where none of those people can be seen from them:
  12 squares across or 9 down (`areacheck.lane_faults`, for **Check area** and `tests/test_dusk.py`).
- Someone killed comes back at the next turn of the day, as on the next visit.
- Each one who comes gets their `sight` order again, and a hostile one theirs to fight. An order given while they were
  away is lost.

**Exits by a script.** A map without a stock doorway can roll again only once its foes are gone:
`"encounter":{"visit":"Hunt roll","ready":"Hunt ready","repeat_after":"Stone","group":"Hunters","chance":35}`. The first
entry spends the visit without rolling. Each outgoing `move` checks every private member of both groups with 80h, where
a distance of 999 means absent. When all are gone, the exit sets the ready flag and clears the visit flag, and the next
entry rolls once. Waiting doesn't roll again. Don't count deaths with event 65h for this: it runs at every blow, so the
hunt would come back too early.

**Ambushes.** `{"ambush":"Drifters"}` on a walk trigger creates the group's custom creatures with 25h, then uses the
ordinary fight orders. Leave the placements peaceful. Guard the trigger with an `unless` flag and set that flag before
the ambush. The figures count toward **Check area**'s budget even though they start off the map.

### Tests that end a fight, and searches

- `{"gone":"Spawn"}` holds when nobody in the group is on the map, in any form it can be revealed in. Use it, not
  `dead`, to end a story fight. It also holds before an ambush brings the group in, so test the ambush's flag beside it.
- In the group's own `killed` handler `gone` still fails at the last blow, as the one struck is still on the map then.
  Test `dead` there, and keep a `gone` trigger the party must walk through as well, for deaths no blow brings. The dock
  raid on the merchants' isle does both.
- `{"member":"Druid"}` holds with one anywhere in the party. `class` asks about the character acting, or the leader in a
  trigger.
- `"flag":"Tomb opened"` on a search marks the find with that flag, which can be a bit, instead of a saved number of its
  own. `"closed":"The stand is empty."` shows when its tests fail and after the find. `"empty":"..."` gives the time
  after the find a line of its own.
- `"skill_xp":N` on a search with `pick` or `"trap":true` pays N XP to the thief alone (21h on the acting character) and
  names them: "Cilla gains 250 experience points!". On a trap, a thief who opens it rolls their own Remove Traps.
  Anyone else leaves the trap to the party's best, for no XP. `"key_xp":N` beside `pick` pays N to each member when the
  key opens it.
- `{"rest":2}` rests two hours.
- A reply whose actions `move` the party to another map is left out of the menu during a fight.

### Items two maps share, and items from the game's world

- **A quest item of two maps**: define it with the same key, the same definition and `"shared":true` in both. It is one
  object, whichever map is built first. Use `give @skimmer-key` in one and `if has @skimmer-key` in the other. A search
  with just that test can set `pick` to the failure message: the Open Locks way then calls the same once-only reward.
- **A plain item of another map's** can be in this one's `loot`: define it with the same key and words and `"of":42`, the
  other map's number, and name that map in `requires`. Draj's braxat carry their shield so in the arena or out in the
  fields.
- **A world gift** is one of the mod's magic items that somebody in the game's world has: `gift Windlash` as an
  instruction, `{"gift":"Windlash"}` in a `loot` or `shop` list or a talk's `give`, and `has gift Linebreaker` as a test.
  The build copies the whole item record to an object of its own, counted down from 29999, and takes the original from
  its owner. An owner drawn with the item goes back to the figure that fits what is left (`npcgear`). Without the
  campaign every owner has theirs.
- **With new items off** a gift gives a stock piece of its kind (`areastory.GIFTS`). Words that describe the gift then
  need a plain version: `"without gifts":{"Arrowbane":{"There's a silver circlet":"There's a bundle of arrows"}}` puts
  the second words in place of the first in every line and message. The build refuses words that no line says.

| Gift | Whose it was | Where it is now |
| --- | --- | --- |
| Windlash | the Bowyer | the Far Sands' camp |
| Arrowbane | Kel | the locker on the Cliff |
| Lotulis +1 | the Hot Springs Guard (object 2624) | under the jars by the wreck on the Cliff |
| Linebreaker | the Troop Leader | Hadra, on the Cliff |
| Amulet of Magic Resistance | Kel | the Collapsed Tunnel's earth elemental |
| Great Sword +2 | the Upper Castle's body | the rubble at the tunnel's fall |
| Greenbright | Arant | the Curse Ruins |
| Boots of Speed | Dagger | the Fear Maze |
| Ironbulwark | the Guardian | the matriarch, in the Tsalaxa Outpost |
| Headsman, Inixhide | the arena's Announcer; one more Inixhide, as Legcrusher keeps his | the captain of the house's guards, in the Tsalaxa Outpost |
| Ring of Protection +1 | Pehtucl | Dirssa, in the Tribe's Village |
| Veiled Robe; Metal Great Sword, Metal Lotulis; Double Spear, Trikal | Kel; Melkor; Jark | the relic trader, on the Merchants' Isle |
| Great Sword +3 | Balkazar's treasure chest | House Tsalaxa in Draj |
| Hooded Lantern, Eternal Light Coin, the two Lanterns of Continual Light and Darkness | nobody: one more of each, a torch (1233) with new items off | the Far Sands and the relic trader, the Giants' Isle, the tunnel, the outpost |

`loot` needs a hostile creature or a chest. A peaceful one may carry it only when a `fight` in the layout names its
group, as the elemental's walk trigger does. Start from a save made before visiting the owners.

### When a pack is full

The game drops a given item without a word when the character's pack is full. The build works round that:

- **A search** gives to the one searching. It counts the party's copies of each item (up to 4, in script locals 4 to 7)
  before and after. If any count did not rise, it takes back the rest, leaves the search unused and says "<name> can't
  carry any more! You put everything back.". Its items and the messages up to the last item come first, in their order.
  Money, XP, flags, counters, fights and any later message run only once every item fits. So a search tried again pays
  once and never announces XP it didn't give.
- **A talk** gives to the character talking, then counts the party's copies and, with none, says "<name> can't carry any
  more!". It can't take its other actions back. So offer the item again while the party lacks it
  (`"unless":{"has":{"item":...}}`), as Toma does on the Cliff.
- **An `offer`** is for a trade, or for a gift that a flag calls given:
  `{"offer":{"give":[1500,1500],"actions":[{"take":30061},{"set":"Count helped"}],"else":[{"say":"Then make room."}]}}`.
  It counts as a search does (1 to 4 items). If everything fits, its `actions` run. If one item doesn't, all of them are
  put back and its `else` runs, which it must have: the party keeps its letter and can come back. It has no tests of its
  own and works only in a talk.
- The count is the query's second test, `(72, 3)`, as the vase buyer's (GPL 71). Without it the query answers only 1 or 0.
- The game's `take` reads the word at +2 of an item as its count, where a spell scroll or a fruit keeps its spell. For
  one of Shattered Lands' own scrolls (1400 to 1418) the build asks for that many, so the whole scroll goes, and a full
  pack's put-back asks for the whole of what was given. **Don't take object 1400**: a scroll a defiler dropped has that
  number too, whatever its spell.

## Named items and placement sheets

An area's `items` dictionary maps local keys to stock-based definitions.
`{"item":"grey"}` resolves only in the build. The item editor writes the
same reference as `@grey` in the script view. A game-specific sidecar
in dos reserves slots by area and key, including removed keys, and lists
the active names and fitted layers. Keep this sidecar with a playthrough.
A different installation needs the same allocation order or the same
reservations to read saves made with new items.

`{"made":"Headsman +2, metal"}` (`mod/Headsman +2, metal` in the script view) is an item of the
mod's (`areamade.py`). The names come from the objects file the Loader makes with everything on,
read against the game's own, so a new item of the mod's is in the lists with nothing to add. The
editor's copy of that file is in `dos/editor`, made again when the game's files or the mod change.
In the build the item gets an object of its own, from 29999 down, whose record still names its
picture's object: that is the number the games know an item by, so `has`, `quantity` and `take` ask
for it (`Imports.shown`). With the item's switch off, `stand_in` gives a stock item like it. The
lists are `areaeditpicker.py`. An item another layout defines is copied into this one as it is
picked (`areaitems.elsewhere`, `adopt`).

**Where an item's numbers come from.**

- Slots start at object and icon 4600. The shipped maps' items leave the low slots to a player's own maps, which 2.21.7
  gave 0, 1, 2 and on: one with a type of its own takes a slot from 84 down, another from 85 up
  (`areanumbers.TYPED_LAST`). A player's map from then whose area a shipped map has now finds its items' slots again after
  the editor gives it another area (`areanumbers.LEFT`; the map's `was` lists the areas it had).
- Shattered Lands names start at 400. Wake fills the existing helper name table downwards from 399 and stops at the
  transferred keepsakes.
- A modified type uses 170 plus its slot, below 255. A free object number alone does not guarantee room for another type.

**After a transfer to Wake** these are read back (`areaitems.sl_made`: the layouts and the sidecar's slots, then the
Loader's copy of GPLDATA.GFF). Each name crosses (`ravitems.Names`). A modified type takes the first sequel type that fits
it in material, slot, damage dice, AC and armour bit (`ravitems.area_type`): a weapon of the kind its name says, else its
base's type where that fits, else one of its base's kind, else its base's.

**The records.** Edit only recognised fields on a private RDFF ([the creature survey](../reports/round-7-records.md) has
the offsets). Scripts keep using their engine's native field selectors. Wake's resistance class at +0Fh selects immunity
and half-damage masks (`ravlog.resist_masks`). Keep +0Eh intact and leave class 17 to `ravobjects.DEVOURER_CLASS`.

**Shops and caches.**

- A merchant uses talk registration 6Eh and command 24h on the speaker, following SL Jark (area 26, GPL 23) and Wake's
  Weaponer (GPL 158). With a `talk`, 6Eh runs the conversation instead and 24h comes from its [`shop` action](#merchants).
- Optional `prices` entries correspond to the merchant's `shop` entries. Null keeps the usual value. A number from 1 to
  9998 replaces the word at +6 on that pack copy. Quest items use `prices.NOT_FOR_SALE` (9999). Both shops accepted an item
  worth zero and removed it from the pack.
- A cache uses 6Dh like the SL safe and cell doors, a saved word for successful use and the existing GPL give command.
  Wake's 2201 is a chest picture on a type 50 object. For loot the build uses the contents list of Wake's crate 5164 (type
  58).

**Magic in an item.** An item's `power` is the number of a spell plus one, put on its wearer while it is worn, as the
game's Serpent Boots do (153, Displacement).

- In Shattered Lands 250 to 255 add its `charges` to STR, DEX, CON, INT, WIS or CHA instead, as El's Ring does (251 and
  3). `charges` of 16 to 31 are the score's least, as the Belt of Might's 24. Above that `charges` less 31 is taken off.
- The game casts it when the party puts the item on. For one of the game's people the Loader puts the item on, and
  `wornpower.keep` puts the effect on them and looks at it each pass: the game numbers a map's people afresh as they
  arrive, and drops the effect when the party leaves, but not the gear.
- On a weapon the power is a spell on whoever it hits, so its holder gets none.

**Gear on people.** Keep hostile loot in a pack. Appearance-only gear on a friendly placement must never add an item
record. Fitted NPC art currently uses the human warrior layer and needs pose review for other body shapes.

### The Loader's own item types

An item's `type` names one of the item types the Loader adds to Shattered Lands
(`areaitems.LOADER_TYPES`), and the item takes it in place of its base's. It is then that
kind of thing everywhere: where it is worn, who can use it, its damage dice or AC, the weapon
kind for specialization, its look on the figure, and its type in Wake of the Ravager after a transfer.

| `type` | What the item is |
| --- | --- |
| `javelin`, `bone short sword`, `obsidian short sword`, `metal short sword` | The mod's own plain weapon of that name. |
| `bone helm` | The mod's Bone Helm: worn on the head, made of bone, AC 1 while the rule **Helms give AC 1** is on and 0 while it is off, with the item's `bonus` on top. The figure wears it as the Bone Helm's spikes. |
| `cloak of protection` | A cloak whose `bonus` counts for AC and saves by the rules for a Cloak of Protection. |
| `robe` | A magic robe worn on the chest, for preservers, psionicists and druids, not armour. Its `bonus` counts for AC and says whose rules it follows: +1 the Ashen Robe's, +2 the Veiled Robe's. A robe +2 with a `power` gives a druid one more change of shape a day in place of the wizard slots. |
| `moonlight` | An obsidian long sword that follows the clock (`moonlight.py`). By day it is +2 with one damage die. From 18:00 to 06:00 it is +4 with two, unless **Day and night** is off on the Loader's Options tab. In its owner's hand it is also the same light as an Eternal Light Coin. |

- The layout can still set the item's `name`, `icon`, `value`, `charges`, `bonus` and `power`. `worn`, `quest`, `edit`
  and every key that changes a type (`weight`, `material`, `slot`, `dice`, `sides`, `damage`, `classes`, `ac`) are
  refused beside a `type`, and so is any `type` in a layout for Wake of the Ravager.
- `base` still has to be an item of the game. It gives the record the type is put on, and the picture if there is no
  `icon`. Draj's Jaguar Helm is a `bone helm` made from the bone scale chest piece (1033).
- The running Loader sets the plus and the dice of every `moonlight` item in the game, whatever its name. Give it
  `"bonus": 2`: another number lasts only until the Loader's next pass. A second sword of this type is a second
  Moonlight.
- The editor's **Items** page has a box for `type`, **mod's kind**, on a Shattered Lands map.

## Check area and DOS limits

Check area counts the built map, after deletions, imports and replacement
sheets. At 90% it warns. Above a limit it reports an error. Save refuses
hard errors. At launch Install skips that file and its doorway together
and gives the reason in the Loader's list of omitted areas. All addresses
below are hexadecimal file offsets in the stock DSUN.EXE unless marked DS
or relative to the load segment.

| Resource | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Draw list including four party members | 1,250 rows, far DS:6690, count DS:1F72 | 1,500 rows, far DS:67B7, count DS:264E |
| Ordinary live records | 48–319 at DS:6694, stride 32 | 48–318 at DS:67BB, stride 37 |
| Picture directory | 300 × 16 at load+3E60:0000, count DS:1F84 | 300 × 16 at load+42A2:0CA8, count DS:265D |
| Picture store (the game's own; the mod gives Shattered Lands' 1 MB more) | 741,376 bytes, handle DS:4C33 | 1,192,800 bytes, handle DS:45A2 |
| Trigger pool | 200 × 13, far DS:42CC | 200 × 13, far DS:40C0 |

**ETAB and map things.** Every eight-byte placement takes a draw row.
The area reads at 68BA8 and 7064F request 10,000 and 12,000 bytes.
SL scans flag 08h at 68F09. Wake stops at object zero or 1,500 at
892D7–892E4. Party insertions at 23812 and 270A9 can return FFFFh on
a full list. Leave four rows free, so at most 1,246 or 1,496 placements.
A full SL buffer also risks a scan past its end. Scripted additions
need room too. Check area shows possible literal Create instructions
in a stock master separately because quest state controls which run.

The distance loop's 320 covers several uses. At 6AFA4–6AFDF and
73C28–73C63 the games set up the free lists. The party occupies 0–3,
4–47 are for combatants, and 320–519 are a separate dynamic pool used
for such things as carried items. A peaceful creature can use an ordinary
record and move to a combatant number later (21BEE and 25583).
Scenery, doors, ground items and creatures all compete for ordinary
records when brought into view. Wake propagates flag 20h to matching
object numbers at 892F9 and shares their live index at 281FC–28232.
Each copy still takes a draw row.

The editor slides a 320 × 200 view over the feet of every placement.
It reports the highest simultaneous demand plus four against 276 or
275. This is a density check. Actual occupancy also depends on the
route. Both engines keep records outside the view (23783, 2701A,
65 pixels horizontally and 64 vertically), can reclaim distant entries
(242AC, 27D09) and can leave a row unresolved when allocation fails.
The empty-list result is 270Fh at 1FCC7 and 23288. A crowded border,
moving actors or a scripted spawn can still cause trouble. In SL area
40 the 359 rows are 222 without RDFF, 104 items and 33 creatures.
The busiest view needs 34 plus the party. Counting every row as a
permanent live record would reject the sewers.

**Pictures.** Count each distinct picture bank once. OJFF+12 gives the
walk or scenery BMP. Its encoded length includes all frames. Creature
combat uses the following BMP in SL and CBMP of the same number in
Wake. The check includes private banks and transformations, and SL
WALL chunks (up to 31, slot table DS:574E). Worn layers are composited
into a party bank. They change its size without requiring individual
slots. The sample parties contribute five slots and 42,729 bytes in SL
(including one stale outfit) and four slots and 33,744 bytes in Wake.
Changing gear can leave more stale slots. A different party, a fight,
walking a different route or an unvisited room changes the total.
Only the placed base banks, walls and four party slots are required
for the hard slot check. The hard byte check uses the base banks and
walls alone. Extra combat banks and sample outfit sizes are estimates.

The allocations are at 60D9B and 67441. With handle zero,
the DOSBox size fields at DS:47FE and DS:3EF0 confirmed both
allocations. Both directories reached 300 in the stress tests.
Wake held 296 layout pictures and four party banks at that point. Directory checks at 26009 and
2A5E7 can leave a picture without a slot and therefore invisible.
Both helpers can reuse unreferenced slots. An exhausted store can
leave a picture visible until eviction, then fail to reload it. The
writes at 26123 and 2A754 do not provide reliable overflow feedback.
An area transition resets the cache.

**Tiles.** RMAP and MAP use one byte per square. Zero clears a square. Wake TILE 0 can still supply art for an import
assigned a nonzero number. Only distinct nonzero numbers still in use count toward 255. Imports reuse abandoned numbers,
and the builder refuses an extra distinct tile before a byte can wrap. A map can show 240 of them: [the ground pictures'
page](#the-ground-pictures-page).

**Triggers.** The initialisers at 1A7E9 and 1CDC6 build one common pool (SAVE 37 and 38), so a talk, use, death or sight
hook can leave no room for a rectangle. The global MAS 99 takes 16 slots in SL and 33 in Wake on entry. The allocators at
D00F and F614 return FFFFh when the list is empty. In the DOSBox stress test only 184 and 167 of 200 requested rectangles
registered. The check counts MAS 99 and each compiled master, including each end of the doorway. Conditional
registrations can overestimate simultaneous use, and callbacks can register more later.

**Scripts.** The allocator at 9F24 or CB78 rejects a request at least as large as the arena, and nested scripts share the
space. Both DOSBox runs gave 11,776 bytes at load+3781:0313 or load+3C13:0313. With the extra byte requested at 9DD7 and
CA36 that leaves 11,774 bytes for a single script. The editor also limits each generated GPL routine to 8,192 bytes. That
is a compiler rule: both games ship larger scripts.

See the [DOSBox measurements](../playtest/logs/2026-12-18-area-limits.md)
and [Recompiled assessment](../reports/area-limits/README.md).

### The ground pictures' page

Shattered Lands draws the ground from one page of video memory (page 5 of its table at `0980:0004`, segment A7E8h,
320 by 200). A picture goes in the next free place the first time the party's view shows it, 20 to a row, and stays till
the party leaves the area. Twelve rows fit, so 240 pictures. The 241st on go in a 13th row. Only its first 8 lines are
on the page, and the pages after it (ABD0h on, the pointer's and the windows') lie under the rest. Each square with
such a picture shows a flat bar of blue grey or black across its lower half.

A map can number 255 pictures, and five of ours showed more than 240: the tribe's village (251), Merchants' Isle (250),
the Giants' Isle (252), the Collapsed Tunnel (255) and Draj's market (244 with its new shade). The builder now ends with
`areatiles.fold`: it puts the likest pictures together until 240 are left, those on the fewest squares first. It
compares them in the map's own colours. On these maps most of the pairs differ by a few pixels. The layout keeps every
picture it names. **Check area** counts them before the fold.

Of the games' own maps only area 15 of Shattered Lands goes past 240 (253), and it shows the bars. The sequel's use
207 at most. Its page hasn't been measured, and its maps are held to the same 240.

`playtest/mapfast.py` takes a picture of a whole map from the running game, and `playtest/tilesheet.py` lists what the
page holds. The editor's own picture can't show this fault.

### Use scripts and service actors

A lock uses the same condition parser as a greeting. Item quantities use
the native party query (33h) and compare its result. Plain count names
remain saved quest counters. A locked or trapped chest uses the one-shot
search routine because an attached contents list opens even on a failed
check. Preserve its Look name. The disarm roll is the party's best at
find/remove traps (who PARTY), not the clicker's: a fighter in front
failed every time. With `skill_xp` on the trap, a thief (class test on the
one who opened it) rolls their own skill instead and earns the XP. Anyone
else still leaves it to the party's best, for no XP (`areastory`). The trap uses the SL 2039 action or Wake
Sorrows GPL 325 action 46 at the user's position.

### The overhead map

M opens picture BMP 20120 + the area. Only shipped areas have one
(RESOURCE.GFF), so in a free slot the window stayed empty under an hourglass. For
each Shattered Lands layout in a free slot, `areamap.overview` draws
one at the stock size, 186 by 139, from the built region. It uses the
commonest ground colour for open squares and the commonest blocked
colour for GMAP 40h squares. A dark edge runs where they meet, and the
darkest colour fills squares with no tile. The picture goes into the
Loader's copy of the objects file, where the game also finds pictures.
A layout whose own art already uses that number keeps the empty map.
In Wake of the Ravager the picture is BMP 20100 + 25 x the area + the view, and the
Loader draws none: M opens an empty stone map on a new area (seen on 70 and 98,
2026-12-23).

### Numbers past the games' own

Shattered Lands' own areas end at 45 and Wake of the Ravager's at 69. Both programs load an area's people
and things for any number up to 98 (`cmp` with 63h: DSUN.EXE 24C80h, the sequel's 8925Dh). 99 is
the common script and 255 the Limbo. Five things had to know the higher numbers:

- **`areas.SLOTS` and `areas.FREE`**, from `PAST`.
- **The helpers' lists of region files** (`%rep 98` in `dsclog.asm`, `%rep 42` from 50 in
  `dsclog2.asm`). Without a name there the game looks for the file in its own folder and quits.
  `test_areas` checks that every number of `SLOTS` is in them.
- **Music and colour cycles** (Shattered Lands). An area's RDAT record in RESOURCE.GFF holds them, and the
  game's file has none past 45. `areamusic.files` adds the source map's under the new number.
- **The sequel's overhead pictures.** 25 numbers an area from 20100 run into other pictures at 74 (21950)
  and from 92 on (22400, the mod's icons), so Wake of the Ravager has no 74 and stops at 91.
- **The editor's lists**, which put free numbers in a row on one line.

A save keeps each visited map's people and things under its number (31 to 40 KB a map). So a number can't
change its map once players have it, and a long save takes longer: in DOSBox 2.4 seconds with 34 maps
visited and 3.3 with 47, and in the sequel 4.0 with 21 and 7.3 with 41. Recompiled takes under half a second
([the log](../playtest/logs/2026-12-23-map-numbers-to-98.md)).

### Local doors, water, shops and rest

**Doors.** Action 2 of 22h ignores ordinary scripted objects at 20000+. SL checks 1130–1180 and 2051–2200 (62B66h,
62D85h), Wake 2400–2949 (69450h, 69669h). Both search for the other leaf by toggling between an odd number and the next
even one.

- Reserve a free pair per door and set bits 0 and 2 on the item at +0Fh in SL or +10h in Wake. Closed and locked makes
  Use dispatch the key check.
- Match leaves by the difference in their stock OJFF positions. Both use the primary leaf for movement and share a lock.
  Only the primary stamps GMAP. The pair 2485/2486 needs the palette from Tyr (50) in Wake.
- The clicked object in SL 28 GPL 10 uses query 20h on field 0. Wake 58 GPL 91 tests field 8 bit 0 directly. State 0
  opens and 1 closes.
- Stock routines 63028h and 69815h change GMAP over the inclusive span from item +0Eh (byte in SL, word in Wake). Under
  10 extends east, otherwise subtract 10 and extend south. SL can reblock the hinge. Start those cells at 192.
- Save before entering a new layout, since old saves can still refer to the earlier private numbers.

**Water** follows SL 11 GPL 177 without the local plot event. Wake 2951 uses Tyr's BMP 699. Translate from area 50 to the
built palette once per floor. Preserve the original object for other areas.

**Healing** checks the balance, subtracts the fee and calls 22h action 1, as in SL 44 GPL 75 and Wake 69 GPL 329. This
calls the rest routine in mode 1. It can leave disease in a low-level party or kill a poisoned member.

**Camps.** The original fire rings (SL 1310, Wake 1317) invoke mode 0 on Look, including Wake 6951Ch. The patch
`fire_ring` runs `camp.py`'s menu there instead. Keep their native identity for safe rest. Neither region format supplies
an encounter list, so the area policy below applies to explicit `rest` actions. Before sleeping, the script rolls
random(99) against the percentage and on success gives the named group the existing hunt orders. Otherwise action 4 calls
the same mode 0 for eight hours (SL 7FF82h to 8066Dh, Wake 8C0A0h to 8CA7Ah). There is no keyboard command: the party must
reach a scripted spot or talk to the speaker. A group consists of placed actors, so its members already count toward the
layout limits.

### Area rest policy

Use a top-level `"rest": {"allowed": false}` to disable camps, or
`"rest": {"chance": 25, "group": "Raiders"}` for a one-in-four
chance at exposed camps. The default is allowed with zero chance.
An actor can carry `"rest": true` for a safe camp or
`"rest": "exposed"` to make a check. Native rings (SL 1310, Wake
1317) enter rest in Look before a use hook can intercept it. Replace
even inherited rings in a closed area. Explicit safe camps stay open. Custom camps use 6Dh and a
normal eight-hour rest (22h request 4) or the existing group fight.
The death counter prevents a defeated group interrupting again.
A `{"rest": true}` action on a trigger or in a conversation makes the same roll as an exposed camp. The check is once
per attempt, and the group must exist in this layout.

### NPC spell selection

On a placement use `"sheet": {"spell set": 1, "psionic set": 2, "psp": 30, "max psp": 30}`.
SL selects resistance through `monster kind`. Wake has a separate
`damage resistance class`. Empty sets stay readable on donors.

A sheet takes a `"kit"` (its number on the KIT page, 1 to 3 or more, of its first class) and `"specs"` (weapon kinds, as `["long sword"]`) too:
[the people's kits](DEVELOPMENT-KITS.md#the-peoples-kits). Raise `"attacks x2"` with a weapon spec.
SL floaters use psionic set 9 for Psychic Crush. Other book templates
clear inherited lists. See [book profiles](../reports/grey-isles-stats/README.md)
for abilities that the shared lists cannot match.

The list selectors belong to the attached **sheet**. Class and level
alone cannot specify a repertoire. The editor reads the installed EXE
and the local names. It never transfers spell IDs across games.

| Choice | SL | Wake |
| --- | --- | --- |
| Spells | +3Eh, 5DAF5h and 5DCBBh. Selector 408h +110h (file 450A0h), seven signed words per row. Row 0 empty, 1–8 populated, 9 zero padding. | +38h, 62259h and 62E84h. Selector 478h +14h (47BD4h), 13 far pointers to word lists ending in FFFFh. |
| Psionics | +46h, 5A7BDh. Rows 1–9 at 2F0h +1Ch (3D31Ch), ten weighted bytes each. Add 138. | +40h, 5F44Ah. Rows 1–8 via 410h +3 (47A43h), FF-terminated byte lists. Add 235. Row 1 is empty. |
| PSP | Creature +2, maximum on sheet +0Ch | Same. 5F56Fh checks the selected power's cost against the current points. |

For instance, SL spell set 1 includes Acid Arrow and Wake's includes
Lightning Bolt. The psionic routines pick an entry at random and test
the target and range. Repeats change the odds. Changing a list does
not grant spell slots, change class, or guarantee a cast. For immunities
and unresolved fields see the [record survey](../reports/round-7-records.md).

Spell set validation uses the three class bytes together. Keep special
selectors on unedited donors. A kit change writes two bits for one
class, preserving the other choices and the top two bits.
Choose 0 for no kit or a number offered by that class or multiclass
group in `kitpages.KITS`.
For stock gear, compare the same party outfit with and without the
items. Fit the changed pixels inside each private NPC frame. For
Isles layers use the corresponding race and class, with party combat
frame 13 for death in eleven-frame banks.

### A creature's own spells

The programs' lists hold the games' own spells only, and the computer gives the mod's no weight. So an actor's `spells`
(`areacasts.py`; the editor's window is `areaeditspells.py`) get a list of their own:

- The creature's sheet gets a spell set past the program's: 10 to 127 in Shattered Lands, 13 to 126 in Wake. The number
  is kept from start to start (`areanumbers.py`), because a save holds the sheet. Actors with the same spells share one,
  and it is kept under every one of them, with the spells beside it (`spell_sets`). So their order in the layout can
  change (#1535), and a change to one actor's spells leaves the others' number as it is (#1552).
- The lists travel in the sixth place of the area's row in `dos/<game>-areas.json`. `areacasts.Table` writes them to the
  helper's table, `OWN_CASTS`: 32 lists, all the installed maps' together. With the mod's new spells switched off, their
  places stay empty.
- Each spell has a weight (`rand x weight / 8000h`, the best above 0 is cast) and a kind: at the party, by touch, on
  itself when hurt, or on itself while the effect isn't on it. The game's own weights and records give both.
  `OWN`, `HEALS` and `WEIGHTS` hold the rest.
- `choices` leaves out what does nothing for a creature in a fight, and Wake's Immunity to Undeath, which wards the foes
  beside the caster too.

What the helpers do at the games' places (OWN SPELLS in `dsclog.asm` and `dsclog2.asm`):

| | Shattered Lands | Wake |
|---|---|---|
| the list read as the day's casts are counted, and as a spell is looked up | 5DB0Bh, 5DCBEh | 622A4h, 622EFh, 624C2h, 624E1h, 62E94h, 62ED8h, 62F80h, 62FC4h |
| a spell's weight | 5A45Eh, 5A48Bh | 5EF46h, 5EF73h |
| where to cast it | 5A4A2h | 5EF8Ah |
| the caster's step back from a foe nearer than five squares (a changed druid under Computer Control goes past its cast there: [KITS](DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast)) | 57AD5h | 5BE32h |

- **A touch.** The game draws a creature's target at random from all in sight, and its casters step back before they
  cast. So one with a touch spell of its own stays, and turns to a foe next to it if the one drawn stands further off.
- **A level.** The game casts a spell none of the caster's classes has at level 0. For a list of ours it is the best of
  the creature's class levels.
- **The casts** are counted at the creature's first turn in a fight, from its classes and levels, times its hit points
  over its most. A priest hurt at 25 of 90 may have no 6th-level cast at all. Shattered Lands deals a level's casts out
  over the list's spells of that level. Wake sets each spell's count to 1 before it adds 1 (62336h and 6235Dh), so
  every spell with a cast left at its level gets two, whatever the level's number.
- **The game's own aim** adds the foes' hit points in the area and takes off the friends'. Below 1 it doesn't cast.

### Keep the room for worn equipment

The last area install step repacks the prepared object file. Preserve
the space after BMP, CBMP and SCMD records for the two live dressers.
The length in the GFF index describes the picture alone. The distance
to the next record includes the room for a replacement. A fresh copy
with an area installed had given Gerakis only 11,413 and 10,280 bytes
in SL. Grey's Scale with his starting weapons needed 12,170 and 11,177.
Without that room the dresser quietly used the plain figure. The same
problem affects stock equipment. Wake also needs both game directories
set for live class outfits.

### Paired scenery in both games

The editor reserves area numbers, flags and counters in both
`areas/<game>/` and `grey-isles/areas/<game>/`. Installation and the
Loader's automatic counter allocation only see active layouts.
An active layout and its staged replacement with the same filename
in the same game share ownership. Saving under another name has to
respect the reservations of both files.

Attach a `door` actor to a closed `grey-isles/glyph-door`, `hold-bars`
or `crawl-seal`. Use its original placement in the layout and target its
square with `open` and `close`. The importer uses the single-leaf door
record (1131 in SL, 2421 in Wake), a private odd number and a copy of
its sequence with frames 0 and 1. The hinge sits one square west of the
opening. The glyph opening sits one square north of the anchor. The
posts stay blocked. The fixed scenery variants still work without scripts.

Append `-timed` to `grey-isles/spice-stall`, `silk-stall` or
`relic-stall` to opt into shutters. A third field in the installed
area marker lists their picture numbers. The Loader checks the draw
list, picture, loaded slot and old frame before changing the frame
byte at dusk and dawn. Collision and shop rules stay unchanged.
The Wake banks use our original shapes mapped to stable Wake colours.
