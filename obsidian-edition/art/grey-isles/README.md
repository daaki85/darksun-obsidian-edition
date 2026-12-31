# Grey Isles art

These figures ship with the area editor and Loader. The
[original art archive](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-creatures/pictures.zip)
records the first designs. Use the banks here at run time. The SL
redraws have their own anchors in `sl/anchors.json`. The 19 figures of the
Isles that Wake has too are the same drawings in its own steady colours, with
their anchors in `anchors.json`.

* `sl` holds the Shattered Lands pictures. `wr` uses Wake of the Ravager's
  stable region colours. Each figure has a base and combat bank.
* Base frames 0–2 stand south, north and east. Walks have four frames per
  direction from frame 3. Combat has three attack frames per direction,
  then hit and death. West mirrors east. `agent` has three more, 11–13: the bow shot
  south, north and east (`isles.motion` plays them when there are more than 11).
* Each change bank holds four frames for each of those three directions.
  The final form uses the doppelganger banks.
* `anchors.json` gives the foot point of each cropped frame, in pixels from
  the top left. Keep the frame order and anchor order together.
* Wake takes the `sl` picture of any figure, piece of scenery or ground that `wr` lacks. `wr/colours.json` gives
  Wake's colour number for each of Shattered Lands', by the source area whose palette the art was drawn in: 35 for
  the thickets, 6 for the giants' huts and the maze's marks. The rest looks the same with either. Each is the nearest
  colour that no Wake map changes, except the greens. Those are set by hand, as the nearest ones are teal.
  `tests/test_isles_wake.py` works the table out again from the two games.
* The original six 32 by 32 talk faces in `sl` and those of `isles.DRAJ_FACES` and `isles.KIND_FACES` (by Codex) serve both
  games. A folder with only `talk.png` and `talk.chunk` is a face without a figure: a layout names it (`"face": "weaver"`). `wr/talk-map.json` maps the colour numbers of those portraits to Ravager colour numbers. It has every number a
  new portrait may use (16-18, 20, 22-28, 30-79 and 128-222, the same on every Shattered Lands map).
  The Loader adds the frame from the player's own installation.

Layouts refer to a figure by name. The Loader chooses picture numbers and
reads the base creature's rules from the local game when building a map.

The wall-walker has frames of its own, drawn after the book's picture (below). It has no talk portrait.
A foot on the ground goes back four pixels a frame as the body goes on, and the others swing forward in the air.

The ruler uses the common doppelganger’s grey ramp. Its front stance is
29 × 36 pixels beside the common 22 × 28. Pale raised scars cross the
chest and arms. A single glint marks the obsidian point in the brow.
Use the disguise’s face before `reveal-ruler self` and `ruler` for the true form. The six additional
32 by 32 talk faces (captain, son, giant chief, elder, ruler and the Old Watcher) have separate SL
and Wake chunks. See the
[tiles](tiles/README.md), [equipment](items/README.md) and
[review sheets](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-assets/README.md).
Scenery defaults to frame zero. Names in
`dsloader/islesart.py` determine which pictures the editor offers.

The Old Watcher is a separate halfling raaig. His 21-pixel figure
carries a lamp. Gaps in his robe let the floor show through. His hair
and robe carry their own highlights and shadows to the outer pixels. Each
game has its own 32 by 32 portrait palette. Kivssan keeps his
original face.

The skimmer has two 64 × 57 pictures in both palettes. Use `skimmer`
for the wreck with the detached wheel and `skimmer-intact` for the
whole vehicle. They share the same foot point and blocking width.

## Act 1 additions

Use the following names after `grey-isles/`. The three people supply
their own talk portraits automatically. Each portrait also appears in
the Shattered Lands face picker.

| Figure | SL base object | Picture |
| --- | ---: | --- |
| `silt-runner` | 114 | Unarmed, with a string of teeth |
| `silt-spearman` | 114 | Wooden haft and bone point |
| `silt-leader` | 84 | Wooden sword and round shield |
| `salt-trader` | 118 | Wrapped head, dusty indigo robe and belt tallies |
| `salt-guard` | 105 | Tattooed mul with an obsidian blade |
| `survivor` | 78 | Crewman in a blanket on a hide, with a bandaged arm |

