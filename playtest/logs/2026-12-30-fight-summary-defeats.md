# The summary of a lost fight, and fallen allies (2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080, quick saves and autosaves off. Members were put to 1 HP and their turns passed to lose a fight. A
script wrote down every change of the game's flags and the party's statuses.

What the games do as the last member falls:

| Moment | What changes |
| --- | --- |
| at once to 0.2 s later | the flag for a lost fight goes up (Shattered Lands' word DS:116Ah, the sequel's byte DS:13FBh); everybody Out Cold is Okay with 1 HP |
| the same moment | the defeat window opens. The fight flags stay up while it is open |
| 1 to 3 s after a click | the fight flags go down, then the lost flag; the clock is 0 on the main menu |

| Lost fight | Before | With the fix |
| --- | --- | --- |
| Shattered Lands, all three Out Cold, window open 8 s | no summary | "Fight lost", 0.6 to 1.1 s after the fall |
| Shattered Lands, window closed at once | not played | "Fight lost" |
| Wake, everybody dead, window open 8 s | "Fight lost" | not played again |
| Wake, one Out Cold, window closed at once | not played | "Fight lost" |

So the time the window was open was not the cause. Being Out Cold was. "Fight over" for a defeat was not seen here; by the code it is the same
fault, with the fight flags down two seconds before the main menu's clock is read.

| Fight with a summoned elemental that fell | Dead | The summary |
| --- | --- | --- |
| Shattered Lands, the sand howlers | 6 howlers, the elemental | 6 kills |
| Wake, Garzak's betrayal | 2 psurlons, Garzak, the elemental | 3 kills |

- Sides: Shattered Lands' party and its summons are 1, foes 2, bystanders 4. In Wake the party is 0, its summons 4, foes 7 to 11, townspeople 1.
- Butler himself was not played.
- A caster learns Conjure Elemental (59) for a test with `spellsetup.py M=11 hp=150 59`. In Wake set bit 59 of the member's known spells (3F3DCh +
  15 a member) and give slots with `ravmem.py wslots=M:5:3`.
- With a level gained in the fight, the summary waits until the spell choice is closed.
