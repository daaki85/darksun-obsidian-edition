# The party's weapons in the hand, in both games

**Under test**: branch `claude/party-weapon-art`: every weapon a party member holds is laid into the figure from
`party-weapons.txt`, drawings lifted from the games' own armed people, and a one-handed weapon stays in the hand while
walking (it hung at the hip before). The build before is `obsidian-edition` at 95343213. The dice log, the Loader's part
that dresses the figures, ran in every step. Nothing was saved after an edit.

To dress a member (a script made the same edits here): `carried.py` for the item's number, `setitem.py ITEM TYPE`,
`itemplus.py ITEM PLUS`, and `itemedit.py MEMBER SLOT slot=60` to hide the other hand's piece. The figure changes a
second or two later, with no inventory opened.

## Shattered Lands (DOSBox, 320x240)

| Step | Seen |
|---|---|
| `pens-after-arena`, a save made with the old, narrower pictures | The four stand where they stood; none jumps on the first step |
| The same walk (down, right, up, left) filmed with each build and laid side by side | The two films stay in step to the last frame: the wider pictures don't slow the walk |
| Long sword +2, great axe, quarterstaff, gythka, two weapons, walking every way | In the hand in every direction, the other fist empty or with the second weapon; behind the body where the arm is |
| The Searing Blade; a sword and a staff +2 | Fire colors along the blade; a few blue glints, the handle plain wood |
| The inventory, the USE screen and the Effects tab | The small figures are whole, head to feet |
| `fountain-user`'s ambush: great sword +3, staff +2, axe +1 with a shield, two short blades | Each blow follows the arm, the shield on the other one; the poses after it show the weapon again |
| A bow shot, a sling shot | The hand weapon goes away while the missile is drawn and shot, and comes back |
| A hidden thief, the selected member | The see-through figure and the selection ring's outline take the weapon in |

## Wake of the Ravager (DOSBox, 640x480)

| Step | Seen |
|---|---|
| `ravager-after-ambush`, the same walk with each build | In step; the thri-kreen carries her gythka (a short bone stick before), the swords can be seen on the street's dark stones |
| A new game: the talk with Sheila ("3", Return), then the Draxans' ambush | The four stand in their right squares; swords, the great axe and the gythka strike in the hand |
| The thri-kreen's gythka | Its two blades have their green glints |

A great sword, a long sword and a short sword had a loose pixel or two past the point in one side blow. They showed as a
forked tip on Tyr's dark stones and not on the arena's sand, so they were taken out: **judge a weapon on both games'
floors**.

## Whole blows on film

After a review of the pictures the half-giants' and the thri-kreen's swords became solid blades, bone got its dark
edge, and the cahulaks hang low while walking. Blows filmed again with those, from the stance before to the one after:

| Game | Blows | Seen |
|---|---|---|
| Shattered Lands, the arena | Long sword, bone short sword, great axe; Gerakis's great sword toward, away and to the side; the thri-kreen's gythka toward and away | The weapon stays in the fist in each picture, the great sword one solid blade |
| Wake of the Ravager, the opening ambush | Short sword, long sword, great axe; Gerakis's two swords and the gythka, toward and away | The same; the bone blade can be told from the stones and from the sand |

To film a chosen blow: hold the foes (`foeset.py N hp=900 eff=34`; in the sequel their hit points and squares written
again every quarter second), put each member beside a foe on the side the blow is to face, give the turn to Computer
Control, and note the frame number of each member's thing (SL DS:6694h + 32 a thing, +11h; the sequel DS:67BBh + 37,
+12h) with the time, so the film can be cut at the blow. Frames 0-2 strike toward the viewer, 3-5 away, 6-8 to the
side.

## Learned

- **Attach the dice log at the sequel's title menu for a new game** (`RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh`, then
  `ravdice.py`, then `S`). Attached in the middle of the first fight, it left the thri-kreen without her gythka till the
  next change of frame, which looked like a fault of the drawings. The Loader attaches at the menu.
- **A pointer left at the screen's edge scrolls the view** between two films of the same walk and puts them out of step.
  Park it in the middle (`xdotool mousemove`) before the recording starts.
- **`arena-celgor-user`'s bout may not start** when the party walks to the gate a second time. For strikes to film,
  `fountain-user`'s ambush is surer.
- `trailer/rec.sh OUT.mkv SECONDS 640x480` films the sequel's window. A sheet of frames to look at:
  `ffmpeg -i OUT.mkv -vf "fps=1,tile=6x4" -frames:v 1 sheet.png`.
- The spell weapons' item types (28 Shillelagh, 29 Flame Blade, 30 Spiritual Hammer) have no record in SEGOBJEX, so
  `setitem.py` can't put one in a hand; `wornreview.py` draws them.

- **A sword can float and pass a review.** The first film of the walk showed the elf woman's sword a few pixels from her
  hand, side-on, and nobody saw it until the user did. The review pages showed mostly the human man, and on grounds where
  the gray handle could be seen. Look at every race at four times the size or more, on the pens' own ground, and let the
  test count (`test_no_weapon_floats`): of 131,000 finished pictures (every figure, class outfit, cloak, robe, shield,
  armor and weapon) 9,202 had a gap.

## Pictures retaken

- `docs/gear.png` and `docs/magic-glint.gif`, from `pens-after-arena`
  ([recipes](../RESEARCH-PICTURES.md#the-docs-pictures-one-by-one)); the `docs/class-outfits/` pages' weapon motions and
  worn pieces (`weaponmotionreview.py`, `wornreview.py`).
- **Still with the weapon at the hip**, for the next documentation review: the pictures of other subjects in which the
  party happens to stand armed (`default-party-armor.png`, `shadows.png`, `rings.png`, `dust.png`, the combat log's).

## Water

No new area in either game.
