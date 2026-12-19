# Figure equipment • review draft

## Review the revised attacks

- [Kraxis, Chahl and Kurzak](five/sl-command.gif) and [the Draxans and Tyrian Soldier](five/wake-company.gif). Watch the feet through the second strike and the elbow on the way back to guard. The [short Wake loop](five/wake-rear.gif) uses the same seven rear frames.
- [Wyvern Master, Krikor and Templars](sl-shields.gif), [Garyn, the Slaver Guard and the commanders](sl-weapons.gif), [2427](wake-draxans.gif) and [polearms](wake-polearms.gif). Compare the hand on the haft with the smaller view at game size.
- [All 14 player bodies](paired/README.md), [four dressed comparisons in all three directions](paired/outfits/sample.gif) and [the profile trial](party/dual.gif). The middle column holds guard while the longer attack finishes.

Each pair shows the source on the left and the proposal on the right. The 3× view enlarges the same pixels shown at 1×. The [Shattered Lands](sl-line.png) and [Wake](wake-line.png) lineups use their own floor tiles.

The [offline generator and rebuild instructions](https://github.com/daaki85/darksun-obsidian-edition/tree/576f3ac6d9715bad0dcc5af4122bcba76b123101/tools/figure_gear) are on a separate branch. The generator uses the original review drawings at f03ec825 as inputs. The two runs produced identical files for all 255 stills and 34 loops. The reach check covers the new NPC poses in 41 equipment studies. Party redraws use each body’s resting arm measurements. These checks cover the drawn joints, so a hand hidden by clothing or a weapon still needs a visual check.

## Before import

These are drawing trials. No sheets are imported. Keep this draft out of the release branch. After Daaki chooses a figure, prepare a separate change with only the selected frames or documentation crops.

- Check the main weapon in the figure's right hand and the shield or second weapon on the left. In the front guard the right hand appears on screen left. In the rear guard it appears on screen right. Make an eight-facing sheet for each selection, including the engine's mirrored views. The three source views here cannot establish how every mirror will play.
- At 160 ms per step, five poses take 800 ms versus 480 ms for three poses, before the guard pause. The first-round comparisons use 180 ms per step. These are review speeds.
- Shattered Lands shares script 2. Give a longer attack its own script number. Check available picture memory, script space, hit registration, impact sounds and the timing of the return to guard in both games. Recheck costume masks on the extra frames.

## Open questions

- Guard 281 points to BMP 1218, a doorway. Which combat picture belongs to this record?
- The Shattered Lands inventory pass found 13 shield carriers. The original survey counted 15. Which two records account for the difference?

## Five-pose attacks and party weapons

[All 20 dual attacks](five/README.md) · [All 14 party figures](party/README.md) · [Party off-hand trial](party/dual.gif)

Compare [Kraxis and Chahl](five/sl-command.gif) with [the Draxan and Tyrian Soldier](five/wake-company.gif).
The extra beat between blows makes the second hand easier to follow in profile.
From behind, follow the right elbow through the first strike, then the left hand past the shoulder.
The arms pass behind the back as they reach forward. At 160 ms per pose, the longer attack takes
800 ms against 480 ms for the original, before the guard pause. These are offline review timings.
The existing three-pose sheets below remain available for comparison.

## Comparing the three-pose strikes

[Rear axe edges on 980, 246 and 2427](axe-edges.gif) ·
[Two weapons on 2414, 2427 and 2421](wake-dual.gif) ·
[Garyn, Kraxis and Chahl](sl-swing.gif) · [Draxans 2427 and 2428](wake-swing.gif)

These loops show the source, the [previous draft](https://github.com/daaki85/darksun-obsidian-edition/tree/f03ec8256463dd434a3b4760fc4e0b488d9161de/reports/figure-gear)
and this revision together at 3×. The small figure at left shows the revision
at 1×. Each attack plays once per direction in these loops. The columns use the same frame order and 180 ms interval. The stills and loops centre the figures on the floor for comparison. The original column for
Wake shows the mod’s redraws.

**Recovery.** The rear axe wind-up starts outside the helmet. The haft comes down on the same side. Garyn raises the staff above the hood and carries its upper end behind the shoulder in profile.

**Off hand.** In profile, the second hand waits above and behind the lead grip. In front, the second hand reaches across the chest while the first drops toward the hip. From behind, the torso hides part of the weapon as the elbow comes forward. The shorter sequence still has only one step to return from the second cut to guard.

### Could the off hand have more time?

The three-pose comparisons keep the source attack counts.
A separate in-memory format check tried two additional drawings in the side
attack of Shattered Lands 563 and Wake 2414 and 2427. The test used copies of
two existing poses as placeholders. The picture banks encoded and decoded
with 11, 20 and 15 combat frames respectively. A new six-step sequence fit
at the end of each SCMD, with only the side attack entry redirected.
The other entries still pointed to their original steps.

Shattered Lands uses a shared script for these figures, so a longer attack
would need its own script number to leave other figures alone. Wake uses
the picture’s own script. The new [five-pose studies](five/README.md) draw both extra poses. In-game timing, sound,
hit registration and picture memory still need checking. No test scripts
or altered banks are included.

### First player weapon samples

[Shattered Lands](sl-party-study.png) · [Wake of the Ravager](wake-party-study.png)

These small studies compare the current party weapon renderer with a
brighter metal edge, a darker haft and a clearer head or point. Both sides
use the same grips and angles. The sample uses the human man (2095) and
mul (2093), without a class outfit, in combat frames 5, 7 and 2. The small
views are 1× and the large views are 3×. Both games use
`spritegear.armed`. Wake maps the Shattered Lands party colours through
`ravdress.Colours`. The [expanded studies](party/README.md) cover materials, magic glints and the other bodies.

## First-round motion review

[Wyvern Master, Krikor and two Templars](sl-shields.gif) ·
[Garyn, Slaver Guard, Kraxis and Chahl](sl-weapons.gif) ·
[Draxan 2427](wake-draxans.gif) ·
[Draxan 2428 with two-handed weapons](wake-polearms.gif) ·
[Draxans 2412, 2414, 3963 and 3964](wake-company.gif)

The walk and combat loops put the original on the left and the proposal on the right. Each pair
runs through the same script steps with the same anchor. I held the floor still
and used 180 ms per step so the grips are easy to compare. The game moves the
figure across the floor and determines the actual speed. The still strips for
[Shattered Lands](sl-motion.png) and [Wake](wake-motion.png) put the originals
above the proposals at game size.

| Comparison | What to look for at 1× |
|---|---|
| Wyvern Master and Templars | The shield sits on the left forearm. Its edge shows behind the body in profile. The wood and leather read most clearly facing forward. |
| Krikor and Slaver Guard | The mace has a dark rim, bright studs and a longer visible shaft. The axe has a single cutting edge. Both follow the hand through the strike. |
| Garyn | The hands keep their order along the staff. Watch the lower hand guide the side strike. The rear grip disappears behind the cloak for part of the walk. |
| Kraxis and Chahl | The right hand leads the cut. The left follows as the right arm draws back. Both weapons should stay visible beyond the shoulder in profile. |
| Draxan 2427 | The front swing starts from the raised hand on screen left and finishes across the body. The return to guard is still quick. |
| Draxan 2428 | Both hands turn the long shaft. Check the lower end of the lotulis as the lead hand rises. The wider view keeps both tips on screen. |

**Correction to the first draft.** The first-round Shattered Lands objects
select script 2 at OJFF +0Eh. Its steps with flag 20h use the next BMP.
For Kraxis this means BMP 563 for walking and BMP 564 for combat.
The first draft missed that second bank. Scripts 74 and 139 instead keep
the Hermit and Tari moves in the same BMP. Wake uses the redraws’ own SCMD
and CBMP. Draxan 2427’s side attack starts with BMP 3, uses CBMP 6 and 7,
then returns to BMP 2. Frame numbers here start at zero.

## Shattered Lands

[First comparisons](sl.png) · [78 studies with every frame](sl.md) · [Object records](sl-records.md)

![Wyvern Master, Krikor, Templar, Garyn, Slaver Guard, Kraxis and Chahl](sl-line.png)

- [Kraxis](sl-563-dragonsbane-great-axe.png) and [Chahl](sl-563-long-sword-long-sword.png)
  share picture 563. [PR #1118](https://github.com/daaki85/darksun-obsidian-edition/pull/1118) gives object 271 Dragonsbane +4 in the right hand and the Great Axe +3 in the left when the revised commander spawns.
  Chahl has two long swords. Reserve his number for him.
- Wyvern Master 5 has **two** long swords and a Wyvern Hook as well as the bow and
  wooden shield. Krikor 16 has a mace. Visitors 207 and 211 share his axe picture.
  Uskuye 75 carries two long swords. Lt. Kwerin 113 and Warrior 93 carry one each.
- The gifts change which weapon wins the hand slot. Arant 22 takes Greenbright +2
  (short sword), Troop Leader 18 takes Linebreaker +2 (polearm), Uzoma 196 takes
  Emberlash +1 (cahulaks). Slaver Guard 123 has an axe, 128 a sword and clone 2623
  a trikal +1. Father Garyn 112 needs the staff while Elite Guard 272 keeps a sword.
- For 980, the Hot Springs Templar 34 has the Searing Blade and Drake Shield,
  37 has Bloodwrath and leather, 131 has **Glasshewer +2 and wood** as well as two
  maces. 321 carries a lotulis. The mace and shield version is an alternate.
- I count **13 creature records with shield types** in this data set. Six carry
  type 4 leather, five type 16 wood, one type 34 drake leather and one type 141
  metal (Guardian 216). A carried shield can stay in the pack. Elven Leader 124
  prefers a gythka +2. His sword and shield are shown as an alternate. Champion
  2661 has a special hand assignment in champions.py. The shield on the warrens
  skeleton is on a scenery object. I could not reproduce the count of 15.
- Mikquetzl 10 has a quarterstaff, but the ordinary hand plan favours
  Chameleon Gloves. His staff study shows the carried alternative.
- A cloak can hide a grip in the rear view. Check the elbow as well as the weapon tip.

## Wake of the Ravager

[First comparisons](wake.png) · [95 studies with every frame](wake.md) · [Object records](wake-records.md) · [Additional Wake gifts](wake-gifts.md)

![Mace, long sword and axe for 2427](wake-line.png)

- 2427 pairs mace 200, sword 201, axe 202 and cahulaks 203 with one set of fists.
  Draxan 210 has the +2 sword and +1 shield. **Templar 519** also uses 2427,
  with mace +1 and shield. 2428 includes the lotulis, polearm, trikal and double spear.
  Additional Draxans use 2414, 3963 and 3964. Tyrian Soldier 136 has two axes.
- The separate gift pass changes 18 packs. Senturnis 464 gains a leather shield +3.
  Draxan 202 gains a short sword +2 alongside the axe, 209 gains a polearm +2
  and 201 has short swords and a great axe as alternatives.
- Ptar 139 shares Beasthead Giant 914 but has a Beast club +2 and shield +1.
  Giants 451 and 522 carry rocks. The skeleton blades match their longswords well.
  Tantris 438 and Solurnis 436 need cahulaks +3 and a Staff of Paralysis +2.
  Prisoner 93 and Jumper 101 have swords but no OJFF to assign here.
- The records include named swords such as El's Drinker on El 6 and Life Stealer
  on Raenika 496. Searching for the word “sword” would miss them.

## How to read the check

I checked the supplied summary. The linked tables returned HTTP 403 and the named
scratch files and PNGs were absent from this checkout. I read OJFF +0Ch for each
object separately, including clones. I decoded the frame sets and compared contact
sheets with RDFF items. The record lists include named templates whose combat
availability is uncertain. They do not establish every possible encounter.
Stock sellers are excluded. A repeated weapon in a pack is evidence of quantity,
not proof that a particular AI uses both.

Shattered Lands uses SEGOBJEX with worldgear.data_chunks enabled, GPLDATA NAME
and names.NAMES, the item type flags and the ordinary people.plan order. The floor
is RGN03 tile 86. Wake uses doccreatures.rav_mod_chunks and only picture keys in
the redraw archive. A dash in the frame columns means no corresponding redraw was
used. The BMP frames precede CBMP. The names come from RESOURCE TEXT 1000,
one-based, with type, name and plus at 0Ah, 14h and 16h. The floor and map palette
come from RGN032, tile 69. For Wake I used leather for type 91 and wood for
type 92, as in the [item list](../../obsidian-edition/ITEMS-RAVAGER.md#shields-and-gloves-in-the-sequel).

I compared the source and proposed poses at game size on the two floors.
The 78 and 95 sheets include alternatives and reference loadouts. They cover
2,007 and 3,022 frame pairs respectively. Bow poses retain their original pixels.
The first-round figures keep the source body orientation. Their arms, wrists
and grips were redrawn around the original foot positions. The catalogue also contains earlier equipment alternatives. Verify any selection against the eight engine facings before use.

The first-round loops are review renders. No pictures have been installed
or played in the Loader. The remaining studies use shared poses where the
figures have the same build. The hardest grips to judge are the giant’s
throw, the yuan-ti’s turn and the second hand behind a cape. Treat those
as proposals pending review.
