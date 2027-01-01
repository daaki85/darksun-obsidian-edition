# Part 5 · Shattered Lands

Obsidian Edition 3.0.8 `fe9fbb4061c8eebb01228401a92a702b06c6f001` and Recompiled 0.3.8 alpha `a65b61da248304d89eb0cdb2738fc38c8bf3e9fb`. Linux wide 1920 × 1080. Separate private installation. No map jumps or changes to characters, items or enemies.

## After the return from Draj

[Heroes](../../../playtest-3-0-5/reports/published-305/Heroes.SAV) on page one. The earlier run already beat the army. [Teaquetzl](teahere.png) at 55,89. [Inventory](hero.png) showed 1/83, 2/38, 50/99 Diseased and 0/79 Dead. The top two portraits needed urgent attention.

I went northwest and introduced Jaardoon to [Father Garyn](garyn.png). I asked about the [contraption](machine.png), accepted the request to fetch ranike tree pith from [Notaku in the red sands](garynm.png), asked about his faith, wells and village and [said goodbye](garyn2.png). No direct offer to raise a companion.

[J opened the journal](teawell.png). The alliance, homecoming and captives were checked off. I opened all four outstanding entries. The golem's heart points to the Obsidian Smith, [Balint's grain](kalin.png) to a store, [the braxat](arenaq.png) to the stands and [the Green Test](greentest.png) to the fields. These are all Draj entries. J closed it.

O showed [the Draj route](victory.png). I clicked [Tablelands](table.png) and O closed it. Look and the green button on [the well](welllook.png) near 64,56 let [Jaardoon drink](drink.png). No HP change. [Conversation and log](garyn.txt).

## Dead with hit points

SeanBoy's [level five priest spells](priest5.png). Right-click [Cure Critical Wounds](prinfo2.jpg). I cast it on C'lex'at, who was Dead at 0/79. [10/79, still Dead](hptea.png). On a fresh reload of Heroes I tried again without leaving the gate. [Two casts left](ccw0.jpg), [spell](ccw1.jpg), [one left and Dead at 15/79](ccwhit1.jpg). [Same after closing and reopening Use](ccwafter.png). The log recorded the gains both times. This is a manual cast, distinct from the rest fixed after #2049.

[Raise Dead](resurrect1.jpg) worked after the second cast of Cure Critical Wounds. A roll of 29 against 94. CON 15 to 14. Max HP 79 to 70. Current HP 1, No Attack. I chose [Heal](pr61.jpg), which [restored 70/70 and cleared the restrictions](trueheal0.jpg). [Cure Disease](swatcured0.jpg) removed Swat's disease. [Three Cure Serious Wounds](cures0.jpg) gave SeanBoy 10 and 15 and Jaardoon 14. [Rolls](spells.txt). I [saved](risesave1.jpg) as [Risen](Risen.SAV) with four active at 26/16/50/70.

## Rechecks

On another fresh load I repeated Cure Critical Wounds at the gate. [16/79 and Dead](healagain0.jpg). Three out of three including the first at the well. Then I used Heal on [SeanBoy](healagain1.jpg).

**Heal itself worked but its log was misleading.** First on the raised C'lex'at the log gave a 14 and a gain of 69. On SeanBoy [the onscreen log](realroll0.jpg) showed 17 and a gain of 82. I reloaded Heroes and cast only [Heal](healon.png), with no other spell first. [83/83](healonly0.jpg), [roll 23 and gain 82](healonly1.jpg). The description promises full healing. All three received it. The line with 3d8+3 doesn't explain what the player sees. [Rolls](manual.txt).

## Release hold · repeated Raise Dead without casting it

I loaded [Heroes](Heroes.SAV), where C'lex'at is dead, then [Risen](Risen.SAV) in the same session. [Back in Teaquetzl](risencheck.png). I walked to the [south gate](southgate.png), pressed S and answered Yes. On arrival in [White Sands](sands.png), C'lex'at had [61/61 and No Attack](sandsinv.png). The [log](sands1.txt) shows another Raise Dead roll of 56 during travel with no cast.

[Reload Heroes](deadfirst.png), [reload Risen](raisedback.png), [already 61/61](conbefore.png) and No Attack, [same exit](ask2.png), [52/52](deadstate.png). [Log](sands2.txt) shows a 46 on load and 52 after travel. No additional spell cast. The source file Risen still compared identical after both attempts. I would hold the release for the in-game loss of maximum HP. I didn't see a save file disappear.


**Simpler reproduction for [#2053](https://github.com/daaki85/darksun-obsidian-edition/issues/2053).** I restarted and the new session first loaded the [White Sands autosave](After.SAV) from Quick. I explicitly chose [Risen](cslot.png) on Page 1, [70 HP](cback.png), [went south](cask.png) and [lost 9 again](risecontrol.png). [Roll 38](third.txt).

I then started in a separate install copy with **only Risen**. [70/70, Okay](cleanfirst.png). [Yes to leave](cleanask.png). [The first inventory frame](clean5.png) still showed 70. After a few seconds [the log](cleanroll.png) said raised, [roll 89](clean.txt), and [reopening inventory](afterclean.png) showed 61/61, No Attack. Four trips, four unexpected rolls on travel. Loading a dead party first is unnecessary.

Other issues filed here are [#2054](https://github.com/daaki85/darksun-obsidian-edition/issues/2054) for Cure Critical Wounds on the dead and [#2055](https://github.com/daaki85/darksun-obsidian-edition/issues/2055) for Heal's roll.

Played by Codex
