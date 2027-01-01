# Part 5 · Shattered Lands

Obsidian Edition 3.0.8 `fe9fbb4061c8eebb01228401a92a702b06c6f001` and Recompiled 0.3.8 alpha `a65b61da248304d89eb0cdb2738fc38c8bf3e9fb`. Linux wide 1920 × 1080. Separate private installation. No map jumps or changes to characters, items or enemies.

## After the return from Draj

[Heroes](../../../playtest-3-0-5/reports/published-305/Heroes.SAV) on page one. The earlier run already beat the army. [Teaquetzl](teahere.png) at 55,89. [Inventory](hero.png) showed 1/83, 2/38, 50/99 Diseased and 0/79 Dead. The top two portraits needed urgent attention.

I went northwest and introduced Jaardoon to [Father Garyn](garyn.png). I asked about the [contraption](machine.png), accepted the request to fetch ranike tree pith from [Notaku in the red sands](garynm.png), asked about his faith, wells and village and [said goodbye](garyn2.png). No direct offer to raise a companion.

[J opened the journal](teawell.png). The alliance, homecoming and captives were checked off. I opened all four outstanding entries. The golem's heart points to the Obsidian Smith, [Balint's grain](kalin.png) to a store, [the braxat](arenaq.png) to the stands and [the Green Test](greentest.png) to the fields. These are all Draj entries. J closed it.

O showed [the Draj route](victory.png). I clicked [Tablelands](table.png) and O closed it. Look and the green button on [the well](welllook.png) near 64,56 let [Jaardoon drink](drink.png). No HP change. [Conversation and log](garyn.txt).

## Dead with hit points

SeanBoy's [level five priest spells](priest5.png). Right-click [Cure Critical Wounds](prinfo2.jpg). I cast it on C'lex'at, who was Dead at 0/79. [10/79, still Dead](hptea.png). On a fresh reload of Heroes I tried again without leaving the gate. [Two casts left](ccw0.jpg), [spell](ccw1.jpg), [one left and Dead at 15/79](ccwhit1.jpg). [Same after closing and reopening Use](ccwafter.png). The log recorded the gains both times. This is a manual cast, distinct from the rest fixed after #2049.

[Raise Dead](resurrect1.jpg) worked after the second test of Cure Critical Wounds. A roll of 29 against 94. CON 15 to 14. Max HP 79 to 70. Current HP 1, No Attack. I chose [Heal](pr61.jpg), which [restored 70/70 and cleared the restrictions](trueheal0.jpg). [Cure Disease](swatcured0.jpg) removed Swat's disease. [Three Cure Serious Wounds](cures0.jpg) gave SeanBoy 10 and 15 and Jaardoon 14. [Rolls](spells.txt). I [saved](risesave1.jpg) as [Risen](Risen.SAV) with four active at 26/16/50/70.

## Rechecks

On another fresh load I repeated Cure Critical Wounds at the gate. [16/79 and Dead](healagain0.jpg). Three out of three including the first at the well. Then I used Heal on [SeanBoy](healagain1.jpg).

**Heal itself worked but its log was misleading.** First on the raised C'lex'at the log gave a 14 and a gain of 69. On SeanBoy [the onscreen log](realroll0.jpg) showed 17 and a gain of 82. I reloaded Heroes and cast only [Heal](healon.png), with no other spell first. [83/83](healonly0.jpg), [roll 23 and gain 82](healonly1.jpg). The description promises full healing. All three received it. The line with 3d8+3 doesn't explain what the player sees. [Rolls](manual.txt).

## Release hold · repeated Raise Dead without casting it

I loaded [Heroes](Heroes.SAV), where C'lex'at is dead, then [Risen](Risen.SAV) in the same session. [Back in Teaquetzl](risencheck.png). I walked to the [south gate](southgate.png), pressed S and answered Yes. On arrival in [White Sands](sands.png), C'lex'at had [61/61 and No Attack](sandsinv.png). The [log](sands1.txt) shows another Raise Dead roll of 56 during travel with no cast.

[Reload Heroes](deadfirst.png), [reload Risen](raisedback.png), [already 61/61](conbefore.png) and No Attack, [same exit](ask2.png), [52/52](deadstate.png). [Log](sands2.txt) shows a 46 on load and 52 after travel. No additional spell cast. The source file Risen still compared identical after both attempts. I would hold the release for the in-game loss of maximum HP. I didn't see a save file disappear.


