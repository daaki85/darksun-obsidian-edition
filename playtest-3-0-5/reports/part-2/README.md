# Part 2 • Release changes

Dark Sun Recompiled 0.3.5 alpha `317a91ee281583fe13bb07672ac74b56b346d5d7` with Obsidian Edition 3.0.5 `44fe21f1929befc0309c4e27235710b06b01358b`. Linux, software rendering, 1920 × 1080 wide.

I rebuilt from the new pair with the Part 1 compiler setting and used the 3.0.5 kit and wide/film.sh. I also read the updated check list at 5db6e432d, including defeat summaries and allied kills.

## Game picker

I used my own Linux staging of this pair with the older release's bundled build tools. I left the mod out of one copy on purpose. Choosing [Shattered Lands](missingsl0.png) and [Wake](missingw1.png) explained where to put the folder and to start again. Enter and Escape returned to the picker.

In the complete copy I selected a source folder and chose Copy. Both new editor layouts came across. I chose [Build Both](p2build0.png) and read [the progress panel](p2both0.png). [Escape hid it](p2cancel0.png) while work continued in the Loader, as the guide says. Trying to copy from that busy version in another Wake picker gave [a useful warning](p2wlock0.png) telling me what to close. “Close the old version first” was a little confusing since both were named 3.0.5.

## Area editor

I made [Silt Sea north as area 98](edslt3.png) and [Forest as area 91](edwcreate4.png) in separate private copies. I used the editor's Test from here button.

**Wake passed.** I started with IN THE ROOST. One step took me to [35,22 in the Forest](ewforest0.png), area 91. I walked west, saved Path while moving and then made [Rock](Rock.SAV) in slot 3 when the party [had stopped beside the doorway](ewstay0.png). I [walked back east](ewstay6.png), pressed F2 and chose Rock. [Back at 27,21](ewback0.png) I clicked twice to walk on, using H in between. I [reached 33,21](ewcont3.png) with no snap back to the start. On quitting, the original Roost save matched the supplied file byte for byte. The test saves were under area-test-saves/made-in-test.

**Shattered Lands passed.** From PENS I walked into [area 98](esground0.png). I walked west and [saved Sand](essave6.png) at 21,22, went east and used F2. I [returned to 21,22](esreload4.png) and [walked on to 26,24](escontinue2.png). The original was restored byte for byte. [Sand](Sand.SAV) remained in made-in-test too. The warning before both tests says the saves are not kept, so I wouldn't have thought to look there. [Issue 1967](https://github.com/daaki85/darksun-obsidian-edition/issues/1967) covers the almost invisible Save As filenames in both editors.

## Wake

I had [Acar thank the party](wothanks0.png) in 3.0.4 and made [Thanks](Thanks.SAV) there. This was the helped party from the supplied psurlons-beaten setup, with 150 HP. Loading it in 3.0.5, I looked at Acar and chose the lips. After his greeting he said the reward would be [“much more substantial”](acarhint0.png) if we stopped the psurlons coming through his tapestry. His reply about the tapestry followed my question.

- [x] #500 and #501. In Aleka I walked to the purple chest between the jars and the table, opened it, right-clicked the gem and pressed T with INFO showing. [Clean return to the map](waT2.jpg). Khamarr took the gem, Lanthazla the bracelet and bone gythka.
- [x] #502 and #503. At Tasarla's I sold a gem for 1,350, declined 1,620 for the spellbook, then accepted it. [Film](wj2sale.jpg). Correct log and purse, no repeat of the flash.
- [x] M, U and I closed their own windows. I carried weapons over the backpack and along the equipment slots. No trail of shine. I clicked the next portrait with INFO showing, then inspected that character's sword. [The new detail matched the new owner](wsh21.png).
- [x] [Middle drag](wpan0.png), right edge, moving the pointer away and [H](wpan3.png) at Tasarla's. I could get the party back. No controller here.

