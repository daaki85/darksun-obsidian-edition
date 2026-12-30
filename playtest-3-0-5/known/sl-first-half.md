# Shattered Lands, first half: evening playtest of 12-28

Build 3.0.2 / 0.3.2 (mod 05ab9afcb, Recompiled 91f9b52), wide view, 1920x1080. A new party of four from the very start:
T'Sharr (mul gladiator), Ulf (dwarf fighter), Seneca (human druid, Lifebinder), Railune (half-elf preserver and thief).
Keyboard and mouse only: no memory edits, no jumps, no weakened foes, no raised hit points. All book rules on.
From 6:48 PM (Daaki's time) on, played on Recompiled 620c6e3, which holds the mend for find 1.
Pictures are in `sl-first-half/pictures/`.

## In short

Played from the character maker to the Nazca Lines: slave pens, arena, sewers with the main way out and its guards, Fields of Draj, White Sands, Nazca Lines. 27 fight tries: 20 won, 3 lost to the end (5, 22, 25), 4 given up and loaded again (5b, 8, 23, 24). One fault stops the game (find 1, mended in the program meant for 0.3.3). Nothing else lost a save or an item.
Not reached: Teaquetzl and everything after it.
Played and all right in the last hour: Old One-Eye's walk and scroll, the serf who trades, the serf with the gem and his end in White Sands, two rests, Toonuu's salt (1,800 pieces, the purse right), Ssovan's whole talk (500 XP each), Maris' path (500 XP to the leader).

## Finds, worst first

1. **The game closes when a gythka is picked up out of the pack with a one-handed weapon in hand** (stops the game, 2 of 2 tries on 0.3.2, exit code 22). The same fault as the Grey Isles list's first find, but here in plain play: any party with a gythka or another two-handed weapon in the pack can hit it from the first arena fights on. Everything since the last save is lost. See it again: load `saves/sewers-after-first-guards.SAV` as SAVQ10, open the inventory, T'Sharr, click the bone gythka in the first place of the pack. Mended: played on Recompiled 620c6e3 (claude/helper-return-twice) from the same save, the weapon comes up and the game goes on. Way round it on 0.3.2: empty the main hand first. Report: `sl-first-half/crash-2026-12-28-234000.txt`. The original: no.
2. **Legcrusher can shut the party out of the arena after his call** (new, 1 of 2 tries). When Kurzak calls for the next fight and the party dawdles, Legcrusher comes to fetch it. In one try he stopped in the gate's doorway (1608,520) with the party just inside the pens (1592,552). Every click past him answered NO PATH FROM HERE, and about 40 seconds later the alarm fight began, which the party could not avoid. In the second try he walked home and the way was free. See it again: win a fight, rest, wait near the gate until he comes. Picture `f5-legcrusher-in-the-doorway.png`. MENDED 12-29 (branch claude/legcrusher-in-gate, for 3.0.4): he walks home once Kurzak has met the party. The fault is in the original's script. Pictures `f5-gate-before.png`, `f5-gate-after.png`.
3. **Color Spray thrown too far is lost without a word** (small, new, seen once). Railune aimed it at a Renegade seven squares off with six foes bunched up. The spell and the turn were gone, nobody was hit, the log had no line and no "too far away" came. At five squares it works. `playtest-2026-12-27/spells.md` says a throw too far is refused. Original: not checked.
4. **Tab and Enter won't shoot when the member is stuck** (small, new, three times). Ulf stood in Entangle with a sling. Tab offered "Leather Sling needs 14+", Enter answered "Ulf can't move, and Slig is out of reach". A click with the attack pointer on the same slig fired at once and hit. For somebody not stuck the log adds "To shoot, right-click to the attack pointer"; the stuck line leaves that hint out.
5. **"Mirlon sent me" at the main gate gets the arena's line** (text, new, seen once). With Mirlon along, "Let me in! Mirlon sent me." is answered "You got here fast! Good to see gladiators so ready to fight! The crowd is waiting! Get moving!", then "Come on then, don't stand around."
6. **The stalker's pen finds its button twice** (text, new, seen once). With the button pressed and the secret door open, walking there again says the party "finds some suspicious cracks in the wall" and "finds the button on the north wall".
7. **The haunted cell's door says it is shut while it stands open** (text, new, seen once). Slave pens, 1408,856. Knock: "After a moment, the door opens slowly". Use it again: "The door doesn't open, it seems sturdy". Pick it: "The door remains locked." Picture `f1-door-open-still-locked.png`. Probably the original's script; not checked.
8. **Coins taken with T stay in the pack as a "Ceramic Piece"** (still there from the 27 December list). The purse doesn't change until the piece is clicked. Picture `f2-coins-as-thing.png`.
9. **A Skull Elder says one line twice in one box** (text, new, seen once). "Is there nothing more you would ask? Is there nothing more you would ask?", after asking for the staff and then "Thank you for sharing your wisdom." Picture `f8-line-twice.png`.
10. **Talking to a Skull Elder opens with its numbers in a talk window** (still there from the 27 December list). "Skull Elder: HP 20/20, AC 4..." and PRESS CONTINUE come before the talk. Ssovan in the Nazca Lines does the same (1 of 1, picture `f10-ssovan-numbers-window.png`). Toonuu and Maris, looked at the same way, don't.
11. **The first look at a member's psionic page in USE is wrong right after the game is started and a save loaded** (new, small, 3 of 3 after a fresh start, on 0.3.2 and on 620c6e3; 0 of 1 when loading inside a running game). Another member leads. The page was empty twice, and the third time it showed one power's icon in place of T'Sharr's four. Look at somebody else and back, and it is right. See it again: start the game, load `saves/nazca-lines-ulf-leads.SAV`, press U, click T'Sharr. Pictures `f11-psionic-page-first-look.png`, `f11-psionic-page-second-look.png`. Original: not checked.
12. **Old One-Eye keeps running back** (new, small, Fields of Draj). He walks faster than the party. Whenever it lags about six squares he returns and asks "Keep in sight, or you won't be able to jump the guards when I distract 'em.", with the same two replies: nine times on one walk, and at once again if the party stands still. Original: not checked.
13. **The obelisk in the Fields of Draj is drawn the wrong way round** (picture, new, 2 of 2). It shows a green gem in its hole before the party has put one in, with the serf's gem still in Seneca's pack. Put the gem in and the hole turns black and empty. The gem is not lost: script flag 348 is set, so the obelisk counts as lit. It reads as a lost gem, though, and I reloaded for that. See it again: load `saves/fields-obelisk-gem-in-pack.SAV`, take the gem out of Seneca's pack and click the obelisk with it. Pictures `f13-obelisk-before-gem.png`, `f13-obelisk-after-gem.png`. Original: not checked.
14. **Nothing says how to open the fields' north gate** (hint, seen 1 of 1). The eye answers with its red ring and the walk arrow with NO PATH FROM HERE. An attack on the gate opens it. The bone wall in the east has Old One-Eye's hint about knocking it down, the gate has none. Probably the original's way; not checked.
15. **Nothing says how to eat a fruit** (hint, seen 1 of 1). The page of a pear reads "Eating it: Cure Light Wounds". The hands and the figure answer THIS ITEM CANNOT BE READIED, and USE doesn't list it. It is eaten by a click on the spell icon at the top right of its page. The manual says this for scrolls only (PLAYING-WITH-THE-MOD.md, "A scroll").
16. **A Web left before the north gate got in the way after the fight** (seen twice, cause not known). It hung there for more than 40 minutes of game time. With the leader among its squares, several clicks did nothing and gave no message; a later click to free ground in the west worked. Corrected 9:06 PM: this need not be 27 December's fault, where a Web held the party. 3.0.1 mended that one (`area_holds_*` in gamepatch.py and ravager.py, test_web_time.py), and that mend is in the build played. The clicks that failed were toward the gate, the Web or a square a member stood on, so it may be the way-finding or a square left marked as taken. See it again: load `saves/fields-web-before-north-gate.SAV` (the party is by the obelisk in the south-west) and walk to the north gate, map 1064,88. Not played in Wake.

## Fights and how they feel
See the table at the end; it grows as I play.

| # | Level | Foes | Rounds | Result | Damage taken |
|---|---|---|---|---|---|
| 1 | 2-3 | 3 sligs, screamer beetle | 4 | won | 26 |
| 2 | 3 | 2 tohr-kreen, sand howler, 2 silt runners (straight after) | 6 | won | 43 |
| 3 | 3 | 2 halfling renegades, 2 wild muls, 2 silt runners | 8 | won | 48 |
| 4 | 3 | 4 thri-kreen, tohr-kreen (night) | 4 | won | 32 |
| 5 | 3 | mountain stalker, 3 sligs | 9 | LOST: all four down, T'Sharr dead outright | |
| 5b | 3 | same | 2 | going badly (Ulf down in round 2), loaded again | |
| 5c | 3 | same, with Adrenalin Control and Entangle | 13 | won | 42 |
| 6 | 4 | 2 tohr-kreen, sand howler, 2 silt runners (straight after) | 6 | won; Ulf paralyzed and down at -4, lived | 65 |
| 7 | 4 | lone Arena Guard at Dinos' door | 3 | won, but the others were roused; loaded again | 0 |
| 8 | 4 | Pehtucl's ambush: templar, 5 bow guards, half-giant | 3 | going badly (Ulf and Railune down), loaded again | |
| 9 | 4 | mountain stalker in its pen | 3 | won; T'Sharr fell at -2, cured in the same round | 52 |
| 10 | 5-6 | 2 worshippers | 2 | won | 0 |
| 11 | 5-6 | Mikquetzl, 4 worshippers | 6 | won | 25 |
| 12 | 5-6 | 1 worshipper | 2 | won | 0 |
| 13 | 5-6 | 11 worshippers at the Skull Temple, 2 skull guardians on our side | 9 | won | 22 |
| 14 | 5-6 | 5 Tyrian slimes, night | 9 | won; their acid (2d6 a hit) does the harm | 88 |
| 15 | 5-6 | 3 Tyrian slimes | 5 | won | 9 |
| 16 | 5-6 | first guards at the way out: templar, 2 half-giant guards; two of ours on the wrong bank | 8 | won | 22 |
| 17 | 5-6 | twelve Drajian guards with bows at the main way out, night | 10 | won; Railune fell at -2, cured, fought on | 66 |
| 18 | 5-6 | 3 Drajian guards on arrival in the Fields of Draj | 3 | won | 13 |
| 19 | 5-6 | 6 guards at the fields' north gate; party tired, no spells, walked in ahead of Old One-Eye | 16 | won; Seneca fell at -1, bound by Railune, woke with 1 HP | 75 |
| 20 | 5-6 | bulette on arrival in White Sands, party still tired from fight 19 | 3 | won, but Seneca died outright: a bite of 33 on 15 HP | 41 |
| 21 | 5-6 | the same again from the gate's save, wounded kept back | 2 | won | 64 |
| 22 | 5-6 | 3 more bulettes a minute later, before the camp was reached | 4 | LOST | |
| 23 | 5-6 | third arrival: bulette, and 6 sand howlers from beside the camp | 3 | going badly (Seneca dead, T'Sharr down), loaded again | |
| 24 | 5-6 | after two rests, three members against 6 wild muls and 2 defilers, night | 5 | going badly (three muls killed, then 3 Fireballs and 2 Ice Storms; Ulf dead), loaded again | |
| 25 | 5-6 | the same, met away from the defilers | 5 | LOST: all six muls killed, then a defiler came up with 3 Cones of Cold | |

## How the new rules feel
- **Bleeding**: works well. Twice somebody fell in a fight we won, and both lived. The turn spent beside the fallen, or a cure, is a real choice, and nobody bled to death while friends stood near. T'Sharr fell at -2 to the stalker, was cured in the same round and killed it with the next blow.
- **Binding** (fight 19): Seneca fell with no spell left in the party. Railune, with 9 HP, gave up a round to walk over and end the turn there, and the bleeding stopped at -1. Clear, and it gave the weakest member something that mattered to do.
- **Damage past 0** is what kills: a stalker's blow took T'Sharr straight to -12 at level 3. That fits a mountain stalker.
- **Raise Dead**: not reached, it comes at level 9.
- **Night vision**: night in the pens and the sewers stays readable, and the braziers look good.
- **Difficulty**: hard at level 3 with no magic weapons, fair at level 4, easy at level 5 and 6 once Strength or Adrenalin Control is on the fighters (at STR 24 each of T'Sharr's blows does 1d8+13; the two did 282 of 315 points in fight 13).
- **The sewers' main way out** (fights 16 and 17) is the best stretch so far: twelve bowmen are dangerous to a level 5 or 6 party, and Hold Person and Web decide it. Web is a real bargain: it catches your own fighters too, and a caught bowman still shoots.
- **White Sands is the hardest place so far**, and the first where I lost again and again. Whoever wanders there is drawn anew at each arrival (three arrivals: muls and defilers, 3 bulettes, 15 sand howlers), and they can reach a tired party before it gets to the camp fire. The defilers cast as level 9: about 35 points a spell on everybody, against 73 HP for our best fighter. Original: not compared.
- **The first real death**: Seneca, with 15 HP, took 33 from one bite and was dead at -18. The sheet says "Dead" plainly. Nobody at level 6 can raise the dead, so as a player I loaded again; playing on with three worked too. The rule makes walking about with a wounded healer a real risk, which felt fair.
- **Night in the open fields** without a light: the party is hard to make out. The Eternal Light Coin on the neck gives a good pool of light (`night-fields-coin.png`).
- **Words that help**: "too big for Hold Person", "No room in the backpacks", and S to sell.
- **Resting on the new program** (620c6e3): twice eight hours at White Sands' camp fire, all right.
- **Clear refusals in a fight**: "too far away" for Web leaves the spell and the turn to try again, and a struck mage's page says YOU WERE HIT.
- **Rest**: the party's healers curing everybody by themselves before the eight hours is very welcome.
