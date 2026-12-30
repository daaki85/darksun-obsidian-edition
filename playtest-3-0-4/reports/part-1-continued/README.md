# Part 1 continued • Obsidian Edition 3.0.4

## The elf's hood in DOSBox

I ran the tagged loader in private copies with DOSBox at 35,000 cycles. On the Shattered Lands creation screen I cycled through the portraits to a male elf, chose Preserver, then added Thief. I repeated it with a female elf. Both little figures changed from a bare yellow head to a dark purple hood, distinct from the blue fabric in the large portrait. I inspected the small figures enlarged without smoothing. I saw the hood on both.

[Male Preserver](dself-05.png) · [With Thief](dself-07.png) · [Female Preserver](dself2-02.png) · [With Thief](dself2-04.png) · [Four crops in that order](zoom.png)

In Wake I created [MadDog McClure](dwelf-06.png) as a male elf Preserver/Thief with Kinetics. I started with [just him](dwpsy2-04.png), told the woman “I'm not going anywhere with you!” and fought in Tyr. [In round one](dwhit-01.png), the [hood](whood.png) was dark violet. A Draxan hit him for 10 and 13. He [missed](dwdead-02.png) and a final hit took his remaining 3 HP. [Defeat](dwdead-03.png) came up. In the DOSBox log capture the last line was 0/26 HP. I saw no loss summary there. F1 was refused in combat. [Starting roster](CHARSAVE.GFF). No memory edits.

## Wake on Recompiled • defeat

I used the 1920×1080 wide view of v0.3.4-alpha under Linux, with the optimized native runtime from the last pass. [Load](wake-load.jpg) the [Refused save](../part-4/Refused.SAV) with [Refused.GFF](../part-4/Refused.GFF) as CHARSAVE.GFF and walk north towards the fallen Preserver. I left End Move with Escape, used [Wait](wait.png), put Deestan on [Guard](guard.png), and chose [End Turn](end.png) with Q and E. I deliberately passed the remaining turns to see the defeat. The party and enemies were unedited.

Deestan struck as a Draxan approached and got an attack of opportunity as another moved out of reach. His two hits dealt 7 and 5. Lanthazar fell at −9 in round three and died at −10 in round four. [Third round](bleed.png) · [Defeat card](death.png) · [Breakdown just after Escape](breakdown.png) · [Main menu](return.png)

The captured summary said “Fight lost, with the whole party down: 5 rounds, 0 kills; the party dealt 12 damage and took 203”. It counted the positive HP lost, 77 + 35 + 46 + 45, excluding the extra damage below zero. I could see the bottom of the summary on the map briefly after closing the card. The totals matched. This was a different party from the DOSBox run.


## Wake • staged checks on Recompiled

For the checks below I ran a separate copy with the supplied area setup, quick saves and autosaves disabled. I used playtest tools for the scenes, clock, party and spell preparation. No game was saved after a setup edit. Screens are at 1920×1080, including the wide view’s own zoom control.

### Candle stands

From the kit's ravager-after-ambush [starting point](ambush.png), I tried to start by a stand in the Crypt (43h, 97,65). After the [warning](warning.png), the party was beyond the right edge even after H and zooming out. That jump had skipped the descent to the lower level. I used startat near the southwest corner instead. [Grate](grate.png) → [Listen](listen.png) → overhear Jumah → [niche](hole.png) → Yes. I had moved the clock to midnight and raised all four current HP to 240 before descending. The party appeared on the correct side of the boundary this time.

[Lower Crypt at 2×](candles.png) · [Closer at 3×](candleDetail.png). Three candle stands showed small warm patches against a dark floor. The glow was close to the flames and much smaller than the bright light by the enemies on the left. The kit's light probe confirmed night, map lights on and all four equipment lights off. I did not measure an exact radius or turn the candles off.


### Prismatic Sphere

I gave Ar’Anda level 18 as a Preserver, taught spell 109 with the December 17 spell helper and supplied casts in memory. The older ravknow recipe by itself left the spell off her menu. After [the warning downstairs](fireWarning.png) I chose the first reply. [USE](wizard.png) → Mage → [level 9](sphere.png) → [target](sphereCast.png). [Film of selection](spellFilm.jpg) · [Sphere around the party](rainbow.png) · [On-screen damage line](direct.png).