These are art templates. The numbers identify stock records for the
Loader. The encounter author still needs to supply the rules. Keep the
survivor stationary: he tosses and turns where he lies.

The two blocking scenery names are `salt-stack` and `salt-sledge`.

## Act 2 art

The pose references are SL object numbers. They describe the movement
and proportions of the drawings. No donor pictures are shipped.

| Pose | Figures |
| --- | --- |
| 78, the Sage | `patriarch` |
| 118, Linara | `matriarch`, `daughter` |
| 55, Castle Guard and 271, Army Commander | `guard` and `captain` respectively |
| 284, Armor Merchant | `agent`, `relic-trader` |
| 17, Druid of Waters | `druid` |
| 84, ssurran | `dirssa`, `chief`, `warrior`, `female`, `shaman`, `young` |
| 312, unarmed | `doppelganger`, `ruler` |
| 182, Gilal | `heir` (in bed, keep stationary) |

The figures were redrawn on 2026-12-22, nearly all from a body of the game's own with new light, clothes and
head. The number before the slash is the body's walking picture, the one after its fights.

| Body | Figures |
| --- | --- |
| 280 / 281, ssurran | `warrior`, `female`, `dirssa`, `chief`, `shaman`, `young`, `kivssan`, `silt-runner`, `silt-spearman`, `silt-leader` |
| 1563 / 1564, robed man | `patriarch`, `tlotipec`, `meorty` |
| 1124 / 1125, robed woman | `matriarch`, `salt-trader`, `chimali` |
| 384 / 385, slim woman | `daughter`, `heir-well` |
| 1669 / 1670, man in a tunic | `guard`, `cell-guard`, `agent`, `survivor-well`, `jaguar-warrior`, `maxtlixoco`, `ohtli` |
| 2123 / 2124, old man in a cape | `captain`, `relic-trader`, `druid`, `kalkin`, `kalkin-unarmed` |
| 154 / 155, robed woman | `watcher`, `tionaca` |
| 2329 / 2330, bare man | `doppelganger`, `cocoton` |
| 1484 / 1485, man in mail | `court-guard` |
| 48 / 49, Blind One | `ruler` |
| Gilad, Wake of the Ravager 2469 | `giant`, `chief-giant` |
| 563 / 564, bald man with an axe | `salt-guard` |
| 162, sick patient in his bed | `heir` |
| 987 / 988, woman in straps | `ular-lael` |
| 154 / 155, robed woman | `citlali` |
| 150 / 151, man in hides | `tochtli` |
| 195 / 196, man in hides, with `npcgear`'s quarterstaff | `cipac` |

Eight stand on no body of the games'. The book's picture gives each its shape, and the games' own monsters of its size how much
detail, shade and texture it carries. They are built as solid shapes, lit in full colour from above and the left, and each dot then takes
the nearest of the colours every map shares: 27 to 58 of them a picture, where Shattered Lands' Dune Reaper has 39 to 47 and its Psurlon
36. No figure uses colours 80 to 127 or 224 to 239: each Shattered Lands map has its own there:

