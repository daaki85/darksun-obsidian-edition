# Gear for people who had none, 2026-12-22

Both games in DOSBox, the Loader's patched copies of `claude/bare-npc-gear`. Autosave and quick save off.
Shattered Lands from `arena-celgor-user`, Wake of the Ravager from `ravager-roost`, moved by `startat.py`.

## Shattered Lands

`npcgear.py` after each arrival, and a picture of each:

| Who | Where (area, square) | Held | Worn |
| --- | --- | --- | --- |
| Wild muls, two | the arena's second trip | Bone Cahulaks, no clubs left | |
| Tari, the three gate guards | the high warren, 0x28 | Wooden Club, Bone Axe | Leather Chest Armor |
| Legcrusher | the pens | Bone Polearm | Leather Inixhide +1 |
| Zeefram | 0x2D (62, 94) | Metal Polearm | |
| Mirlon | the pens, 0x29 | Bone Short Sword | Leather Chest Armor |
| Trustee | the pens | Wooden Club | |
| Dinos | the pens | Bone Dagger | |
| Merzol's three gladiators | the pens (106, 53) | two Double Spears, one Trikal | Leather Chest Armor, bone arms |
| Demothi | 0x07 (105, 84) | Bone Short Sword | Leather Chest Armor |
| Rogue Shaman | 0x0F (26, 53) | Metal Galefang +2 | Leather Chest Armor |

Seref (0x1A) stands on the caravan's wagon at (79, 48): Leather Chest Armor, Leather Arm Armor, Bone Polearm +1. A jump there
with the shaman's talk box still open did not show him; close any talk first.
The Trustee walks about the pens, so read his square (`gd.thing_square` of his thing) just before a picture.

The wild muls' fight: THAC0 14, 1d6 less 1 for bone, plus their Strength. A hit on a man-sized member rolls the
tangle save: one made it, K'ratchek failed and lost the next turn. The half-giant Gerakis rolls none. Worked out
for one mul against AC 4: about 1.9 damage a round with the two clubs, 3.15 with the cahulaks.

- Walking from the arena's start to the muls, `stepfight.sh` stuck on the bone fence. Its gap is at x 504.

The Tari's fight (a jump to 0x28 (84, 44), then a click on the guard at (82, 46) with the attack pointer): each guard strikes
with the axe and then the club, every round. THAC0 17, 1 worse for bone, 2 worse in the main hand and 4 in the off hand
for two weapons (DEX 12). Three guards beside the party struck six times in a round and hit once.

- A jump to (80, 48) in 0x28 lands the leader on top of a wall, and no jump or walk leaves it. Reload, and use (84, 44).

Arant (0x04, a jump to (81, 65); his guard's "Halt!" comes up, Goodbye closes it) was played on two builds:

- With PR 1361, which moves Greenbright to the Isles, and his shield taken off with it: Bone Cahulaks +1 in hand, no shield,
  the new figure. In a fight he swings three times a round, twice with the main head and once with the other (THAC0 13, 1 better
  for the weapon, 2 and 4 worse for two heads).
- Without it: Greenbright and his shield in hand, their figure, the cahulaks in his pack.

## Wake of the Ravager

- The Pyramid garden's five defilers carry the bone dagger (item type 126). It is in the pack until a fight starts,
  then in the right hand. Their figures show it standing and walking. In the fights played they cast spells and never
  stabbed, so the stabbing frames were only looked at on a sheet.
- The laboratory's thief guard is made by a script there (GPL 87) that was not played. Her object was written over the
  defilers' in the test copy and she fought in the garden: the bone short sword was in the right hand, and on her figure
  standing and walking. In a second fight, everybody's hit points raised in memory, she struck Gerakis for 4: the sword
  stays in her fist through the whole blow.
- Her figure's fall and bow frames keep the colours of the figure it was made from (blue and purple). Older than this
  change, and left alone.

## The figures drawn again

Every frame of the new figures was looked at enlarged, and these were redrawn: Dinos' dagger (it crossed his face and
sat behind his hand; the final battle's Psionicist had the same fault), the Trustee's club (flat), the short swords (too thin),
the Tari's axe (some poses had no hand on it), Zeefram's polearm (one frame) and the wild muls' cahulaks (blue-grey heads, now bone; two poses had the
heads on the chest). The wild mul's black pixels are the game's own shading of his arms. All were then seen on the ground in both games. The wild
mul's figure was put on the pens' gladiators in the test copy (object 181's picture number set to 290's in
`dos/SEGOBJEX.GFF`). The cahulaks' heads were then drawn once more, four-bladed with a dark line round them, which looked like
stamped icons, and at last in the shape of the game's own steel heads: cream on the lit side, tan, and brown in the gaps and on
the shadow side. Seen on the arena's own sand on the two wild muls, and on Arant. The polearms of Zeefram and Seref were held across the body when standing: now the butt is by the foot
and the hand round the shaft. The Tari's axe head got a dark edge too: without one it was lost on the warren's pale tiles.

Check a new drawing's colours against `spritegear.REGIONAL` first. Browns 80-127 change with the area; 64, 134 and 168 don't.

## The axe, clubs and polearms from the game's own pictures