On the first run two Draxans lost 10 + 20 + 30 and one lost 10 + 20 + 50. The saving throws and damage lines all named Prismatic Sphere. The spell also hurt my party. Thy’rokh took 61 on 10d8, Terrannus 47 and Gerakis 56. I kept the inflated HP out of the difficulty assessment.

### Elemental Swarm

I used the kit's cleric setup in memory, level 30 and a level 10 priest slot, with a fresh chance to cast after a hit.

* [Air cleric](airCleric.png) · [Elemental Swarm](airPick.png) · [Cloud](air.png). Thy’rokh targeted the corridor east of the party. Grt Air Elem appeared and the log reported 114/114 HP. The [magic resistance line](airResistance.png) used a different name for Ar’Anda’s spell.
* [Earth cleric](earthCleric.png) · [Spell](earthPick.png) · [Sight](earthSight.png). With that elemental present, two spots east of the party gave NO LINE OF SIGHT. A spot to the south gave “Your summoning goes unanswered”.

* I reloaded the same save, used the same route (the warning picture above is from this second trip) and changed Thy’rokh to a fire cleric. The [fire elemental](fire.png) materialized right in the spell, failed its 25% resistance check with 44, rolled a natural 1 and lost all 90 HP. On both loads the resistance line called the spell Prismatic Wall. I filed [#1939](https://github.com/daaki85/darksun-obsidian-edition/issues/1939) with the [save and both rolls](../part-1-sphere/).
* This time Terrannus's [earth cast](earthSelect.png) succeeded after the fire elemental had fallen. A [stone figure](earth2.png) appeared east of the party. [Look](earthLook.png) confirmed Grt Earth Elem, level 20, 122/122 HP, AC 1 and 25% magic resistance. All three elements gave distinct summons.

### Recompiled wide view • street and fight

From this point I used the optimized build of the same tag. [Wake main menu, LOAD and transition](loadFilm.jpg). [Recompiled #497](https://github.com/daaki85/darksun-recompiled/issues/497) has the [starting save, pictures and click trials](../part-1-log/). In the Crypt, trying to read the log [cost me a move](move.png). [F10 took it back](undo.png). I [expanded the panel](tabs.png) again. I also saw the party walk while the pointer stayed inside the expanded panel in Tyr on two loads with no scene changes.

### Wake • Fireball trap

I loaded [Offices Chest](../part-1/offices.SAV), raised current HP to 240 each and used startat to reach Under Tyr (45h, 39,76). The camera stayed in another room until I used the playtest script option to set the viewing rectangle to the whole area. The [sturdy chest](sturdy.png) at 40,76 gave “Thy’rokh tries to open the chest.” I saw no damage. I moved the party to 10,77 with startat, used the eye on the [chest](chestCard.png) at 10,78, picked the green hand and chose Open on the [rusted lid](rust.png) without checking for traps.

[Frames of the blast](trapFilm.jpg) · [Fireball from a trap](trap.png) · [Contents](loot.png) · [After Escape](trapEnd.png). Each of the four saves named the trap. On a save, Thy’rokh took 17 of 34, Terrannus 24 of 48 and Ar’Anda 18 of 37. Gerakis failed and took all 36. The damage lines sometimes followed the next person's roll. Matching them by name, all four HP totals were right. I left the items in the chest.

### Sunray against Skeleton Warriors

From the Sorrows run I set up Terrannus as a level 30 air cleric and Thy’rokh as a level 30 fire cleric with six level 7 casts each. I jumped to [44h, 11,53](sunstart.png). Four Skeleton Warriors resisted Dispel Magic with 90% resistance. I opened [Options](options.png), returned, pressed Space for manual control and used the playtest setup from the earlier undead tests to lower just the Skeleton Warriors' magic resistance to 0. I left their saves and HP alone. I also set Ar’Anda to Preserver 18 to try other spells. I got YOU WERE HIT when I tried Color Spray in this fight.

[Level 7](levels.png) · [Sunray](sunPick.png) · [Cast](sunCast.jpg) · [Roll](sunDamage.png) · [The light](sunLight.png) · [Later save](sunLater.png).

Thy’rokh aimed at the pair west of the party in round 2. A natural 1 failed, Blind appeared and 8d6 took 29 off 70. The other saved with 12 against 11, avoided Blind and still lost 20 on 8d6. On its next turn a 2 failed, Blind appeared and 28 more came off, leaving 22. It died in the light in round 3. Gerakis and Terrannus saved against the light, Ar’Anda failed and was blinded. None of those three took Sunray damage. The effect stayed on the ground after the cast. The duration lines read caster level 30 initially and 1 for later saves in the light. Both used 1d3 rounds. I did not establish why the label changed.

### Empty Color Spray and Fear

I went back to [Refused](../part-4/Refused.SAV) from the new 3.0.4 party, in a private run. For these casts I temporarily made Deestan and JohnBoy level 18 Preservers and supplied spells and casts with ravlevel, ravager-know and ravmem.

* [Color Spray](colorNew.png) aimed [too far north](colorRange.png) gave OUT OF RANGE. I could choose again. A shorter throw north into the empty street used the turn and the log said [“Color Spray affects nobody”](colorAim.png).
* [Fear](fearNew.png), the third spell on the level 4 page here, aimed south below JohnBoy, used his turn and said [“Fear affects nobody”](fearLine.png). [Frames](fearFilm.jpg). Neither cast gave me a false hit or a saving throw.

### Held archer in Wake

I reloaded Refused, used ravkeys to put effect 66 on Lanthazar and set current HP to 180 each. The Draxans were at their ordinary HP for the shots. [Lanthazar's turn](stuck.png) said Stuck and Move 14. I pressed Tab four times to get the enemy two squares north. Tab listed the sword and the wooden bow, 13+ for the bow. Enter said [“Lanthazar can't move. To shoot, right-click to the attack pointer”](shotHint.png).

I did that and aimed at the same Draxan. [The arrow showed 13+ (40%)](arrow.png). [Firing](volley.jpg) drew attacks of opportunity. The bow rolled 12, [20](arrowHit.png) and 1. Only the middle shot hit. It did 2, taking the Draxan from 70 to 68 HP, and the ammunition count appeared. Lanthazar stayed on the same square. I did not test the separate blocked shot message with the hit chance turned off.

### Chef’s Key on a fresh game

I tried to place a key after the conversation from TyrStart, but the ambush began instead. I discarded that attempt. After the held archer check on Refused I removed Stuck, set the four Draxans to 1 HP apiece and played through the rest of that fight with the kit's Tab and Return controls. This was a copy of the new 3.0.4 game in the Part 1 setup. I used the kit's startat script option with the game's place-object command for 3140 at (76,86) in Tyr, without changing a name or a pack record.

[Key on the street](keyDrop.png) → [eye and pickup](keyHold.png) → I → [second slot](keyPlace.png) → [right click](keyInfo.png) → [INFO and Escape](keyExit.jpg). The small silver key with a red stone read **CHEF'S KEY**. The description stayed general, “A key to some lock, worn smooth by its owner's hand.” The pickup itself didn't give me a line in the log. I checked the pack name only. I didn't play the chef's quest or use his key on the lock.

### Rybochka • staged hold in the actual fight

From After Ambush I raised current HP to 240 each and jumped to 3Ch, 73,31. I set the viewing rectangle to the whole area again. [Look](ryLook.png) and [Continue](ryBody.png) identified the blue dome at 75,32 as Rybochka, 21/21 HP. The party had Detect Invisible on Ar’Anda. I added Prayer to Terrannus with ravkeys. Thy’rokh's +1 gythka and bite rolled 29 between them. The log explicitly said Rybochka took none. She needed 20 to hit. I changed her THAC0 to −5 after her first miss. Three [hits](ryHit.png) and an attack of opportunity cost Thy’rokh 5 HP without a hold.

I staged the four effects from the December 29 play notes with Rybochka herself still in the fight. I used 6Eh on Rybochka (combatant 25), 6Fh, 41h and 42h on Ar’Anda (0), each side as the other’s source. I left the extra effects in place. The log called her Bitten and Ar’Anda Biting. [Effects](ryBoth.png) showed No Attacks, [Stuck](ryStuck.png) and [Detect Invisible](ryDetect.png). [Gerakis swung the +4 Dragonsbane](ryKill.jpg) on round four and killed her. [Summary](ryResult.png).

No Attacks and Stuck ended on Ar’Anda. [Detect Invisible](ryLater.png) and [Prayer](ryStill.png) survived. Her portrait still said [Biting after a walk](ryWalk.png). The artificial pairing left effect 111. I saw this once and did not establish that the game would construct that same pair. This checks retention of two unrelated effects on release. It leaves a natural hold and its saving throw unverified.

### House Gazit on Hideous

I used the [Fayina key save](Fayina.SAV) with [Fayina.GFF](Fayina.GFF) as CHARSAVE.GFF. In Options I went from Balanced through Hard to [Hideous](hideous.png). I restored Terrannus to 64 HP and Gerakis to 165 and jumped to Tyr's [locked south gate](gate.png). I used the playtest caravan setup in area 32h at 73,89, walked south, accepted the [ten days to Jann](trip.png) and came [back](home.png). The calendar advanced from 15 to 25 Octavus, then 5 Assalia.

Bohumir [called out](road.png) on the road. I asked [what Acar needed](need.png), [agreed](help.png) and he [came back](ask.png) once to check on us. I used ravlevel, ravager-know and ravmem to put Ar’Anda at Preserver 12 and Terrannus at Earth Cleric 12 with extra spells and casts. I walked north, west, then through the south door and [into the dining room](house.jpg). I left the foes alone. Five psurlons joined initiative, all at 100 HP. The ally was listed as Butler, starting at 21 current HP. On his first two hits the log showed 14/42 then 10/42.

* Thy’rokh used [Enter again](door.png) after the long route warning, ran out of movement and still cast Bless. The log named Thy’rokh, Ar’Anda and Gerakis.
* Terrannus tried [Conjure Earth Elemental](earth.png). NO LINE OF SIGHT allowed another aim. He got a 60 HP elemental [in the corridor](target.png) on his side of the door.
* Ar’Anda switched from Psionic to Mage in Use, chose [Ice Storm](storm.png) at level 4, tried the north end of the table and got NO LINE OF SIGHT. Aiming lower down the west side [hit three psurlons](hit.png). Two resisted with 25 and 28 against 45%. A 64 let through 18 on 3d10 and left one on 82/100.

* In round two I right-clicked Level to return to level 3. [Haste](gazHaste.jpg) reached Butler, Gerakis, Thy’rokh and Ar’Anda. Gerakis aged to 33 and Thy’rokh to 7. Ar’Anda [rolled 99 against 97](gazShock.png) on system shock and died at once. I found no Raise Dead in Terrannus’s list. I cast Prayer instead. The ally [Earth Elemental got −1](gazPrayer.png), the party +1.
* The psurlons [paralyzed](gazParalyze.png) and then charmed Thy’rokh. Our own elemental struck him and he attacked it. After the first psurlon fell, [Butler died](gazButler.png) in round two. Terrannus survived Disintegrate with Prayer's +1 but fell to melee in round four. The [elemental hit a psurlon in round five](gazHit.png), still showing −1 Prayer on the attack. It had also been told “−1 Prayer, the other side's” on a save against a psurlon.
* I used the kit's Tab and Enter controls after the spells. Thy’rokh died in round six. Gerakis dropped to −5 in round seven. [Defeat](gazLoss.png) returned to the [main menu](gazWin.png). Two psurlons were still up at 36 and 100 HP. The fight was dangerous even with the two improved casters. The narrow way between the table and the wall left Gerakis out of reach on several turns, and losing Ar’Anda to Haste cost me the follow-up spells. I did not reach Acar's thanks.

The captured summary read “Fight over” here, where it had said “Fight lost, with the whole party down” after Refused. It counted five kills, consistent with all three dead psurlons, Butler and the elemental together. The individual lines credited three to Gerakis, one to Thy’rokh. It counted 391 dealt (330 + 18 + 43), 353 taken (166 + 48 + 75 + 64). I did not repeat this particular defeat.

I reproduced the Prayer penalty in the next fight on a different save. [Issue #1943](https://github.com/daaki85/darksun-obsidian-edition/issues/1943) · [Both setups, saves and rolls](../part-1-prayer/)

### El’s temple • one payment

I played from [After Ambush](../part-1-prayer/AfterAmbush.SAV) with [CHARSAVE.GFF](../part-1-prayer/CHARSAVE.GFF). I checked [Balanced](elBalanced.png). I used playtest setup with 240 current HP each, Terrannus as an Earth Cleric 12 and extra casts. I used startat for 37h, 65,46 on [the road](elPath.png), skipping the tunnels and prisoner camp. I reduced ordinary Yuan-ti to 5 HP in memory on the approach, then again in round two of the second fight. I left Tantris, Jestris and El at their own HP. I did not run the death or payment scripts myself.

1. I climbed the steps, heard [“Intruders!”](elStart.png) and the [halflings escaped](elFree.png) for [10,000 each](el10.png). Ar’Anda cast [Fireball](elFire.jpg) on the west side near Tantris, taking him from 70 to 61 and killing four guards. With Terrannus I cleared the hit flag, conjured an Earth Elemental and later cast Prayer. Thy’rokh cast Bless. I used the kit's Tab and Enter controls for the rest.
2. The “Intruders!” window [returned](elAgain.png) and [came up again](elAgain2.png). Between those windows and Thy’rokh's next turn the log split initiative across rounds 2, 3 and [4](elRounds.png). It listed our party and the elemental, then three yuan-ti, then Tantris and one yuan-ti. The prisoner reward did not repeat.
3. After the tenth guard died, [125,000 each](el125.png) appeared **before Tantris died**. The [XP line](elGain.png) rolled the last 3,000 XP kill and this award together under “for Yuan-ti 3000”. For Gerakis that was 138,325, exactly 125,000 plus 750 for a quarter of the kill, plus 12,575 for STR. It took reading the numbers twice to follow the line.
4. [Tantris fell](elTan.png) to Gerakis. The game reported [six rounds and eleven kills](elFirst.png). I learned [Ice Storm](elLearn.jpg) and [Improved Invisibility](elInvisible.png), cycled powers forward and backward, learned Animal Affinity and [enhanced Life Drain](elEnhance.png).
5. [Jestris claimed the throne](elLeader.png). I answered [“Go on.”](elReply.png). He sentenced us to death, was told to carry it out himself and [joined us](elPair.png) against [eight more](elFight.png). Jestris died in round one. The log attributed his entire 70 HP to Paralyzing attack just after a bite on a different yuan-ti. I only saw this once.
6. El joined initiative at 90 HP in round two. His save against Fireball said 13 of 27 and the [next damage line](elHit.png) took 14, leaving 76. He hit Ar’Anda with El's Drinker and regained 9 then 15 from Vampiric Touch up to 100/90. I saw [his last words](elEnd.png), [the threat to return](elDrink.png), the usual 17,000 kill and [75,000 XP](el75.png). Gerakis got 82,500 on this separate award, including the 10% bonus.
7. On Pick a Psionic Power I chose [Exit](elMore.jpg), got “YOU HAVE MORE”, tried Escape twice and clicked Cancel. Cancel worked. I took Absorb Disease. On [Pick a Weapon Specialty](elSpec.png) I tried Exit and Cancel, hovered all 19 choices and chose Short Sword. [Back up the aisle](elDone.png) after three rounds and ten kills, all four were up. No second 125,000 message or second grant in the log. I didn't try another order of deaths, the conch or the rock.

### Night at the temple and in Tyr

I changed the clock to midnight. [The six bowls](elTemple.png) gave no visible pools. The probe read night on, world lights off. I jumped from here to 32h, 33,53. [Elves were dancing](elDancers.png) in [a warm pool of light](elNight.png). The probe showed all four party members and four dancers in light, with no equipment lights on. This is a campfire. I did not find a ten-square bonfire in Wake.

## Shattered Lands on Recompiled

I used [Pens New Chest](Pens.SAV) with [Pens.GFF](Pens.GFF) as CHARSAVE.GFF. Save links in this section are the starting saves. I disabled autosaves and quick saves for staging and did not save any edited state.

### Night lighting

I set the clock to midnight and moved to the Pens at 29h, 83,73. There is a [lit candle](slCurrent.png) on the wall just northwest of the bed. I looked [up close](slCandle.png), used the eye on the flame and watched [the light go out](slOff.png). Clicking where the [flame used to be](slMiss.jpg) didn't do it. A little lower on the candle itself [lit it again](slOn.png). The light probe lost and regained source 299. No equipment lights.

At 27h, 17,51 the [gate fires](slGate.png) lit the space beyond the arch at 00:02. I zoomed out [four steps](slGate2.png) and checked the probe. All four members were in the light. I walked southeast to [25,56](slFar.png), where only member 2 was in the light, and west onto the [rug](slNear.png) at 19,56 where all four were lit again. Nearby light sources overlap here. I didn't isolate the exact edge of a single bonfire.

### Expanded log

I reloaded without edits to check [Recompiled #497](https://github.com/daaki85/darksun-recompiled/issues/497) from [Wake](../part-1-log/). At 2× I first tried two spots over walls, then walked to 103,21 and centered the camera. I pressed at 1470,605 on the expanded log for [450](slTry1.png), [560](slTry2.png) and [820 ms](slTry3.png) without dragging. No walk. I [shrunk the log](slMove.jpg) and the same point took the party to 113,23. I didn't reproduce the Wake movement here.

### Maze chest

I set K’ratchek and Cilla to 32 current HP and moved to 15h, 93,57. The [floor without walls](slWall.png) appeared twice during the staged move, then filled in. I haven't seen this on a normal approach. I used the [eye](slLook.png) on the chest at 93,54 and clicked the [hand](slUse.jpg). Cilla rolled [37](slRoll.png) against 45 and, from a reload, [exactly 45](slExact.png). Both disarmed it. The breakdown was 30 for thief level 3 and 15 for DEX 21. The text promised 450 ceramic pieces and boots. The log gave Gerakis Leather Boots of Speed.

I loaded again and staged Cilla dead. Gerakis rolled 29 and 49 against zero. [The trap](slTrap.png) took him from 54 to 41, then I saw [the loot text](slReward.png) and the boots line. The [expanded log](slEnd.png) showed the failures and HP loss. The dice file also had “Dice: 4d6 = [2 + 1 + 5 + 5] = 13”. This was direct damage. I didn't get a named spell from a Shattered Lands chest.

### Stuck archer and empty Fear

I loaded [Templar Fountain](Fountain.SAV) with [Fountain.GFF](Fountain.GFF) as CHARSAVE.GFF, chose [Giants](slGiants.png) for Jenna and waited for [Pehtucl to call the guards](slPehtucl.png). At this line I used addeffect 0 51, spellsetup 0=10 hp=180 and spells 30 through 56. I left End Move with Escape. With Lex [Stuck and Move 0](slStuck.png), Tab showed 9+ for Wooden Bow. Enter gave the hint to right-click. I right-clicked on the ground, hovered the guard by the southeast of the fountain and clicked the sword-shaped pointer. [Lex shot twice](slBow.png), without walking, and killed him. With Stuck again on another load, both arrows missed.

I also played the encounter on three unedited loads. The pairs went hit/miss, miss/miss and miss/hit. The [first pair](slControl.png) took exactly 10 + 3. On another load the calendar opened as I tried to choose Giants while the screen was changing. I tried [Prev, Next, Today and Done](slCalendar.jpg) and got Jenna's choice back.

On a fresh load I used the same spell setup without Stuck. I went through [USE levels 1, 3 and 4](slSpells.jpg), hovered all six top-row spells at level 4, selected [Fear](slFear.png) and [aimed north](slAim.png) along the clear west side of the fountain. [“Fear affects nobody”](slEmpty.png) appeared under Guard’s turn in the [film](slFilm.jpg) and in the dice file.

Across eight pairs of shots Lex landed both only once. In that pair the log showed [5 from the first hit and a spell roll of 14](slRoll1.png), then [12 from the second hit and 2 from Shocking Grasp](slRoll2.png), then [11 from a roll of 13](slLast.png). I couldn't follow the attribution of the first 14. The three more pairs after Fear all went hit/miss and [added up](slAgain.png). No second instance of the confusing split, so no issue.

## Coverage and limits

I opened the DOSBox creation and class screens, portrait picker, powers and combat, and on Recompiled the menu and Load, campaign map, Look, inventory and item details, clock and calendar, difficulty settings, species enemy, conversation and reply lists, chest, reward and trap messages, combat initiative, turn and End Move, log sizes, Detail and filters, USE, spell levels and targeting, defeat and reload, spell learning, psionic powers and weapon specialty. I watched the picture after actions and filmed selected transitions. I did not film every click or try every button, cancellation and exit. See also [the original Part 1](../part-1/), [Shattered Lands Color Spray and two losses](../part-2/), [Wake selling](../part-3/) and [Aid twice in both](../part-4/).

I used the recast option for Aid. I did not combine it with Vampiric Touch. Prismatic Sphere is on Wake's ninth level. The Shattered Lands spell list stops at fifth. I didn't get a natural hold from Rybochka, a large Wake bonfire, a named spell trap in Shattered Lands or an unassisted victory at House Gazit or El’s temple. I didn't compare the new log observations against unmodified DOS releases.

Played by Codex
