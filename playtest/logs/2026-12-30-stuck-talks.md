# Talks with no reply left (2026-12-30)

Under test: `obsidian-edition` 13a9e980 with the Loader's copies of both games, in DOSBox. The question: can a talk menu with every line
off be reached in play? DEVELOPMENT-INTERNALS.md said only the endgame talk out of story order could. Two can. Both are the original
scripts' faults. Both were mended the same day (below).

- **Wake of the Ravager, Asim Drac** (object 469, region 3Bh, the tents; script 57). `ravager-roost`, `startat.py --rav 0x3B 31 26`, Computer
  Control off, the sword on him, then the eye on him on the next party turn and the Talk button: "Please, don't hurt me. I beg mercy!" with three
  replies. "I've got some questions." brings "I'll tell you anything you want to know, just ask!" and WHAT DO YOU SAY? with nothing under it.
  The script loops at 1581 to 1594 on a menu that has no lines at all. Escape, Return, Space, 1, F1, left clicks in both boxes and on the map,
  and a right click did nothing. ![](img/2026-12-30-asim-drac-stuck.png)
- **Shattered Lands, Kalinin** (object 314, region 8, the magera's wagons; script 208 at 2528). `pens-after-arena`, `startat.py 8 48 67 --run
  1600014d013c1600018d091409e000d031` (flags 316 and 9 set to 1, then the script): "Well, the magera are dead -- but so is everybody else. What
  happened here?" and no replies. Escape, Space, Return, 1, F1, F3, Q and clicks did nothing. The branch for both flags (3133 to 3207) never turns on
  its replies (locals 15 and 16), as the branches beside it do. The flags were set by hand here: in play the scripts set them when the party
  strikes the two groups of travellers (script 210 at 579), read in the script and not played. ![](img/2026-12-30-kalinin-stuck.png)

## After the repair

`claude/stuck-talks-repair`, the same saves and steps, DOSBox:

- **Kalinin**: "It was a big battle. I tried to save them." and "I killed them like I'm going to kill you!" stand under his question. The first failed
  its roll ("Liars, pestilence! Scum!") and the talk closed; the second gave "Vile villains! Die!". ![](img/2026-12-30-kalinin-mended.png)
- **Asim Drac**, in the fight: "I've got some questions." brings his questions, more than one page of them. "How did you get so rich?" got its answer
  and the list came back. ![](img/2026-12-30-asim-drac-mended.png)
- **The safety net alone**, `RAV_SKIP=asim_questions`: "just ask!" stays with no reply box, a click closes it, and the fight goes on, Ar'Anda's
  turn and then Gerakis's. Shattered Lands: a line said from a test script, then Kalinin's menu entered with every reply off (script 208 at 3373):
  the line waits, a click closes it, and the next talk works.

**Recompiled, the wide view** (a build of `darksun-recompiled` 2c609e5 with this branch, 1920x1080, both games), no "no function" line in the log:

- Kalinin's two replies stand and the second ends in "Vile villains! Die!". ![](img/2026-12-30-kalinin-mended-wide.png)
- Asim Drac's four questions stand; "Goodbye." gets "Please, any time." and the fight goes on. ![](img/2026-12-30-asim-drac-mended-wide.png)
- The safety net alone, in both games: the line waits with no reply box and a click closes it.

A first build pushed the print command's window after the text, not before: the talk closed, but its last words came up at the start of the next
talk. The unit test had the same mistake in it, and only the play showed it.

How the others were ruled out: a random walk through every script's talk, following calls into other scripts, looked for a menu with every line off.

Learned:

- **Talk to a foe in a fight** (Wake of the Ravager): on a party member's turn two right clicks turn the sword into the eye; a click on the foe
  opens its Look box, and the first of its three buttons (the mouth) talks.
- `ravager-roost` has Computer Control on for all four, and they killed Asim Drac within two turns. Turn it off first (the top-left icon, then each
  portrait's lower small icon) for any test that needs the foe alive.
- Water: none seen in the part of the tents or at the wagons the view showed.
- A control without one script fix in Recompiled: a copy of the mod's `dos` folder with that fix's bytes put back in `GPLDAT2.GFF`, `KEEP_COPIES=1
  RAV_DOS=COPY`. `startat.py` writes its jump into the mod's `dos` folder, so link that `GPLDAT2.GFF` to the copy's while it runs.