| Figure | Book | What the picture shows |
| --- | --- | --- |
| `red-horror` | *Terrors Beyond Tyr*, p. 95 | A long body that lies low: a beak on a wrinkled snout and four reaching arms in front, four arms that carry it, a great ragged shell with gills behind, two pairs of eyes on stalks at its top |
| `black-horror` | the same, p. 93 | A glossy black mantle veined at its hem, a low wrinkled grey head with gold eyes, eight barbed arms, silt heaped along its sides |
| `white-horror` | *Terrors of the Desert*, "Silt Horror" | Two tall pale arms, blotched black at the root and dotted above, hooked at the tip: the body stays under the silt that churns round them |
| `razorwing` | the same, "Razorwing" | A long toothed jaw, a ribbed body, wide stiff wings edged with bone, a paddle at the end of the tail |
| `silt-spawn` | *City by the Silt Sea*, monster pages, p. 27 | A pitted head that is mostly a round toothed mouth, a ringed neck, a sheaf of arms behind |
| `wall-walker` | the same, p. 31 | A small scaled body slung between eight great thin legs, a bristled head with two round eyes, a ringed belly curled under it, feelers; the sting is from the text |
| `wood-golem` | *Terrors of the Desert*, "Golems, Sand/Wood" | A dead tree with bare boughs for a head, its limbs logs bound on with rope |
| `obsidian-golem` | the same, "Golems, Obsidian/Rock" | A strong man of black glass, a bright line where two muscles meet, his teeth bared |

These eight have more pictures than the others. `combat.chunk` has 20: the usual 11, then three more for each side they face (front, behind,
side), so that a blow has six (`isles.BLOWS`: their order, and how long each is shown). `idle.chunk` has six or seven for each side, what they do while they
stand, once round (`dsloader/idledrawn.py`). Every one stands on its foot point, so a body stays where it is while its arms go out.

`kalkin` is Draj's: Count Kalkin, a frightened noble in a turquoise cloak, a gold headcloth with the one feather a Draji who is no
warrior may wear (*Veiled Alliance*, p. 40), and a silver necklace with one blue stone. His dagger shows only in
a fight, where the game's own swordsman of this body (980 / 981) holds his blade, cut to a dagger's length: a psionicist can't use
a sword. `kalkin-unarmed` is the same man in his cell, with nothing in his hand. His head with its headcloth is 7 pixels wide and 7
high, as the captain's is, and centred over the neck: a bigger one looks set on the wrong body.
Wake has fewer steady teals, so his two light tones have Wake's own (`wr/kalkin`): the nearest colour would be a grey.

**Cloth.** Each pixel of his cloak starts from the colour the game's body has there, not from a light worked out by rule. The browns of the
old cape go to turquoise, its olives and maroons to dark blue, each to the nearest lightness. So the folds and the second hue stay
where the game's artists put them; five even tones in stripes look painted on. Where the body under a figure is bare (`cocoton`,
`maxtlixoco` below the belt), the cloth comes from the robed man (1563) in the same step.

Six more of Draj's people have figures of their own. `maxtlixoco`, the high templar, wears the bone Jaguar Helm and a shirt of
bone scales over a long blue robe, with a round shield and Moonlight. `jaguar-warrior` looks out from under a jaguar's head and
pelt, over brown leather. `tionaca`, the queen, has red hair, a green gown and a gold headdress. `tlotipec`, the merchant, wears a
cream turban and a plum robe. `cocoton` is a bald mul with blue tattoos, in a quilted vest. `chimali`, the old wizard, has a grey
topknot in a copper band and a striped poncho over a red smock. All have pictures of their
own in `wr`, as `kalkin` has: Wake's nearest colours would turn plum to pink, dark blue to purple, tan fur to peach, red hair to
scarlet, gold to olive and cream cloth to the colour of skin.

**What moves.** A belt, a hem, long hair, a poncho or a shield laid over one of the game's bodies has to move with that body, or it reads as a
strip pasted on. The waist's line is a different one in every frame: it is read off the game's bare man (2329 / 2330, the edge of
his loincloth) and slim woman (384 / 385), who walk and strike on the same skeletons. Along that line the belt tilts with the hips,
bends round the waist, takes the light of the body under it, passes behind the hand and the hair, and its loose end swings with the
step. A hem follows the robed man's (1563), and a poncho's edge ripples over the folds below it. A garment covers the same part of
the body in every frame, so nothing flickers from cloth to skin. The game's swordsman trails a grey streak beside his blade: only
the blade is copied, or its tip looks forked. Look at all 26 frames beside the body they are drawn on, in both games' colours.
The hit and the fallen picture keep the same hair, hat, colours and folds as the rest: Draj's robed people are laid along the
thrown-back body from their own standing picture, with their own side head tipped back a quarter turn.

