# Draj notices race and class

Under test: branch `claude/draj-race-class-talks` on `claude/joined-2-22-0` (7666c38e): the lines and roads of
[Who notices race and class](../../obsidian-edition/areas/sl/DRAJ.md#who-notices-race-and-class). SL in DOSBox, two games side by side, save
`pens-after-arena` with `gameflags.py 138=1 264=0`; the wide pictures on Dark Sun Recompiled (`claude/joined-0-3-0`). Memory edits only,
nothing saved.

[2026-12-26-draj-race-class-play.py](files/2026-12-26-draj-race-class-play.py) is [the side talks'](2026-12-25-side-talks.md) player with a
race and a class for the leader; [the scenes](files/2026-12-26-draj-race-class-scenes.json) are its input. It writes the race byte and the class
flags of member 0, walks to the person, and checks each line and menu against the layout.

| Who | Played as | What came of it |
|---|---|---|
| Avenue guard | elf, half-giant, mul, thri-kreen | The elf's lie fails and costs 50 ceramic, 20 leaves only the way out; the half-giant is sent back to a regiment |
| Night watch | elf (both roads), half-giant, mul | Each line and menu as the layout has it |
| South pen's guards, by day | mul | CHA check made: the captives go free. Failed (CHA 1): the guards fight |
| Pyramid gate | psionicist | "The House of the Mind sent us.": the party stands inside the pyramid |
| Xicotencatl | preserver | The sign: the party is led into the pyramid |
| Old pens' captive | thief | Lock opened, and lock slipped: below |
| Pehtucl | anybody, the cell empty | He knows that the four are gone |
| Bartender | dwarf, elf, half-elf, half-giant, thri-kreen | A greeting for each |
| Fruit seller, cloak seller, Izel, Kurzak, villa's guard, Papan | elf, thri-kreen, elf, mul, thri-kreen, halfling | A greeting for each |
| Chimali, Cocoton, Tlotipec, Ylakez, the serf | preserver, mul, psionicist, cleric and druid, preserver and druid | The reply for the class, and its answer |

The other races of the same greetings (`tests/test_draj_race_class.py` walks them all) weren't played.

![The guard on the avenue and an elf](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2824151d89465342d450184604afbb9d2edf3e9b/draj-race-class/guard-elf.png)
![The same guard and a half-giant](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2824151d89465342d450184604afbb9d2edf3e9b/draj-race-class/guard-half-giant.png)
![The pyramid gate's guard and a psionicist](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2824151d89465342d450184604afbb9d2edf3e9b/draj-race-class/gate-psionicist.png)

(The leader is the save's own gladiator with another race in memory, so the figure doesn't change.)

## Found and mended

- **A `message` and a `say` between a line and its replies run together.** Ylakez's "There's one next door. Come with me." and the story text of the
  sick man stood in one box under the storyteller's picture, and her question was gone when the replies came up. Tlotipec's cup had the
  same shape. Now the reply carries the `message`, and the next line is the person's: each has a box of its own.

## Learned

- **The captive who speaks on sight** comes before the one with the lock: the scene's `bark` and a `hook` that says Goodbye
  ([bye.py](files/2026-12-26-draj-race-class-bye.py)). A class flag alone gives no thief's skill (0 of 100): `thief.py 0 18` does.
- **A fight called from inside a shut cell waits** until the guards can reach the party: nothing happens at first, and all four fight as soon as the
  party stands in the corridor (60,51). The guard there speaks first and stops the party until `Pens passed` is set.
- Landing squares: the bartender from 22,31; Tlotipec from 53,71; Ylakez from 61,27.
- **Recompiled at 1920x1080**: `click.py`'s relative moves miss there. Click by `xdotool mousemove` in the window: a reply's row N (from 1) is at
  y 826 + 40 x N, x 300; the lips are the Look box's first button. The kit's `loadsave.sh` stopped at the main menu: LOAD SAVED GAME at (163,156) and LOAD at
  (241,103) in the 330x273 window.
