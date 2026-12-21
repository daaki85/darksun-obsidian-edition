# Grey Isles, the bend and Arrowbane

I used three disposable copies of SL in DOSBox. Each uses pens-after-arena
with active levels set to 8 in the scratch slot. A test step in the pens
leads to the approach. Autosave and quick save are off. No saved changes
to the original party. I kept the arena equipment, HP, XP and spells.

## Ordinary weapons at the bend

Started at (56,53) in 22. The two private creature records, camp
sling and script hooks were present. All scripts decoded. The
merged DSCLOG.EXE matched a fresh assembly. buildcheck.py reported
the known label_put difference and the larger item tables. Both
tables in memory matched the fight build. The two tunnel runs
preceded the change of locker reward. The map 22 fight and talk
didn't change when I switched rewards.

Walked through (61,59) to (63,59). Word 152 went from zero to eight.
foepos.py showed two Wall-Walkers at 27 HP each. I used Tab and
Return with PT_NO_EDIT=1 KEEP_HP=1. The party won initiative.
Gerakis hit AC 3 with a bone long sword, dealing 18 and 17. K'ratchek
finished the other one unarmed. One round, 62 rolled damage, none
taken. Each kill logged a base 1,500 XP before the party split.

Walked on through (77,65) and (88,65) to (93,62). I panned south,
looked at the Watcher at (91,64), chose the lips and clicked the
word Continue. Asked about the Grey Isles, the last sledge and who
lives there. The keeper left another route open and named the
enchanter of the Grey Scale. The warning at (109,32) mentions the
roof. I returned to (61,59) without another fight. Word 152 was 8.

## Giving the hunters a turn

In a fresh copy I passed K'ratchek's and Gerakis's turns at the
same crossing. The first hunter rolled 14, 3 and 13 at THAC0 14
against Cermak's AC 6. The first claw did 7 (2d6), the second
missed and the bite did 5 (2d4). Cermak went from 20 HP to 8.
The other hunter hit Gerakis for 9, 4 and 4 with 2d6, 2d6 and 2d4.
The party fought normally after the passes. K'ratchek killed both.
Three rounds, 56 damage dealt and 41 taken. Both tests used the
same party. Initiative and how quickly the hunters close matter.

## From the camp to the skimmer

From (37,71) on 19 I used the crate at (34,70). Gerakis got Windlash
+1, the Hooded Lantern and the Skimmer Key. I followed the northern
track via (43,35), (88,35) and (122,56), crossed to 1 at (126,56)
and headed for (56,50). I panned south to use the locker
at (56,53) in the final build. Gerakis found Arrowbane. I put it on
his head. effects.py showed Prot Missile (28) on Gerakis, and his
AC stayed at 5. I put it back in his pack. The effect disappeared
and his AC was still 5.

The build check found the locker reward in the new script and
compared its record to the one removed from Kel. Kel kept his Veiled
Robe and Amulet of Magic Resistance.
The automated test covers both new-items settings and removal of
the campaign. See the [ledger](../../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).

Check area on 22 reported 31 / 276 records, 212 / 1,250 draw rows,
43 / 300 pictures and 111,095 / 741,376 bytes. No findings.
No new water sources. I kept no saves.

## Earliest route, checked separately

I checked the owner's SL walkthrough, sections 3.2–3.5 and 3.8–3.11,
and the game's map scripts and blocking grids. This was a route
check. The level 8 replays above used the two local approaches.

* Leave the pens through the grate. Go through the sewers to the
  Fields. Dagolar's tunnels are optional.
* Break the guarded bone wall in the southeast of the Fields. MAS 38
  at A5h calls GPL 60 at FB9h. The move at FF8h enters Wagon Train
  at (2,71). This skips White Sands and Teaquetzl.
* Head north three times. GPL 80 at 171h, 115h and 3CCh connects
  Wagon Train (8), Red Sands Plateau (7), Sand Oasis (18) and the
  Elven Slavers (20). The walkable ground connects each arrival to
  the next exit.
* From (37,94) in 20 the party can reach (126,40) without going
  north of row 40 or crossing any of the three stock local walk
  triggers. It needn't resolve the elven leader's dispute first.

There is no level check on the new route. The same party in the
sewers-entry and sewers-worshipper fixtures has class levels 5/4,
5/5, 5/5 and 5/5. The actual level on arrival depends on the route,
encounters and classes. The camp and locker are both before the
compulsory fight.
