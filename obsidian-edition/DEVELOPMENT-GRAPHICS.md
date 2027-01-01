# Development: graphics

*Part of the [development notes](DEVELOPMENT.md). For developers working on what the game draws: how the magic items'
shine and the item pictures, the party's map figures dressed in what they wear, the elves' and half-elves' own figures,
shadows, dust, see-through figures, and day and night on the map with its lights are done: where the patched game calls
DSCLOG, and what the Loader reads and writes. A graphics bug of the game's own (figures disappearing in a busy area) is
with the others on [the spells, items and people page](DEVELOPMENT-CONTENT.md#graphics-disappearing-in-a-busy-area). Most headings name the section of a player's page they explain (the [features page](FEATURES.md), the [README](README.md), [items](ITEMS.md), [kits](KITS.md), [bugs fixed](GAME-BUGS.md), [how the game works](HOW-THE-GAME-WORKS.md), [the dice log](DICE-LOG.md)); the rest, a part of one or a note of their own, say which at their start.*

## Contents

- [Magic items' shine and item pictures](#magic-items-shine-and-item-pictures)
- [What the party wears](#what-the-party-wears)
- [Elves and half-elves](#elves-and-half-elves)
- [Shadows](#shadows)
- [Dust](#dust)
- [See-through figures](#see-through-figures)
- [Figures that move while they stand](#figures-that-move-while-they-stand)
- [Day and night, and lights](#day-and-night-and-lights)

## Magic items' shine and item pictures

How a magic item's icon shines in a shop and in both games, and how Wake of the Ravager's item
pictures are matched to Shattered Lands' (`ravshine.py`, `ravicons.py`, `ravglow.py`). The mod's
named weapons, shields and each tier of Bracers of Defense (the AC 9 pair, the sequel's plain Bracer's, among
them) have icons drawn pixel by pixel (by Codex) in
`namedicons.py`: each character of a pattern is one game pixel (`INK`, the palette's shades), and
`sprite` walks the marked edge in the same diagonal phases as `icons.glow`. For players: [magic
items' icons](FEATURES.md#magic-items-icons) and [icons and names](ITEMS.md#icons-and-names).

- **How much glows** (the user's ask, 2026-11-30: the glows that were all glow, a whole blade or head, too
  strong; the others fine). Both games' own magic items (every one measured) shine in 3 to 12 in a hundred of
  the icon's pixels. Every glow the Loader draws goes through `icons.glint`, called by `icons.glow`,
  `icons.shining`, `namedicons.sprite`, `ravicons.own` and `sequelicons.look`, so it holds in both games and for
  every builder (the SHINE items, ravshine's, ravglow's, ravgear's): a glow lights at most `GLINT_SHARE` (15 in
  a hundred) of the icon's drawn pixels (`GLINT_LEAST`, 4, at least; less what already shines in the run); one
  that asks for more lights that many spread evenly along it (by x + y), sparks from one end to the other; the
  rest keep their colour (a sprite's marked edge the ink beside it). 59 Shattered Lands icons were over it
  (the Great Swords, Trikals, Lotulis, Double Spears, Searing Blade, Kreenfang, most SHINE items); the rest
  are as they were. What the stock picture already cycles is left (the sequel's darts' flights, the
  Flameblade). Tests: `tests/test_icons.py` (`test_glow_sparks`, and every Loader magic icon at 4 to its
  `glint_budget` with the game's files).

- **Icons drawn as pictures** (`itemart.py`, by Codex): some items have a picture for each game,
  `art/item-icons/sl/NAME.chunk` and `wr/NAME.chunk`, in that game's colours. `icons.py` gives a Shattered Lands item its
  own with `itemart.drawing`. When a party takes the item into the sequel, it shows the `wr` picture
  (`itemart.sequel_pictures`), not the other one in the nearest colours. The sequel's own gear with such a picture is in
  `ravgear.ART`.

- **A shop's magic items shine.** The colour cycler (22F8h; its table at
  CS:6, 16 x 8 bytes, set up by the region's load at 1CECFh: colours 1-5,
  6-10, 11-15 and 240-248) turns only from the map's main loop (1A935h:
  DS:1194h, set by the timer every 8 ticks, then a far call to 22F8h:047Ch,
  then 1194h cleared). A shop, opened from a conversation, runs its own loop
  (7DDE4h, while DS:11B2h is 1: a character's screen open) and, as the
  pointer stands on some things, waits in the game's wait for an event
  (2531:083Ch), so 1194h stayed 1 and the glow stood still. DSCLOG's
  `SHOP_LOOP` (7DE11h, the loop's "cmp word [11B2h],1") and `SHOP_SHINE`
  (2AFA6h, the wait's "or di,di / jz 084Fh") do as the main loop while 11B2h
  is 1, then the replaced test. `SHOP_LOOP` also stamps the BIOS tick in
  `shop_at` (header +1858), so S counts only on a shop's screen, and shows the
  sell box for an S counted (`SELL_ASK`,
  [DEVELOPMENT-SCREENS](DEVELOPMENT-SCREENS.md#selling-plain-gear-s)).
- **In Wake of the Ravager** the same: its map loop turns the cycles (1CF0Eh: "cmp byte [1424h],0 / jz /
  call far 2796:047C / mov byte [1424h],0"; the cycler at 2CFDCh is SL's, its runs 1-5, 6-10, 11-15,
  16-23 and 24-31), its shop's loop (88D52h, while byte [143Dh] is 1) and the game's wait (its test "or
  di,di / jz" at 2F7BEh) don't. DSCLOG2's SHOP_LOOP (site 82, already there for S) and SHOP_SHINE (site
  163, `shop_shine`: the jump made by moving the way back 4Ah, as the site's INT returns past its byte)
  call SHINE_TURN; header `shine_turns` +1982 counts the turns. **Twelve of the sequel's magic items had
  fewer than three pixels in a cycled run** (eight none; objects 733, 853, 30010 and 30012 two, one, two and
  two: a survey of OBJEX.GFF's item records with a plus or a power): the Loader's
  copy of OBJEX.GFF (`ravager.objects_fixed`, step `item_shine`) has their icons, each its object's own,
  with every other pixel of their blade, metal or brightest shades in a run (`dsloader/ravshine.py`:
  Dragonsbane and the Chatchka +1 the water's blue, as in Shattered Lands; the Toothed Club and the Boots
  green; the Amulet's gold the fire's; the rest the water's blue-greys; an icon another object shows too,
  as modified files may have it, left as it is), written in Shattered Lands' kind of picture, which the sequel draws as its own. Saved games
  shine too (the icons are read from the copy). `RAV_SKIP=item_shine` (`playtest/ravstart.sh`) leaves them
  out: the control. Played:
  [log](../playtest/logs/2026-11-26-ravager-shine.md).
  Tests: `tests/test_ravshine.py`, `tests/test_ravshopshine.py`.
- **The sequel's item pictures match Shattered Lands'** (Daaki's approval, 2026-11-28; the comparison of all 428
  carried items' pictures, every verdict and the sheets: `reports/ravager-item-icons/`). The Loader's copy of
  OBJEX.GFF (`ravager.objects_fixed`, step `item_icons`, after `item_shine`; `dsloader/ravicons.py`) changes 73
  pictures in place, each its one item's (the One-use Scroll's 39), so saves and the ground show them too. **62
  swaps** (`ravicons.SWAPS`): the sequel's own drawings where Shattered Lands has the item (body armour by place
  and material, boots, bracers, belt, gloves, the plain bow, club and stone daggers, the obsidian sword and axe,
  the pick, javelins, the spell weapons, scroll, rope, hook, bags, SL's heirlooms) take SL's picture from the
  player's SEGOBJEX.GFF (the Loader's own SL pictures among them), each colour the nearest stable one; the
  Twohand Sword its own, its blade three steps longer, as SL shows it. A magic item's colours that SL cycles go
  to its run at the same place along it (`ravshine.sequel_colour`: the two games cycle other numbers, SL's 1-5
  green, 6-10 violet, 11-15 the water's blue and 240-248 fire, the sequel's 1-5 blue, 6-10 violet, 11-15 green,
  16-23 fire and 24-31 the water's; SL's 16-31 are still greys, which kept as they were would make El's Shield, the
  bracers, gloves and necklace flicker fire all over) and, with fewer than three, it shines in the
  run its own picture had (else the fire for weapons, the water for the rest; SL's heirlooms and the spells'
  weapons their SL colour; ravshine's four in ravshine's run); a plain item's lie still. **11 redraws** (Life Stealer, three
  pants, hats and sandals, the Stalker Cloak) are the mod's own art in `dsloader/ravager-item-icons.txt`, in
  the sequel's palette numbers (Life Stealer's glints and the cloak in cycled greens and blues). Without
  Shattered Lands, the redraws and Darts +1 (below) alone. `RAV_SKIP=item_icons` leaves them all out. Tests:
  `tests/test_ravicons.py`.
- **Four more pictures, for magic items the game gave none** (#392). The Metal Dagger +1 and +2 (objects 731,
  745), Darts +1 (732) and the Net +1 (735) have an item record and no OJFF, as the crystal rod, so a slot
  holding one looked empty. The object mend `pictureless_items` (`ravobjects.PICTURELESS`, with the crystal
  rod's in `OBJECT_MENDS`) gives each an OJFF, a copy of a like object's (the stone Dagger +1's and +2's, the
  Darts'), with a picture number of its own (3990 to 3993), and `item_icons` then draws them
  (`objects_fixed` hands it the pictures the mends added): three more swaps, so `ravicons.SWAPS` holds 65
  (the mod's Metal Dagger in the fire and the violet the sequel's stone Dagger +1 and +2 shine in, and Darts +1
  the sequel's own darts, the picture it was given a copy of, with their points and their flights in the green:
  `ravicons.OWN`, read from the sequel alone, so it needs no Shattered Lands, and `sequelicons.look` gives
  Shattered Lands' Darts +1 the same pixels), and a twelfth redraw in the art
  file, the net (a rope mesh, its knots in the violet run). So the copy has 77 pictures of the Loader's: 73
  changed in place and these four. `RAV_SKIP=pictureless_items` leaves them out. Played (the net thrown, its
  picture on View Character): [log](../playtest/logs/2026-11-29-ravager-net.md). Tests:
  `tests/test_ravager.py` (`test_pictureless_items`), `tests/test_ravicons.py`.
- **Magic items glow alike in both games** (the user's ask, 2026-11-29: every magic item of the sequel shining
  as SL's, and an item both games have in the same colour). A survey of the Loader's two copies (every SL magic
  item with what the transfer gives it in the sequel, every sequel magic item) found four gaps, mended:
  (1) `ravitems.picture` (the transfer's own objects for what the sequel lacks, the mod's gear, ravgear, and the
  spell arrows, ravarrows) turned SL's cycled colours into still ones, so Bloodwrath, Greenbright, Hayneedle,
  the mod's 14 magic weapons and the rest lay still; it now gives them the sequel's of the same colour
  (`ravshine.sequel_colour`). (2) The sequel's objects SL's magic items cross into (ITEMS.BIN) often shine in
  another colour (the Mace +2, Gythka +3 and Dragonsbane fire for SL's blue, the arrows, sling, chatkcha, rings,
  gloves and the Living Cloak's cloak): the Loader's copy (`ravager.objects_fixed`, step `shine_match`, after
  `item_icons`; `dsloader/ravglow.py`) moves their cycled pixels to SL's colour (`ravshine.COLOUR`: the sequel's
  two blues are one), and gives a shine where fewer than three; most are the sequel's own items too, so they
  glow so wherever found. (3) SSI's pairs that give an SL magic item a plain sequel object (the Bow +2 a plain
  Bow, Tanelyv's arm and leg pieces plain chain, the Silk Armor +2 a plain Brigandine Armor) and Soulcrusher
  (into the Axe +1, as SL's Axe +1) are made as the Loader's own objects instead (`ravtransfer.loader_pairs`,
  `PAIR_DROPS`), their type still the pair's (a wearable chain arm piece); the Helm of Contemplation, which
  ITEMS.BIN made a Brigandine chest piece, is the sequel's Helm of its power (837, `PAIR_FIXES`). Since 2026-12-24 the
  items SSI's pairs turn into something else are too (`PAIR_DROPS`, the Light of Dawn's Rod among them), but the
  sequel's objects they were keep the colour given here (`PICTURE_DROPS`), as older crossings have them. (4) Magic items
  with a glint of one or two cycled pixels, too small to see, shine as the rest, in their own colour: in SL
  twelve (`icons.SHINE`'s last: the Helm of Might, Soulcrusher, the magic arrows, El's Drinker, Balk's Staff,
  El's Shield, the Helm of Contemplation, the Quicksilver Glove, three wands' and necklaces'), in the sequel
  every such magic item (`ravglow`'s WEAK: the Cahulaks +3, Bloodletter, the Helm of Domination, Promere's
  Armor, the Fire Ruby...). Potions, fruit, doors, spellbooks and scrolls were left as both games have them; those that lay still shine since 2026-12-29 (below).
  `RAV_SKIP=shine_match` leaves (2) and the sequel's (4) out. Tests: `tests/test_ravglow.py` (with both games:
  every paired item's colour checked in the copy).
- **The last magic items without a shine** (Daaki's ask, 2026-12-29): `dsloader/stillshine.py` gives a few cycled dots to every magic
  item that still has fewer than three: Shattered Lands' spell scrolls, 15 magic fruits, six psionic rings and two Helms +1, the sequel's one-use
  scrolls, 15 fruits and a potion, and six of the areas' own items (`areaitems.shining`). Scrolls shine blue at the ends of their rods, as the
  sequel's spell scrolls do; psionic rings violet; the rest in the color nearest their own, and a fruit both games have alike in both. Nothing a plain item shows changes: the spell scrolls and the Helm +1, whose pictures plain letters and
  a plain Helm share, get copies (pictures 2970 and 2971). Celgor's six scrolls have no record in the objects file, so `stillshine.CELGORS` names their objects. An area's item shines only if it is magic, so the Old Metal Helm keeps its secret, though it is drawn as Grey's Scale's
  helm. Doors, walls, traps and the Grappling hook stay still. Tests: `tests/test_stillshine.py`.
- **No magic item fire by default** (the user's ask, 2026-11-29: an earlier audit found too many of SL's in fire;
  the user: SL's colour wins, but an item SL has from the sequel keeps the sequel's). A survey of the stock
  pictures showed the fire left came from the Loader's own choices (`icons.ICONS`, `icons.SHINE`, `ravgear.MAGIC`,
  `ravshine.SHINE`), not the games': each now takes its story's colour (fire kept for the burning, the drakes'
  and gold: the Searing Blade, Emberlash, Nightsliver, Drakejaw, Headsman, the Burning Arrows, the
  Drake Armor, the Golden Torque's gold), else the colour the sequel gives its own of
  that item or kind (Blackmace the sequel's Mace's green, Light of Dawn its Rod's blue, the great axes violet,
  the Cahulaks +1 and the mod's cahulaks fire as the sequel's), else one of the four spread among the kind's
  (the short swords and picks, which the sequel hasn't). Where a game's own picture had a glint (the twelve weak
  ones, El's Drinker, the rings), its colour is kept: it is SSI's. The sequel's own Javelin +2, Helm +1 and
  Helm +3 shine in their own picture's colour (green, fire, fire: `ravicons.SWAPS`); the sequel's weapons the
  Loader brought to SL keep the sequel's colour (`icons.RAVAGER_SHINE`, unchanged), and none crosses back into
  a sequel object of another colour (`ravglow`'s pairs hold none of them).

## What the party wears

([In the features page](FEATURES.md#what-the-party-wears).)

Much of the outfits' and paintings' art is Codex's ([which](OUTFITS.md#the-pictures-on-this-page)); the
code that dresses the figures is below.

How: the party's figures are objects 300 to 313 in `SEGOBJEX.GFF` (300 and the
figure picked at character creation). The Loader's copy of the file (see
[Icons and names](ITEMS.md#icons-and-names)) gives each its own walking and fighting
pictures, the game's with room round them for gear (frame by frame, as much as the
longest weapon needs there: `partyweapons.room`), and free
space after each in the file. The game draws a figure's whole picture at every
step, so each picture is exactly as long as it needs to be. While the game
runs, when someone's worn items change, the Loader draws their pictures anew
(`dsloader/spritegear.py`, from where `dsloader/spriteparts.py` finds the
head, hair, hands and the rest in each frame), writes them into its copy of
the file ([how](#a-picture-changed-while-the-game-runs)), and empties the
figure's slot on the map: the game draws the new pictures at once, in a few
thousandths of a second (`dsloader/sprites.py`). When the Loader writes its copy anew (the next start,
a copy with more room), `Dresser._check_copy` forgets what it had shown and built for the old copy:
plain pictures chosen to fit the old copy's room would otherwise be kept and the outfit never drawn
(Codex's #846, `tests/test_sprites.py`).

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

For the party in class outfits, both games use the same fitted equipment before
Wake converts the palette. `spriterelease.py` replaces the bow in the three
shooting frames (9–11) for a javelin, dart, chatkcha, sling or staff sling.
The grip table uses the outfit layer, including the two half-elf layers.
Real bows keep their original pictures. In Tyr the ordinary javelin (type 59)
also needs a close attack. `ravdress.Sources.pictures` supplies it to the
combat drawing only if neither hand has gear. It leaves the inventory alone.

**The weapons in the hand** (`partyweapons.py`, its drawings in `party-weapons.txt`). The games' own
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

Bare skin under an outfit (the Gladiator's arms and chest, #1226) is drawn by `spriteskin.py`.
`spritegear` tags every skin pixel of the undressed figure with a `spriteskin.Skin`. The tag keeps the
old colour index for fitting gear and carries the new shade: the stroke and dark contour of the race's
own party model (`DARK`, the deep folds under L* 25). A bare Gladiator so looks like that race's default
figure. `sprites.py` writes the Shattered Lands shade and `ravdress.py` the sequel's (tan flesh in
Tyr); a weapon painted in the same colour replaces the tag. The half-giants keep their own skin, and
the halfling man keeps his. `tests/test_spriteskin.py`; the measurements and DOSBox comparison are in
the [play log](../playtest/logs/2026-12-21-skin.md).

`outfitrepairs.py` repairs the class outfits by the pixel after their layers are read: `SPOTS` for every
outfit of a figure (the game's own white dots, holes), `PATCHES` for the outfits named (a piece one pose
left out, a loose scrap). A patch joins its region, so armour covers it like the cloth round it; one marked
`CLOTH` joins the outfit's own cape or hood, which a worn cloak dyes. Draw a patch with the light of the body
under it and an uneven edge, and look at it in both games' colours: Wake of the Ravager shows 53 to 56 as teal
and 188 and 189 as leaf green, so a fold needs 53 between them. (`ravdress.Colours.CLOTH` gives 53 to 56 four teals from
dark to light. By distance alone 55 and 56 were one colour.) Where a figure of the game's own
wears the garment on that body, recolour it rather than draw one. The Druids' cape, in the outfit archives, comes from two
such figures. One is the caped old man (pictures 2123 and 2124), who stands on the human man's body. The other is the
human woman's own green cape (2099 and 2100), which the two women keep from the side and from behind. To put the old man's
cape on another body, the human man's plain picture (2095 and 2096) was bent, pixel by pixel, until it lay on that
body in the same pose, with the wristbands matched first; the same bend then carried the cape. Each of its colours became
the green of about the same light, up to the palest. Over and under it each figure keeps the cloth it had: the human man's
leafy collar lies on the cape, and the Mul's tunic leaves one shoulder bare. The cape's folds are the outfit's `cloak`, so
a worn cloak dyes them; the black lining (254) is not dyed. A worn belt lies under it (the archive's `-belt` layers leave
the cape out). An outfit's image and its dye may be wider and taller than its masks, for a cape
that reaches further than the body. Points are in the game's own picture; `Frame.corner` says where that picture begins on the layer's
wider image. To see one picture of an outfit in the running game, use `playtest/outfitpose.py`
([play log](../playtest/logs/2026-12-22-outfit-pixels.md)).

The game keeps every picture it loads in a table of 300 slots and a store of
a fixed 741,376 bytes (1,789,952 with the mod), appends a slot (and the room after the last) for each
picture number it hasn't got, and gives neither back until an area loads. So
the Loader puts each new picture where the game already keeps one
(`Dresser._in_store`), finding a picture by its number as the game does: a
slot it took out earlier that holds exactly this picture (an outfit changed
back) is given the number back; else the picture's own slot, when it isn't in
memory (the inventory open lets every picture go), has the new picture
written into the store at its place; else the smallest slot taken out earlier,
not in memory, with room for it, gets the picture and the number. The old
slot is taken out of the table (its number changed: the game frees its
memory itself, as any it no longer draws). Only with no such slot does the
game load the new picture into a new slot, and then only while the store and
the table keep room for it and the game's own (64 KB and 24 slots,
`_room_for`); else the figure stays as it was until the next area. The store
is a handle of the game's paged memory manager whose pages are in XMS
(`sprites.Store`: the handle at DS:4C33h, the handle table at DS:47FAh, the
page directory at DS:42D2h, backend 0's XMS move at 1187:04B0h); in DOSBox the
XMS block is ordinary memory above 1 MB, found by an in-memory picture's
bytes. Nothing in memory is written (the game moves its pictures' memory when
it makes room), nor a slot's length (the memory the game frees with it), and
DOSBox is held still for the writes. Where the store isn't found (another
memory backend, Dark Sun Recompiled), each new outfit takes a new slot as
before, under the same room check. It then has DSCLOG draw the view again (see
[Shadows](FEATURES.md#shadows)), so the shadows show the new outfit too. A
picture the game loads later (in a fight, in another area) comes dressed, from
the file.

Every pixel the outfits and the gear add is drawn in a palette entry no area
changes (`spritegear.steadied`, the last step of `Pictures.build`). The class
outfits were drawn and approved in the portraits' palette (GPLDATA's PAL 1), but
each area's palette (PAL 1-45) has its own entries 80-127 and 223-239, and a few
change 19, 21 and 29: drawn as they were, the outfits' browns turned grey, their
plums magenta and their teal red in the desert, and their pinks dark red in the
slave pens. So each such pixel becomes the nearest entry of 16-79 and 128-222
outside those (`STEADY`) in the portraits' palette; the game's own pixels keep
theirs (its figures use only 29 of them), and the colours the game cycles (0-15
and 240-248, the magic glows) are left as they are. The copy also has a spare pair of pictures for each party place.
Each thing on the map names the picture it is drawn with and the slot in the
game's picture table it is drawn from; for a second member of the same figure
the Loader names their spare there and empties the slot, and the game loads
the picture and fills it.

The creation screen's figure is drawn in the outfit of the class chosen
(`dsloader/creationfigure.py`). At start-up the game reads frame 0 of each
creation figure's walking picture (from the Loader's copy) into a handle of
its own (DS:4C2Fh, entries listed at DS:543Dh), and draws the figure from
there. The Loader writes the figure's entry anew, in the class's outfit or
plain with no class, moving the entries after it along. DSCLOG asks for it
and draws the figure again when the class or the figure changes (`FIG_WAIT`,
after every click on the screen), and when the screen opens: the game gives
a new character its class only after it first draws the figure.

Each party member's small figure (the inventory's party column) is drawn by a
routine of the game's (67964h) from the same handle's entry for the figure
(20h + the figure), read once at start-up, so it kept the game's own clothes
and two members of one figure showed the same. DSCLOG's `SMALL_FIGURE` hooks
the line that picks the entry: with the creature one of the party's (0-3), it
asks instead for the walking picture the Loader names for that member in
`SMALL_PICS` (+1893, `Dresser.write_small`: their figure's pair, or their
place's spare, once dressed), and `INVENTORY_LOAD` reads it from the Loader's
SEGOBJEX copy with the game's own chunk reader; the routine draws its frame 0,
so the small figure is the member's map figure, standing, in their class
outfit and what they wear. A 0 there (no Loader, not dressed yet, the creation
screen) or a failed read draws the handle's entry as before.

The inventory's full-length painting is dressed too (`dsloader/inventoryart.py`): each figure's painting
for each class combination is a layer in `dsloader/inventory-garments.zip` (`{figure}/body{classes}`) laid
over the game's stock painting from the player's RESOURCE.GFF, written into the Loader's copy as a picture
of its own (`inventoryart.picture_id`: `FIRST` + the figure x 256 + a bit for each class). DSCLOG's
`CREATION_PORTRAIT` shows the creation screen the painting for the classes being picked, and the
inventory the selected member's (`INVENTORY_FIGURE`), both read from the copy by `INVENTORY_LOAD`. In Wake of the Ravager the same pictures
(`inventoryart.rav_chunks`, in the sequel's stable colours: each the nearest by plain RGB distance,
`ravitems.picture`, where the map figures take the nearest in Lab, `ravdress.Colours`, so one Shattered
Lands colour can come out differently in a painting and on the map: the gold 181 is the sequel's red-orange 178
in a painting and its tan 205 on a map figure) are read by DSCLOG2's `INV_FIGURE` and
`INV_LOAD`; with no class picked its creation screen asks for the class-less key (`CR_KEY`), which holds
Shattered Lands' stock painting of the figure, as Shattered Lands shows (#371). The thri-kreen's class-less key
is its one painting in both games (`inventoryart.KREEN`; Shattered Lands' `CREATION_PORTRAIT` fell back to the
stock figure there, another pose, so the picture changed as a class was picked or dropped).

## Elves and half-elves

([In the features page](FEATURES.md#elves-and-half-elves).)

How: elves (objects 304 and 305) get pointed ears (`dsloader/figures.py`): 2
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

How: the Loader's copy of `DSUN.EXE` (see [How the dice log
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

**Pictures out of memory.** The shadow is traced from the figure's picture in the game's picture
cache, and in a big fight (the arena, ten monsters) the game lets go of most pictures between
drawings: in a save in the arena every figure but one had its picture out of memory as the floor was
drawn, so no shadow. Loading one from here, in the middle of a drawing, could push out or move a
picture the game is about to draw, so instead DSCLOG keeps each frame's shadow as it draws it
(`SC_START`, `SC_PUT`, `SC_END`: the runs that cast a shadow, three bytes each, at most 64, under
the picture's number from the cache slot's `+6` and the frame) in 80 slots of 208 bytes in DSCLOG's far block (`SC_SEG`, at `FAR_SC`: see [the far block](DEVELOPMENT-INTERNALS.md#the-far-block)),
the oldest given up first. A figure
whose picture is out casts its frame's kept shadow, or another frame's of the same picture
(`SC_FIND`). Measured in the arena: 74 slots filled in a few rounds, the party and the monsters seen
in memory once casting shadows after; one whose picture was never in memory at a floor drawing still
has none. Only pictures already in the game's cache cast one: never have the game load a missing one
(1DF3:2A3Ah) in the middle of drawing the floor (DSCLOG did before 2.6.0), which can push out or move
another picture while the game is drawing; a freeze report of 2026-10-21 has a figure's picture
unpacked from garbage, the row decoder (0980:709Ch, into a 5,408-byte buffer at 0980:11BCh) never
meeting its row's end and copying over the code after it, itself included, with the game's data
segment then overwritten by its stack. A figure whose picture isn't loaded gets its shadow when the
game has loaded it to draw the figure, a frame later; one the game leaves undrawn (its map thing's
80h bit) or with no picture at all (FFFFh in its cache place) casts none (`shadow_of`). The Loader
keeps DSCLOG's list of who casts one (`dsloader/shadows.py`) and has DSCLOG draw the view again when
it changes (from the game's main loop, as centring the view does: marking the figures changed
instead, as the game's own code does to draw one again, can set one in a fight walking again).

The list can be up to half a second old, so as it draws DSCLOG also checks
the creature's status (`SHADOW_GONE`: the things table, then the creature's
`+1Ch`) and gives a dying (4) or dead (5) one no shadow. Otherwise it would
load the dying creature's new pictures through the game's picture loader from
inside the floor drawing, the most likely cause of a crash seen in the arena
as a creature died (not reproduced).

**In Wake of the Ravager** (DSCLOG2's FIGURE SHADOWS, `dos/dsclog2.asm`): the same shadows, drawn in the floor
pass the walls' shadows already hook (sites 40 and 41 at 2B81Ch and 2B97Fh, FLOOR_POST), after the walls' and
before the squares and rings, through the walls' DARK (WS_DARKEN, WS_FLUSH). DSCLOG2 picks the casters itself, no
table from the Loader: each draw list entry (DS:67B7h far, DS:264Eh of them, 8 bytes: SL's) whose thing is a
creature in the things table (load + 3F49h:0C33h, 3 bytes) with a status (+14h of its 31h-byte record, DS:19C9h
far) neither dying 4, dead 7 nor gone 8, so a creature's death takes its shadow off at the next drawing. The map
thing is 25h bytes at DS:67BBh (its picture's slot +10h, the frame +12h, SL's +0Fh and +11h; the placed entry's y
less a word at +8, SL's byte); the picture cache's slot is SL's (+6 the number, +0Ah the picture, +0Eh bit 2 in
memory) at load + 42A2h:0CA8h. The sequel's figures are runs as SL's (OBJEX.GFF: every picture of 8 frames or
more; its planar "PLNR" pictures cast since 2026-11-28, as **Big figures** above has it, its "PLAN" ones none). **The sequel lets a picture go from memory as soon as it
wants the room** (the slot's +0Eh bit 2 cleared, its memory given to another; in Tyr's street the leader's
picture was out at nearly every floor drawing), so SL's shadow cache is here from the start and filled where the
picture is sure to be in memory: as the thing drawer (2A28Fh) calls the picture routine for it (`call far
1D40:3BEC` at 2A347h, its first three bytes site 162, FIG_KEEP, which then makes the call itself, the segment
word left for the load's relocation), each living creature's frame is kept: 64 slots of 152 bytes in the far
block (`FAR_SC`, 9,728 bytes: in the HMA in a GOG start), each the picture's key (the slot's number, +0, and the
low word of its place in the store, +6), the frame, its width and bottom row, and up to 48 casting runs (how far
up, x, pixels). A figure whose picture is out casts its frame's kept shadow, or another frame's of the picture.
The two redraws reach further right and down:
the redraw of what moved at its first push (2868Ch, "push word [bp+8] / push di", its rectangle at [BP-0Ch] to
[BP-12h]: site 160, FIG_WIDE_ALL) and the rectangle's (21E0:128C, 2828Ch: site 161, FIG_WIDE). Header (its own,
well past the other ports' fields): `fig_shadows` +1960 (1 on), `fig_passes` +1962, `fig_drawn` +1964,
`fig_wides` +1966, `fig_kept` +1968, `fig_from_kept` +1970, `fig_other` +1978 (cast from another frame of the
picture), `fig_missed` +1980 (none: the picture out and nothing of it kept) (`playtest/ravfig.py` reads them). A copy without the
three sites (`RAV_SKIP=fig_wide_all,fig_wide,fig_keep`) draws none: the control. Played:
[log](../playtest/logs/2026-11-26-ravager-figure-shadows.md).
Tests: `tests/test_ravshadows.py`.

**On Dark Sun Recompiled** shade, dust and see-through figures are shown in full color ([its
notes](https://github.com/daaki85/darksun-recompiled/blob/main/docs/SHATTERED-LANDS-WIDE.md#soft-shade-dust-and-see-through-figures)).
It knows them by how they are drawn: a dot read and written in place, one plane at a time, with DS:BX on DARK (`SPANS_FLUSH`, `WS_FLUSH`), FS
the far block and ES:BP the dot (`PUFF_DRAW`), or BL the color under and BH the figure's (`GHOST_DRAW`, whose arguments it reads at [BP+6] on).
Change one of these and `soft_mark` or `see_through_dot` there needs the same change, or that effect falls back to the nearest of the 256.

## Dust

([In the features page](FEATURES.md#dust).)

How: DSCLOG notes, each time round the game's main loop, how far each figure
that casts a shadow has walked, and raises a puff a little behind and to one
side of its feet every 6 pixels (the feet in turn). It keeps 24 puffs, each
living a second (18 ticks of the clock); while the oldest is still in its life,
no puff is raised and every walker's step grows a pixel, shrinking a pixel back
(to 6) with each puff raised, so a game walking fast (Dark Sun Recompiled, a
fast CPU in DOSBox) raises fewer puffs, from all its walkers alike, rather than
cutting each one short before it spreads and fades (`PUFF_RAISE`, `d_step`:
taking over the oldest instead left Recompiled's puffs short of half their life, solid
pale dashes in rows behind the party). The puffs are drawn on the
floor after the shadows, lightening it through a table of each colour's lighter
one, which the Loader makes from the area's palette (`dsloader/dust.py`):
only warm, middling colours (sand, dirt) have one, so stone, water and the
figures take none. Each puff is dithered thinner toward its edge and as it
fades, by a pattern fixed to the map, so a puff looks the same however much of
it the game draws again. While anyone walks, the rectangle the game draws again
round what moved is made to take the puffs in; once everyone stands, DSCLOG has
the view drawn again a few times a second until the last puff is gone.

**In Wake of the Ravager** (DSCLOG2's DUST, `dos/dsclog2.asm`): SL's code (DUST_TICK, DUST_NUDGE, DUST_UNION,
DUST_PASS, PUFF_DRAW, DUST_BUILD) on the figures' shadows' ground: the walkers are the draw list's living creatures
(FIG_ALIVE, no Loader table), the feet the list's entries (DS:67B7h, DS:264Eh of them); DUST_TICK runs in the main
loop's PROBE_SCROLL, the puffs are drawn after the figures' shadows in the walls' floor pass (DUST_FLOOR), and
DUST_UNION widens the redraw of what moved at site 160 (FIG_WIDE_ALL, its rectangle at [BP-0Ch] to [BP-12h]). The
far block holds the puffs (`FAR_PUFFS`), the dither table (`FAR_DUST`, 2,688 bytes) and each thing's last place and
walk (`FAR_LAST_X`, `FAR_LAST_Y`, `FAR_WALKED`). LIGHT is the squares' (header +1926), made by the Loader from the
palette whenever DSCLOG2 reads it again (`ravlog._dust_pass`), which then sets `dust_on` (+1972; `dust_puffs`
+1974 counts the puffs, `dust_sig` +1976 marks a helper that has DUST). **The sequel's dirt is darker than SL's
sand** (Tyr's 56,44,28 to 85,73,52 of 255): `dust.light_table` takes it with a least value of 0.2 (SL's 0.4) and a
step of 0.2 toward white (SL's 0.45, which gave it near-white puffs), `ravlog.DUST_LEAST` and `DUST_LIGHTER`, and the
squares' LIGHT is made the same way. `RAV_NO_DUST=1` (`playtest/ravdice.py`) clears `dust_on`: the control. Played:
[log](../playtest/logs/2026-11-26-ravager-dust.md). Tests:
`tests/test_ravshadows.py` (DustTests), `tests/test_dust.py`.

## See-through figures

([In the features page](FEATURES.md#see-through-figures).)

How: the game draws each thing on the map through one call, `call far 1A0A:3180` in its routine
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

`dsloader/ghost.py` keeps `GHOST_TAB` (520 bits) from the game's effects: a party member with effect
23 always, anyone else only while no party member has effect 15. It makes `REP` (the palette's
colours 16-223, the ones the game doesn't animate, cut into 32 boxes by median cut) and `BLEND` (32
x 256) from DSCLOG's copy of the palette each time DSCLOG reads it again with `DARK` (0.2 s of
Python, in a thread), keeps the last eight by the colours the game never cycles (`ghost.key`: every
colour but the cycled 1-15 and 240-248, as 224-239 differ between areas; `MADE_KEPT`: the whole
palette changes every 30 s where the game cycles fire's or water's colours, and each change once
made them again, solid meanwhile), and writes them into DSCLOG's block, 885 paragraphs of upper
memory taken at `KEEP` (`GHOST_SEG`, header +1826; none, no see-through figures). `GHOST_ON` (+1828)
is 0 until they are written. The view is drawn again when a figure turns see-through or solid
(`TSR_VIEW_REDRAW`). That is done from the map's main loop, which doesn't run in the enemies' turns,
so a thief whose turn had ended kept the see-through picture until a party member's turn (about 1.4
s, seen 2026-11-06). So `PROBE_GHOST` notes each party member it draws see-through while hidden
(`GH_SHOWN`), and `GHOST_UNION`, in `PROBE_REDRAW_ALL` (the game's drawing again of what moved, at
each step of anyone's), has the whole view drawn once when one of them is hidden no longer: solid at
the enemies' first step (test `test_solid_at_turn_end`). The same once the Loader writes GHOST_TAB
anew (it sets `GH_CHANGED`, the room's last byte): an invisibility ending in the enemies' turns
shows at once (test `test_whole_view_when_the_table_changes`; verified: [log](../playtest/logs/2026-11-07-review-fixes.md)). Verified: [log](../playtest/logs/2026-11-05-fight-test.md).

**In Wake of the Ravager** DSCLOG2 has the same code (`GHOST_WANTED`, `GHOST_DRAW`, `GHOST_UNION`), on the
sites the figures' shadows already use: FIG_KEEP (site 162, the drawer's picture call at 2A347h) draws a
see-through figure itself instead of calling the game, and `GHOST_UNION` follows `DUST_UNION` in the
redraws widened at site 160 (the whole view: the sequel's rectangle at [bp-0Ch]..[bp-12h]). **Its tables
live in the far block**, not in the upper memory block: `BLEND` (32 x 256, as SL's), `REP` (256) and
`GHOST_TAB` (80 bytes, `GH_CHANGED` its last) from `FAR_GH_BLEND` (the HMA in a GOG start: 8,528 bytes of
its last 9.3 KB), so the upper memory block (`GHOST_SEG`, header +1984, `umb_alloc` at install; none, no
see-through figures) holds only the figure's pixels and runs (4,096 + 192 x 8 = 5,632 bytes, SL's 885
paragraphs less the 8.5 KB of tables). The blend itself is SL's, unshrunk. Header: `ghost_on` +1986,
the tables' offsets in the far block +1988, +1990, +1992 (the Loader writes there), `ghost_draws` +1994
(counted). The hidden bit is the STEALTH word DSCLOG2 already has (+204). The Loader's `RavGhosts`
(`dsloader/ravlog.py`, on `ghost.Ghosts`, its colours parameterised): the sequel cycles 1-31, so REP is
made of 32-255; Invisible is effect 53 and Detect Invisibility 25; the dice log's `_ghost_pass` writes the
tables after the dust's. `RAV_NO_GHOST=1` (`playtest/ravdice.py`) leaves them unwritten: the control.
Memory at the port (2026-11-26; DSCLOG2.EXE is far bigger now): DSCLOG2.EXE 55,840 bytes, 94,512 bytes of upper memory left (the shine's build: 100,832). Without
an HMA the far block, 8.5 KB bigger, goes to upper memory too. Played:
[log](../playtest/logs/2026-11-26-ravager-see-through.md).
Tests: `tests/test_ravghost.py`.

## Figures that move while they stand

([In Dark Sun Recompiled's page](RECOMPILED.md#figures-that-move-while-they-stand).)

**Dark Sun Recompiled only** (`idle.held`): a start in DOSBox or DOSBox-X gets neither the patches (`idle.PATCH_NAMES`) nor the
frames and the moving scripts, so there the game is as it would be without `idle.py`. Dark Sun Recompiled redraws a small part of
its map for such a figure; DOSBox draws its whole view again.

How the game animates: a figure's script (SCMD: 36 words, the step each animation starts at, then steps of 8 bytes: frame,
wait, flags, movement, foot, sound) is run by one routine (Shattered Lands' at 256D9h, the sequel's at 29837h). A stance is one step
with the end flag (2), and the routine passes over a figure at rest, so it can't move.

- **The routine** is written again, shorter, in its own place (`playtest/idle/stepper.asm`; `build.py` makes `idle.py`'s
  bytes), with room for one more thing: a step with the flag 8 (`IDLE`) goes on to the next while the figure is at rest.
  Such a step has the end flag too, so to the rest of the game the figure rests all the while: a blow that waits for a
  figure's script to end, a save, a walk that begins. Only a figure in view is moved, and only with animations on; how wide the view
  is, Dark Sun Recompiled says in four words at 0040:00F4h (its `runtime/wide_view.h`). The game puts every script out of memory now and then (a new area, a big picture): a figure
  that moves has its own loaded again.
- **What stands the party** (#1722): each pass of its main loop the game looks up the stance for the side a figure looks to, for each
  of the party walking about (Shattered Lands' 1C6E0h, the sequel's 1FC11h) and for the one whose turn it is in a fight (1C324h,
  1F78Ah), and starts it unless the figure is on that very step. A breath is four steps, so it was cut short at its second, every
  time. Both places are written again, shorter, in their own room (`playtest/idle/stance.asm`): they go back from the figure's step
  while the steps have the flag 8, and leave alone one that comes to the stance's first.
- **What begins at once**: a figure keeps the wait of the step it was on, and both games count that wait again from the start of the
  next script they start it on. Their own figures rest on steps without a wait; ours rest on steps of up to a second, and a walk's last stride
  on one of 12 ticks (`idle.SETTLE`). So in 3.0.0 every square of a walk waited 125 ms (the party went at a third of its pace in Shattered
  Lands, under half in the sequel), and the first step, or a blow, up to a second. The routine that starts a script (25690h, the
  sequel's 2971Eh, and 297A8h for what is tied to a figure) is written again, shorter, in its own place (`playtest/idle/start.asm`): a figure at rest whose wait
  is over 10 ticks begins with none (the games' own people and beasts rest on 10 at most, a few of the sequel's doors on more). `tests/test_idlestart.py` runs it.
- **Who is in front**: both games draw the figures from a list, back to front, in the order of the row of their feet, the column and the height
  (Shattered Lands' at DS:6690h, the sequel's at DS:67B7h, 8 bytes an entry). Each step took the figure out of the list and put it in again, and
  the search for its place ends at any of those with the same three. So two on the very same spot, as the party often stands in a narrow place,
  changed places with every breath. That routine (1AAE4h, the sequel's 1DD04h, the same bytes) is written again, shorter, in its own place
  (`playtest/idle/order.asm`): a figure whose spot is the same is written over its old entry.
- **The scripts**: each of the four stances becomes a loop of such steps, added at the script's end (`idling`), and every walk and blow
  that ended in a stance goes on into the loop: the step it ended on becomes a jump with the flag 80h (`THERE`), which the
  routine follows for a figure that is on that very step too, as in a save made before. Many figures of Shattered Lands share script 2, so there a picture that
  moves gets a script of its own, numbered 20000 and the picture's number: a saved game keeps that number, so it mustn't change with the
  other figures. The sequel's scripts are each one picture's already.
- **Leaving an area in mid-stride** (`leave_in_stride`, gamepatch.py): as the party leaves, the game takes each figure off the map and plays the
  walk of one in mid-stride to its end first (23FCCh). By then the figure's record holds its script's number below 0, for the save,
  and Shattered Lands took that for a place in its table of loaded scripts and looked for the walk's end in some other part of memory. The game's
  own 256 numbers all lead to the interrupt table, where an end is always found. 23 of our 53 from 20000 on led to places with none, and the game
  stood still at PLEASE WAIT. Now a number below 0 is passed by, as the sequel's own test does (279FAh). [Played](../playtest/logs/2026-12-26-leave-in-stride.md).
- **The frames**: the mastyrial's are its standing ones with parts moved; the jaguar has frames of its own (`idle` in its art folder). The
  wyvern goes round its own four with eight between them, twelve a beat. Those are bent from its own frames, root first and tip last, and
  `wing-beats.zip` holds only where each dot comes from (frame, column, row), no colour: the Loader puts them together from the player's
  file. `playtest/idle/wings.py` makes the zip. The wyvern's
  steps have the flag 40h and a foot point each (in the zip): both games stand a frame on its last row otherwise, and the wing tips, which
  reach the ground in one frame and not in the next, had the body jump 12 and 16 dots. It rises and sinks 3 now, from every side. A
  figure that should hang in the air does the same: `idling`'s `points`. People get two
  new frames for each side they stand on, made from the standing one (`idlebreath.py`, below), and three more for what else a person does
  (below). Each picture has a pace of its own. `people` finds them by their size and their walk; `LARGE` names those as big as a beast, `STILL` those that don't
  breathe. The maps' own people come into the copy later, so `areas.py` has it gone over again (`chunks` passes by what moves already).
- **The glide**: Dark Sun Recompiled's wide view fades each dot that changed on a standing figure from the old frame to the new over the step's own wait,
  0.06 to 0.3 seconds (its `runtime/wide_ease.h`), which moves a part by less than a dot at a time. Walks, blows and turns change at once. So a
  breath's two steps between rest and full (`idlepeople.Pace`'s `rise`) last as long as the longest glide. More drawings between them were tried for people:
  over one dot there is nothing left between them, and mixed ones lose the eyes. The wyvern's wings go far, and have 12 drawings a beat.
- **What comes next** as a figure stands is picked by chance (`idlerounds.py`): below.
- **A frame's place**: both games stand a frame without the flag 40h on the middle of its last row, but only when its step names another
  foot point than the figure has. The jaguar's third frame from the front named the point the second had been given, so it hung five dots
  low for a moment, once a round. The steps name the true point now (`grounded`).
  With the flag it stands on the step's own point. Facing west the picture is turned round and the point isn't: the step names it from the
  turned picture's left edge (its width less the point's column), as those with a spear or a staff do (`isles.PLACED`; `aside` here).
- **How large a picture may be** (`picturelimit.py`): Wake of the Ravager draws no picture over 37,600 bytes and Shattered Lands none over
  60,000, and neither says so: the figure can be talked to and can't be seen. Each compares the chunk's length as it loads it (`LIMIT`).
  Of a picture of the sequel's over it, the frames its script never comes to are emptied (`lean`): a figure redrawn with its weapon in hand
  has the game's own frames before the new ones, a third of the picture or more. One that is still over it gets fewer new frames, or none
  (`idle.tries`, the one with the most first: a person gives up two of the three poses, then the
  third, then the breath), and stands still. The sequel's half-giants in the party have one pose (`idlepeople.party_poses`): with a great weapon in
  each hand, as they may have, three were too many. `within` goes over all that is written to either game's copy, the maps' own
  people too. More frames for anybody: see that `tests/test_idle.py`'s `test_none_is_too_large_to_be_drawn` passes, and look at them in the game.
  The wyvern and the jaguar have fewer drawings in the sequel for this (`SPARE`; the jaguar's `idle` in `wr`), in a round as long.
- **Creatures with a movement of their own** (`idlebeasts.py`), where a person's breath doesn't suit the body: below.
- **The party's** new frames are made with the rest of its picture as it dresses (`sprites.Pictures.build`), and the room kept
  for each picture grows by them.
- **A druid's beast** needs the script and the steps the copy has for it: `beastforms.shown` reads them there, and
  `Shape._stance` finds which way a druid looks whose own stance is a loop.
- **A game saved before all this** keeps its people on a step of the game's own script, at rest: once a second `Waker`, which the party's
  dressers run, puts each on our step for the same stance and has the script run.
- **A game saved with this and opened in DOSBox**: DOSBox's copy has Shattered Lands' scripts of ours too, each the game's own there. A step
  past the script's end does no harm (the routine takes the script's first), but a figure showing a new frame was drawn as nobody
  until it moved. Within a second of the load `Waker.settle` puts it on the game's own stance for the side it looks to. Don't put
  the new frames in DOSBox's pictures as places that point back at the standing one: tried, and the next fight stopped Shattered Lands.

Its cost on Dark Sun Recompiled: that program's `docs/SHATTERED-LANDS-WIDE.md`. Played: [log](../playtest/logs/2026-12-26-idle-figures.md). Tests: `tests/test_idle.py`,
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
  that row, except where a fist is held up beside the face. Up to 3.0.4 the turning part was 18 (half-giants) to 25 in a hundred, which ran
  through many faces: the forehead went aside and the mouth stayed. Rather a row of the chest too many than a row of the face too few.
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
  and the other; a long rest. No round ends and the next begins with a deep breath (Codex's review, #1982). A person has
  `POSES` new poses a side, or `SUDDEN` or `FEWER` where the picture has no room for them. The new frames are made from the standing one. `build` follows the body up from the belly to find the head, which goes a
  dot aside whole, down to its `chin` and without the shoulders beside it (`head`); who has a head outside what `build` measured (a slaad's
  snout, a thri-kreen from the side) doesn't turn it; for the shift everything over the hips goes, with whatever hangs or is held there (`leaning`: a hand, a cloth, a shaft with
  its blade, also where it crosses a leg: `shafts` finds it beside the body, `lower` follows it down to its foot a row at a time). The party needs no such guess: its frames are made
  from the member without gear, and what they carry is put on whole (`carrying`). `EMPTY_HANDED` rest longer, `GIANTS` are slower,
  `ONLY_BREATHE` have no head to turn. A new map's people belong in one of the first two if they are peaceful or huge.
- **A head that turns** (`facing.py`): a person looks about by turning the head halfway, by a smaller step, hair, hood and helmet with it. The games drew
  everybody from the front, the side and behind, and a turned head is made of two of those: the front's head with every dot two columns over, the side view's hair
  behind it, or the back's hair with a little of the side view's cheek. Never further: a whole side view on shoulders seen from the front looked wrong (Daaki,
  2026-12-30). All of a face goes equally far, a column at a time, or an eye seems to stay behind, and the light stays on its side: a mirrored head put the eyes back
  where they had been (`turned`). `facing.json` has the 35 head shapes, measured by hand: the first and last column of head and face in each row, no dot of the games. What hangs under the head between the shoulders,
  a chin or a beard, goes with it: `c` for all heads of a shape, `beards` for one head, known by the digest of its rows (`facing.digest`). A
  shape is known by the front view's top five rows, and the side and the back must fit too (`unlike`): the lizard people have a man's outline from the front and a snout from the
  side. Who has no such shape moves the head aside as before. For a new figure's head, add its shape, and look at every figure that has the same outline.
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

**The hour's colours** (`nighttint.py`). The game's clock has no time of day; the Loader reads it
(`game_time`, 0 is 08:00 of the game's opening day, `game.CLOCK_START`, as the combat log's header and the save names count it too) and, every quarter of an hour of it (`STEP`), makes a table
of 256 colours: each palette colour's nearest among the palette's own to itself in the hour's light (`night_table`,
`WEIGHTS` and `HUE`, which keeps grey streets from going violet). A colour
with next to no blue of its own gets some first, by its brightness and by how blue the hour's light is (`MOONLIT`): the light only takes
colours down, so orange sand and pure green leaves stayed orange and green all night among blue ground (2026-12-27). The palette itself is never changed, so the
interface, portraits and screens keep their colours. DSCLOG's `NIGHT_PASS` (SL: `NIGHT_SITE`, `NS_IMAGE` + 147, at
six `add sp,8` after the game's map drawing calls, `gamepatch.NIGHT_SITES`; the sequel's site 128) puts each pixel
of the map the game has just drawn through the table, before its boxes and the pointer go on. The cycled colours
(0-15 water and glints, 240-248 fire, `CYCLED`) are kept, so fires and magic still glow. The table lives in the
helper's tail after the mark `NIGHT` (the header's `NIGHT_OFF`, +1901, gives its offset); the Loader rewrites it
as the hour or the palette changes, and has the view drawn again 0.3 s after a new one (`REDRAW_AFTER`). Open sky follows the
clock (`OPEN_SKY`: the region maps read from the RGN files, any case, by `files.find_file`; the slave pens, the
Gemfields and the serfs' field count as open); roofed rooms and caves take the fixed warm `INDOOR_NIGHT` from 18:00
to 06:00 and the plain palette by day. The leader's square decides for the whole view.

**Going to another area** (`areapalette.py`). The helper reads the palette off the screen, so its copy is the last
area's until the new one has been drawn, and its main loop stands still through the load. The new area's first pictures then went through
the last area's table: Draj's palettes have 35 unused colours of bright pink, and its sand flashed pink (2026-12-23).
The game writes the new region's number some 5 to 7 seconds before it draws, so the Loader makes the table from the region's own
palette meanwhile: `PAL ` of the region's number, in GPLDATA.GFF in Shattered Lands (the Loader's copy has the added
areas') and in the region's RGN file in the sequel. Once the helper's copy has the same colours, in any order, it is
used again, since an area may cycle colours beyond `CYCLED` (the sequel's mosaic museum: 32-36). The combat log's
picture is drawn anew in that palette too, the panel hidden or not (`Panel.stale`): DSCLOG puts the picture it has back on
the new area's first view. The same in a fade inside an
area (the sequel's mine cars): a copy darker than `FADED` of the area's own is a step of the fade, and the file's is used.

**Carried lights.** Five new items, drawn once for both games (`lightart.py`: objects 2750 torch, 2752 lantern,
2754 Eternal Light Coin, 2758 and 2760 the Lanterns of Continual Light and Continual Darkness, 8-bit indexed PNGs beside the module; the sequel's own numbers through
`ravitems.own_object`). Where each counts (`lightslot.SLOTS`): a torch in either hand, the lantern in its own
square or, in an older save, the girdle, the coin at the neck. `nighttint.carriers` gives each of the four party
figures its strongest (1 torch, 2 lantern, 3 coin); the helpers draw a pool round each (`dos/carrier_light.inc`, SL;
`dos/rav_light_row.inc`, the sequel, which finds a party figure's draw-list entry by its map thing's +1),
radii 30, 44 and 60 pixels, through five brighter tables the Loader writes after the hour's (`light_tables`: two
warm bands for a flame, two cool ones for the coin, the outer edge the hour's own hue). Every source's three
radii and tables, the map's wicks (4) and coals (5) too, are `dos/light_sizes.inc`'s, set right after
`WORLD_PROFILES` in both tails, where Recompiled's wide view (`runtime/wide.c`, `light_world`) reads them to draw
the same pools over the whole wider map. The sequel's one-light stamp
covers the torch and the lantern (`STAMP_KINDS`, sized by the lantern's radius); a lone coin goes the way of two
lights, `light_row`.

**Gear that gives light** (`gearlight.py`). Weapons with a fire spell (`SL_FIRE`, `RAV_FIRE`) and the spells' blades are
kind 1, the sequel's Fire Ruby kind 2. Kinds 7 and 8 (`COOL_TORCH`, `COOL_LANTERN`) have the coin's tables at a torch's
and a lantern's size, for the Crystal Sword and the Light of Dawn: `light_row` takes the radius of the kind less 6. A
helper without the mark `COOL` in `light_sizes.inc` gets the warm kinds in their place. `carriers` asks for the party,
`bearers` for a foe, `stealth.carried_light` for a hider.

**Continual light and darkness.** The Lantern of Continual Light is the coin's kind (3). Continual darkness is kind 6:
its radii are the coin's (`dark_radius`, after the mark `DARK` in `light_sizes.inc`; a helper without the mark gets no
dark), its tables the ninth to eleventh pages (`DARK_PAGE`; `nighttint.DARK_BANDS`: 0.6, 0.46 and 0.36 of the hour's
colour, edge to core). `dark_row` runs after `light_row` has put the row's lights in: it marks continual light's
pixels, darkens the rest and puts a pixel in both back to the hour's own table. The pass runs by day too while anyone
wears the dark. Outside the party, `nighttint.bearers` gives the light to every living foe that wears one (`people.py` puts
it on in Shattered Lands; the sequel's people aren't dressed by the Loader, so there a foe that carries one counts),
never to a neutral, who may be a merchant with one the party sold. `worldlights.dark_things` marks who stands in it with
40h (`IN_DARK`) in the thing's kind byte ([the rules](DEVELOPMENT-CHARACTERS.md#day-and-night-rules)).
The night pass keeps bit 40h of the graphics controller's mode register set while it reads and writes the planes
(`4005h`, not `0005h`): with it off the VGA isn't in 256 colours, and a pass as long as the dark's now and then showed a
frame of stripes in DOSBox.

**The lantern square** (`lightslot.py`, `dos/inventory_light.inc`). The inventory (`WIND` 13500) gets a 15th
worn square: form `APFM` 11271 at (57,141) below the waist, a copy of the girdle's form (11221), item slot 55
(`game.LIGHT_SLOT`), the inventory's square 59; it takes lanterns only. Its empty picture is frame 23 added to
`BMP` 13007 (the lantern's outline in the colour of an empty worn square), not painted into the stone picture
13001, which the creation screen shares (#591). The game's code knows 14 worn squares: twelve patch sites send it
to the new square (`gamepatch.LIGHT_SITE`, 244-255, and `light_empty_frame`, `light_bind`, `light_hover_next`,
`light_hover_name` and the rest; `gamepatch.light_hover_jumps` mends the stock labels' jumps the hover patch moved).
The site numbers are kept at the top of the byte so a new `NS_IMAGE` site can never take one; DSCLOG's build fails
if its table reaches them (they were 199-210 until the psionic defence took 199, and the inventory then ran the
psionic defence: #590). The sequel's sites were never shared with another rule's. No change to the save
format.

**Torch fuel** (`torchfuel.py`). A torch's minutes left are its record's charges byte (+0Eh), 60 when new
(`fresh`). As the game's minutes pass, with Day and night on, `burn` takes them off each torch held in a hand (the
item gate held), and a spent torch is unlinked ("Dag's torch burns out."). A completed rest refills every party
torch, worn or packed (`relight`); a rest broken by a fight does not.
A jump of the clock of more than 10 minutes (a rest, a wait, a trip) burns none.

**World lights** (`worldlights.py`). Each pass the Loader reads the area's map things in one go and gives each a
light profile by the picture the game is drawing (`SL`, `RAV`: 1 torch, 2 lantern, 4 a wick, 5 banked coals, and
the flame's height below the picture's top); an empty wall bracket, a cold tripod or a candle put out stays dark (`DARK`), and a fire elemental (`ELEMENTALS`) only while alive. Only things on the game's draw list
(`listed`) and with their picture loaded count, as the helpers' `WORLD_COLLECT` draws them: the list holds the
whole area in both games, so the view panning changes nothing (#1162). The helpers draw them as the carried
ones, from the block after the mark `WLD1` in the tail (a helper without it gets no world lights). At night the
top bit of a thing's kind byte (`LIT`) says it stands in a light, for the shot rule `NIGHT_HIT`
([CHARACTERS](DEVELOPMENT-CHARACTERS.md#day-and-night-rules)); `lit_things` sets it and the light code masks it off.
**Recompiled's wider light** (2026-12-29): while its wide map draws the *Player's Handbook*'s reaches (p. 118, Table 63) it writes `BOOK` at FFFE4h
(`nighttint.BOOK_AT`), and `lit_things` and `dark_things` take `worldlights.BOOK` for the radii, with campfires and bonfires told by picture
(`BOOK_FIRES`; keep it the same as `fire_kind` in Recompiled's `runtime/wide_glow.h`). No mark, as in DOSBox: the helper's `light_sizes.inc`.
**Walls stop Recompiled's light** (2026-12-30): while they do, the program writes `WALL` at FFFD4h (`nighttint.WALLS_AT`), and `lit_things` gets the
game's map of ways (`squares.walk_map`). A light then counts for a combatant only if at least two of five places in their square have a clear line
to it (`worldlights.sees`): a wall or a shut door is C0h there, and a window open to sight is not. A flame on a wall counts from the ground before
it, as the program draws it (`runtime/wide_walls.c`); keep the two the same. The shadows of things and people are the look alone.
**Recompiled's moving shadows** (2026-12-30, `sunshade.py`): each start writes `SUNSHADE.DAT` (the sequel's `SUNSHAD2.DAT`) beside the copies, and
`_tell_hour` the hour at FFFE8h where the program has put `SUN1`. The file says, for each map under the open sky, where its sky is, what ground its
walls stand on, and which colors are the shade painted beside them (`LIFTS`, SL's seven walled maps); and for all, which pictures cast (`CASTS`).
A new map's things cast by themselves; a new picture casts once it is listed, and not if shade is drawn in it.

**People's lights** (`npclights.py`). 49 placements (30 in SL, 19 in the sequel), keyed by the region, the
placement's number in the region's `ETAB` and its stock object, with the light's profile and its square; read from
the region copy the game opens (`region_homes`), and matched to the living creature by its slot
(`_CREATURE_ROSTERS` for the scripted reinforcements). A friendly bearer's light is drawn only; a foe's is a real
item: while it fights, `give_loot` stages a torch or lantern (from `SEGOBJEX.GFF`, the sequel's `OBJEX2.GFF`) so
the game's own death pass leaves it in the body's pack, with an hour of fuel. A guard's light follows the guard.
Bands (`SL_BANDS`, `RAV_BANDS`: object to profile) light one in `BAND_SHARE` (3) of a kind's people in the area,
script-made ones too, keyed `(BAND, map thing)`: the lowest creature numbers first, kept while any of the band
is left (a dead bearer stays dark); a band with none of the old left is a new one. Not where the object has a
placement. `SL_SHOW` lights the arena's opening show's Defiler (area 2Ah, object 296) with a torch, keyed as a band,
only while the party's leader stands on the neutral side (the show's spectators): 296 is also the champions'
Defiler's and the pens' defiler's object, fought with the party on its side.

Tests: `tests/test_nighttint.py`, `test_daynight.py`, `test_lightart.py`, `test_npc_lights.py`,
`test_torch_rest.py`, `test_stealth.py` (the switch reaching the clock).

## Wake portrait, animation and furniture comparisons

- **Talk portraits at Shattered Lands' size**: the sequel's faces in its talk and message boxes were 72 by
  72 in a box 72 high, the text starting a quarter of the way across. The Loader's copy draws them as
  Shattered Lands does: a 32 by 32 face in a 48-pixel stone frame at the box's top left, the box 58 high
  and the text from the same place as Shattered Lands' (five lines, as there). The empty frame at the end
  of a fight ("Each party member receives ... experience points!") and the merchant's face in a shop are
  the smaller size too. The faces are the sequel's own made smaller
  ([side by side](docs/ravager-portrait-resample.png)), the eyes, nose and mouth touched up so they read at
  that size.
  ![Uhubito's talk box: the sequel's own, with its 72 by 72 face (left), and the Loader's, with the face at Shattered Lands' size (right)](docs/ravager-small-portraits.png)
  With no speaker the frame holds Shattered Lands' stone dark-sun emblem, as there (or the sequel's grey
  wash, with the box for Shattered Lands' screens and icons unticked), and the shop's
  right-hand panel is laid out as Shattered Lands': the merchant's face at the top, SELL under it, MORE
  alone at the bottom.
  ![The no-speaker frame: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/ravager-no-speaker.png)
  ![The shop's right-hand panel: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/ravager-shop-panel.png)

![Eight of the sequel's monsters, the sequel's figure above and the redraw below: the Umber Hulk, the Mind Flayer, the Yuan-ti, the Giant Snake, the Shambling Mound, the Revenant, the Skeleton Warrior and the Magma Golem, each smaller, darker and more outlined when redrawn](docs/ravager-redraws-1.png)

![Eight more: the Intellect Devourer, the Fire Elemental, the Jann, the Ptar, the Snappersaw, the Sundew, the Shadow and the Obsidian Golem, the sequel's figure above and the redraw below](docs/ravager-redraws-2.png)

**Rising.** In the Crypt the Giant Skeletons lie as piles of bones until the scene wakes them, and
each rises from the floor. Recorded in the game, the sequel on the left and the Loader's redraw on the
right, slowed down so the rise can be seen:

![The Crypt in the game, the party by the stone portal: on the left the sequel's piles of bones rise into tall white skeletons with glowing yellow ribcages; on the right the same piles rise into the redraw, smaller grey skeletons with a sword and a round shield at Shattered Lands' size](docs/ravager-skeleton-rising.gif)

The rise up close, at the game's size, from the design study made before the redraw went in: the
sequel's skeleton and the redraw in the Crypt, and the redraw beside a Shattered Lands creature (the
Outcast) for scale:

![A pile of bones rising, frame by frame: on the left the sequel's tall white skeleton in the Crypt ("Ravager in the Crypt"); in the middle the redraw in the same place ("Obsidian Edition in the Crypt"); on the right the redraw alone ("The redraw") beside Shattered Lands' Outcast, the two the same size](docs/ravager-skeleton-rising-close.gif)

**Moving.** The sequel's figure above and the redraw below, in each facing, standing, walking and
attacking:

![The Skeleton Warrior, a skeleton in a red cloak with a curved sword: above, the sequel's figure; below, the redraw at Shattered Lands' size, walking and striking in each facing](docs/ravager-skeleton-warrior.gif)

![The Umber Hulk, a horned grey beast with green eyes: above, the sequel's big smooth figure; below, the redraw, smaller and outlined, walking and striking in each facing](docs/ravager-umber-hulk.gif)

**In their fights.** The same moment in each game, the sequel's figure on the left and the redraw on
the right:

![The sequel's air drakes in their fight at the Cloud, the same moment of the fight in each game: on the left the sequel's own figures, long cyan and white serpents; on the right the Loader's redraw, winged grey drakes with teal wings at Shattered Lands' scale around the party](docs/ravager-air-drakes.gif)

![The Aurumvorax prowling the room behind the Templars' offices in Limbo: on the left the sequel's own figure, a spiky golden blob; on the right the Loader's redraw, a golden badger-like beast with legs, head and tail at Shattered Lands' scale](docs/ravager-aurumvorax.gif)

**The Tarrasque.** The cinematic of the Tarrasque rising before its fight, the sequel's on the left
and the redraw on the right, frame by frame:

![The Tarrasque's cinematic: on the left the sequel's pale, rounded beast with a curled tail; on the right the redraw, a darker, more muscled Tarrasque with tusks, its tail sweeping and its head lunging toward the viewer](docs/ravager-tarrasque-cinematic.gif)

The redraws are of the people lying or sitting in its scenes too, a mul or an elf of the sequel on the
same body as Shattered Lands', and its elementals Shattered Lands' own; the redrawn Elderbrain appears in
its tank and when the glass breaks, and freeing Kovar leaves his shackles on the wall.

**The furniture.** The sequel's tables, beds, chests, jars and thrones were drawn for its bigger
people, so beside the redrawn party they stood too tall. The Loader lowers them for Shattered Lands'
steeper view in all twenty of the sequel's areas, keeping each one's place on the floor (Tyr's to
two-thirds of its height), with what stands on them kept at its size and pieces drawn in two still
meeting; the Mines' dining room is laid out again for its smaller furniture, five soup bowls in front of
the seated mind flayers. The sequel's room before, the same room after, and a Shattered Lands room for
scale:

![Three rooms of the sequel before and after, with a Shattered Lands room beside each: the Forest dining room, its table, chairs and pot lowered; the Veiled Alliance's crate and vase, smaller; the throne in the third mine, shorter and narrower; and beside them Gedron's table, the upper castle's chest and Gedron's throne from Shattered Lands](docs/ravager-furniture-squash.png)

Every room checked in play: [the furniture review](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-furniture/README.md).

## Shattered Lands icon colours and drawing credits

The [item tables](ITEMS.md#every-magic-item) show each magic item's inventory icon. Many adapt the
plain item's picture. The named weapons, shields and each tier of Bracers of Defense are
drawn pixel by pixel (Codex drew the named weapons, the worn items and the bracers; Claude drew Last Word). Each shimmers in its story colour as the game cycles its palette. No glow
covers more than about 15% of an icon (a small one keeps at least four pixels): where a whole blade or head would glow, sparks run along it.

Bloodwrath is the original game's fire example. In the mod, the Searing Blade, Emberlash,
Nightsliver, Drakejaw, Headsman, the Obsidian Lotulis +1 and the Drake Armor also use fire. Kreenfang, Thornwall, Gutterknot, Deepbiter, Inixhide, Hornblade, Blackmace,
the Boots of Speed, the Sling +1, Greenbright, Ironbulwark and Last Word (all three from the Green Age) shine green. Silk Armor, the Living Cloak
and the cloak and boots of Elvenkind share that green. Glasshewer, the Terror Blade, Dag's
Dagger and Mindshard shine violet. Linebreaker, Gutterward, Dunesong, Light of Dawn, the
arena's Ring of Protection +1, Stillwater, Hayneedle, the Cloak of Displacement and the Manual of Quickness in Action use water blue. The Ring of Fire Resistance's stone burns with fire. Windlash, Galefang
and Skycutter pair that blue with the white of air. Shadowseeker keeps its dark night-steel blade. The Bracers of Defense take the two colours the sequel gave its own bracers: green for AC 9, AC 8, AC 6 and AC 5, water blue for AC 4 and AC 2.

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
Quicksilver Glove, the Wand of Missiles, the Wildwynd Wand and two necklaces. The mod's own magic
items are never in fire by default: they shine as their story has it (fire for the burning ones,
such as the Searing Blade), else in the colour Wake of the Ravager gives its own of that kind (water's
blue, the air's white and blue, violet or green). Most of the games' own glows cover 3 to 20% of an icon.

## Wake item picture sources

**Icons.** Five of the sequel's items have no picture in its data, and showed as an empty slot. With
the mod each has one: the Metal Dagger +1 and +2 (Shattered Lands' metal dagger, shining as the
sequel's stone Dagger +1 and +2 do), Darts +1 (the sequel's own darts, their points and flights shining
green, as Shattered Lands shows its Darts +1), the Net +1 (a rope mesh drawn for the mod, its knots
violet) and the Crystal Rod (a rod picture of the sequel's own). The other icons are the sequel's own,
but for 62 that are Shattered Lands' picture of the same item and 11 redrawn in Shattered Lands' style by
Claude and Codex ([the comparison](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-item-icons/README.md)).

## Legacy item substitutions in CHARTRAN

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
