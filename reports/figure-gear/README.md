# Figure equipment • review draft

## Review after the grip changes

- [Shattered Lands walk and attacks](sl-shields.gif) and [the lineup at 1× and 3×](sl-line.png). Follow Krikor's raised fist up the handle to the studded head. The Wyvern Master and Templars carry their shields on the opposite arm.
- [Garyn, the Slaver Guard, Kraxis and Chahl](sl-weapons.gif) and [the dual attacks](five/sl-command.gif). The sword starts where the axe was on figure 563. Garyn keeps both hands on the staff.
- [Wake 2427](wake-draxans.gif) and [the Draxan lineup](wake-line.png). Compare the mace, sword and axe against the patterned floor.
- Party axes and great axes in [Shattered Lands](party/sl-detail.png) and [Wake](party/wake-detail.png). The second row shows the filled blades and bright cutting edges.


[Player dual attacks in all three views](paired/README.md) · [Kraxis’s revised rear swing](paired/kraxis.gif)

Daaki chooses what to keep. These sheets have no Loader changes or import data.
Each numbered pair shows the current picture on the left and a study on the right,
first at game size and then at three times that size. The larger views repeat the
same pixels. The lineups put the studies beside their neighbours on the same floor.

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

These loops show the source, the [previous draft](https://github.com/daaki85/darksun-obsidian-edition/tree/05ca5097b841cf0d7b551fa635d1afa147cc7252/reports/figure-gear)
and this revision together at 3×. The small figure at left shows the revision
at 1×. Each attack plays once per direction in these loops. All three columns use the same script
positions, frame order and 180 ms review interval. The original column for
Wake shows the mod’s redraws.

**Recovery.** Watch the axe head after the inward cut. In the previous
draft it stayed out to the left until the figure snapped back to guard.
Now the elbow bends and the haft comes upright in the third pose.
The blade still faces inward. The guard and Templar lift the haft to
clear their heads. Garyn’s row is unchanged in this pass.

**Off hand.** In profile the left hand prepares the second blow near the
shoulder as the right reaches full extension. The right forearm then folds
back to the waist while the left strikes. This shortens the path back to
guard, especially for Chahl’s swords. The heavier weapons still have only
one step to settle after the second hit. These are drawing choices for a
single swing cycle. They do not affect attack rolls. Merzol’s attack drawings
use the corresponding swing poses from the same bank in place of the extra
ready poses in figure 1669.

### Could the off hand have more time?

The comparison pictures keep the source frame counts and animation scripts.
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
| Draxan 2427 | The front swing starts from the raised hand on screen right and finishes across the body. The return to guard is still quick. |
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
  share 563. The records here precede the code change. Object 271 has the Great Axe +3.
  GPL 62 creates Dragonsbane separately. The study adds the sword in his right hand.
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
- The weapon is sometimes hidden during steps. For example, compare 563 frames
  0 and 3. Guard 281 points to 1218, a doorway. I left that one unresolved.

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
and grips were redrawn around the original foot positions. Some other studies
reflect the front swing around the script anchor for a right-hand lead. The game also mirrors directions,
so one picture alone cannot establish handedness in every direction.

The first-round loops are review renders. No pictures have been installed
or played in the Loader. The remaining studies use shared poses where the
figures have the same build. The hardest grips to judge are the giant’s
throw, the yuan-ti’s turn and the second hand behind a cape. Treat those
as proposals pending review.