**Faces.** The game draws no eyes on its people, only the shade of the brow. From the front that is one row right under the hair or
hat: a shadow two pixels wide on each side, joined by red-brown over the nose (128 129 131 129 128 on 424, 130 134 131 129 134 on 924),
with the lit cheeks right under it (146 148 151 146 133). Two single dark dots stare, and a row of lit forehead under a hat pushes the
eyes too low. From the side there is no eye at all: three rows (133 144 147, the same a pixel further back, then 134 132 144), so the
face slants back from the nose to the chin.

`kank` is drawn from nothing, as the Campaign Setting (Revised) describes it: a giant black ant with a head, a waist
and a hanging abdomen, six long legs and pincers. Its shell has the greys of the game's spider and scorpion (1312, 2159),
and its legs are the spider's: black, with a thin light along the top. `heir` and `survivor` toss and turn with the sick
patient's own frames and waits (`isles.RESTLESS`; the patient's script is SCMD 17). In the giants' side walk (frames 11 to 14) the two
legs pass each other and the arms swing against them, as in the game's half-giants (2072). `chief-giant` is Gilad a twelfth
larger, with the crown and string of teeth of his portrait. `survivor` tosses as the patient does,
but on a hide on the ground: one knee up under a grey blanket, his old head on his pack, a bandaged forearm. The two who lie
down throw no shadow, like the patient (`isles.no_shadow`): a standing figure's would leave a gap and they would float. `erdlu` keeps its first shape under new scales and a yellow neck.
`floater` keeps its first shape and poses to the pixel under new light: a round ribbed dome and whole arms.

`jaguar` is Draj's, drawn from nothing: a body in rounded parts, posed for each frame, lit from above and slightly left and
brought down to the coat's own eight shades (170 to 208). The rosettes sit at fixed points of the body, whole pixels, dimmer in
the shade, and the heads are drawn by hand. From the front the head is low and the back rises behind it, darker and
quieter than the face, so its length shows as the game's own long beasts' does (30 pixels high, 58 long). In the walk a foot on the ground goes back four pixels a frame, as the map goes by. Its records are the Sand
Howler's (Wake: the Aurumvorax's), its scores the Monstrous Manual's (p. 36) at twice the hit dice, eight (`islesrules.JAGUAR`).
`white-jaguar` is the same beast in a white coat with grey rosettes and blue eyes, with one hit die more (`islesrules.WHITE_JAGUAR`).

`ular-lael`, `citlali`, `ohtli`, `tochtli` and `cipac` are the people of Draj's three side stories. Each is a body of the game's own
in new colours, every garment in one run of shades: Ular in spotted hides with a short sword of dark glass, Citlali in yellow and red silk with
empty hands, Ohtli in plain undyed cloth, Tochtli in a hide vest, and Cipac, grey, in furs with a staff.
Ular's short sword is the dark glass of the court guard's (27 with 17 beside it), 8 or 9 pixels long, drawn from the fist. Cipac's staff goes
through one closed hand of four by four pixels, in front of the arm from the front and the side; the arm is that of picture 150, the same body with
nothing in its hands.
**Both stay in the same hand**, so their pictures from behind, their blows to the north and their first blow to the east are the game's turned
round. Seen from behind, Cipac and Tochtli have hair alone: the band across the back of a head looks like a face. Citlali, Ohtli and Tochtli are hit
and fallen as their own standing picture, thrown back and turned over, since the game's fallen people wear other clothes.

