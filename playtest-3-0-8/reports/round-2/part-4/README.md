# Round 2, part 4 · Remaining playtests

Obsidian Edition 3.0.8 `2b0613434abffe1edef120071db8a46e3fbe7bcb`  
Recompiled 0.3.8 alpha `82b2de8b0823b2d824d156b5bee8c8efbee788a2`  
Linux, 1920 × 1080 wide. Fresh build after deleting the game and transfer build directories.

**New fault · Celgor changes kits.** Fresh game, no edits. Object 296 gets Arcanist in `dsloader/npckits.py:104`. In the [arena show](arenadef.jpg) all three claw rolls included “THAC0 14, +2 STR, +1 Erdlu Claw, +1 Ravager = 10”. The hit gave “Defiler hits Rampager for 7: 1d6 = [1] +1 weapon +1 Ravager +4 STR 18”. The live sheet showed Ravager during the fight and Arcanist [afterward](celgor.jpg). Confirmed separately with `celgor.stronger_sheet`. Classes [18,0,0] become [18,9,0] with unchanged kit byte 3. The old fighter class then gets active kit 15 instead of the defiler's 23. One opening played. The first save opportunity comes afterward.

**Wake kits · passed.** Loaded Jcokwasd at the Roost before each first visit via startat. Read-only checks before attacking. At 0x33 (11,36) all three [VA Guards](va.jpg) had Sentinel and 75 HP. Thy'rokh hit one for 4. At the volcano (0x3F, 63,14, long 13 set to 14000) both 60 HP class 19 Draxans had Crusader, long sword and club. [The templar called out](templar.jpg), the bridge broke and combat began.

**Half-giant Brute · passed.** Made Rick th'Untamed with a bone great axe and transferred Kornec's obsidian great sword during creation. Fuller starting gear re-equipped Kornec. [Before](twin.jpg) → saved Twin after Celgor's bout → F3 Quit → fresh process → [loaded](twinload.jpg) → startat Gemfields 55,17 → Tab and Enter → [after combat](twinend.jpg). No number edits. Types 137 and 148 stayed in slots 3 and 10. “Rick th'Untamed hits Thrikreen for 24: 2d8 = [8 + 7] -1 bone +2 specialized (2d8 instead of 1d10: a large target) +8 STR 20”. The next axe swing missed on 3 and “Rick th'Untamed attacks Thrikreen with Obsidian Great Sword (1d10): d20 = 1 (natural 1)”. Main hand −5, off hand −7 at DEX 12.

## Sizes and maneuvers · passed

| Target | Cahulaks | Trikal | Lotulis |
| --- | --- | --- | --- |
| [Thrikreen](lotk.jpg), race 8, large | 1d6, no tangle | 1d10, no trip | 1d12, redirected twice |
| [Dark Spider](spider3.jpg), medium | 1d6, no tangle | 1d10, no trip | 1d10, redirected |
| [Great Feyr](great.jpg), medium | [1d6](feycah.jpg), saved on 17 vs 5 | [1d10](feytri.jpg), saved on 12 vs 4 | 2d4, [redirected](pairlot.jpg) |

Shattered Lands, Twin reloaded per fight. I stowed the sword, used profset and setitem for three level 13 specialists, startat for Gemfields 55,17 and Undermountain 121,42, foeset for 195 current HP to survive hits, placefoe for adjacency. Computer Control and Tab/Enter. No race or size edits. The spider survived three cahulaks and two trikal hits. Its separate immunity to tangling also prevents trips (`dos/dsclog.asm:16420–16450`). The save against paralyzation was for Taunting.

Wake, Rest at the pyramid ring. Unedited, walked east toward 90,10. Long and short swords rolled 1d8 and 1d6. Replayed with profset and ravsetitem for three level 14 specialists with +4 weapons. The game still used offhand swords despite the slot edits. I raised the Feyr from 4 to 240 current HP with ravmem before the trikal swing. For a clean second-target test I reloaded, stowed Pethius's sword by hand and used startat to place two Great Feyrs (401) by the ring. “Pethius's last attack with the lotulis goes to Great Feyr, beside Great Feyr”. Separate 2d4 hits for 32 and 28 with Identify Weakness left 68/100 and 72/100.

**Grey Isles · [Wall-Walkers](wall.jpg).** Fall.SAV after the elemental, startat to Cliff 102,24 and back to the tunnel 35,52. Jumps skip the exit script, so on the Cliff I set n177 to 19924, preserving the other flags, setting Hunt ready and clearing Hunt roll. Last round's 96 had already spent the roll. Unchanged 35% chance. Both appeared on return six, 27 HP and AC 3 each. Pale legs stood out against the paving. “Wall-Walker hits Ulf for 7: 2d6 = [5 + 2]”. [Two rounds](wallend.jpg), 2 kills, 54 dealt, 20 taken, 1,500 XP each. Enemy rolls followed the party-only headings (23 and 24, then 20), consistent with late rolls in `dicelog.py:4606–4611`.
**Lantern at 22:00 · uneven walking.** Lamp.SAV on the Cliff actually had an Eternal Light Coin. I used gameclock and setitem, replaced the coin in memory with a [Hooded Lantern](hooded.jpg) in slot 55, verified light sources [2,0,0,0] and clicked southwest from 44,56. The eight-second 1920 × 1080 silent film remains local because automatic review blocked uploading the video. The light moved with T'Sharr. Visible motion paused and caught up.

| Sample | Gaps | Median | 95th percentile | Longest |
| --- | ---: | ---: | ---: | ---: |
| Recompiled, filmed walk | 34 | 128 ms | 470 ms | 602 ms |
| Recompiled, return without recorder | 38 | 128 ms | 399 ms | 449 ms |
| Changed frames of original film, 1.5–7.5 s | 25 | 167 ms | 527 ms | 700 ms |

[Game intervals](intervals.csv) are wide-flip times during movement, omitting the first interval that straddles the start. [Film timestamps](frames.csv) use the original variable-rate capture. I counted a change when over 150 sampled pixels changed by more than 12 gray levels, sampling every other pixel in the central 1200 × 840. Xvfb, software rendering, four CPU cores. Capture requested 30 fps but got 148 frames in eight seconds without shared memory. The game itself also had long intervals. These two paths cannot isolate the cost of the lantern.

**Green Test · story only.** [Hemp](../../part-5/Hemp.SAV), Jaardoon dead. Profset for 285 HP, higher abilities and four attacks on the survivors. Foeset for 8 HP on the six enemies during combat. Disregard the resulting Color Spray attribution. Won in four rounds. Stepped into the rows, asked [Ohtli](sent.jpg) who sent him, learned he coughed to guide the templars, and asked Chimali to spare him. [He got the job of counting beans](clerk.jpg). The three left together.

No saves after number changes. Automatic review also blocked public upload of Twin.SAV, kept locally.

Played by Codex
