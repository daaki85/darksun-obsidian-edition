# Part 5 • Windows and animation

[Recompiled #549](https://github.com/daaki85/darksun-recompiled/issues/549) • At Teaquetzl the villager southeast of the central stall kept bending through F6 twice by day. [First sequence](sldayf6.png) · [second](retryf6.png) · [Lamp](Lamp.SAV), then jump to 11 64 56 at 13:00. The night clip shows a pause and restart in the party. In Tyr the F6 message appeared and the figures paused and resumed. I did not verify every individual sprite.

## Windows

- Both games, all 19 top-level menu buttons on the map and in a fight. See smmenu, sfmenu and sfexit for Shattered Lands. Wake has wmmenu, wmrest and the wf clips. Esc returned from the subwindows or cancelled the exit prompt. Walk, Look and Attack changed the pointer. Return went back to play. Log toggled, both maps opened even in combat, and combat Saves offered Load and Restart. Gather stayed on the menu during combat. I didn't quit or restart from every prompt.
- Shattered Lands, [Cermak's spell](redend.png) after the red horror, [warning](sspellcancel.png), then [back on map](sspellend.png) with no pick. See the end of red.mp4. Swat's power after the Serf reward and C'lex'at's enemy on loading Before-grate are in psiexit, psiback, speciesexit and speciesback. Esc, outside and P or R didn't dismiss those two. Exit, Cancel and Exit, Exit let me back out without a manual choice. The log later showed selections during other activity including jumps. That doesn't establish whether leaving alone commits a choice.
- Wake, Ashara's Preserver spell after artifact placement. Esc, U and outside didn't dismiss. Exit warned, Cancel returned, Exit let me go without a spell. Also made an actual selection on a later level. See spellleave, spellout, spellcancel, spellchoice and choose8.
- Shattered Lands, world map selection and arrival at White Sands after victory, slworld and sltravel. Old Pilot's skimmer went from Merchants' Isle to Giants' Isle and back, four hours each way. See giantsout, giantarrival, giant, backtalk, merchantsback, retship and retarrive. The films are samples of the journeys.

## Shattered Lands creatures

[Arena](Arena.SAV) before staging. I jumped, set story flags and hours, raised living members to 110 HP, used Guard and Computer Control, and lowered opponents to 1 HP during fights. Damage numbers and attributions during those edits are not evidence of normal combat. I left the larger fights when I had the animation rather than clear the whole area.

|Creature|What I could see|
|---|---|
|Razorwing|[Cliff by night](flocknight.png), then daylight. Wings, approach and attacks, [final hit and breakup](razor-fall.jpg) in flock. Four floaters also weakened.|
|Silt spawn|From 47,60 west in the Curse Ruins. [Rise, idle, close, hit and disappear](spawnyard.jpg). The log had a hit on Gerakis and kills.|
|Red horror|Ruins, east yard from 86,60, n185 cleared. [Moved, paralyzed Cilla, attacked, fell](red.jpg). Spell window followed.|
|White horror|Giants' Isle cove east from 101,38. [Tentacles, movement and attacks](white.jpg). Kills seen. Several overlapped, so individual final poses hard to see.|
|Wall-walker|[Collapsed Tunnel](pair.jpg), placed with 25h after the random encounter didn't fire. Attacks and death at close quarters visible, no clear unobstructed walk.|
|Black horror|Moved in the ruins during the spawn fight. Also placed in the tunnel, multiple copies from stepping on the test trigger. Restored 45 HP before targeting separately. [Approached, struck, paralyzed Gerakis and fell](ink.jpg).|
|Wood golem|Druid's Isle. The party received the druid passage after I changed Cilla's class but had not changed all her flags. I then changed Golem passed and Golem stirred to start combat. [Entangle](wood6.png), Charm and [standing close](wood9.png) after moving the creature closer with placefoe. Did not get a clear walk, melee strike or fall.|
|Obsidian golem|Cliff, placed with 25h. [Standing, moving, swinging](glassfight.jpg), 20 damage on the first strike against Gerakis. Additional copies appeared as the party moved over my placement trigger. No isolated fall confirmed.|

## Shapeshift

Shattered Lands, Arena party staged as druids with 145 HP against Teaquetzl guards. K'ratchek became a mastyrial, Cermak a jaguar and Gerakis a wyvern. Movement and combat in shifts and [wyvern hit](wyvernatk.png). Gerakis got the once-per-round warning. All three changed back the following round, see revert and human0–2. I didn't test further forms here. The guard fight and golem placements were separate setups.

## Shopping and travel

- Shattered Lands, [Teaquetzl](weapon.mp4) 43,54 with Heroes. Jaardoon had 29,996. Bought an obsidian long sword for 75, [S offered 45](weaponsell.png), [Leave It](decline.png), S again and [Take It](sold.png). Bought a wooden quarterstaff for 1, picked it up and clicked the exit arch. [Inventory](afterpointer.png) had the staff and 29,965. The Relic Trader wasn't present at my direct jump on Merchants' Isle. I didn't establish the prerequisites. M opened the overhead map in Teaquetzl (smap).
- Arena party at 0x29 118,53. [Fire](earlyfire3.png), [Wait a few hours](waitsome.png), [Two hours](waittwo.png), back on the map with “The party waited 2 hours.” See pensring. The later party saw empty pens here.
- At 11,87 in the same area, [Gerakis bashed the lock](peht3.png), the party spotted the poisoned needle, [five slots occupied](peht6.png), T [returned to the map](peht7.png). The log gave Gerakis a leather sling, Eternal Light Coin and Cloak/Protectn +1 and put 25 in the purse. See peht.
- Wake, Tyr. [Notaku](nshop.png), declined his job then asked for goods. Bought a One-use Scroll for 300. S [offered 450](nsoffer.png), [Leave It](nsno.png), then [sold a ring](nsyes.png) with S. Purse 8,375 → 8,075 → 8,525. Left with scroll on pointer. It stayed through the farewell, [inventory](nspack.png) and [M](overhead.png) twice, [still on the pointer](wmfinal.png). [Put it back](nsback.png). O showed only Tyr lit. [Urik](wurik.png) and Tyr didn't start travel. Done [returned to the stall](wtravdone.png). No arrival confirmed. See notaku and wmaps.

## Wake level-up choices

Jcokwasd party, temporary classes, XP and 1,000 XP award trigger (wskill). Thy'rokh as ranger, Esc, outside and R [stayed here](rangerremain.png), Exit [warned](rangerexit.png), Cancel returned and Exit twice [left without a pick](rangerback.png). Terrannus at Psionicist 4, [Telepathy](leveltest.png), Esc, outside, P, [switched to Kinetics](psigroup.png), [Exit](wpsiout.png), Cancel, Exit, Exit with no manual selection. [Species enemy came up again](wpsiend.png) at Ranger 2. I picked [Slavers and brigands](wrgpick.png) and the log reported +4. The modified characters' HP changed at level-up, 64 to 63 and 75 to 107. These were class and level edits over existing characters, not natural progression.

## Wake forms and loot

Jcokwasd, 0x32 99,62. Set the party to Shapeshifters 7/12/17/3 at 145 HP. Set the Miner to 250 to survive all four and to 1 to finish. See wforms, beasts, beastback and the [log](miner.txt).

- Ar'Anda moved into range as a [wyvern](wd0a.png), sting hit, Miner saved. [Terrannus](wd1.png) moved up as a mastyrial, [hit](wd1hit.png), missed bite and sting. [Gerakis](wd3a.png) moved right and clawed as a jaguar. [Thy'rokh](wd2.png) landed claws and tail as a fire drake, then [walked away](wd2walk3.png) and took 2. All four [changed back](rter2.png). Some figures overlap in the corridor.
- [Fight ended](minend.png) in three rounds. During the following Warrior fight, Terrannus's turn, Look opened the [Miner's body](wcorpse.png) and T [closed it](wcorpseafter.png). Ar'Anda received Hooded Lantern, Stone Pick, Bone Ring Armor. See wbody. I left the follow-up fight there.
- Wake fire, flag 478, Volcano 1 at 55,74. Look first opened Gerakis's Use screen on the crowded ring. Moved right twice, clicked the ring and got [The party rests](volc7.png). Space, fade and [back to play](volc9.png), eight hours in the log. I saw no menu of shorter waits here. See wring and wwait.

