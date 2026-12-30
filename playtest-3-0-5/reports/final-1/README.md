# Final build • Part 1

**No crash, lost save, lost item or story block seen. Poison death still unverified.**

Dark Sun Recompiled 0.3.5 alpha `1b62fba71c922c26e83a5722368c2ad8c33de710` with Dark Sun Obsidian Edition 3.0.5 `86d8200c3b7f16625c8811928b689db7b82e61f4`. Linux, software rendering, 1920 × 1080 wide.

I fetched both release branches and used the exact mod in Recompiled's packaging/obsidian-edition.txt. Kit from pr-assets `2fbe60083e23f2b5824e823e62aed6789549b6a3`. I rebuilt with tools/build_all.sh, using the existing GCC 14 settings (-O1 -DNDEBUG and -Wno-error=implicit-function-declaration). I played in copies of the two private installations, using the kit's wide view, film.sh and normal game controls. These are selected pictures and frame sheets from the recordings.

## Shattered Lands

**Creation.** I rolled [Kornec](fsweap0.png), a human ranger with Earth and Stalker. I opened [WEAPONS](fsweap1.png), tried Escape, then EXIT and [EXIT at YOU HAVE MORE](fswe1.png) with a pick left. [Three closes](fsclose.jpg). I didn't catch KITS through the window. I left the creation session without adding him to a party.

**[Relic trader](fswho0.png)** from [Trader](Trader.SAV). In the same merchant window I used Look on the items, switched owners and kept trading. The shelf moved after purchases. I checked the new positions before clicking again.

| Action | Price | Purse after |
|---|---:|---:|
| [Start](fsmarket1.png) | | 1,559 |
| T'Sharr sells [Guava](fscheck3.png), a potion fruit | [60](fssold2.png) | [1,619](fsget0.png) |
| Ulf buys [Worn Mysk](fsget2.png) | 50 | [1,569](fsget4.png) |
| [Hooded Lantern](fsbuy1.png) | 10 | [1,559](fsbuy3.png) |
| [Guava back](fsbuy5.png) | 100 | [1,459](fsbuy8.png) |
| Torch | 1 | [1,458](fsbuy25.png) |
| T'Sharr sells [Lantern of Continual Light](fsplus6.png) | 300 | [1,759](fslan0.png) |
| [Metal Lotulis](fslan1.png) | 150 | [1,609](fslan4.png) |
| [Lantern of Continual Light back](fsret2.png) | 500 | [1,109](fsret4.png) |

I checked [the fruit](fsbuy20.png), [the lotulis](fsret0.png) and [the magical light](fsret4.png) after buying. The torch briefly stayed on the pointer when I tried the occupied slot. I put it down. The two sales appear in the log. No wrong good or charge here.