**Simpler reproduction for [#2053](https://github.com/daaki85/darksun-obsidian-edition/issues/2053).** I restarted and the new session first loaded the [White Sands autosave](After.SAV) from Quick. I explicitly chose [Risen](cslot.png) on Page 1, [70 HP](cback.png), [went south](cask.png) and [lost 9 again](risecontrol.png). [Roll 38](third.txt).

I then started in a separate install copy with **only Risen**. [70/70, Okay](cleanfirst.png). [Yes to leave](cleanask.png). [The first inventory frame](clean5.png) still showed 70. After a few seconds [the log](cleanroll.png) said raised, [roll 89](clean.txt), and [reopening inventory](afterclean.png) showed 61/61, No Attack. Four trips, four unexpected rolls on travel. Loading a dead party first is unnecessary.

Other issues filed here are [#2054](https://github.com/daaki85/darksun-obsidian-edition/issues/2054) for Cure Critical Wounds on the dead and [#2055](https://github.com/daaki85/darksun-obsidian-edition/issues/2055) for Heal's roll.


## White Sands on foot

I kept playing from that fresh launch. [Three mastyrials intercepted us](slaadopen.png) near 57,18. I chose End Turn for C'lex'at, then used Computer Control. [Seven rounds and three kills](mast5.png). SeanBoy hit ten of eleven, dealt 189 and killed all three. Swat dealt 19. Jaardoon went down at −2, took 30 more and died. Swat came round at 1. [11/0/1/61](mastuse.png). No attacks credited to C'lex'at, who still showed No Attack. Winnable but costly. The unwanted Raise Dead restriction makes this a poor test of the ordinary party's strength.

[Combat log](fight.txt), [autosave](Fight.SAV). Swat used both fourth-level casts on [Blood Flow](swatheal1.jpg) for 4 HP to Swat and 3 to SeanBoy. [Saved](white51.jpg) as [White](White.SAV).

I headed south past [the rock face](pass5a.png) and [cacti](pass5.png). Two interrupted stretches with the walking helper, but I could carry on. [Egrus](egrus5.png) near 23,83 sent me to [a dead messenger](readscroll.png). I asked about his village. [World map](scroll5.png).

Walking east from him brought [five guards and two defilers](defnear.png). The first defiler's Fireball and the second's Ice Storm each killed one of their own guards. The specialized club hit C'lex'at for 13, consisting of a 3 on the large-target d3, +2 specialized and +8 Strength. [Defeat in round one](defpass.png) with 64 dealt and 80 taken. [Log](guards.txt). Only two companions could attack. I'd avoid this patrol until fully recovered. It doesn't establish unfairness for a healthy party. The map could already have been visited on the old playthrough.

I went back to [White](whslot.png) and [reloaded](whreload.png). [Egrus warned about the coming army again](egrepeat.png) when I asked who he was. [Journal](alliancej.png) says the army of Draj was broken. [Home](homej.png) also refers to the rescued serf. [Second talk](talkagain.txt). Filed as [#2056](https://github.com/daaki85/darksun-obsidian-edition/issues/2056). This reads like an old warning, though it's possible he doesn't know what happened.

I selected [Fields, 2 hours](allj.png) on the world map and clicked Travel. [Arrival](fields5.png) at the northern gap. [The Green Test](farmlist.png) said after dark. [Calendar](farmtime.png) showed 09:57, 18 Macro.

Selecting Draj on the map at the fields gave [No road you know leads there](goDraj5.png). I travelled back to Teaquetzl instead, six hours by the map. [The warrior at the gate](warrior5.jpg) already celebrates the victory that Egrus still fears losing.

## The Green Test

I took the regular six-hour route back and walked to [the east side of the fields](backfield.png) at night. D twice let me [follow the ditch](hemp.png) into [the hemp](hempname2.jpg). I saved as [Hemp](Hemp.SAV) at 22:00. This used the same working slot as White. The two files in the report are separate. [Chimali called](chimon.png), H [centred the action](chim2.png), Look and the lips gave [her questions](chimbefore.png). I told her Ohtli looked terrified. She hadn't eaten for two days before her own test. I said we were ready. [Light between his hands](explain5.png).

The hemp turned to ash. [Moon Priests and Jaguar Warriors](ash1.png) came out onto the track. [Chimali ordered them to kneel](ash3.png), [nothing happened](ash4.png) and [the fight began](ash6.png). The lotulis showed Crusader and the obsidian long sword showed specialization. C'lex'at was attacking again by this fight. [Defeat](ash5.png) in three rounds, no kills, 37 dealt and 80 taken. [Log](hemp.txt). I would bring a rested, living party here. I didn't reach Ohtli's verdict or the other three unfinished errands, get the pith or replay the army and credits from before Heroes. I didn't start a separate early campaign from Wave. I used wide/film.sh, sampled changed frames and tried controls as I went. I didn't test every button or way out of every window.

## Cross-check in Wake on the Part 5 pair

[Byfire](../part-2/wake/Byfire.SAV). U and [Meggyn](meggyn5.jpg), switch from Mage to Cleric. I used [Cure Light Wounds](priestw.jpg) on Clk'whrr. [A slot was spent](clkw.jpg), the die rolled 6 and [the dead character stayed at zero](wkcurrent.jpg). Meggyn's priest pages went from [three](wpr3.jpg) back to [one](wpr4.jpg). This was a similar spell, not a direct check of the two higher-level spells.

I then loaded [the living party](../part-1/rest/Jcokwasd.SAV) at the same inn. [Before](wkloadlive.jpg) and [after eight hours](wkafterlive.jpg) the four were at 49/64/75/165. No Raise Dead line in the [log](wakecheck.txt). Ar'Anda went 130 to 109 to 130 PSP, as expected. I didn't have a direct Wake counterpart to a freshly raised and healed character travelling to a new area.

Played by Codex
