# Shattered Lands | The last shot after combat

For the release after 3.0.1. Reviewed `claude/next-patch` at `283795b88e0aeee9a74f8adaacf15efcc2cde87d`. Report only. Script numbers and map numbers are decimal. Offsets are hexadecimal bytes from the start of each script. MAS is a map's master script.

**No scene found that needs another fight to end after the killing shot.** The important distinction is what calls the script again. In particular, the final battle gets another check from the shot itself. The arena already has a repeating check. Some rewards wait for the party to walk back or speak again.

| Severity for this fault | Result |
|---|---|
| Blocks the main story | None identified. Check GPL 62 first in play. It controls the ending and admission to Draj. |
| Loses a quest or reward | None identified. The dock raid, maze reward, silk shop and braxat purse have explicit ways to collect after combat. |
| Harmless for this fault | All waits below. “Automatic” assumes normal event delivery and the relevant actors and quest still present. “Retry” gives the player action. |

There is no demonstrated broken site to patch or stuck save to repair. The play checks below are predictions, not reports of a live reproduction. A dead quest giver, an intentional surrender or flight outcome, and a death that bypasses the hit handler altogether are different cases.

## What would constitute a match?

In Wake, GPL 183:0019 registers **use** (6D) of object −2975 at GPL 162:029D. The combat epilogue in Wake's DSUN.EXE pushes −2975 at file offset 5E737 and calls at 5E73E. It is easy to miss this by searching for an opcode called “end combat”. MAS 51:05CD separately binds −2976 to 162:020E. [The two repairs](../obsidian-edition/dsloader/ravscripts.py#L1175) defer a check from the death path until the dying enemy no longer counts, and retry from GPL 163:10CA on the stairs for an earlier save. They require peace, an active assault and the right missing groups before reusing 162:029D.

I compared SL's combat exit at 572AD–572FB, in particular the call at 572C6 to 59D20. The corresponding leader selection loop ends at 59E4D and jumps to the return at 59E56. There is no corresponding use call there. I also checked **all** 6D target objects for a different number. Neither the 133 distinct stock targets nor the 202 in the default build matched an immediate 16-bit PUSH of that signed object in the corresponding executable. That last check alone would miss an indirect call. I found no equivalent registration in SL.

In SL, 35 starts combat. The next byte need not be a continuation. For example, GPL 62:1674 starts combat and **another entry** at 1675 pays out. Variable 89h, index 32, reads whether a fight is on. Testing it does not subscribe to the transition. I traced who starts or retries the checks, including 65 (attacked), 6F (idle), 1B (sight), 68/6A (step), 6D/6E (use/talk), and local and cross-script calls. Distance 80h returns 999 for an absent object. A test made inside a killing blow can still see the victim.

## Stock scenes and Loader changes

### The ending and the arena