`braxat` is the arena's, drawn from nothing after the Dark Sun Campaign Setting (p. 88) and drawn again (2026-12-25): a hunched
beast that walks upright in a deep crouch, its arms and legs clear of a domed shell. The shell is six rows of gold-brown plates,
each rising from under the one above, with spiked keels and a pale shoulder plate, and the hide is a plum red. The shell is
drawn once for each view and moved by whole pixels from step to step, so its seams don't crawl; only the blows facing east and
north, where the shell turns and drops with the arm, and the fallen one have drawings of their own. Arms, legs and club are
posed for each frame under and over it; the heads from the front, the side and behind are drawn by hand, and so are the fist and
the open hand. Each material has a ramp of the game's own colours with a dark start, set once from the three standing views, and
the light falls from the upper left and off the lower rows of the shell. The surface was measured against the Mountain Stalker's
(2026-12-25) and has as much in it: the skin has muscles, folds at the joints, scales and warts, with a cooler red on the side
away from the light; the plates are the same from every side, each with a dark seam, a lit upper left rim and rust-brown growth; the horns have rings, and the club
has grain and a bound neck. Each mark is set by its place on the limb or the plate, so it goes where the limb goes. The club is always in its right hand, upright and clear of the arm from the front and behind. In the
walk the arms swing against the legs and the heel lifts; in the blow the body sinks over the front knee. Standing it is 53 to 58
pixels high and 51 to 64 wide with the club; no frame passes 64 by 64. Fallen, it lies face down with one arm slack on the sand,
both legs trailing behind it and the club under its chin. Its records are the Mountain Stalker's (Wake: the Beasthead Giant's), its scores the Campaign Setting's
(`islesrules.BRAXAT`), and `talk.png` is its own face, in `isles.LATE_FACES`.

`guard` is the game's body with a spear laid over it. He was given his grip by colours alone (Daaki's way): from the front and the side the spear
is drawn in front of the arm it ran behind, in the very same place, its shaft has light and dark spots that keep their place along it from
picture to picture, and the dots at the hand that is there are coloured as fingers closed over it, with a shadow on both sides. No dot was added,
taken away or moved in any of the 38 pictures. From behind they are as they were but for the shaft's spots: there his arm is nearer to us and
hides the shaft. In base frame 8 alone the hand had to be coloured too, to close on the spear and not stop beside it.

