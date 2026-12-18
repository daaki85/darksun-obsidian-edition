# The selected story scenes, 18 December 2026

Loader on 3bf9198f with the restoration edits. Original GOG DOSBox on a private display, old selling-junk-user save, no quick saves or autosaves. Decoded the repaired jump targets before play. The probes and test flags exist only in disposable copies. No new saves.

## Shattered Lands

- Loaded into the pens (320 by 240). Calling Semyon from Kalzith with the water flag still checks the speaker's row. South of row 19 he asks the party to wait. For the dialogue check use the post-water branch after the row guard.
- Semyon's random introduction thanked Gerakis twice. Goodbye returned to the pens. On the third talk he asked about escape. Both replies appeared. 1, 4, 4 reached the army, an alliance between the villages and the Veiled Alliance quest. The fifth visible answer was followed by a down arrow on the first page. No new water seen.
- Introduced the party to A'poss and asked who betrayed him. Flag 287 set. Clicked the scroll arrow twice and took the final goodbye. On Zeefram's friendly return menu saw directions and all three names. Asking about Tynan set 660. Heard the other two accounts, then chose goodbye.
- Direct call to Tristram's inner menu (4E9h). Both asking her to follow and asking why reached her replies. The direct test ended with an unresponsive goodbye. This probe called a subroutine without its outer talk. Reloaded and kept no save.
- Reloaded, victory flag 138 set, 123 and 163 clear. Jumped to the peaceful caravan at (74,90). Identified the party and asked for refuge. The guard directed us to the visitors' circle. Walked north to row 52, then staged the party by the circle and took a step. Flag 163 set. Saw Alhena moving north past (73,34) to (75,15). Look showed her by name, level 5. Asked her name. She was returning to her family in Cedrilte. Goodbye, then spoke again about the battle. One Alhena. No water seen.
- GPL 21 at 3C0h tests for Alhena the same way as Katura at 334h. Both call 3EEh if present. The 212 check and MAS 26's repeat registration are unchanged.
- Jumped to the salt flats at (35,40) with number 66 at 1 and 588 clear. Walked to (36,42). At state 2, spoke to Ssovan. As he announced his tribe I saw three Tribesmen at (32,41), (39,44) and (33,45). The centre and approach stayed open. The original 500 XP on leaving triggered level changes. I spoke to him again at state 3 and counted three, with no new arrivals.
- Using Kalzith to run the talk routines in the pens, scrolled Dinos's first menu to the bottom. The number keys select a row on screen. Selecting five on the last page chose Goodbye. On return, selected his other prisoners, then Merzol. He described the gambling debts and the former guards. Changed the subject, asked about escape and the kitchen grate, then why he stayed. Goodbye returned to play.
- The Trustee's first talk offered the villages, luck and rest together. Asking why the party was lucky opened the attack, survival and joint defence questions in that order. Asked where to rest, then Goodbye. Called GPL 147's freed conversation with 407 and 559 set. Asked about the attack, how he heard of it, then claimed to represent the Alliance. Changed the subject, asked about the others and left.
- Repeated Tristram from GPL 170 at 67h using 617, then number 2 at 1 to hear the long wait for her escort. Asked about the wait, asked her to follow and why she would not. Checked the question about carrying her. The final Bye on the normal outer talk returned cleanly to the pens.
- Called Tynan with both 287 and 660 set. Both answers showed after an introduction. Asked about the wizard, then for the short version of the task and how the crystals help. Asking how to enter one set 662. Goodbye returned to the pens.
- Tynan originally named A'poss in the gate guard's answer. Rebuilt with Zeefram's name and reloaded. With only 660, the gate guard question appeared on its own. Tynan named Zeefram. Asking why he could not help himself and whether she was still there led to asking where Tristram was. With only 287, the party could cite A'poss. With 595 and 596 set and 3 clear, asking the same questions omitted her whereabouts. These were staged states, without playing the two captures.
- Gilal's first conversation with 527 and 528 clear had nine answers. Scrolled four times and selected the fourth row, escape. Asking whether the pain had happened before repeated her cry and opened another copy of the same menu. Goodbye worked. Changed the first cry to consume the escape question before opening the menu.
- Called the door with the party east of column 88. Yelling got no answer. The option disappeared and Leave stayed available.

## Wake of the Ravager

The original GOG game loaded the old ravager-roost save on a separate display at 640 by 480.
Checked the repair targets in the Loader's script copy before playing. The long comparison in
ravprobe.py includes another Loader repair. Checked the 240 bytes starting at GPL 140 offset
45 against the original and used only that range for temporary travel via Reyhan.

- On island entry with 301 staged, Danya appeared at (32,35). Look showed Danya, 15 HP. She introduced herself, described the tunnel and warned about the drakes. The last page returned to the map.
- The first trial square for El overlapped existing activity. After moving him to (35,80), entered the Yuan-ti Tunnels at (33,80). Used Look then the mouth. With neither item he demanded his possessions and answered how he died. His portrait was 83. The demand question was absent. On trying to talk again I cycled the pointer into Attack and started combat. Reloaded.
- With DOSBox sound off, used ravsetitem.py in memory, items 173 and 174, to test both relics, then just the shield, then just the sword, speaking to the same spirit through Look each time. Both gave the sword answer first. Shield alone gave the shield answer. Sword alone gave the sword answer. Both were still in the party's hands after the first goodbye. No combat on the repeat talks. GPL 235 has no transfer. GPL 236 and 252 handle those elsewhere.
- With DOSBox sound on through the dummy device, loaded with 522 set. Number 18 was zero after entry. He threatened the party. Set the live number to 10. At the next meeting he asked for the other relic. With 522 he sought the shield and the party could ask about the sword. With 523 instead, he sought the sword and the party could ask about the shield. The stream of life follow-up appeared. Checked the 22 speech calls in the decoded copy. This did not test audible playback of every recording.

