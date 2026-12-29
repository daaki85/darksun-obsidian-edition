# A disguise struck before the talk (2026-12-28)

Dark Sun Recompiled (620c6e3), wide view, Shattered Lands. A level 9 party, brought in with `startat.py`.

Before: the false patriarch and the ruler of the fear maze, struck before their talk, died as old men of 15 hit points
for 65 XP. Their guards stood and watched, and the lantern of darkness was gone. The ruler's court stood still too. Dirssa's layout had the same fault (read, not played before the change).

Now a first blow, a miss too, brings out the true form and the guards.

| Who | Struck | What came |
| --- | --- | --- |
| Ruler | wounded, from 5 squares off and from 2 | ruler and six doppelgangers; won in 10 rounds, 15,000 XP, the ending's lines |
| Ruler | killed by the blow (1 hit point by `hp.py`) | the same; he stands a square to the west |
| Patriarch | killed by the blow (`hp.py`) | patriarch and three guards; won in 3 rounds, the lantern in the body |
| Dirssa | missed | Dirssa and two guards; won in 5 rounds |
| Dirssa | Domination, in a fight with his champion | he unmasks and the charm goes with the disguise; won in 4 rounds, his ring in the body |
| Patriarch | wounded, in a save made in 3.0.2's hall | patriarch and three guards, as in a new visit |
| Dirssa | killed by the blow (`hp.py`) | Dirssa and two guards; the fight not finished |
| False prisoner of the fear maze | before the change | dead as an old man of 15 hit points, 65 XP |
| False prisoner | wounded | "He laughs, and his face runs like wet clay. Then the cell is empty."; no fight, nobody in the cell |
| False prisoner | killed by the blow (the test copy's layout gave him 1 hit point) | the same; the party gets the 65 XP |

The prisoner's slip doesn't set "Caught out": only the talk about the bones thins the ruler's court. The line is the one that talk already had.

Engine: a kill is finished after the script, on the dead one's place in the fight. A true form that took this place,
because the script had removed the body, fell with it. The order of removing and placing made no difference. Left alone, the
game clears the body away itself.

By talk (flag set: `gameflags.py n229=4096`, "Hall called"), the patriarch and his guards still change as before.

Not played: a spell that kills the disguise, DOSBox. Wake has no such map.
