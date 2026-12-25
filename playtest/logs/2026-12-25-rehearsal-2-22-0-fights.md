# 2.22.0 rehearsal: the two optional fights (2026-12-25)

Build under test: claude/draj-braxat at 735fd58a (obsidian-edition with #1608 and #1611), played from the worktree /tmp/braxwt with its own kit. DOSBox 0.74.

## Braxat (save war-won-A: Draj after the last battle)

Pictures in /mnt/project-files/release/rehearsal-2026-12-25/fights/ (b-NN).

1. `loadsave.sh war-won-A` (b-00), `startat.py 42 30 12` (a Teaquetzl talk was up: Goodbye, one step, then startat again).
   Narration: "The stands are empty. Old blood has dried black in the sand." (b-01). **Pass**
2. Papan in the box, portrait up: "We're looking for a fight." / "We'll fight your braxat." / "Yes. Open the gate!", then her calls (b-02). **Pass**
3. Onto the sand: "The east door grinds up, and two braxat stoop to get under it..." (b-03); their talk, "Is this all? The woman up there promised us a crowd." (b-04); "Enough talk. Fight!" starts the fight. **Pass**
4. Game menu in the fight: USE (20,15) then the menu button (236,171); it opened, Return went back to the fight (b-05). (Tab in a fight picks an enemy, as it should.) **Pass**
5. Computer Control fought it out: "Fight over: 3 rounds, 2 kills; the party dealt 373 damage and took 18" (b-06). In the dice log: Psionic Blast worked, Psychic Crush failed, **acid breath** hit Cenna for 18 after a failed save; Protection from Missiles was up on a braxat. XP 687+62 a class each, "(for Braxat 5000)", right for the multi-class split. **Pass**
6. Papan as the party walks on: "They did it! Citizens of Draj, you missed it! Every one of you!" (b-07). **Pass**
7. Bodies (b-08, b-09; bodyitems.py): body 1 a Wooden Spiked Club and the **Bone Braxat Shield +2** (value 60000, power 37); body 2 a club and two gems (250, 500). **Pass**
8. Journal, Quests, finished: "The braxat under the arena / The city of Draj / The two braxat in Draj's arena are dead." (b-10). **Pass**
   Note: the Journal first gave "The Journal needs Tk" in the log because the dice log was started with a python without tkinter; restarted under /usr/bin/python3.12 it opened.

### Let them go (war-won-A loaded again)

9. Papan: "Why are the stands empty?" → "What beasts?" → "What's a braxat?" → "Why don't you let them go?": "I would, if I knew they'd go out and not come up here after me! You ask them." (b-11) → "We'll fight your braxat." → "Yes. Open the gate!". **Pass**
10. On the sand, the braxat: "What do you want?" → "Then go. She'll open a door for you." → "Open a door! They're leaving!": "We will remember you. We never forget what we did not eat." (b-12); narration "The announcer leans on her winch. The west door grinds up, and the two braxat stoop under it and are gone." (b-13); Papan "That's all? I had an ending ready! At least somebody else can feed them now." (b-14); "The party gains 3,000 experience points!" (b-15; dice log: each member +1650 with the prime-score 10%; Cenna made 10th level Thief). The braxat walk off the map (b-16). **Pass**
11. Journal: "The braxat under the arena": "The west door was opened for the two braxat, and they walked out of Draj's arena." (b-17). **Pass**

## Meorty, the judge in the tomb (war-won-A party, levels 9 and 10, moved by `startat.py 12 37 37`)

No party save from the judge's own play was kept, so the Draj party went to the Curse Ruins court (area 0x0c) by startat from war-won-A.

1. The coffin: the look box names it "Coffin" (m-01). Use: "The lid grinds aside. A small man lies curled around a metal helm. There's another body under him." (m-02), then (leader not a cleric) "As you pull the helm free, something cold runs its fingers down your back." The helm went to the pack. **Pass**
2. Use again: "Under the small man lies someone tall, wrapped in rotten cloth. Both hands are closed on a wooden staff." (m-03); the lid's warning: "A picture is cut into the lid. A judge with this same staff stands over a thief who has no hands. The small man has none either." (m-04); the question "Take the staff?" Yes/No (m-05). **Pass**
3. Yes: "You pull on the staff. The dead hands pull back!" (m-06); "The body climbs out, gripping the other end of the staff. Green eyes light up above a gold collar, and a voice fills your heads." (m-07). **Pass**
4. The talk, portrait up (m-08, m-09): "That staff is mine. Let go of it." → Who are you? → There's no city left. → What was it like here? → Who's the small man in your tomb? → Can we keep his helm? ("It was never his. Take it to its owner.") → The staff is ours now!: "Then you will lose your hands. Guards, get up. The court needs you." (m-10); "The paving cracks, and the dead guards climb out!" with eight guards in a ring (m-11). **Pass**
5. The fight (m-12). The game menu opened in it by USE then the menu button (m-13), and its Journal showed "The judge in the tomb" open: "The judge in the ruins' tomb was buried with a staff. The lid shows a thief with no hands." (m-14). **Pass**
6. `PT_NO_EDIT=1 fightout.sh` (no hit points changed): "Fight over: 5 rounds, 9 kills; the party dealt 395 damage and took 139" (m-15). Meorty hit with his staff (15 and 13); he cast nothing in this fight. XP: 420 for each guard, 30000 for Meorty (each member +4125). **Pass**
7. The judge's body (m-16; bodyitems.py): **Wooden Last Word +3** (value 63600) and **Metal Judge's Collar** (value 18000). The collar's "Metal" prefix is the judges-court log's known point 6, still there. **Pass** (the known point stands)
8. Journal: "The judge in the tomb" finished: "The judge of the dead city won't get up again." (m-17). **Pass**

### The way out without a fight (war-won-A loaded again, the same startat)

9. The coffin twice, Yes to "Take the staff?", the judge's first line, then "Keep your staff. We're leaving.": "A thief loses both hands. If you give back my staff, it is ten blows each. Then you may leave." (m-18) → "Did the small man get a choice?" ("He did. He would not let go of the staff.") → "We'll take ten blows each.": "Stand still." (m-19); "The staff comes down ten times on each of you. The voice in your heads counts every blow." (m-21). Three hits of 1 to 10 on each member: Cromwell 15, Balthbeorn 16, Finster 22, Cenna 17 lost (m-22). "Now go. If you touch my staff again, I will take your hands." (dice log; clicked away before its picture), "The judge lies down in the tomb again, and the green eyes go dark." (m-23, m-24). No fight. **Pass**
10. Journal: "The judge in the tomb" finished: "You gave the judge's staff back and took ten blows each." (m-25). **Pass**
11. The coffin again: "The judge lies still, holding the staff." and "Take the staff, and risk your hands?" (m-26); No: "You leave the staff where it is." **Pass**

## Result

Every step of both fights passed. No new fault. One point carried over from the judge's own play: the collar reads "Metal Judge's Collar" (the game puts the material before an item's name), while its note and the narration call it gold.

Not played here: the flight from the judge's court, the judge struck first, the fight with the braxat lost (all in the two PRs' own logs).

