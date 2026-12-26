# Draj's assault on Teaquetzl, after the party turns on the village

Under test: the game's own story, nothing changed. Shattered Lands on Dark Sun Recompiled (`origin/obsidian-edition` a2bb34ae,
recompiled `main` 5c44b8b), first in the small window, then at 1920x1080, from `selling-junk-celgor`. Scripts 173, 175, 176 and
177, which hold the assault, are the original's byte for byte in the mod's copy. `startat.py` put the party in the village.
The question was whether a player ever sees the assault: read from the scripts alone it looked as if none could. One does.

| Step | What was seen |
|---|---|
| In by the gate (`startat.py 0x0B 53 96`), water paid for, one step inside, the guard hit with the attack pointer | "You treacherous blackheart!", then "I'm sorry. It was an accident." or "No! You will regret it. Now die!" |
| The second reply | The guard fights. Flags 265 (hostile), 269 (betrayal) and 270 (battle due) set, number 107 still 0 |
| Cilla's attack takes her a step back toward the gate, in round 1, no memory edit | "Help! The Drajian army has attacked!"; number 107 = 1; 14 Drajian Guards on the map, the villagers but the guards gone |
| The same after the villagers were killed in memory, walking to the gate | "The Drajian army begins swarming over the walls, turning the once peaceful village into a field of death." Seen twice |
| On through the gate | "Waves of city troops block the gate...", and the party stays |
| The eighth Drajian Guard killed (nine at the next look) | The second wave: more of them |
| Number 108 moved to 28, the next one killed | Nine Mountain Stalkers. The low-level party, healed every 12 seconds, lost to them |
| Again, the party healed twice a second and the counts moved on | Stalkers' 14th death: six Guards (object 293). Number 107 up to 4: the last wave, at the gate |
| Number 107 set to 6, the gate | "Do you wish to leave Teaquetzl?", the dust cloud, and the last battle at White Sands |
| A save made after the betrayal, loaded | Nothing starts by loading; the walk to the gate still starts it |
| The same save, the well opened (flag 639 set), down it | "Do you wish to climb down the well?", the dust cloud, the last battle: number 107 went to 6, no assault |

**Why reading alone missed it**: map 11's master script (MAS 11) has a box on row 94, columns 50 to 57, that runs script 177 from
its start at every crossing, not only on arrival. The assault's test (265 set, 107 and 138 clear) passes there.

**Not seen**: "We are overrun! For the love of mercy, help us!" needs flag 265 clear in a call that needs it set. Not played: every
kill of the assault (counts were moved on by hand), a win without healing, Llod's Rod in the hostile village (script 82 refuses it).
Number 107 had to be set to 6 because foes killed in memory still stand on the map for the scripts, which wait for none to be left.

Water: the two wells already listed for Teaquetzl.