| Place and entry | What happens after a last shot outside combat |
|---|---|
| Battlefield, map 10, first wave. GPL 62:0DAF, test 0DBA | **Automatic.** 65 registrations at 045C–047C and 0E90–0EB0 cover 159, 171, 295, 165 and 174. When all are absent, 0E38 writes stage 1. |
| Second wave, 62:0EC2, test 0ECD | **Automatic.** 0D48–0D60 and 0F89–0FA1 cover 59, 18, 152 and 257. 0F3F writes stage 2. |
| Kraxis and the last force, 62:0FAA, test 0FB5 | **Automatic.** 1151, 1178, 128B–12A3 and 105E–1086 cover 271, 272, 258, 257, 295 and 35. 1047 writes stage 3. The next idle dispatch leads to victory. |
| Draj arena before the war, map 42, Celgor's exhibition. MAS 42:003D → GPL 2:0001 → 2525, test 25F0 (built 29E7) | **Automatic.** The announcer's idle object −2059 revisits the show until flag 16 advances it. The party watches. [Celgor](../obsidian-edition/dsloader/celgor.py#L540) also bounds the wait for a result and the walk. |
| Arena bouts, including the added champions. GPL 2:000C → 3:0044 | **Automatic.** While flag 8 is set the same idle loop checks the seven opponent slots N5–11. A survivor returns without clearing 8. At peace with all absent, 014B–0171 clears 8 and resumes the bout logic. Separate 65 handlers at 3:0176 handle individual deaths. |
| Return to the pens, 3:073E (built test 0A69) | **Retry.** Step across x28–32, y11 again with flag 11 set (MAS 42:012C). The corridor asks again. The postwar arena has separate rules below. |

**Why a broken-off wave still works.** A hit enters 62:0D77, sets flag 10 and installs the stage's idle routine on −1297 at 0D85, 0D99 or 0DA4. Combat still on leaves that check pending. At peace it disarms itself and checks the current force. A survivor leads to hunt orders and renewed hit registrations. The final arrow therefore arms a fresh check even if the earlier one already ran. Waves one and two go through 10E3/10F9 and wait for the next 20-second game-clock bucket. Stage 3 goes through 1055 → 00EF → 017F → 1675. Flag 138 at 1685 opens Draj, and 16DC awards 20,000 XP. MAS 10:0026 also installs 00EF on entry under flag 270. The exceptional 5,000th arena visit calls 62:0FAA directly from 2:0ACC. It is unnecessary for normal recovery.

**Play check for each wave.** Save before the wave. Leave just one wounded member of a listed kind, break sight or withdraw until walking resumes, let the first idle check run, then kill it with one arrow or sling stone without entering combat. Remain on the map with time running. Check N49 for 1, 2 or 3 and, after the last, flag 138 and a single award. For a control leave the survivor alive. In the arena use the same sequence and watch flag 8 and the announcer. If a live trace ever shows 65 missing, the smallest fallback to investigate is a local retry of the existing presence check while that wave is pending. Do not advance on peace alone or replay the payout.

### Other scenes worth distinguishing

All rows here are **harmless for the missing fight-end event**. These are script readings. The table includes apparent waits that actually watch a death, disappearance, timer or conversation.

| Place or scene | Entry and outcome |
|---|---|
| Cedrilte, wyvern riders | GPL 41:03FC counts killing blows on −160/−55 and calls 0442 on the sixth or on absence. Flag 204 prevents a repeat. 0470 schedules the survivor's thanks at 45:0001. **Automatic** on the hit/count path. 45 can instead turn hostile during fighting or under alarm 182. |
| Gedron party returning home | MAS 4:008D–009D → 84:1722 → idle 1766. **Automatic** once −82 is absent. N51 controls the farewell. |
| Elven Pass, the pen and attackers | MAS 20:00E9/00F1 → 94:0083/012E. **Automatic** checks at 00F0 and 0172 watch −131 and −59. Flags 381/383 and 213 control the approach at 01B0. |
| Sands, messenger and second band | 132:0391/070E/0AA9 → 133:0195. **Automatic** after −199 and −200 disappear. Flag 339 and the timer at 01C6 handle the next band. |
| Hot Springs workers | MAS 35:008F/0097 → 148:0784, also idle on −2601 at 07C2. **Automatic** when −98 and −34 are absent at 07EB/07FB. Flag 485 and the worker scene follow. The Loader restores speech at 148:08A9 and 153:0928. |
| Sewers, reinforcements and worshippers | 114:0155 counts occupants and services flags 427–429 on −1373. 114:0478/0485 checks −1372 and the leader's position. 118:029F delays the warning on −243/−60. **Automatic** on idle while armed. These respond to population, position or quest flags. |
| Wandering waves | 106:00EC → 00F7 arms 003D on −1294. **Automatic** after 005C sees peace and the minute check passes, unless 404 was cleared. |
| Fungus grove and spider queen | 200:0256 retries spawning while at peace on −2018. 202:0011 checks the queen's status and quest flags. **Automatic or talk again** to −38 (MAS 30:012E). |
| Balkazar and the transformed slaves | 7:2464 clears idle before 2473. **Retry** by talking to −140 (MAS 14:0071 or 44:0056). The 2,000 XP at 75:03BD is independent. |
| Balkazar and his summoned foe | 162:053E installs 054C on −14 with flag 10. **Automatic** on the ally's idle turn. No test for a combat-end event. |
| Other delayed interactions | 10:012D (timed spawn), 14:0751 (hiding), 47:0C0C (Goburnix), 136:0001 (pens schedule) **retry on idle** under their own conditions. 90:000D, 116:0050/0065, 145:0038 and 172:0001 have talk or sight entries too. 93:1221 chooses a refusal during a fight. These do not withhold a victory. |
| Pens, overheard talk and searches | 137:182E/1C54, 142:116D and the added hay check 137:2094. **Retry** the step or interaction. The same applies to ordinary combat restrictions on doors, dialogue and travel in the index. |

## Grey Isles and Draj

I scanned the [21 layouts](../obsidian-edition/areas/sl/) and decoded their default build. All are **harmless for this fault**. A `killed` action runs from 65 on a lethal targeted hit. A `dead` counter records those hits. A `gone` test asks about presence when the action runs. [The builder](../obsidian-edition/dsloader/areastory.py#L1850) guards certain steps, repeat searches, sight and dusk changes with “fight off”. Step again, search again, or approach on a fresh visit if the sight event was consumed. No common fight-end hook pays these rewards. Checks that merely restart a fight against surviving enemies stop doing so when the group is gone.

| Grey Isles layout and map | Last shot and way forward |
|---|---|
| Elven Pass 20, skimmer crossing 49 | No added group clearance wait. The pass's original encounter is covered above. |
| Far Sands 19, cliff 1 | Reapers and Drifters use absence checks. Walk the route again. Roaming encounters on later visits are separate. |
| Collapsed tunnel 22 | Return to the Watcher after stirring and clearing Stone. The conversation checks absence and the promise or crawlway state. |
| Merchants' isle 36 | Six Raiders count lethal hits before testing the group. If the raid started, walking across x48–73, y71 with all gone sets Raid fought and gives the clue even if the count missed one (merchants-isle.json lines 6109–6144 and 7319–7328). |
| Tribe village 16, Tsalaxa outpost 24 | Recheck the champion, fire mask and war band in the village interactions. The house guards, pens guard and young are tested by presence in the outpost. Return to the relevant interaction. |
| Druids' isle 25, giants' isle 37 | The stirred golem is checked again in talk. Guards and Spawn have absence checks on the routes. Walk back through after the shot. |
| Curse ruins 12 | East and west Spawn and Floaters have survivor checks. The judge's tomb can be searched again. Progress elsewhere does not require the judge. |
| Fear maze 21 | Face groups and real captives use presence. The Ruler's lethal hit also sets Ruler fight if necessary. With the Ruler absent, cross x91–125 y79 or x105–109 y72. Both set Ruler fallen before awarding 15,000 XP once (fear-maze.json lines 3104, 3351–3372). |

| City of Draj layout and map | Last shot and way forward |
|---|---|
| Teaquetzl 11, sewers 40 | Entry depends on the war result, flag 138. Alliance deaths are recorded on hits. The sewer addition is a route. |
| Pens 41, fields 38 | Revisit the prisoners after the pens guards are gone. Bearer and Mate have individual death actions and presence checks in the fields. |
| Arena 42 | Papan's two braxat must have been let out to fight. Walk the sand, e.g. x12–51 y21–24. With both absent the trigger sets Braxat beaten, clears Walked out and scatters money once (draj-arena.json lines 236–282). Deliberately releasing them forfeits the purse by design. |
| Market 46 | Pen guards, watch, captives, Izel, crowd, last patrol and Ydris's men use flags or presence. For Citlali keep her alive and return to the shop at night (x58–71 y80–83) or talk to her. Both check the seven killers while deployed. Daytime removal alone cannot win the fight. The seven death flags persist. |
| Villa 47 | Door guards, night office and store watch are checked on interaction. Death effects such as the count's are on the actors. Retry the route or talk. |
| Hemp fields 50 | Trail and kill packs only restart while present. Re-enter the encounter for Ular, his cat or the white jaguar. The two paths check which form is gone (draj-hemp.json lines 3978–4003 and 4078–4103). Cell, clerk and hunters also use presence. |
| Pyramid 48 | Recheck both golem groups at the passage. Captive dialogue tests Moon priests, Hall priests and watch. Stair, garden, basin and warned guards have their own presence conditions. The basin story checks both high and drained templar forms (draj-pyramid.json lines 5587, 6207, 6304, 6680–6696). Speak or interact again. |

## Evidence and limits

**Executed.** I used Python with [dsloader/gpl.py](../obsidian-edition/dsloader/gpl.py) on the local DS1 game files and on a temporary `launch.prepare_patched_game` build with `SWITCH_DEFAULTS`. Preparation reported no omissions. The source GPLDATA.GFF SHA-256 begins `405fdadcf703b9ac`, DSUN.EXE `7bbd84f105b1ebe5`. I decoded Wake too (330 GPL, 20 MAS), disassembled the two exits with objdump, and checked immediate operands against the decoded use targets.

| Decoded set | GPL | MAS | Fight tests | Start fight | Attacked | Use | Idle |
|---|---:|---:|---:|---:|---:|---:|---:|
| SL stock | 217 | 33 | 259 | 91 | 332 | 162 | 612 |
| SL default build | 1,154 | 48 | 426 | 441 | 551 | 461 | 733 |

Counts are top-level instructions, including registrations that clear a hook. To repeat the census, call `load_scripts` on each file, then `decode(data, field_types)` on every returned chunk. Count 35, 65, 6D, 6F and instructions containing the tuple `("var", 137, 32)`. Every such read was in 18. Follow the registered offset and script arguments, including registrations made later in GPL. A guard is not a scene count.

**Executed with supplied inputs.** A temporary Python branch evaluator stepped the decoded tests, assignments, branches and idle registrations for both copies. For each of the 5 + 4 + 6 wave entries it supplied a hit at 0D77, combat on, then peace with that survivor at distance 5, then another hit with combat still off and all distances 999. The check stayed pending during combat, left the stage unchanged with a survivor and advanced after the last hit. I supplied the next clock bucket for waves 1–2. The third reached 138 and the 20,000 XP instruction. I tested 3:0044 with each of N5–11 occupied in turn, then absent. Flag 8 stayed set then cleared. The evaluator stopped at the survivor rearm routines and the arena's follow-up call. It did not simulate AI, animations, or the engine scheduler.

**Executed separately.** From obsidian-edition with DSUN_SL pointing to the stock folder, 139 unittest tests passed across test_ambushes, test_isles_way_on, test_isles_quest_order, test_draj_deaths, test_draj_arena, test_draj_silk, test_draj_jaguar, test_draj_walkout and test_draj_way_in. These check layouts and quest logic.

**Read only.** The engine interpretation, other scene paths and proposed play checks are static findings. No live DOSBox or Recompiled session, real arrow or sling delivery, saved-game recovery or actual reward receipt was tested. In particular, the evaluator assumes a lethal aimed hit dispatches 65 and that idle events run afterward. A live counterexample to either assumption warrants reopening the relevant row.

## Offset index

All 259 stock fight-state tests, including refusal lines, alarm choices and ordinary interactions excluded from the scene count. The default build moves 2:25F0 to 29E7 and 3:073E to 0A69 and adds the hay check at 137:2094. Other stock test offsets remain. The 166 additional scripts with a test are grouped below.

<details>
<summary>Stock tests in 151 GPL scripts</summary>

GPL | Offsets
---:|---
2 | 25F0
3 | 0044 073E
5 | 03A6
6 | 001F 0975
7 | 0005 2473
9 | 0125
10 | 012D
11 | 001F
12 | 006C
13 | 0001 0051 0285
14 | 0751
15 | 03CA
16 | 0007 04C3 0B8C 1029
17 | 0695 0853 09DB
22 | 0005 00CE
23 | 0001
25 | 0001
27 | 0001
28 | 0488
29 | 0001
30 | 0004 00EC
31 | 0001
32 | 0001
33 | 0001 0059
34 | 0001
35 | 0001
36 | 0001
37 | 0001
38 | 004A 0143 01B3 02B2 02E5
39 | 0005
40 | 0001 0097
42 | 0001
43 | 0001
44 | 00FB
45 | 0001
46 | 01CF
47 | 0220 091F 09D3 0C0C
49 | 0002 0026 004A 0229
51 | 0001 1A15
52 | 1F8A
57 | 07E8
58 | 095D
59 | 0001
60 | 0001 0CA9 0FB9
62 | 0DBA 0ECD 0FB5
63 | 005E 0481 0A20
64 | 0001
65 | 000B
66 | 007C 0C35
69 | 0001
71 | 000F 0054
72 | 0005
75 | 0001
77 | 0001
78 | 0105
79 | 0005
80 | 053C
82 | 0001
84 | 0017
87 | 0001
88 | 0001
90 | 000D
91 | 00B7
92 | 0036
93 | 0001 0FB9 1221
94 | 000C 0324
95 | 0018
96 | 0001
97 | 0001 1614
100 | 0056 01BD
101 | 0001 0551 0B19
102 | 0001
103 | 0001
105 | 018D
106 | 005C 0105 0150
108 | 0001 014E
109 | 0784 0CE6
110 | 0021
111 | 03EC
112 | 0005
113 | 0011 006F 00AC 00E0 0114 0148 017C 01B0 01E4 0218 024C 0280 02B4 02E8 031C 0350 0384 03B8 03EC 0420 0454 0488 04BC
114 | 0155 0485
115 | 0001
116 | 0050 0065
117 | 0013
118 | 029F
119 | 0013
120 | 000A 0023 07A1 0924 0A2B 0B00 0E3F
121 | 0014 0029
122 | 0030 0308
123 | 000E
124 | 08E1 0DED
126 | 0001
127 | 0010 0025
128 | 00E2 06F0
129 | 0016
130 | 0005
131 | 0005
132 | 0004 0045
134 | 0001
135 | 000B
136 | 0001 02B9
137 | 0168 029B 0DF0 1319 182E 1C54
141 | 01E4 036D 094D
142 | 0012 10E7 116D
143 | 034C
144 | 0097 0C93
145 | 0038
146 | 000F
148 | 006B
149 | 040B
151 | 0001 019C
152 | 04ED
153 | 0063
154 | 0226
157 | 0001
160 | 00D9
161 | 0001
162 | 0B3F
167 | 0001
168 | 0012
170 | 0001 0067
172 | 0001
176 | 0001
177 | 04FF 059A
180 | 0001
185 | 0D8D
186 | 0001
187 | 0198
190 | 0001
192 | 0001
193 | 01CF 026B
194 | 0060 00DC 0BDD
195 | 0044 039E 03D8
196 | 0001
197 | 01C0 0566
199 | 0002
200 | 018E 0256
201 | 0010
202 | 0011
203 | 04CA
204 | 0005
205 | 0724
207 | 001F 01B0
208 | 00CC 0996
210 | 003D 0125 040E 0504
211 | 0001
214 | 00EB
215 | 0005
216 | 0001
217 | 06F6 0886 0A79

</details>

### Additional scripts in the default build

The camp menu and travel scripts can be used again after combat. The other entries are steps, sight and the judge's repeat search, respectively. Generated numbers depend on the selected layouts.

| Offset | Fight state | Entry | GPL numbers |
|---|---|---|---|
| 0000 | != 0 | Camp and travel | 262, 300–345 |
| 0001 | == 0 | 6A | 360, 389, 409, 410, 411, 413, 415, 417, 418, 419, 420, 421, 422, 446, 447, 482, 483, 485, 486, 487, 579, 580, 581, 583, 601, 602, 603, 604, 605, 606, 607, 608, 609, 610, 611, 740, 747, 748, 752, 797, 860, 862, 863, 864, 923, 984, 985, 989, 997, 998, 1023, 1026, 1029, 1030, 1031, 1063, 1064, 1067, 1068, 1132, 1133, 1177, 1180, 1181, 1182 |
| 0004 | == 0 | 1B | 423, 424, 449, 450, 491, 584, 585, 586, 587, 588, 589, 590, 591, 592, 593, 594, 595, 596, 597, 598, 691, 692, 693, 694, 753, 754, 755, 756, 757, 758, 759, 760, 761, 762, 816, 865, 866, 867, 868, 869, 870, 871, 872, 873, 999, 1032, 1069, 1070, 1071, 1072, 1129, 1183, 1184 |
| 0200 | == 0 | 6D | 406 |
