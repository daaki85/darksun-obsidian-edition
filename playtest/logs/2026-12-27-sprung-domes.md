# The Gem Fields' false domes, once sprung (2026-12-27)

Branch `claude/sprung-domes`. Dark Sun Recompiled at 2da4f73, 1920x1080, a playtester's save beside each dome (region 6,
(17, 52) and (65, 72)). Test edits, never saved after: a pick put in a pack (`giveobj.py 0 1381`), the ambush ended with
`killfoes.py` in two of the runs, and in Wake the party moved with `startat.py` and two thief checks made to succeed.

**The game's own way** (the mod before the domes were touched, 3ecfffd72, the same script there as in the game as sold):
the cord pulled, then an attack on the dome during the ambush. The trap's menu came again, and the cord snapped a
second time.

**Why a change doesn't stay**, measured by copying each step into saved numbers and watching the dome's record:

| Moment in GPL 164 | The dome's kind |
|---|---|
| Set to -2025 before the thri-kreen are made (1784) | -2025, and still so after the first is made |
| N39 and N40 after the first is made | -215: they name the new thri-kreen, no longer the dome |
| The dome looked up by kind (41h) at the script's end (1899) | none found |
| About a hundredth of a second later | the area's things are loaded again, in new places, and the dome is -2028 |

**With the mend**

| Step | Seen |
|---|---|
| Cord pulled (east dome), attack and look during the ambush | the ordinary dome's words, no menu; number 51 has 16384 |
| The fight won by Computer Control | the dome still ordinary |
| Cord snapped while disarming (west dome), look and attack in the ambush | "A lava dome which is unblemished, and quite large.", "The dome is unhurt."; number 51 has 8192 |
| Cord pulled, ambush over, the pick used as the first touch | "The lava bubble breaks open easily, revealing a gem.", no XP |
| A good disarm, then attack and look | 500 XP, once; ordinary after |
| The west dome marked, the east one attacked | its trap's menu, as it should |

Not played: a save made between the cord and the next touch (the mark is in a number every save keeps), and DOSBox.

**Wake of the Ravager** has no such reward to take twice. Every find and disarm check in its scripts was read; the sewer
grates (region 67) are the ones that pay. Played on the grates by (20, 58): disarming one gives 1,000 XP and its menu then
has no "Check for traps."; one that sprung says "The trap has already been sprung." Both the same after coming back to the
area.

**Tool trap**: `killfoes.py` is for Shattered Lands. In Wake it writes over other memory without a word: start again after it.
