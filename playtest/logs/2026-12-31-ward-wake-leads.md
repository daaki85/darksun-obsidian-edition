# 2026-12-31 Four faults of Wake's from ElWardoLoco's lists, tried in play

**Under test:** four addresses of Wake of the Ravager that ElWardoLoco (Preserver Engine) named, each in the original game, in 3.0.6 and with
the mends (branch `claude/wake-leads-from-ward`), and Shattered Lands for the same fault.

| Lead | Original | 3.0.6 | With the mend |
|---|---|---|---|
| 5D3BAh, a missed magic arrow's power | Real: after a miss with an Arrow of Binding, plain blows of Thy'rokh, Terrannus and Ar'Anda bound the foe, three times | A blow is safe (`plain_arrow`). A sling's stone after the miss still did it: "Draxan's saving throw vs Thorns of Binding from Ar'Anda" | Three hits after misses (Thy'rokh's thrown chatchka twice, Ar'Anda's sling once): the word goes from 189 to 0, no save rolled, nobody bound. An arrow that hits still casts its spell |
| 7350Eh, part of a pile laid down | Real (played in the mod's copy, the bytes are the game's): 1 of 3 red gems fell, 3 stayed, and the pack's list ran on into another member's things | as the original | 1 falls, 2 stay, the list whole |
| 865AAh, foes counted round the wrong spot | Read only | mended since `bless_from_cell`, both games | |
| 86A93h, 86BA5h, an item that absorbs spells | Read only: no item of the game's files or the mod's has that power (138h, 139h) | | |

**Shattered Lands** (6A894h, the same fault): Pehtucl's guavas (GPL 145 at 5EBh, run with `startat.py --run 1405eb0091`).

| Packs | 3.0.6 | With the mend |
|---|---|---|
| The talker's full (12 water pots) | one guava on the ground, its type 52h | the next member gets all four |
| All full | the same | the narrator's line, a click, then four guavas at their feet |
| 5 of 20 arrows laid down (2Fh) | not run | 5 on the ground, 15 in the pack |

A blue gem turned down in Wake's mines (GPL 267 at A76h) falls as itself (956), no longer as a red one (955).

**How:** Tyr's ambush with Gerakis given a bow and 40 arrows of spell 188 in memory, a foe of 70 hit points held at a distance, and the
two sides' AC moved so that the arrows miss and the rest hit.

**The same on Dark Sun Recompiled** (main ebc6ac4 built with the mod at 4b8ef99f, `DS_WIDE=0`, both games):

| Play | Result |
|---|---|
| Wake, throws after a missed arrow | four hits with the word at 189 before them (Thy'rokh twice, Ar'Anda twice): it goes to 0, and every "Thorns of Binding" save in the dice log is from Gerakis's arrows |
| Wake, 1 of 3 red gems laid down; the blue gem | 1 falls, 2 stay, the list whole; the blue one falls blue |
| Shattered Lands, 5 of 20 arrows | 5 on the ground, 15 in the pack |
| Shattered Lands, the guavas | one pack full: the next member gets all four. All full: the line, then four on the ground |

No "no function" line in `dsun.log` in any of them.

**Learned:**
- An Arrow of Binding doesn't pile: one shot uses it up. For a run of shots the test item was type 6 with that power.
- A foe's bowman clears the power on its turn (the ammunition check), so it shows only when no bowman comes between.
- `startat.py --run` can fill a pack: 14 gifts (39h) of a thing that doesn't pile, 30119, stop at 12.
- `scriptfixes.Repair` whose WAS is wrong is left out without a word in play. The game's files in the tests catch it: set `DSUN_GPLDATA`.
- Tyr's ambush on the program: `RAV_MENU=1 ravload_recomp.sh`, S, about 85 s, one click up the street, and the talk opens. Keys go through only with the
  window focused and held a moment (`xdotool keydown`, 0.15 s, `keyup`). The records in memory read right before the opening is over, so don't wait on them.