## Follow-up checks

- Reloaded after Gilal's menu change. Her second cry returned to the remaining questions. Goodbye closed the conversation. The next talk went straight to her headache.
- From the caravan gate, walked the entire way from (74,90) to the circle at (75,16). Saw one Alhena at (73,30), then at (75,15). Moved aside, used Look at her feet, spoke and asked her name. She said she was going home to Cedrilte.
- Walked south, accepted the exit at row 96 and met the Wild Muls and Defilers on the road in region 20. Used fightout.sh with healing and reduced enemy HP for the first battle. Cleared the next group of Wild Muls and Defilers in memory with aging.kill. Ended the turn and took the north exit at (78,1). No save kept.
- The caravan guard recognized Gerakis on re-entry at (75,92). Flag 163 remained set and there was one Alhena, now at (68,8). Walked back north, used Look and spoke again. She described watching the battle and the sandstorm at Teaquetzl.
- Repeated Ssovan's arrival with the stock award flag 753 already set to skip the level prompts. Walked from (35,40) through the camp to the southern exit at (28,97), entered the Lava Rift (27), and immediately came back through the north exit. Back in the salt flats at (28,96), number 66 was still 3. Counted three Tribesmen, each on his original square.
- In a separate island check, Gilad walked from (31,37) towards the swarm. His work routine changes him to 49. For both checks of his reply, held his schedule still with number 76 at 5. With 301 clear, Danya was absent and asking about reaching the drakes opened the hunting reply. Entered with 301 set in a separate run. Both spouses were at home. Scrolled down twice and asked about her. Gilad pointed to the crops.

## DOSBox screenshots

The pens, arena and temple dialogues below use the temporary speaker in the pens.
The other screens show the people in their own regions. All are window captures.

### Alhena

![Alhena (honour)](img/2026-12-18-restorations/honour.png)
![Alhena (alhena name)](img/2026-12-18-restorations/alhena-name.png)
![Alhena on re-entry](img/2026-12-18-restorations/second-visit-war.png)

### Temple memories

![Temple memories (guard only)](img/2026-12-18-restorations/guard-only.png)
![Temple memories (aposs only2)](img/2026-12-18-restorations/aposs-only2.png)
![Temple memories (tynan met)](img/2026-12-18-restorations/tynan-met.png)
![Temple memories (enter crystal)](img/2026-12-18-restorations/enter-crystal.png)
![Temple memories (find tristram)](img/2026-12-18-restorations/find-tristram.png)
![Temple memories (tynan captured)](img/2026-12-18-restorations/tynan-captured.png)

### Ssovan’s tribe

![Ssovan’s tribe (tribe)](img/2026-12-18-restorations/tribe.png)
![Ssovan’s tribe (ssovan again)](img/2026-12-18-restorations/ssovan-again.png)
![Camp after walking back from the Lava Rift](img/2026-12-18-restorations/tribe-reentered.png)

### Uniting the villages

![Uniting the villages (semyon)](img/2026-12-18-restorations/semyon.png)
![Uniting the villages (quest)](img/2026-12-18-restorations/quest.png)
![Uniting the villages (lucky)](img/2026-12-18-restorations/lucky.png)
![Uniting the villages (trust group)](img/2026-12-18-restorations/trust-group.png)
![Uniting the villages (alliance)](img/2026-12-18-restorations/alliance.png)

### Life in the pens

![Life in the pens (dinos why)](img/2026-12-18-restorations/dinos-why.png)
![Life in the pens (others)](img/2026-12-18-restorations/others.png)
![Life in the pens (trust2)](img/2026-12-18-restorations/trust2.png)
![Life in the pens (lost pens)](img/2026-12-18-restorations/lost-pens.png)
![Life in the pens (gilal fixed)](img/2026-12-18-restorations/gilal-fixed.png)
![Life in the pens (gilal once)](img/2026-12-18-restorations/gilal-once.png)
![Life in the pens (door)](img/2026-12-18-restorations/door.png)
![Life in the pens (door shout)](img/2026-12-18-restorations/door-shout.png)

### Temple conversations

![Temple conversations (betrayal)](img/2026-12-18-restorations/betrayal.png)
![Temple conversations (zeefram)](img/2026-12-18-restorations/zeefram.png)
![Temple conversations (tristram new)](img/2026-12-18-restorations/tristram-new.png)
![Temple conversations (why stay)](img/2026-12-18-restorations/why-stay.png)

### Danya

![Danya (hunting)](img/2026-12-18-restorations/hunting.png)
![Danya (gilad here)](img/2026-12-18-restorations/gilad-here.png)
![Danya (danya)](img/2026-12-18-restorations/danya.png)
![Danya (tunnel)](img/2026-12-18-restorations/tunnel.png)
![Danya (drakes)](img/2026-12-18-restorations/drakes.png)

### El’s spirit

![El’s spirit (elcheck)](img/2026-12-18-restorations/elcheck.png)
![El’s spirit (spirit)](img/2026-12-18-restorations/spirit.png)
![El’s spirit (both demand)](img/2026-12-18-restorations/both-demand.png)
![El’s spirit (shield ask)](img/2026-12-18-restorations/shield-ask.png)
![El’s spirit (sword only)](img/2026-12-18-restorations/sword-only.png)
![El’s spirit (relic1)](img/2026-12-18-restorations/relic1.png)
![El’s spirit (relic2)](img/2026-12-18-restorations/relic2.png)