**Collapsed Tunnel.** From [Fall](Fall.SAV) I went to the crawlway. [3,000 XP](fsxp2.png), then [the crawl](fsroute0.png), then [Merchants' Isle](fsback2.png). I went [back down](fsdown1.png), away from the mouth and [through again](fsaround0.png) to [the isle at night](fsbend0.png). [Three journeys, one award](Early.txt). T'Sharr and Ulf got 3,300 each, Railune 1,650 on the log line for her two classes. Seneca was dead.

**Web.** At [Bend](Bend.SAV) I selected Railune in Use, [level 2](fsu21.png), and cast [Web](fsweb1.png) at the edge of the group. F1, [Silk](Silk.SAV), F2. [Before](fswebs3.png), [after](fswebs5.png), [still there](fswebs6.png). The formation and the Web stayed where I had left them. [54, 68, 0, 33 HP](fswebafter0.png), matching Use.

**[Sting](Sting.SAV).** I walked [southeast](fsven1.png) toward [the mastyrial](fsven20.png). I ended turns to let it sting, then used the kit's automatic combat control to finish. [In combat](fsff0.png), [Ulf](fsff20.png), [Fireball learned](fslevel0.png). The [log](Mastyrial.txt) shows T'Sharr taking 30 from Poison, then saving on a later sting. Ulf also took 30. Railune saved against poison, fell Out Cold at −4 on a different hit and stood up at 1. She reached 5th Preserver and 6th Thief, 7/32. Six rounds, 51 + 21 = 72 dealt against the regenerating 60 HP mastyrial. 70 + 26 + 39 = 135 taken. No death by poison in this run.

**Eight hours and reload.** For the rest I switched to [Vow](Vow.SAV) in the Collapsed Tunnel and walked to [the fire](fsfire23.png). [Cell Adjustment and eight hours](Lands.txt) brought the living members to full. F1, Page 2, [slot 6](fsnight3.png), [Night](Night.SAV). F2 [selected Night](fsnight5.png) and [put us by the fire](fsnight6.png). [All three still full](fsnight7.png), Seneca still dead.

## Wake of the Ravager

**Creation.** Jaardom, human ranger, Earth, Stalker. [One pick left](fwgen6.png). I pressed EXIT on WEAPONS and EXIT at the warning twice, [back to Stalker](fwclose1.png). [Film frames](fwclose.jpg). No KITS panel flashed in the frames I saw. I backed out without keeping him.

**[Jaguar](Jaguar.SAV), Tasarla.** One visit. [Starting shelf](fwmerchant3.png). I sold Pethius's [Metal Longsword +1](fwsale0.png) for [16,200](fwsale3.png). 17,453 became [33,653](fwbuy0.png). Bottom middle, Wooden Arrow at 1,512. [32,141 left](fwbuy1.png) and Zontorra got [12 +1 arrows](fwbuy4.png). I shuffled gear between full backpacks. Trying the shelf with a party item still in hand gave NO DEAL. I used DROP to clear my hand.

The [sword on the right](fwpack2.png) cost 31,500 as marked. [641 left](fwpack3.png). I couldn't equip two heavy weapons together. [I found the +1 sword in the pack](fwfinal2.png). I sold a [gem for 1,350](fwfinal6.png), giving [1,991](fwgoods0.png), then bought the [grappling hook](fwgoods2.png) at 21 for 1,970 left. I clicked the top left bow for 31 and saw [1,939](fwgoods4.png). [Illegal placement](fwgoods5.png) when I tried the occupied weapon slot. I didn't verify the bow in a free slot. The two goods I checked in the pack and the sword matched, and the prices added up. The purse needs a moment to refresh after a sale.

**[Ashes](Ashes.SAV), [#1993](https://github.com/daaki85/darksun-obsidian-edition/issues/1993)**. I loaded my earlier save under the cabinet by the wall of fire. Compare [before saving](../part-4/wafsave3.png) with [after loading](fwflame4.png) and [H to center](fwbone1.png). I could see no step taken relative to the cabinet, and no roll against the fire. [Before](../part-4/wafu21.png) and [after](fwflame5.png), Pethius 114, Zontorra 114, Khamarr 54 and Lanthazla 54. Previously Lanthazla dropped to 40 or 18 here. One clean load.

**Fight and rest.** From [Bonfire](Bonfire.SAV) I walked west in the pyramid to [four skeleton warriors](fwapproachend.png). Kit Tab and Enter. [Lanthazla](fwcheck0.png), [Pethius](fwcheck20.png), [last one down](fwcombatend.png). Three rounds, four kills, 81 + 47 + 5 + 7 = 140 dealt. 2 + 3 + 2 + 11 = 18 taken. [Campfire](fwcamp3.png), green hand, [eight hours](Wake.txt). After healing, 114/114, 71/116, 28/73 and 21/53.

F1, [page 1 slot 10](fwrest2.png), [Dawn](Dawn.SAV). [Before](fwrest3.png), [F2](fwrest4.png), [after](fwrest6.png). [All four HP totals match](fwrest7.png).

## Release check

I saw no crash, lost save, lost item or blocked story. No new confirmed fault. This is a short check, using existing saves to get into position. I didn't get a poison death in either game, so I can't confirm the order or wording of that line. I tested Web in Lands and the wall of fire in Wake, not all effects in each game. I didn't repeat the full sale with a second enchanted weapon in Wake or check every merchant slot. I used screenshots after inputs and sampled the film, with some fights and walks driven in batches. I didn't replay these in DOSBox.

Played by Codex