`cipac`, `silt-spearman`, `silt-leader`, `shaman`, `druid` and `captain` got the same, but only where the weapon ran behind the arm or beside the
hand. **Where a closed fist lay on it already, the older picture stays**, dot for dot (Daaki's word): fingers drawn over a solid fist only break it
into stripes. So one frame of the captain's is changed (base 6), three of the druid's (6, 11 and 13), nine of Cipac's, eight of the Runner
Leader's, and nearly all blows are the older ones. The Silt Runner's spear and the shaman's staff, each of two plain colours, have grain along the
shaft in every frame. In base frames 12 and 13 the Runner Leader's hand is beside the blade, as it was: that walk swings it above the handle.

A weapon held out to one side makes a picture wider on that side, and both games stand a picture on its middle: a bearer's body jumped
aside in a blow, by up to 7 or 8 dots. The scripts of those in `isles.BEARERS` name the foot point (flag 40h) from `anchors.json`, where
the game stands the body they are drawn on.

`meorty` and `court-guard` are the dead of the ruins' court, with the judge's portrait (`meorty/talk.png`). Both were drawn again on
2026-12-25: the first judge stood stiff in every blow, and the first guard's hands were lost in his armour. Now each is one of the
game's own men in new colours, pixel for pixel, so the folds, the stride and the blows are the game's. The judge is the robed man in
moldy green that goes to brown rot at the hem, with a wrapped head, a thin gold circlet with a red stone (from the front and the side), a dried face and a gold
collar. His staff lies where `npcgear` lays the quarterstaff (980's), in old wood with a gold head and a green stone, but his hand is drawn
for it in every frame. From the front the shaft stands before the sleeve and the palm, and the thumb and fingers cross it. **From behind he
is the other way round**: the staff stays in his left hand, at the picture's left. The forearm goes away from us, so the robe hides the arm, and
only the back of a small hand in the shade lies over the shaft. The head is the same pale linen as in front, wound at a slant with a loose end at the nape, with no gold
band and no dark dots, or the back of it looks like a face. The game's men change hands when they turn their backs,
so his three blows to the north are theirs turned round, with the light put back to the upper left. West is always the east turned round.
The guard is the man in mail with his mail gone to bronze and verdigris, a bronze cap over a skull (the same dome and rim from behind, over a
neck guard), grey arms, the game's dark teal breeches and brown boots. Arms and legs must not share a colour, or they melt together where
they cross in the blows. The green is always on his right shoulder, so it changes the picture's side when he turns. His
sword lies where `npcgear` has the blade of the game's own swordsman of this body, in the dark glass of the obsidian swords the party
carries (`partyweapons.BLADES`): one light line (27; their 28 turns steel grey in the light of noon) with a dark one (17) beside it, 8 to 11 pixels long.
The game's mottled white and grey, made this dark, falls apart into dots. It stays in his left hand as the judge's staff does: at the picture's left from behind, in the far hand in every step to the side, with his
three blows to the north and the first one to the east turned round, and on the floor by that hand when he has fallen.
On his right arm he has the game's round wooden shield, as its own swordsman of this body (394) carries it: its face from the front and the side, its
inner side with the two straps from behind, drawn behind him with his forearm laid to the grip. The bright rim is his own bronze (168), and its
brightest colours are the nearest ones that noon leaves alone. Hit and fallen (combat pictures 9 and 10) are the game's man in a blue shirt (2062, pictures 12 and 13) for the
guard, and for the judge his own standing picture, thrown back with the staff out of his hand, and turned round on the floor with the staff beside him.
The eyes of both glow (193). Colours 30, 31, 52, 216 and 217 are left
out, as midnight turns them bright blue. The portrait takes its bones and its light from the game's two skulls (portraits 72 and 73).
The records are Shattered Lands' 114 and 266 and Wake's 432, and neither has pictures in `wr`: Wake
takes these.

Where a body of the game's own lies under a figure, each pixel takes its light from the same pixel of that body
and its colour from the figure's own cloth, skin or scale. That brings back the game's near-black folds and
hatched scales. The giants swing on Gilad's own redrawn body in every frame, because his original attack
pictures show a thinner man. Most hit and fallen frames follow the game's own
(pictures 2054 to 2100, frames 12 and 13). The rules records are in `dsloader/isles.py` (`BASES` and
`ART_BASES`) and stay as they were: a figure given another base record than its own stops the game on entering the area.

To judge a figure, compare it with the game's own people, not with averages. No outline: the edge of the
body is its own cloth or skin, a step darker at the right and below. The light falls from above and slightly
left, with one highlight to a muscle or fold. Folds are one pixel wide. Near-white is kept for steel, bone
and hair.

The new art templates supply no encounter stats. The five new figures
use editor record templates 55 (captain), 78 (heir), 84 (shaman and
young) and 284 (relic trader). Use the existing captain and son
portraits for the captain and heir. The shaman and relic trader have
their own 32 × 32 faces.

For spice, relic and silk stalls, frame zero shows the goods and
frame one draws the shutter. The `-shut` entries also let you preview
the closed picture in the editor. For `glyph-door`, `hold-bars` and `crawl-seal`
the order is closed then open. Use `glyph-open`, `hold-open` or `crawl-open` to
preview the far side. Opening a passage also requires an accessible
square. The [handoff](../../areas/sl/README.md#handoff-squares) lists them.

`tent`, `lodge`, `reed-hut`, `shaman-hut` and the stalls carry the shade
they throw south-east in their pictures, so skip them under **Shadows**.
The shade takes the map's own colours on 36 and 16 and stays off maps
built from any other source. The Druid's hut and the giants' huts have no drawn
shade. On 25 and 37 theirs is painted on the ground, so paint it again
under **Shadows** if you move them.

Stand loose plants, stones and bones in clumps beside walls and cliffs, clear
of the wall's own picture. Shattered Lands' maps hardly ever let one overlap.

## Scenery for the outer isles

Use the first name for scenery that changes in play. Its first picture
is frame 0 and its second picture is frame 1. The second name places the
fixed second picture. Opening a passage also needs a grid change.

| Frame 0 | Frame 1 |
| --- | --- |
| `bramble-gate` | `bramble-gate-open` |
| `signal-pyre` | `lit-signal-pyre` |
| `halfling-bloom` | `halfling-bloom-cut` |
| `curse-door` | `curse-door-open` |
| `device-stand` | `device-stand-empty` |
| `mirror-door` | `mirror-door-clear` |

The spring uses the single picture `spring-fountain`. The figure names
are `wood-golem` and `silt-spawn`. In Wake a picture doesn't change in play: place the frame you want.

## The skimmer

Shattered Lands only. Under way, for [the crossing](../../DEVELOPMENT-AREAS.md#the-skimmers-crossing), it is
`skimmer-stern`, `-bow`, `-rail`, `-aft`, `-fore`, `-sail`, `-wheel` and `-dust` round a deck of market tiles 262 to 277.
The silt is `silt`, `silt-edge` and `silt-plain`, placed by the names in `islesart.SILT` (`-far` at the end stands
north of the craft).

At rest it is the `skimmer-parked-` pieces, in colours every map has, with `skimmer-plank` for a board to the shore.

## Papan in the arena's box

Shattered Lands only. The game's picture of the box (object 1203 of area 42, picture 1860, 64 by 63, one frame) is the balcony, a
dragon's head and the old Announcer in one. `papan-box` is Draj's new announcer alone, 24 by 24, laid over him: place it 15 pixels
east and one south of 1203, on a map made from area 42. She covers him to the pixel, is cut by the rim where he is (the last two
rows hold only the fingers of her two hands) and comes out in front of the balcony. Where he stood and she doesn't, the picture holds the box's own black and its dark red (80), a
colour only that palette has; all her own are the same on every map. It blocks no square and has no Wake version. Her talk face is `papan`.

**Both of them move**, in DOSBox too, as the crowd beside them does (`dsloader/arenabox.py`). The chunk here has one frame, and so has the
game's box. The Loader makes the rest: the chest rises a dot, the face turns to one side and the other by way of a half-turned one, and the Announcer
lifts his hand. The turned faces are drawn dot by dot (`FACES`, `PAPAN_FACES`): the far eye and cheek narrow away, the nose comes to the
edge, and hair or hood fills the near side. A head only moved a dot aside, the first try, did not look turned (Daaki, 2026-12-30).
His frames are the whole box each (2.8 KB, 28 KB for the ten), since the game draws one picture for it, and the stone in them never changes.
He goes on moving under Papan, so every frame of hers covers wherever he ever is (`COVER`; `tests/test_arenabox.py` holds the two
together): after a change of his poses, make `COVERS` again. Both play from slot 0, round and round.
A saved game keeps a thing's flags and its step, so one saved while the box had no script has it at rest on step 255 for good.
`idle.Waker` begins it, within a second of the load.

Both were drawn again on 2026-12-25. In the box she has the old Announcer's measures: a small head, the body cut by the rim, light
from the upper left and cloth in narrow folds from light to nearly black. She leans on the rail with both hands. Each arm is two
straight pieces with the elbow out at the waist's height, 13 or 14 pixels from shoulder to hand, in a sleeve that ends in a yellow
hem at the elbow. (A hand raised to the mouth came out as a tube, then as a curve with no elbow; one arm stretched along the rail
looked like a raised knee in a tub, since the box has that shape, and a bare shoulder made it more of a tub.) Her eyes are the game's:
no dots, but a line of brown shade across the face, lighter over the nose, and lit cheeks right below it. Her mouth is three warm
pixels.

The portrait was modelled in three dimensions, lit from the upper left, brought down to 32 by 32 in the game's portrait colours, and
its eyes, nose, mouth and hair finished by hand. Both pupils look the same way with a white of the same shade on each side, and the
smile has the measure of the game's own (portraits 56, 52 and 49): narrower than the eyes, one row of teeth between two red lips,
the corners turned up. In both she has the same things: a turquoise headcloth with a yellow edge that falls behind her left cheek,
gold hoops and a wrap with a yellow edge.

## The crowd in Draj's arena

Shattered Lands only, on a map made from area 42. Two groups of seven people of Draj, `crowd-rail-1` and `-2`, for the gallery on both
sides of the box: four lean on the rail and three stand behind them, a little darker, with a shade on the wall. All are human, as Draj's
people in the mod are, and nobody wears more than one feather, since more are for the city's warriors (*Veiled Alliance*, p. 40).

They are the game's own townsfolk (men, women, a tunic, a vest, robes, a cap, a cape), pixel for pixel in new colours of that map's, cut
off at the rail with both hands on it. An arm in the air is each body's own, from its cheer. Each strip has eight frames. In the first
two the group is at rest, breathing or with a head turned. In the next three one of them pumps a fist, and in the last three another
does. `islesart.CROWD_ROUND` has the order and how long each frame stands, and `islesart.CROWD` an anchor of its own for each: place
it on the middle of a square. They block no square. A layout brings them in and sends them home with
[`show` and `hide`](../../DEVELOPMENT-AREAS.md#a-crowd).

Keep such strips small. The game holds 60,000 bytes of pictures at a time for a view, and the wall, the box and the figures at the
gate take most of it. These two take 30 KB.

## Landscape additions

The earlier numbers 1–20 keep their original pictures. In the druid,
giants and ruins banks, 21–24 are silt and 25–38 join it to solid
ground. The isles have two boulder rims per shape. The ruins have
wind-scoured paving instead. For a low beach use 39–52. Ground fills
are 53–56, earth transitions 57–70 and earth fills 71–74.
For each transition add the occupied corners (NW 1, NE 2, SW 4, SE 8)
to the number just before its range.

For a two-square hedge, fill both rows with druid 75 plus the adjacent
hedges (north 1, east 2, south 4, west 8). The open south side has
exposed roots. Giants and ruins 75–90 are masonry. Stairs, pillar
quarters and deep rock use 91–94, 95–98 and 99–102 (maze 21–24,
25–28 and 29–32). The quarters go left to right, top row first.

For a hedge that grew by itself, stand `thicket-1` to `thicket-6`, `wide-thicket-1`
to `wide-thicket-4` and `low-thicket-1` to `low-thicket-3` close together, each over
the next, and block the squares under them (grid 192, which also stops the view).
The Druid's maze is made that way.

`chief-hut`, `squat-hut` and `fallen-hut` are the giants' three homes, in the basalt and earth
colours of the lava maps (source areas 6 and 27). On another Shattered Lands palette their colours are wrong.

`blackwash` is the sinkhole in the silt by the tribe's village, in the silt's greys (a map from area 7). It lies flat, blocks
nothing and hangs from the middle of a square at its north edge. A script sets it down with `show`.

`fallen-column`, `fallen-shaft` and `fallen-drum` lie beside Shattered Lands' own standing
columns (scenery 10158 and 10165) and take their greys. They block the squares under them.
On a map from area 6 they match: their shade is drawn for its dark paving, and `fallen-column-earth`,
`fallen-shaft-earth` and `fallen-drum-earth` are the same three with shade for its red earth.
`broken-column` is the older, blue one.

The walls of the curse ruins are the game's own, from area 31, recast in black stone, and those of
the fear maze are area 28's in slate: see [`recast`](../../DEVELOPMENT-AREAS.md#what-the-layout-records).

`mirror-door` is black glass between stone posts, drawn for a doorway three squares wide in those walls. Its
clear picture shows the floor and the party through it.
`carved-eye` and `claw-marks` go on the face of a dungeon wall, `wall-crack` stands at its foot, and
`floor-mask` lies on the floor. None of them blocks a square. Their colours are for a map from area 6.

Use `tomb` as the switch and `tomb-open` for a fixed open picture.
Only `ember-vent` emits light. `halfling-bloom` is supplied
as a separate inventory picture in items/sl. `heir-well`, `survivor-well`, `chief-giant` and Draj's seven
people are separate standing figures. These art entries grant no new powers.