Both builds completed in the picker. The [Loader confirmed both were ready](gazt0.png). The test-save warning is [issue 1969](https://github.com/daaki85/darksun-obsidian-edition/issues/1969).

### The tapestry

I used the kit's gazit-tapestry-given party and startat.py for the quest flag and return to Tyr. The first --run step reported NOT MOVED while the party was in 3C. I continued with the two area commands. The known Jann and psurlon HP lines showed up on that test jump. I left the party as supplied at 120, 74, 68 and 49 HP. [Garzak turned on us](gazinto0.png).

**[Hard](gazhard1.png)** brought Garzak (153 HP) and three psurlons (75 each). I fought with Tab and Enter using the kit, with no pre-buffs. [Dag reached Garzak](gazstart3.png) and hit with his dagger. JohnBoy dropped a psurlon in round two. Morg fell that round, Dag in the third. By [round four](gh40.png) a psurlon with 24 Strength hit JohnBoy for 19, 21 and 23. I left the [defeat card](gdef0.png) up more than five seconds. [The log](Hard.txt) said “Fight lost, with the whole party down” in round five. JohnBoy and Morg were up to 1 HP, but it counted the loss. One kill, 177 dealt, 311 taken. The HP losses add up exactly. JohnBoy alone did 160 of the 177. Garzak still had 136 HP. [The last lines were visible after dismissal](gdefexit0.png).

**[Hideous](ghid1.png)** from the same save, with Dag's [Prayer](ghprayer4.png) on all four before [Garzak spoke](ghpr2.png). This time it was 204 HP and four psurlons with 100 each. [Mass Domination failed](ghmid0.png). Even so, we lost three members by the end of round two. The psurlon that hit Morg for 19 and 26 in succession left him with 4 HP. Another finished him. I used a screen match to click [the card](fastdismiss.png) as soon as it appeared. The [log](Hideous.txt) got the loss right again, three rounds, 0 kills, 131 dealt (6 + 15 + 23 + 5 + 23 + 16 + 20 + 23), 311 taken. Prayer was in the rolls. No false “takes none” or “can't reach” between hits in these two logs.

**Can this party win?** I couldn't win either attempt. On Hideous even getting all six of JohnBoy's blows to land left 473 of 604 enemy HP. A second hard hitter, better protection for the casters and focused targeting would be worth another try. I wouldn't call either fight unwinnable based on these two runs. This tests a particularly weak approach for the wizard, who fought with his staff.

At the Elder Brain I tried to reach the tank during the mind flayer fight. I saw Control Body give Ashara −6 to hit when she took a swing at Durny. I didn't get a damaging roll on the barrier.

## Shattered Lands

- [x] **Spectators' XP repeated** on the ready-made party. This time Celgor died and we got credit for the two sligs. No HP dealt or taken, two kills. [Issue 1970](https://github.com/daaki85/darksun-obsidian-edition/issues/1970) includes [the log](Exhibition.txt) and the different outcome on the first pair. The earlier 3.0.4 level-ups did not repeat here.
- My staged folder stalled twice on Load with an extra SAVE11.SAV. I had given a test save an unsupported filename. Using SAVB01.SAV for that slot instead, the title load and [F2](srF1.png) worked. The ten-file limit per prefix is documented in DEVELOPMENT-SCREENS. I saw no loss and could not produce this by saving normally.
- [x] **Thornwall.** I jumped beside the [rack](srway5.png) in pens-thornwall-rack, inspected [the first weapon](srtake0.png) and pressed T. [Gerakis](srtake2.png) took Bone Thornwall +1, two polearms, a quarterstaff and a metal axe. The carried flag became 1. Semyon was absent. In semyon-rack-user a guard sounded the alarm when I approached the rack. I reloaded and staged just the carried flag (758) and a move to the pen with startat.py. [Reply 4](son35.png) paid [250 XP per member](sonwin1.png) under the stone sun and [disappeared from the menu](sonwin3.png). Each two-class sheet rose 137 (125 plus 12). Cromwell 10,620 to 10,757, Balthbeorn 9,736 to 9,873, Finster 9,599 to 9,736, Cenna 8,609 to 8,746. These were separate pickup and reward checks.
- [x] **Reward sound outside the arena.** The old save loaded with effects off. I repeated the reply with [effects on](son20.png). SDL disk capture at 49,716 Hz and soundheard.py gave r = 0.97 for sound 53 against 0.01 and 0.02 for 37 and 36. With effects off it was 0.00.
- [x] **Mirlon #1951.** I used mirlon-stuck-user, n136=1 to close Kurzak's call, startat for 36,89 and inside the room, and giveitems to fill packs. Mirlon said [“Just in this room”](smir1a0.png), walked west and [noticed Pehtucl was gone](smroom0.png). I asked for [the gem](smnl21.png). The first time the fourth pack was still being filled when Seneca got the gem, so I redid it. Twice I verified all four packs were full, and twice Mirlon [said he kept it](smstop33.png). On the second run I removed one test item from Ester's slot 25 with dropcell, kept Zulak's pack full and [asked again](smtryagain3.png). The answer was “Take it!” and [Ester had Mirlon's Gem](sge2.png). No loss.
- [x] **#500 and #501.** [Gifts](Gifts.SAV), Teaquetzl, chest to the left. Right-click the arrows, then T. [Clean return](sgT.jpg) and all four items logged. M and U each opened and closed their screens. I carried Swiftbite over the backpack and put it back. [The +2 sword](sgshine4.png) and then [Ulf's axe](sgshine6.png) both appeared with the correct owner. No trail of shine.
- [x] **Reply transitions.** [#512](https://github.com/daaki85/darksun-recompiled/issues/512) has the two films with Semyon and the [starting save](Semyon.SAV). The undimmed map appeared for 100 and 167 ms. In [Acar's talk](acarhint.jpg) the answer appeared over the old reply list for roughly 100 ms. Different symptom, one recorded example there.
- [x] **Algernon #1947 and #1948.** Two [loads](Algernon.SAV). [Swiftbite](sal31.png) now matches the weapon. Choosing Nothing, the lower arrow and None for now gave [a goodbye](sal42.png) without a second offer. [#513](https://github.com/daaki85/darksun-recompiled/issues/513) shows his next speech appearing over the previous choices, also visible once with Acar.
- [x] **Inventory shortcut failure** in [#1975](https://github.com/daaki85/darksun-obsidian-edition/issues/1975). I alone toggled. I, right-click sword, Escape, I, I left inventory open on two fresh loads. Escape worked.
- [x] [Middle drag](smap20.png), right edge, move away, [H](smap23.png). The manual view stayed put until I brought it back.
- [x] **Tab and Enter #1946** worked at the White Sands crowd even with recording running. [T'Sharr](slhow6.png) and [Ulf](slhow21.png) hit. [Railune](slrail1.png) rolled and missed with both hands. It also worked at House Gazit.
- [x] **Mastyrial #1949.** Sting, southeast through the gap. [Log](Sting.txt) showed 33 to 39 as one 6 HP regeneration, then two separate 3 HP lines to 42 and 45. No healing from poison. [Defeat](ssdie4.png) after seven rounds with a long wait on the card, 42 dealt, 167 taken and no kills. The mastyrial ended at 48 (60 – 42 + 30 recovered). Once I saw “T'Sharr has died” and then “T'Sharr falls Out Cold, bleeding at -4 HP”. Treat this as a lead only.
- [x] **#502 and #503** at Celgor's. [Sale film](sltrade2b.jpg). I took 1 ceramic for Gerakis's Wooden Club and got the correct line in the log after Farewell. No leftover pieces from the shop. The same brief bright map as #512 between lines of talk.

### At the fountain

I loaded [Fountain](Fountain.SAV) twice. I gave the party powers 2, 3, 4, 5, 17, 29 and 32 and 200 PSP with setmem. I used 200 party HP and gave the other side Mass Domination after the first barrier in the [first fight](Fountain.txt). In the [second fight](Static.txt) I left HP and foes alone.

- [x] **Graft Weapon.** [Lex](sgraft1.png) spent 10 PSP. Both +1 to hit and +1 damage appeared in [his attack on the Templar](slexatt2.png), a hit for 10.
- [x] **Ballistic Attack.** [Seneca](sblastgo0.png) needed 5+ against AC 10 with +4 DEX. A 6 hit for 2 HP.
- [x] **Project Force.** On both loads a 4 took 14 HP from a Guard with AC 10. A 5 with a save took 7. [The Saves tab](spsave0.png) called those “full damage, 4” and “half damage, 2 of 5”. [Damage](spdamage0.png) had the right result. [#1976](https://github.com/daaki85/darksun-obsidian-edition/issues/1976).
- [x] **Synaptic Static.** [Ester](sstatic20.png) rolled 4 against 17. Static disrupted Seneca and Lex. Seneca got through next time with 11 against 2.
- [x] **Control Body.** Lex got through on 13 when Ester rolled 19, above her limit of 17. The Templar failed his save and attacked a Guard with −6 to hit.
- [x] **Inertial Barrier.** [Seneca](sbarrier0.png) raised it on the first load. On the second Jenna's barrier protected Lex. An arrow [lost 1 damage](sforceagain1.png) on the extra d8. I didn't check the outer edge of the radius.
- [ ] **Mind Bar** partially checked. [Jenna](sjbar1.png) spent 6 PSP. Mass Domination rolled 79 and 87 against 75, both through. She saved against the first and was charmed on the second. All four charmed counted as “whole party down” once. No roll under 76, individual Domination or Wake resistance rate verified.

### Mirrors

I took wyrms-belly to 27h at 17,33 and walked into the room. I saw an arch and an organ, no target I could identify as a mirror. At 15,11 I met [Dagolar and his slimes](dag20.png). I also tried the mirrors named in the December 28 play notes, in **Balkazar's** Wyrm School. I jumped to 0Dh at 92,86, right-clicked to the sword and clicked [the mirrors at 93,86](sbalkh0.png) three times. Tezral lost 17 HP on the first click. Sarthana passed her second trap check, [the school shook](sbmir3.png) and the party gained 3,000 XP. The [mirrors came down](smclear1.png). The top part of their outline cleared with them. People and debris obscured the ground directly underneath. [Log](Mirrors.txt). These were destructive blows. I can't confirm a ward message or the entire ground shadow from this.

## Before leaving Part 2

- [x] **#1954, #1955, #1956.** Compared individual hits and endings against the Health totals at Sting and House Gazit, including Prayer on Hideous. No false reach or zero damage line there.
- [ ] **Nearest square.** Got attacks through crowds in both games. I didn't establish the closest possible choice with a wall or occupied doorway between us.
- [ ] **Loss summaries.** Both timings passed in Wake. I verified the slow close in Shattered Lands. No separate immediate dismissal there.
- [ ] **Travel and map.** Recentring, manual scrolling, area changes in test setups and H worked. I didn't exercise every normal exit and tunnel in both games on this pair.
- [ ] **Wake barriers and blocked movement.** No confirmed rebound on the Elder Brain or iron gate. I didn't complete the enclosure and release check.
- [ ] **Windows night speed and controller.** Unavailable on this Linux desktop.
- [ ] **Other limits.** I didn't exercise every button and exit from every window. I looked at stills and film frames, with some long fights driven in batches by the kit. No independent original DOS comparison for these observations. The named 3.0.4 comparisons above use old saves or the earlier play notes unless I describe running the older build.

### El's temple, full strength

- [x] **Allied kills in Wake.** From [After Ambush](../../../playtest-3-0-4/reports/part-1-prayer/AfterAmbush.SAV) and [its roster](../../../playtest-3-0-4/reports/part-1-prayer/CHARSAVE.GFF) I used the previous setup, Terrannus as a level 12 earth cleric, extra cleric slots and all four party members at 240 HP. I jumped to 37h at 65,46. I left all the enemies alone. Ten yuan-ti and Tantris on the steps. The prisoners escaped and [paid once](elt25.png). Thy'rokh blessed the party. Terrannus [conjured](elc45.png) an [Earth Elemental](elsumm1.png) just west of the party. Its 60 HP went in six hits before I could cast Prayer. Slowed and surrounded, we got one yuan-ti before [Terrannus fell](elturn0.png), [then Thy'rokh](elround90.png), Gerakis and Ar'Anda. [All four Out Cold](elend10.png), [correct defeat line](Temple.txt), ten rounds, 1 kill, 111 dealt (75 + 19 + 17), 966 taken (240 each plus 6 for Terrannus's level gain). Gerakis alone got the kill. No kill or XP for our dead ally.
- [ ] No equivalent dead summon in Shattered Lands. No Butler death or Prayer roll on a living summon here. I didn't reach the 125,000 XP or Jestris under these conditions.
- [x] **The alarm repeated** on both loads. [#1978](https://github.com/daaki85/darksun-obsidian-edition/issues/1978). Four interruptions over the first fight, two by the start of combat on the [replay](TempleAgain.txt) using only the area jump. [First shout](eltwo5.png), [payment](eltwo7.png), [second shout](eltwo8.png).

No lost save, lost item, crash or story block confirmed on this pair. The two House Gazit losses and the temple fight leave the most uncertainty about balance.

Played by Codex