The axe's dark edge and the straight, flat polearms did not look like the game's figures. Most stock people share one set of
poses (picture 1712's 24 frames are 239's: 0:0, 1:0 to 1:2, 0:1, 1:3 to 1:5, 0:2, 1:6 to 1:8, 0:3 to 0:14), so the weapons now
come from the stock frame of the same pose: the Tari's axe is picture 239's with a bone head, their second club the stock Tari's own,
and the polearms are the staff of 559, 724, 1179 and 1448 (the pixels those four have in common), made longer and given a head.
Zeefram, Seref and Legcrusher hold it on the side the stock staff is held.

Every armed person's carried weapon was then compared with the drawn one, in both games, on the build with PR 1361. Three were wrong: the Troop
Leader (0x21) drew a sword and fights with a quarterstaff, and the Guardian (0x0D) drew nothing and has a gythka, both since their gifts went to the Isles;
in Wake Sureshot has a long sword. The first two were seen in the game on that build, with the Tari, Legcrusher, Zeefram and Seref. The Tari's fight was filmed
at 12 frames a second: the axe's raised swing shows. Not seen: Sureshot (a jump to 0x01 (80, 14) shows the trees and no people); his picture
is two other halflings'.

- `panel.sh hide` before a picture: the combat log hides whoever stands in the lower right of the window.
- `click.py` takes the game's 200 lines: a point read off a 240-line picture is 1.2 times too low.

## Those drawn with a weapon, but carrying none

Daaki's pick, the same evening: each gets the weapon in the drawing. Loaded `arena-celgor-user`, jumped with `startat.py`, read with
`npcgear.py` and looked at each: Karas and nine Gladiators (0x04, 57, 22) hold a Bone Axe, its head drawn in bone; the Druid of the Steaming Waters
(0x21, 89, 34) and Balkazar's image (0x0D, 68, 43) a Wooden Quarterstaff; the Sage (0x07, 69, 28) a Bone Dagger; Mow (0x27, 34, 88) a Wooden
Club. The druid's, the image's and Mow's talks open on arrival, and a jump from an open talk is refused ("did not step"): load the save again
before the next. Not seen in play: Jasmine and the warren chief's daughter (scripts bring them in; the patched copy gives them the dagger
and the club) and, in Wake, Nnamdi. The Troop Leader's even staff waited for #1361, which picks a figure anew for what is left.
`buildcheck.py` said NOT THE BUILD for the item types' and names' sizes only (the helper's code and vectors were right).

## After the item moves (#1361)

Same save and tools. Arant (0x04, 78, 69) has his Cahulaks +1 and bow in hand, his long sword in the pack and no shield, and is drawn with the
cahulaks. The Isles' house captain (`tsalaxa-outpost`, 44, 63) is drawn with Headsman. The other captain stands with the House guards and
didn't show from 87, 74 or 82, 73. Both people talk on arrival: Goodbye is a click on its line in the game's 200 lines (22, 166 for the captain,
22, 182 for Arant). `loadsave.sh` needs up to 80 seconds: a shorter `timeout` leaves the game at its menu. The Announcer's dagger is
checked by a test only, and the captain's swing wasn't seen.

## Even staffs and the Isles' house agent

Same save. The Druid (0x21, 89, 36) and Balkazar's image (0x0D, 68, 45) hold the even staff. The house agent (`merchants-isle`, 74, 46) holds a Bone
Short Sword and a Wooden Bow, wears leather and arrows, AC 5. `pointer.py attack`, then a click at (118, 56), starts his fight; from 79, 44 the
red sign says he is out of reach. Side by side he swings the sword; with `placefoe.py 43` putting him five squares off each turn he shoots the bow.
`figfilm.py check` found the sword frames and the bow's frames 26 (south) and 28 (side) pixel for pixel; 27 (north) played behind a heap of
sacks and only its top was seen. He died and the fight ended as it should. Not seen: Maris, and the one raised swing of the eleven others (the pictures only).

- `figfilm.py record` puts foes at 1 HP after a third of its time, and a foe not in a fight keeps that: load again before the next film.
- A click can hit the party member in front of the target: `underpointer.py X Y` says who is there (the last line wins).

Daaki, on the pictures: the bone blade blends into the sand. His sword is an obsidian one now, the blade in the obsidian long sword icon's greys
(208, 210, 212). Seen on the same square.

## The even staffs in Wake of the Ravager, and Maris

`ravager-roost`, then `startat.py --rav 0x33 51 52`: the Veiled Alliance's rooms, five of the staff people near (objects 164, 167, 169, 170, 172).
The sword pointer (DS:1440h is 4) and a click on the fair-haired one's chest (143, 57) started a fight with them all. Filmed for 45 seconds:
170 (figure 2430) made the raised swing with an even staff, 167 and 169 the side one, as drawn. Maris (Shattered Lands, `startat.py 0x22 26 10`) stands with
his even staff. Not seen: the raised swing of the ten others.

- A click takes the game's 200 lines in Wake too: a point read off a 240-line picture is 1.2 times too low.
- In a map thing's record, bank bit 4 (1Dh) is the combat picture; 39h and 31h are walking. The raised swing is combat frame 1, played only
  toward someone to the south: put the attacker one square (16) north of a member, once, and let the turns run. A place off the 16 grid, or
  a foe moved again every few seconds, leaves the foe's turn hanging.