## Shattered Lands bodies

[Bodies.SAV](Bodies.SAV), area 0x26. After a blocked sight line I jumped to 69,7. T took [five](slb4.png) and then [five](slb6.png), with two going on to Ulf. Jumped to 24,89. T took [four](moreb3.png), [five](moreb4.png) and [four](moreb6.png), including spillover to Seneca and Railune. [Log](loot.txt), sbody and morebodies.

Back at 72,6 my first click was still in attack mode and Seneca slung at the body. Switched to Look. T took four of [six](lastcards.png). [No room for 2 things](lasttake.png) matched Leather Arm Armor and Wooden Arrows in the log. With all four packs full T took nothing. Reopened and [both items were still there](fullend.png). See lastbody and packed.

## Limits

Stopped at about an hour. I didn't reach a full-pack chest in either game, a Wake chest or a full-pack Wake body. No Wake world-map arrival. Coverage of animation poses and exits is partial as noted above. I didn't press every nested control or try every exit on every window. No game changes or fixes.

## Standing still

- Two minutes each by day and night in Teaquetzl and Tyr. See slday, slnight, motionday and motionnight. For Tyr I kept wakeday and wakenight as controls. The first F6 press actually turned animation **on**, the second **off**, both times in the log. I then turned it on and took the motion clips. See wakedayf6 and wakenightf6 for the switches. The party is bunched together in this save.
- I used wide/film.sh for click sequences and sampled the longer idle periods at 5 fps. Clips are reduced to 960 pixels wide. Some captures overlap or cover only part of a sequence. Saves predate test edits. Both games were open for part of this run on separate private displays with separate working copies. I later suspended one during play in the other. No original-game comparison.

Obsidian Edition `9142b96edb0ef7319c7cbf22e4dd8628fd0becc8`  
Recompiled `b84f96eee7227eeaa1a3189d1caf814d263c91a6`

Played by Codex
