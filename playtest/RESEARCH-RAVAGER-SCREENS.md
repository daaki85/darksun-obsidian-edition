# Research recipes: Wake of the Ravager's pictures, screens, fights and items

Part of the playtest guide's [research recipes](RESEARCH.md) (read the startup procedure of [PLAYTESTING.md](PLAYTESTING.md#startup-procedure) before any
in-game test). Tools: [TOOLS.md](TOOLS.md). How the sequel draws and runs what a player sees, and how to test it. Setting up and driving the sequel:
[RESEARCH-RAVAGER.md](RESEARCH-RAVAGER.md).

Addresses like 2A568h are places in the sequel's DSUN.EXE, and DS:1408h in its data segment. "SL's" gives Shattered Lands' address for the same thing.

## Its figures and the camera

- **Shattered Lands' figures in the sequel** ([log](logs/2026-11-20-ravager-sl-figures.md)): Recompiled's `tools/sl_figures.py build SL_DIR WR_DIR OUT.GFF`
  writes the sequel's `OBJEX.GFF` with the party's 14 figures taken from Shattered Lands (the walking `BMP n`, the combat `CBMP n`, the script `SCMD n`; the
  study is that repository's `docs/research/FIGURES.md`).
  - **Copy the install for real** to play it (`cp -a $WORK/rav $WORK/ravsl`, 287 MB): with hard links the game's writes (DARKRUN.GFF, saves) would change the
    original too. Put the built file in the copy and `sh ravstart.sh $WORK/ravsl`.
  - **`build-ui`** does the same for the interface (`RESOURCE.GFF`: pictures and icons).
  - **`regrade SL_DIR WR_DIR RGN032 STRENGTH OUT.GFF`** regrades a region (Tyr is RGN032, the opening street): put it in the copy as `RGN032.GFF`. **`squash`**
    lowers a region's structures for Shattered Lands' angle.
  - **For the same start each time**, copy `__support/save`'s three files back into the copy between runs: the game writes its run files into the folder it runs
    from.
- **Filming an action**: `sh ravburst.sh NAME SECONDS X Y W H` grabs the window as fast as `import` goes (about 15 a second) and makes a sheet of 24 grabs
  cropped to X Y W H (window pixels). Look at single grabs (`$WORK/burst/NAME-NNN.png`) round a moment at full rate. For a death on cue, set members' hit points
  to 1 (the creature records at DS:19C9h, +0; `ravcreatures.py` lists them): a test edit, never saved. Shattered Lands' standing side frame has the legs apart:
  it isn't a walk frame left on screen.
- **A figure waiting in a fight** is drawn from its walking picture in both games, in DOSBox and in Recompiled: a held script step without the 20h flag is a
  walking frame. The fighting picture's ready frames 0 to 2 show only in a few fight moves. Replacing them with a calm stand changed those moves away from
  Shattered Lands' and was taken back.
- **The dressed people** ([log](logs/2026-11-21-ravager-dressed-people.md), Recompiled's `tools/proto/people_dress.py build`) are quickest seen at the start:
  the blonde woman of the opening talk is picture 2426, and answer 3 brings the Draxans' ambush, whose two Draxans are 2428. Which regions hold which pictures:
  each RGN's ETAB objects (negated) through OBJEX's OJFF (+PIC).
  - **A figure that stands elsewhere**: build a test OBJEX with its dress put in a slot the opening shows (`dress['2428'] = dress[N]`). Writing the camera
    (DS:1408h) in a fight doesn't redraw and snaps back, and 0 hit points on the Draxans don't end the fight.
  - **A restyled creature** ([log](logs/2026-11-22-restyled-creatures.md)) goes in the same way, its chunks written over the slot's: BMP, CBMP and SCMD of 2428
    or 2426 replaced by the creature's from `restyle.py`'s or `loosen.py`'s `build(pic)` (`tools/proto/restyle/`), then `write_ranged` on the built OBJEX. It
    then walks the Draxans' route and fights by its script. Tyr's street is grey, so a grey creature is hard to see there.
- **Clicks in that fight**: **Q** brings the END menu and Escape closes it. A click on the status box (window 560,50) captures the mouse and does nothing else.
  USE is at game (22,17), VIEW INVENTORY at (74,171) on USE, and Escape in the inventory closes it and USE together.
- **The sequel cycles palette entries 16 to 23 at run time** (torches, fire): a colour put there shows in the game's glow colours, not the file's. To check a
  colour on screen, sample the grab's pixels and match them to the region's PAL (in its `RGNxxx.GFF`). Shattered Lands draws region N in `GPLDATA.GFF`'s PAL N
  (the pens, RGN29, in PAL 41).
- **What's on screen where**: the camera is DS:1408h (x, y), in map pixels, and the screen shows map pixels minus the camera.
  - **The ground**: `MAP ` (or `RMAP`) is 98 rows of 128 tile numbers, tile (c, r) at map pixel (16c, 16r). `GMAP`, the same shape, holds flags for each square.
  - **A region's entities** (its `ETAB`, 8 bytes each: x, y, height, flags, the object negated) stand at map pixel (x, y). An object's record (`OJFF`) anchors
    its picture by +2 (x) and +4 (y), the bottom centre.
- **An exact frame from a grab:** the sequel's 320x200 frame shows in DOSBox's 640x480 window with every pixel doubled across and rows repeated 2 or 3 times (2,
  2, 3, 2, 3...), no blending: the first row of each repeat, every other pixel, is the frame exactly, and each pixel matches a palette colour shown as v x 4 + v
  / 16 (`darksun-recompiled/tools/proto/frame.py`). Sampling rows at (r + 0.5) x 2.4 instead picks the wrong row now and then, enough to spoil tile matching.
  The frame isn't in guest memory as a 320x200 buffer.

## Its shadows, dust, shine and see-through figures

- **Wall shadows at run time** ([log](logs/2026-11-20-ravager-shadows.md)): DSCLOG2's WALL SHADOWS darkens the floor right of and below each wall square (GMAP
  C0h, DS:0538h far, 128 a row) as the game draws it, as DSCLOG's SHADOWS does Shattered Lands' figures'.
  - **The sites**: 40 at 2B81Ch (the view's floor: page, camera x, y) and 41 at 2B97Fh (a rectangle's: page, x0, y0, x1 + 1, y1, camera x, y), both going back
    through FLOOR_POST. The page table is in segment load + 0BF3h, FLOOR_ON is DS:29EAh.
  - **The shape**: each wall square is swept 45 degrees by a full square, so an open square with a wall to the north-west is all dark, one with a wall to the
    west only where x <= y, to the north only where x > y. The walk map pads each wall a square into the room (drawn as floor), so a square marked as wall is
    darkened only when wholly in shadow.
  - **The tone** is neutral: lightness x 0.73 with the hue kept, the nearest of colours 32 to 255. Shattered Lands' warmer one read maroon on the sequel's grey
    cobbles.
  - **When DARK is made**: from the DAC when the palette changes, once a second at most and not in a fade. The sequel cycles colours 1 to 31, and some areas
    others too (the mosaic museum, 3Ch, 32 to 36), so the check is a sum that doesn't mind the colours' order. DARK is made for one area (`DARK_REGION`): in a
    new one no shade is drawn till its palette is in, and then the view is drawn again.
  - **Did it run?** The header (signature `DSCLOGR1`, found in guest memory) has wall_shadows at +1872, the passes drawn at +1874 and DARK's builds at +1876.
  - **The same view with and without**: write the header's +1872, press U, then Escape (the left half is redrawn).
  - `RAV_LOADER=1 sh ravstart.sh FOLDER` loads it. Rebuild with `nasm -f bin -I dos/ -o dos/DSCLOG2.EXE dos/dsclog2.asm`.
- **Which walls get shade, and what shape** ([log](logs/2026-12-23-ravager-wall-shade.md)): the swept squares above are only for maps made in the editor. In the
  sequel's areas they were too short for walls three squares tall, and lay on top of the shade that fifteen of the nineteen areas have painted into their tiles.
  - Those fifteen get none from DSCLOG2, nor do the tents (3Bh), where carpets cover the floor.
  - 01h, 32h and 37h get theirs from a table (`dos/wall_shade.inc`), a few hundred pieces an area ([how it is
    made](../obsidian-edition/DEVELOPMENT-AREAS.md#wake-of-the-ravagers-own-areas)). A piece is some rows with a first and a last pixel, each end still or a
    pixel further right on every row. The colours are the area's too, laid over DARK after WS_BUILD has made it, and the figures' shadows there use them as
    well.
  - **To see it**: `ravload.sh ravager-roost`, then `startat.py --rav 0x32 43 26 --shot FILE` (0x37 119 55, 0x01 113 60). A jump to 0x32 45 24 can leave the
    leader shut in, and 0x37 107 47 starts a talk: start again after either.
- **The figures' shadows at run time** ([log](logs/2026-11-26-ravager-figure-shadows.md)): DSCLOG2's FIGURE SHADOWS draws in the walls' floor pass. Out of a
  fight only the leader is on the map.
  - **The sequel lets a picture go from memory whenever it wants room**, so a floor drawing mostly finds a figure's picture out. Read a picture only at the
    drawer's call (FIG_KEEP, site 162): the thing drawer (2A28Fh, SL's 25E0Ch: SI the slot, DI the thing) loads it again through 2A1F7h and draws it through
    `call far 1D40:3BEC` (2A347h).
  - **A picture cache slot** (load + 42A2h:0CA8h + 16 x slot) has +0 the number, +2 the length, +6 its place in the store (XMS), +0Ah its memory (far) and +0Eh
    bit 2 "in memory", which the freeing loop (2AB90h on, each through 2AD2Ah) clears.
  - **The draw list's entries** are SL's (8 bytes): flag 10h not drawn, 20h placed by the entry (x less the map thing's byte +7, y less its **word** +8 and the
    height), else by the map thing's +3 and +5. The map thing's picture slot is +10h, its frame +12h.
  - **`ravfig.py [0|1]`** reads (or switches) the header's +1960 to +1971. A switch in the same view lands a frame late and the street's walkers move, so make
    the control a RAV_SKIP run (`fig_wide_all,fig_wide,fig_keep`) and the same walk (`ravgo.py x 1180` from `ravager-after-ambush`).
  - A throwaway copy of the sequel can link the 200 MB `game.gog` to the plain install's: DOSBox only reads it.
- **A shadow's feet** ([log](logs/2026-11-27-ravager-shadow-feet.md)): the sequel draws a figure from its frame's top left (the draw list's place less the map
  thing's +7 and +8). A frame with clear rows under the feet (the redrawn figures have a margin all round, 10 to 22 rows) so stands right but would cast its
  shadow that far below. FEET_ROW (both helpers) takes the frame's last listed row as the feet. To see which picture and frame a party member is drawn with, the
  log's probe reads the draw list and the cache.
- **Planar figures and big ones** ([log](logs/2026-11-28-ravager-shadows-review.md)): the drakes (RESOURCE 11005 to 11007) and the Tarrasque (11001, 11002) are
  planar pictures (FFh "PLNR"), drawn through the same call as the others. DSCLOG2 unpacks such a frame there to keep its shadow. `ravfig.py`'s "none for want
  of one" counts a planar figure never drawn yet.
  - **The Tarrasque is two map things**: the back half (thing 41, 11001), the creature, and the front half with the claws (thing 252, 11002), kind 0 in the
    things table. A map thing's +21h names its part, +23h the thing it is part of (FFFFh none).
  - **To see what the Loader adds to a view**, switch the header's +1872 (walls) and +1960 (figures) off and on and press U then Escape
    (`logs/files/2026-11-28-ravager-shadows-onoff.sh`).
- **Dust** ([log](logs/2026-11-26-ravager-dust.md)): Tyr's ground is darker than Shattered Lands' sand. Its dirt (Shadow Square, west of the ambush street) is
  colours 230, 95, 229 and 228, below `dust.is_ground`'s usual least value of 0.4, and the grey cobbles have no hue, so with Shattered Lands' table no floor in
  Tyr takes dust. The sequel's table (`ravlog.DUST_LEAST`, `DUST_LIGHTER`, both 0.2) takes the dirt one or two up its ramp. The house floors, the same browns,
  take it too. Find a dirt square with the area map (M): the brown ground west of the grey streets.
- **Shadows in a full fight** ([log](logs/2026-11-26-ravager-dust.md)): the Draxans' ambush under Computer Control, eight figures and then the bodies, cast
  2,753 shadows, all but 4 right, so the 64 slots for kept frames are enough. On dark floors the shadow is a faint darker streak, as Shattered Lands' on dark
  ground. `ravfig.py` reads the counters of both, the dust's too.
- **The magic items' shine** ([log](logs/2026-11-26-ravager-shine.md)): the sequel cycles colours 1 to 31 in five runs: 1 to 5 blue, 6 to 10 pink and violet, 11
  to 15 green, 16 to 23 fire, 24 to 31 the water's blue-greys.
  - **The code**: Shattered Lands' cycler (2CFDCh, 2796h:047Ch), called only from the map's loop (1CF0Eh, when byte DS:1424h is set). So a shop's screen stood
    still, as Shattered Lands' did. The shop's loop (88D52h, while byte [143Dh] is 1) and the game's wait (2F7BEh, the jump to 2F777h) are Shattered Lands'
    7DDE4h and 2AFA6h.
  - **Does an icon shine?** Burst-grab it (`ravburst.sh`) and count the frames its box changes in.
  - **The magic items in OBJEX.GFF**: an item record in any RDFF (+0 its picture negated, +10h a power, +16h the plus, +14h its name, `ravitems.sequel_names`),
    its object's icon decoded with `sequelicons.decode`. Most magic weapons have 2 to 8 cycled pixels; the twelve with none or one or two are
    `dsloader/ravshine.py`'s.
  - A picture of Shattered Lands' kind put in the copy of OBJEX.GFF for one of the sequel's icons is drawn as it is.
- **See-through figures** ([log](logs/2026-11-26-ravager-see-through.md)): DSCLOG2's header has `ghost_draws` (+1994, the figures drawn so), `ghost_on` (+1986,
  1 once the Loader has written the tables) and `ghost_seg` (+1984, the upper memory block). The STEALTH word (+204) has a bit for each party member hidden.
  - **To see one without a lucky roll**, a test edit of STEALTH to 1 (member 0) out of a fight draws the leader see-through at the next redraw. The map isn't
    drawn again while nothing moves, so take a step. Write it back to 0 and never save.
  - In the Draxans' ambush under Computer Control Ar'Anda tries to hide each turn, but daylight halves the chance (36%): one hide in the fight.

## Fights and spells for a test

- **The first fight** ([log](logs/2026-11-19-ravager-fight.md)): the opening talk (3, Return) ends in the Draxans' ambush at once. For a new game start
  `ravdice.py` at the title menu (`RAV_MENU=1 sh ravstart.sh`, then `S`), as the Loader does: attached in the middle of this fight it can leave a figure without
  its weapon till the next frame ([log](logs/2026-12-23-weapons-in-hand.md)).
  - **The pointer**: right clicks on bare floor cycle it: arrow, sword, look (the mode at DS:1440h: 1 the arrow). A talk's end sets it back to the arrow, and
    the arrow keys walk only with the arrow. A figure under it turns red. A look opens a box (name, level, weapons) that a click on it closes.
  - **USE** opens for the one whose turn it is (DS:426Dh, SL's 4979h).
  - **Creature records**: 31h bytes at the far pointer DS:19C9h, +0 the hit points, all the region's people listed (`ravcreatures.py`).
  - **`ravds.py HEX`** finds the sequel's address of a Shattered Lands data offset by the code before its uses.
- **Keys and turns** ([log](logs/2026-11-19-ravager-scare.md)): **Q** brings the END menu (**E** in it is END TURN), G is guard, W wait, N and P the next or
  previous foe, 1 to 4 the leader, U the USE screen. Escape with nothing up opens the game menu. `ravfight.py until N` ends the others' turns until member N's
  (the order varies from run to run). A caster hit this round has every icon crossed out.
- **The leader** (DS:426Dh, whose turn) is the same after every load of a save (Thy'rokh, 2, in `ravager-after-ambush`). The number keys 1 to 4 on the map make
  member 0 to 3 the leader, so a talk's answer key that lands on the map before the talk is up changes the leader, and with it the shop's prices: CHA 18 is 5%
  off. The shop's portraits change whose inventory is shown, not the leader.
- **The first fight won quickly for a test** (the XP message): `ravstart.sh` (a new game), the talk (3, Return, four times), a click up the street (160,45).
  Then in memory, never saved, set the party's hit points (creature records 8016h to 8019h, +0, `ravcreatures.py`) to 250 and the foes' (side 7 at +15h, hit
  points above 0) to 1. Put all four on [Computer Control](RESEARCH-RAVAGER.md#fights-and-shots), which wins it in under two minutes. `ravfight.py fight` or
  `tabfight` can take 8 to 20 minutes, for the party misses a lot.
- **To throw by hand in a fight** ([log](logs/2026-11-21-ravager-stinkpots.md)): walk two squares off, one right click (the sword), hover a foe until red shows
  under it (yellow is a friend), then mousedown and mouseup. Web from the Draxans gives a webbed member an END menu and turns its Computer Control off: E ends
  the turn, and taking effect 66 off the party in memory keeps the fight going.
- **Creature size** ([log](logs/2026-11-21-ravager-size.md)): in the attack's frame the swing's dice are at [BP-10h] count, [BP-12h] sides, [BP-14h] bonus, and
  the call's first swing at [BP-0Ch]. The Draxans are people (race 1 to 8), so medium; the Giant Skeletons up the street are large. To make a medium foe large
  for a test, patch `sizes.large_by_table` in the dice log's process: RAV_NAMES alone won't do for a people, whose race wins.
- **Aiming Hold Person**: `ravclick.py X Y none` until red shows under the pointer (yellow is the pointer itself), then mousedown and mouseup. A right click on
  bare floor drops the pointer and ends the turn.
- **To place a figure for a test** ([log](logs/2026-11-21-ravager-reach.md)): move its map thing's top left (+3/+5) and its feet (+0Ah/+0Ch, sixteenths of a
  square) by the same amount. The game draws it there at its next redraw, and its distance and line tests use the new place.
- **The game's dice for an item type**: +08h the sides, +09h the count, +0Ah the bonus (signed). A creature's item lists are things 201h and on in the
  combatants' table.
- **Spells known** ([log](logs/2026-11-19-ravager-scare.md)): a 15-byte bitset a member (bit n, spell n; wizard spells only), the roster's `SPST` chunk,
  Ar'Anda's at 3F3DCh after START GAME. A bit set there is offered on USE at once: a test edit, never saved.
- **An area spell's reach** shows as a ring of dots round the aim, on bare floor or a foe but not on a party figure.
- **Afraid**: a creature record's +18h is 60h.
- **Spell slots**: DS:446Ah + 22h a member, wizard casts left by level, the priest's 0Bh on: a cast went off if its level's count dropped
  ([log](logs/2026-11-19-ravager-cant-save.md)).
- **A creature's level** for the saves (1987:154 in build_image's image): a human's first level (sheet +1Eh), else the best of its class levels. In the file, an
  overlay's far call names an overlay-manager selector (98h), not a segment: follow it in the image.
- **Its spells** ([log](logs/2026-11-19-ravager-fixes.md)): the program has no spell table. Each spell is `RESOURCE.GFF`'s `DATA` 0 to 319, 73 bytes (SL's
  32-byte record, then the name and an 8-letter short name), read one at a time as the spell is used. A right click cancels a spell's aim.
- **`ravfixes.py [OUT]`** makes a copy of the sequel (`$WORK/ravfix`) with the mod's fixes that carry over unchanged: five of the program's at their twins'
  offsets, the spell records' by name.

## Choosing an enemy and the combat log's panel

- **Choosing an enemy** ([log](logs/2026-11-25-ravager-tab-target.md)): the routine lighting the thing under the pointer is 21062h (SL's 1E126h). It keeps that
  thing in **DS:0DADh** (SL's 0BCBh; FFFFh none), beside DS:0DABh (1 on the map).
  - **The finder** is 21E0:2DBD (file **29DBDh**, SL's 25B52h, DSCLOG2's site 77). It reads a map thing's flags +0 (10h drawn), left +3, top +5, rise +0Eh,
    picture +10h, width +13h and height +14h (unsigned bytes).
  - **The pointer's mode** is **DS:1440h** (1 walk, 2 look, 4 attack), set by the routine at 2037Ah (SL's 11B8h).
  - **The facing byte** of a creature is at +5Eh of the round's segment (load + 3C4Fh; SL's +5Bh). The eight directions' flag is a byte at DS:0442h (the
    direction routine 1109Dh, SL's word DS:01F8h).
  - **`ravtab.py`** prints DSCLOG2's Tab words and these, `ravtab.py feet` each combatant's feet and screen place.
- **To give the game a click**, call the handler it sets with INT 33h 0Ch with event 2, then 4 (DSCLOG2's TARGET_MOUSE; the helper keeps its address in
  GAME_HANDLER). Its mouse routines at 35B9:0000 on are for the pointer's place and the edge scrolling only. Not the handler the driver holds, which INT 33h 14h
  finds: that is the helper's MOUSE_EVENT, and it keeps a press on the combat log's panel from the game.
- **Tab** is the Loader's on a party member's turn in a fight, with the dice log attached.
- **The view to the chosen enemy** ([log](logs/2026-11-25-ravager-tab-followups.md)): the sequel's centring routine 1C5F:01F3 (file 219E3h; x, y the view's
  middle, then 1 to draw) sets the view's top left to (x - 160, y - 100) rounded down to 8 and keeps it inside the map's limits itself (DS:14D7h, 14D9h the
  least, 14DBh, 14DDh the most). So DSCLOG2's PAN_TICK (PAN_X and PAN_Y at +230 and +232) only adds the Loader's pixels to the view and calls it. `ravtab.py`
  prints PAN and `pan_moves`.
- **To scroll the view off a fight's figures for a test** ([log](logs/2026-11-25-ravager-tab-target.md)): `ravclick.py 319 100 none`, then `xdotool
  mousemove_relative -- 20 0` a few times (the game's edge scrolling: about 500 pixels in 3 s); `ravclick.py 160 100 none` stops it.
- **A monster's items are unplaced until it first fights** ([log](logs/2026-11-25-ravager-tab-followups.md)): their slot bytes (item +13h) run 14, 15 and on in
  list order. By its first attacker's swing the game has put them on (chest 9, legs 6, arm 0, right hand 3, missile 2, ammo 1), and the AC routine weighs them
  so. The Draxans are gladiators of level 8 (sheet flags 40h, class 10), AC 1 better in armour, so the Loader asks `game.armour_ready` before it counts armour
  by the slots.
- **Testing Tab's chance and view**: `ravdice.py` with `RAV_PREDICT=1` takes a Tab line's chance apart, and `RAV_NO_PAN=1` is the control for the view. Enter on
  an enemy out of reach (in a room behind the doorway) gives the click and the game does nothing.
- **The sequel's sides** (the creature's +15h) are an index into bit masks, not Shattered Lands' "same or not". A foe is one whose `1 << side` is in **0F80h**
  (sides 7 to 11), for the pointer's colour (21112h) and in the combat code (5B649h, 5C29Dh, 8664Eh). `rings.HOSTILE_SIDES` is the Loader's.
  - **In the Tyr ambush** the party is 0, the four ambushing Draxans 7, and everyone else on the map 1 (the Caravan Master, Notaku, Templar, Boric, the
    soldiers, the pedestrians, the Giant Skeletons up the street, other Draxans). Shattered Lands' rule (another side than the leader's, not 4) would make 31 of
    them foes for Tab.
  - `ravtab.py sides` lists every combatant's side and Tab's list both ways, and `ravdice.py` with `RAV_FOES_SL=1` is the control.
- **The combat log's panel** ([log](logs/2026-11-21-ravager-combat-log.md)):
  - **The fight flag** is a byte at DS:13FAh, as SL's DS:1168h: really "the party is not in one figure". It is 1 on the map too once PARTY_LOAD has spread the
    party, so a test of a fight reads the fight's state, 3C10h:19h.
  - **The view moves** by the centring routine 1C5F:01F3 (its end 21A5Ah) or by following a figure (262C:0D80 given CAM_X's and CAM_Y's addresses, then drawn by
    262C:06C4: calls at 1E3E7h, 2018Eh and 21439h). The game's drawing scrolls the screen, panel and all, so DSCLOG2 draws the view again after each (INT D7h,
    D8h).
  - **Other addresses**: the clock DS:9C0Ah (scale) and DS:9C0Ch (far pointer), the flip 16974h (pages segment 0BF3h, [118Eh]), the pointer routine 2D72:0942
    and its DS:332Ch, A10Dh, A115h, A155h, 3330h, 33B6h and 33B8h. The interface's blue-greys are palette 232 to 239 (combatlog.LAST 253).
  - **To play with it**: `ravdice.py` running, L on the map (the dice log starts with the panel closed). The collapsed panel's line sits at game y about 190.
  - **To catch a copy of the panel after a scroll**: it lasts one frame, so grab with `import -window` in a loop (about 20 a second) and look for the panel's
    well colour (56,56,77) outside the panel, left of x 134.
- **The panel's copies in Shattered Lands** ([log](logs/2026-11-27-panel-scroll-autosave.md)): `framegrab.sh DIR SECONDS` in the background while `untilturn.sh`
  plays, then `panelcopies.py DIR` counts the frames with the panel's colours left of or above it and their runs. The game's moves of the view: following a
  figure (2191:0BE3 writes CAM_X/CAM_Y, 2191:0648 draws, from 1B278h, 1CA32h, 1E439h) and centring (191F:01FF on a thing, 191F:0281 on (x, y)); 2191:0648
  scrolls when the view moved 40h or less. Redrawing the whole view after a move leaves the copy up as long as before (the top is drawn first): draw again only
  where the copy went.

## Its USE screen and inventory for a test

- **On USE out of a fight** ([log](logs/2026-11-20-ravager-use-slots.md)): MAKE <NAME> LEADER (the small top button left of a portrait) doesn't change whose
  spells show, but a click on that portrait then does. A spell is cast by clicking its icon (it hangs on the pointer), then the target's portrait.
- **Opening a box** ([log](logs/2026-11-20-ravager-item-box.md)): I (inventory), a portrait on the left for the member, a right click on the item (Ar'anda's
  left hand at game 174,92, chest 174,67); a second right click closes it.
- **Using an item's power** (the powerstone, a fruit; [log](logs/2026-11-28-ravager-item-powers.md)): its box from the pack's first cell (196,28) has the
  power's icon at about (289,20). Point (`ravclick.py 289 20 none`), then press slowly (0.2 s): the box shuts and the power works.
- **Thief gear on the panel and in boxes** ([log](logs/2026-11-29-ravager-thief-gear.md)): Ar'Anda (member 0, the ambush saves' elf preserver/psionicist/thief 7)
  is the default party's thief.
  - **Without finding the gear**: `ravitemset.py` turns Ar'Anda's items into a cloak (type 28, slot 12), a belt (type 0, slot 5), the Boots (44, slot 13, power 327)
    or the Gloves +3 (42, a hand). **The panel keeps its numbers until another portrait is clicked and then Ar'Anda's again** (game 30,75, then 30,25).
  - **The worn slots** (game): the cloak's item at (174,50), the feet's at (174,147), the right hand's at (65,91). A right click opens its box, Escape shuts it.
  - **An item type's +05h** is where it is worn: 8 a cloak, 4 the feet, 2 a belt, 5 a hand. The sequel's belts are types 0, 12 and 15, boots 17 and 44, cloaks 28.
    Type 42, the Gloves +3's, is a weapon held in a hand.
- **An item's picture seen in the game** ([log](logs/2026-11-30-ravager-darts-plus1.md)): `ravsetitem.py ITEM OBJ` makes a held item any object of the Loader's
  copy (never saved), so its picture shows where the item sits. After an edit with the inventory open, close it and open it again. Check `ravcopied.py` first:
  the game must have opened `OBJEX2.GFF`.
  - **In `ravager-after-ambush`** Ar'Anda's items are 0 to 3 (`ravitems.py 0`): the chest piece, the dagger in slot 10, the Longsword +1 in slot 3, the sling in
    slot 2, the bow's place. `ravsetitem.py 3 732` puts the Darts +1 there.
  - **On the screen**: I, then the portrait (25,25). The bow's place is at game (65,51). A right click opens its box, which shows the price of the whole stack,
    and a second one shuts it. The inventory bar's first icon (170,187) is View Character, whose three weapon boxes show the missile weapon first.
  - **What a party brings from Shattered Lands** is in the copy only after a transfer. For a test, `ravtransfer.with_added` with `lacking` giving the items'
    records makes `RAVITEMS.GFF` before the start ([log](logs/2026-12-23-item-icons.md)).
  - **An object with no OJFF** (the sequel's plain Darts, 703) shows an empty cell, and its line still stands in the weapon list.
- **A bag to open** ([log](logs/2027-01-01-bags-open-in-time.md)): `ravsetitem.py ITEM 2225` makes a held thing a bag; show another member and come back to see it,
  then right-click it. In Shattered Lands `giveobj.py 0 1060` gives one.
- **The shimmer** ([log](logs/2026-11-30-ravager-darts-plus1.md)): `ravburst.sh NAME 3 X Y W H` (51 grabs in 3 seconds), then count the slot's window pixels
  that change from grab to grab and the colours they pass through (PIL: each grab cropped to the slot, 110,100 44 by 44 for the bow's place): a game pixel is 2
  by 2.4 window pixels, so 16 cycled pixels gave 76, all in the green run's four colours on screen.
- **Reading the panel's numbers** ([log](logs/2026-11-20-ravager-inventory.md)): zoom the screenshot, for the small font's 6 looks like a 5. The portraits are
  at game x 30, y 21, 67, 112 and 158. Check a row of the mod's against the game's by the yellow pixels' rows in a grab scaled to 320x200, not by eye: both
  games draw STR to CHR from y 35h, 7 apart.
- **Its creation screen's clicks** ([log](logs/2026-11-22-ravager-rolled.md)): after `ravcreation.sh`, a score answers a click on its number (`ravclick.py 40
  Y`, Y 140, 147, 154, 161, 168, 175 for STR to CHR; left +1, right -1, going round past the least and most), the hit points on the line below their numbers
  (`ravclick.py 100 176`). The screen's numbers: the creature being made DS:142Dh (scores +19h), the sheet DS:1429h (hit points +8), the least and most score
  DS:42D4h and 42D2h, the hit points' most and least DS:42D6h, 42D8h.

## Its items, sheets and screens in the program

- **Its item records** ([log](logs/2026-11-20-ravager-item-box.md)), 17h bytes at DS:19C1h, keep Shattered Lands' fields to +0Eh (the charges, read as a word).
  Then **the power, spell + 1, is a word at +10h** (SL's byte at +0Fh), and the rest stands two bytes later: the slot +13h, the name +14h, the plus +16h.
  - **Matching fields**: counting each field's uses in the two programs (`imul ..,15h/17h; les bx,[items]; add bx,..; <op> es:[bx+N]`) matches them where a
    running game has nothing to show.
  - **The item box's routine** ends at 9A4FEh (SL's 8C1A1h). The box has an INFO button at the right of its last row, so a line drawn there must stay short.
  - **The material to-hit routine** is 1D401h (SL's 5EB31h), with the same table.
- **Its item types are OBJEX.GFF's ALL 4** ([log](logs/2026-11-22-ravager-item-types.md)): 102 types, read into memory at the chunk's length, so a longer chunk
  adds types. The Loader's OBJEX2.GFF adds the mod's from 102 on (`ravager.RAV_TYPE_COUNT` in all). A test edit of an item's type (the word at item +0Ah) shows
  in the item box at once (material and dice).
- **Its item names** ([log](logs/2026-11-22-ravager-item-names.md)) are RESOURCE.GFF's TEXT 1000, 255 lines; an item's +14h word is the line. Lines can't be
  added: 4 more ran past the game's table of 256 far pointers (DS:56F3h) and broke the inventory screen. DSCLOG2's SITE_NAME, at the table's 7 reads, gives
  names 256 to 421 from its ITEM_NAMES, which the Loader writes as it attaches.
- **Its item types and helms** ([log](logs/2026-11-21-ravager-helms.md)): the types' table at DS:19CDh, 15 bytes a type (AC +0Eh, 80h at +0Bh counts for AC,
  slot +05h); the items' types and names can be listed from OBJEX.GFF's RDFF records (kind 1, 17h bytes, as in memory) without a save that has them. Helms: type
  55 (AC 0, hats too) and 56 (AC 1). The AC function's worn list is at [BP-324h], 10 bytes an entry.
- **Its inventory's two hands** ([log](logs/2026-11-21-ravager-half-giant.md)): the routine that puts an item in a hand at 7761Bh (SL's), the character on show
  at (load + 3E71h):0B44h, an item type's two-handed bit +0Bh 40h (SL's +0Fh), tested at 77976h (the other hand's: "Two handed weapon in use") and 77A0Dh (the
  new one's: "Need two free hands"). The far "has effect" routine 608h:20h and "take it off" 608h:4Dh (SL's 598:20, 598:4D; the bytes in a call are `08 06`).
- **Its inventory panel** ([log](logs/2026-11-20-ravager-inventory.md)): SL's code at the same distances, ending the weapon lines at 91286h (SL's 6F6BFh); the
  thief tables at load + 449Bh (race rows from +8, DEX's low/high/top at +A0h/+A8h/+B0h, the armour penalty +B8h), the DEX reaction and defence tables at
  DS:084Ch and DS:0866h. The thief routine (8C647h) gets DEX and the level from functions; for a check run `ravthief.py MEMBER` (it needs `ravfixes.py` run
  first, for `$WORK/ravfix`).
- **The inventory's numbers** ([log](logs/2026-11-29-ravager-stats.md)): the weapon list's routine is 7ADD7h (SL's 726ACh): `[BP+0Ah]` the combatant, the list
  from `[BP-330h]` 10 bytes an entry, the item first, `[BP-2]` the entry, the window `[BP+6]`, y `[BP+0Eh]`, the colours `[BP+10h]` and `[BP+12h]`. One more
  word is pushed for its line routine: "add sp,12h" at 7AE9Bh after each weapon (SL's "add sp,10h" at 7276Eh), the line routine's lcall operand at 7AF80h.
  - **DSCLOG2's STATS need the dice log attached**, which answers them from its pass: the panel shows the Loader's THAC0 (the first weapon ready's; with a bow
    alone, the bow's), saves and `T` numbers. Kill the dice log, wait over 5 s (STATS_FRESH) and a redraw (another portrait, then back) shows the sheet's.
  - **An item clicked into the pack** (`ravclick.py` on the hand's icon, then a pack cell) changes the THAC0 in the same redraw (RS_SYNC).
  - **On View Character** the portraits are at (70,56), (117,56), (70,127) and (117,127), and its bar's (74,171) goes back to the inventory. `ravload.sh` leaves
    the window at 640x480, and ravclick takes game coordinates.
- **Its View Character screen** ([log](logs/2026-11-21-ravager-view-character.md)): SL's screen and code, ending its panels at 987FBh (SL's 8A471h), the text
  routine, window and character at SL's distances (-1A9h, -1B4h, -19Bh); the creature's movement +13h. The game's text routine changes ES: read what you need
  before drawing. Opened by the bar's top-left icon (22,17), then VIEW CHARACTER (47,171).
- **Its creation screen** ([log](logs/2026-11-21-ravager-creation.md)): SL's code and boxes (DS:11F4h on, the hit points' DS:1224h); the sheet, creature and
  window at DS:1429h, 142Dh, 1431h (SL's 119Ch, 11A0h, 11A4h); the creature's THAC0 (+16h) follows the classes as they change; the hit points drawn by 6C87Bh,
  PSP after them (6D6AEh, 6B79Ch); the labels' ink DS:2D14h, F0h white there. Title menu's CREATE CHARACTERS (160,92), right-click a slot (70,56), NEW (110,57);
  EXIT (280,160).
- **Its USE screen and spell slots** ([log](logs/2026-11-20-ravager-use-slots.md)): SL's code at other addresses: the LEVEL button labelled at 7950Dh (its "add
  sp,0Ch" 79543h), a window brought to the front ending 303BEh; the window on show DS:1431h (SL's 11A4h), the level on show DS:43ECh, the list a byte a member
  DS:43E8h (1 MAGE, 2 CLERIC, 3 PSIONIC), the character on show selector 370h:0B44h (load + 3E71h), the USE screen's window selector 4D8h:0 (load + 45C9h), the
  text routine 301Bh:172h (SL's 2B7Ah:16Dh, its one far caller 221E3h).
- **The slot routine** is 626B7h (SL's 5E0ACh): the same but for its test switch (a byte, DS:13F8h) and which classes cast, asked of 62B45h (spell, class):
  wizard spells classes 11 and 18, priest spells by a jump table of spheres (1-8, 13-16, and 19 all of them; the spheres a byte a spell at selector 3D0h:7D3h,
  load + 41F1h).
- **Its rules and hit dice** ([log](logs/2026-11-21-ravager-hit-dice.md)): DSCLOG2's header has DSCLOG's RULES (+170) and RULES_HI (+270), written by the Loader
  with only ravager.RULES_PORTED; a dice log started without settings (`ravdice.py`) writes 0. The hit-die rolls: 9501Dh (94F60h's: creation's die and the
  level-up from XP, called from 9574Bh), into the sheet's +0Ah, the class table's +38h by CON a floor; and 95CCEh, a level lost (the XP set lower, the rolls
  taken off). The most hit points from +0Ah: 95193h (SL's 874B0h), which the sequel calls only in the level-up (957E0h): creation's fix,
  logs/2026-11-21-ravager-creation-hp.md.

## Its attacks, map and far calls in the program

- **Its picture cache** (2026-11-20): the loader at 2A568h (SL's 25FA6h) keeps SL's 300 slots, 16 bytes each (number, length, store place, memory, flags), the
  count at DS:265Dh, the table at load + 42A2h:0CA8h; 253 taken at the start of Tyr (`cache.py`-style dump: the count, then each slot). Its one caller is the
  map things' routine (2A388h: DS:67BBh, 25h bytes a thing, up to 141h, the slot at +10h); the walls don't come through it. `ravsites.py [NAME...]` finds SL's
  patch sites in the sequel by likeness (about 8 minutes for all 454; its finds are leads to read by hand).
- **Its weapons and the attack's frame** ([log](logs/2026-11-21-ravager-cahulaks.md)): from OBJEX.GFF's items, Cahulaks 24, Double Spear 39, Gythka 52, Polearm
  80, Sling 93, Staff Sling 98, Trikal 100. The attack routine's frame: [BP-0Ah] the round's swings, [BP-16h] the swing, [BP+12h] the item, [BP+14h] its type,
  [BP+16h] the range, [BP+18h] the attacker, [BP+0Ah] - [BP+0Ch] what the d20 must reach; each swing starts at 5D052h; a hit's damage done at 5D1FEh ("mov byte
  [bp-19h],0").
- **Its two weapons** ([log](logs/2026-11-21-ravager-two-weapons.md)): SL's two-weapon routine at 5DE34h (called from the attack, 5C78Ch: [BP+6] the weapons
  ready, [BP+8] the combatant, [BP+0Ah] the item; the ranger test on the sheet's +10h 200h), the attacks a round stored at 5CEE8h ([BP-0Ah]; the attack's item
  [BP+12h], range [BP+16h]). A creature's item lists (+8, +0Ah, +0Ch) are things in the combatants' table numbered from 201h for the party, not below 400.
- **Its distance routine** ([log](logs/2026-11-21-ravager-reach.md)): 1D40:35EFh (file 25BEFh), [BP+6] and [BP+8] two combatants, the squares between in
  [BP-1Ch] at its end (25CDDh); its melee callers' ways back 20617h (the sword pointer), 1EADCh (the attack click), 1E2AAh (the walk arrow on a foe), 1FF39h and
  260CBh (the walk to attack), 2420Ah (the step switch), and the combat overlay's IP 14A2h and 1A72h (the computer's). The line test 0B0Bh:00A4h (10354h); the
  map things' feet DS:67C5h. The pointer cycles on a right-click (walk arrow, sword, eye); "no" on the floor in sword mode is normal.
- **Its Look box and damage resistance** ([log](logs/2026-11-21-ravager-look.md)): the box's routine at 640FBh (the combatant in DI, the lines' count [BP-0Ah],
  the text routine -20h); its damage resistance (85052h) by a class byte at the creature's +0Fh, the classes' immune kinds at DS:2588h (18 words; weapon kinds
  only below the magic bits B000h) and halved kinds at DS:25ACh (7). To Look in a fight: right-click to the eye (arrow, sword, eye) and a slow press on the
  figure.
- **Its map and names over figures** ([log](logs/2026-11-21-ravager-labels.md)): the map things from DS:67BBh, 25h bytes each, their feet at +0Ah/+0Ch
  (`ravfight.py`'s +3/+5 is the top left, about 30 above); the object list's far pointer DS:67B7h (8 bytes an entry, +6 the thing), its count DS:264Eh; the view
  DS:1408h/140Ah; DS:0DABh 1 on the map. The view's rectangle routine 21E0:128Ch (SL's 1DF3:142Fh), the cast routine 80580h, the main loop's pointer call
  20230h, the timer 3DA2Ch.
- **To catch a label** ([log](logs/2026-11-21-ravager-labels.md)): capture frames (`import` every 0.2-0.4 s) during `ravfight.py fight` or a cast, then look for
  the label's ink in them (a Miss is about RGB 239,239,223, a spell's name 251,223,93) rather than by eye. A label written by a script of its own stays until
  cleared (its byte +0 zeroed): only the dice log ticks them off.
- **Finding a far data address** ([log](logs/2026-11-20-ravager-use-slots.md)): SL's selector (the segment table at load + 4137h, + the selector; the sequel's
  at load + 45E8h) and the code using it, then the same code in the sequel (`b8 SEL 8e c0 26 ...`).
- **Its far calls and stubs** ([log](logs/2026-11-21-ravager-stinkpots.md)): a far call names a selector (388h, 598h, 608h and so on), a row of the word table
  at file 4B080h, 8 bytes a selector, its first word the segment less the load:

  | Selector | Segment |
  |---|---|
  | 388h | 3F49h |
  | 598h | 46A7h |
  | 608h | 473Bh |
  | 628h | 475Ah |

  - **Overlay routines** are reached through a stub segment in the root: `CD 3F 00 00`, the overlay's place from file 57580h as a dword, its size, then 5 bytes
    an entry from +20h (`CD 3F` and the routine's offset).
  - **598h:75h** is the saving throw, 66D26h (target, thrower, power, level; AL 0 failed). **628h:25h** is the damage resistance, 85052h. **608h:3Eh** is the
    effect adder, 7F9E6h (target, thrower, spell, effect, a dword time in seconds or negative charges, a last byte). DSCLOG2 calls them as DS + (segment -
    47E0h) : entry.
  - **The effects' records** (31 bytes: name, icon ICON 21000 + spell) had two empty ones: 12, now Nauseated, and 88.

## DSCLOG2's room, the Loader's window and comparing builds

- **Comparing two builds of the Loader**: start the game afresh from the save for each (`ravload.sh`, then `ravdice.py --all 25 OUT`). A second `ravdice.py` on
  the same running game says nothing of the stock, the party or the ages, which the first wrote into the game (once a game).
- **The Loader's window on the sequel** needs `python3-tk` and a display bigger than `:55` (Xvfb `:56` at 1440x900): `python3.12 -m dsloader view --pid $(cat
  $WORK/rav.pid)` from `obsidian-edition/`. Stop `ravdice.py` first, and the window (by pid) before running it again: both take the game's lock. For a moment
  out of a fight, load a save (`ravload.sh ravager-after-ambush`): the opening talk ends in the ambush.
- **DSCLOG2's upper memory** ([its segment and tail](logs/2026-11-27-dsclog2-segment-room.md)): the game puts nothing in upper memory (no overlay or music
  buffer there, unlike Shattered Lands'), so DSCLOG2's limit is the 9,718 paragraphs at CA00h to EFFFh less its two blocks (the helper's and the see-through
  figures') and their headers. `dosmem.py` walks the chain.
- **DSCLOG2's three parts** ([log](logs/2026-11-27-dsclog2-segment-room.md); DEVELOPMENT-INTERNALS.md has the details under DSCLOG2's segment, tail and
  install):
  - **The segment** (CS): the header and the code, to IMAGE_END, under 64 KB.
  - **The tail** (TAIL_PARAS on): tables and buffers, read through FS = CS + TAIL_PARAS (`TAIL_FS`), by the Loader at the header's +1834 x 16 + the buffer's
    word. In the file a tail table is at the header's +1836 x 16 past the image.
  - **The install** (INSTALL_PARAS on, the EXE header's CS:IP), freed once it has run.
  - `test_dsclog2_room.py` fails on a nasm warning or under 2 KB free, and names a tail label read through `cs:`. In memory (`dosmem.py` after `RAV_LOADER=1
    RAV_UMB=1 sh ravstart.sh`) the helper's block is the segment and the tail together (10h + KEPT_PARAS paragraphs with its PSP). `ravtail.py` checks the tail
    in play.
- **A DSCLOG2 routine must go above RESIDENT_END**: code after it is freed as the helper goes resident, and the next allocation writes over it. `dosmem.py` then
  finds the upper memory chain "broken" just past DSCLOG2's block.

## The talk portraits

All from [this log](logs/2026-11-27-ravager-small-portraits.md) where no other is named.

- **The face's routine** is 88E67h (Shattered Lands' 7DEDFh, the same code). It loads `PORT` n into DS:6558h (88DA2h), then draws it by C8h:3BECh (1, x, y, 0,
  the picture, the frame number). The face is frame 0 at (0, 0), the shop's at (0EEh, 6).
  - **With no speaker** (n 0) it loads BMP 12000 and draws **frame 1**, the frame round a grey wash: the XP at a fight's end. It does so only in a fight (es:[4]
    of selector 480h) or a shop (es:[3Ch] of 3A0h): a talk out of a fight with no speaker draws nothing.
  - **The shop** (908B9h) draws 12000's frame 0, the frame with a clear middle, at (0EEh, 6) first.
  - A picture chunk with one frame where the game asks for frame 1 draws nothing.
- **The talk window** is WIND 12500 (Shattered Lands' 3007): its height at head +0C0h, its places 30 bytes from +105h (BUTN 12300 the 300 by 58 click area at
  (0, 0), EBOX 12400 the text at (75, 6), the scroll buttons 2093 and 2094 at x 305). WIND 12501 is the replies' window (Shattered Lands' 3008, the same), 12502
  a 58-high box with its text at (56, 6) (Shattered Lands' 3500).
  - Shattered Lands' talk window has its frame as BUTN 2090 at (8, 6) and the face drawn at (16, 13). The sequel draws its frame inside the face.
- **The sequel's PORT faces** are 72 by 72 in the PLNR form (one 73 by 72, PORT 24), the frame drawn in, so the face itself is 56 by 58 at (8, 7). BMP 12000 is
  73 by 73, two frames.
  - **The Loader's copy makes them 48 by 46** (`ravportraits`). It reads painted 32 by 32 faces from `dsloader/ravager-talk-faces.zip` by PORT ID (`python -m
    dsloader.ravportraits import` takes indexed PNGs), cuts the frame from that speaker's stock PORT, and uses the area-averaged face for an unpainted ID.
  - **For a fresh comparison**: Bakula (called Kael in logs before 2026-12-26) speaks at the start of a new game, Uhubito's second reply identifies him, and
    loading `legcrusher-fountain-user` opens Shattered Lands' box.
- **Shattered Lands' no-speaker picture and shop panel** ([log](logs/2026-11-27-ravager-no-speaker-shop.md)): its 7DEDFh draws BMP 12000's frame 1 for no
  speaker too. There that is a 32 by 32 stone dark-sun emblem at the face's place (16, 13), inside the window's frame (BUTN 2090). Frame 0 is the 48 by 47
  frame, which its shop (836F1h) draws at (0FCh, 0Bh) with the face at (104h, 12h).
  - **Both games' shop window** is WIND 13500, the same but for SELL (BUTN 13304: (255, 59) under the face in Shattered Lands, (277, 159) in the sequel) and
    MORE (13303: (255, 159) and (235, 159)). The panel is BMP 13004 (86 by 170).
- **To see the no-speaker picture without a fight** ([log](logs/2026-11-27-ravager-no-speaker-shop.md)): `RAV_POKE=88E6F=33f690` (every face the empty one) and
  a shop: the shop's flag loads 12000 for it, frame 1 drawn at the shop's place.

## Its grabs, outfits and creation pictures

- **The creation screen's full-length picture** ([log](logs/2026-11-27-creation-inventory-pictures.md)) is the inventory's painting for the classes picked, as
  in Shattered Lands (DSCLOG2's CR_FIGURE, CR_DRAW from KP_CLASS and CR_HP). With no class it is Shattered Lands' picture (`inventoryart.rav_chunks`' class-less
  keys).
- **The creation screen's figure in the sequel** ([log](logs/2026-11-27-creation-figure-outfits.md)): it wears the class's outfit from the screen's first draw
  too (CR_HP draws it again once a new character's class is set, 2026-11-29).
- **After DONE the sequel leaves its creation pointers (DS:1429h, 142Dh) on the member made** (its own sheet and creature) until the next NEW or EDIT: SMALL_KEY
  tells the two apart by the sheet ([log](logs/2026-11-29-ravager-noclass-portrait.md)).
- **A painting's colours and the map figure's are not converted alike** ([log](logs/2026-12-13-hair-repaint-options.md)): for each Shattered Lands colour the
  sequel's paintings take the nearest steady one by plain RGB distance (`ravitems.picture`, from `inventoryart.rav_chunks`), its map figures the nearest in Lab
  (`ravdress.Colours`). The two rules differ for 72 of the 156 steady entries. Among hair's:

  | Shattered Lands' colour | In a painting | On the map figure |
  |---|---|---|
  | 181, gold | 178, red-orange | 205, tan |
  | 182 | 177 | 176 |
  | 65, yellow | 205, tan | 112, olive |
  | 66, yellow | 193, the parchment's colour | 100, pure yellow |
  | 184 | 204, tan | 100, yellow |

  Judge hair or cloth meant to match in both games on the sequel's screen (`paintshots.py rav`), not from Shattered Lands' colours.
- **The thri-kreen's no-class painting in the sequel** ([log](logs/2026-11-29-thri-kreen-portrait.md)): at a native 320 × 200 window the sequel places the 79 ×
  95 painting at (11, 13).
- **The sequel's class outfits** ([log](logs/2026-11-27-ravager-class-outfits.md)): `ravdress` dresses the party only with the dice log attached (`ravdice.py`'s
  `dress` pass) and only with `game_dir` (Shattered Lands' folder) in `obsidian-edition/settings.json`. Without it the dresser never starts and says nothing.
  Until then the copy's plain pictures show.
  - Only the leader is drawn outside a fight: keys 1 to 4 make each member the leader, to see each outfit. Thy'rokh (the thri-kreen) has none.
    `RAV_SKIP=class_outfits` is the control.
  - **The inventory's party column and the creation screen's small figure** (DSCLOG2's SMALL_FIG) need no dice log: their pictures are keyed by figure and
    classes, made at the copy. The creation screen's follows every class, race and portrait click, and is the stock figure with no class.
- **Wake of the Ravager's screen in its own pixels and colours** ([log](logs/2026-11-28-outfits-vs-stock.md)): `shot.sh` is Shattered Lands' capture only. The
  sequel's grab (`ravload.sh`'s `$WORK/rav-loaded.png`, or `import -window`) is 640x480, each game pixel twice across and 2.4 times down, in ImageMagick's own
  palette: take every second column and row `int((y+0.5)*2.4)` for the 320x200 picture, and the region palette (`ravitems.region_palettes`, each 6-bit value as
  `v*4+v//16`) for the game's colours (region 1 is Tyr's).