## Learned

- A party save for any optional fight late in the game: war-won-A (`/mnt/project-files/draj/saves/war-won-A.SAV` as SAVE01.SAV with temple-saved's CHARSAVE.GFF and DARKSAVE.GFF) has a party at levels 9 and 10, and `startat.py` takes it to the Curse Ruins court (`12 37 37`) as well as Draj's arena (`42 30 12`). On load a Teaquetzl talk is up: Goodbye, then one step, then startat.
- In a fight, Tab picks an enemy; the game menu is USE (20,15) then the menu button (236,171). Its Journal opens from there in a fight too.
- The Journal needs the dice log run by a python with tkinter (`/usr/bin/python3.12` here; the plain `python3` has none, and the log says "The Journal needs Tk"). `loadsave.sh` starts the log again with plain python3, so restart it after each load when the Journal is wanted.
- The Journal's quest list shows a few names at a time: click "(N more)" to scroll it.
- With the party on the square below the coffin, a look at (165,70) hits a member and opens the USE screen; look at the coffin's far end (182,52) instead. Its look box's Use button is (257,82).
- Talk replies in this build: the first reply row is y=157, then 8 apart (y=149 is the "WHAT DO YOU SAY?" line).

## The final files: a short second play (2026-12-25, about 12:00Z)

The release zip built from the final draft 44060aea (with #1611 and #1613), unzipped and played from there with the kit beside it.
Shots in project files `release/rehearsal-2026-12-25/final/`.

1. `loadsave.sh pens-after-arena`, the combat log docked; F5, then F9: the LOAD window shows PAGE 3, PAGE 4 and QUICK uncovered
   (01-f9-load-window.png); Escape, and the log is back (02-after-escape.png). **Pass** (the #1613 fix).
2. Tab: the menu (03); World map opened THE LANDS OF DRAJ (04), DONE closed it; Journal opened (05: "No quests yet.", a fresh
   unzip has no journal history), DONE closed it (06). **Pass**.
3. Autosave and quick saves off. war-won-A (assembled as below from `/mnt/project-files/draj/saves/war-won-A.SAV` with
   temple-saved's CHARSAVE.GFF and DARKSAVE.GFF), Goodbye to the Teaquetzl talk, one step, `startat.py 42 30 12`: the arena's
   narration (07), then Papan's talk with her portrait (08). **Pass**. Then `startat.py 12 37 37`, look at the coffin's far
   end (182,52), Use: "The lid grinds aside. A small man lies curled around a metal helm. There's another body under him." (09).
   **Pass**. Nothing saved after.

Lesson: a dice log restarted by hand under python3.12 for the pages must be stopped before the next `loadsave.sh`, or
start.sh stops silently after "GPL 4000-4063 put in GPLDATA.GFF" (the old log's pid is still in dice.pid and alive).
