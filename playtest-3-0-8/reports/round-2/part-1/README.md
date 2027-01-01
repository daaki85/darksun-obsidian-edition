# Round 2, part 1 · Release retest

Obsidian Edition 3.0.8 `2b0613434abffe1edef120071db8a46e3fbe7bcb`  
Recompiled 0.3.8 alpha `82b2de8b0823b2d824d156b5bee8c8efbee788a2`  
Linux, 1920 × 1080 wide. Fresh build after deleting the game and transfer build directories.

**2053 · Shattered Lands fixed.** [Heroes](../../part-5/Heroes.SAV) in Teaquetzl, U → SeanBoy → priest 5 → Raise Dead on C'lex'at. “Raising C'lex'at from the dead: d100 = 39, needs 94 or less (CON 15) -> survives”. Four restrictions, 1/70 instead of 0/79, CON 14. Heal gave “C'lex'at can act again”. Went south, F5, F9, returned north. Loaded Heroes then [Risen](../../part-5/Risen.SAV) in the same game, and again went south, used F5 and F9, and returned north. Both exits showed the old dead 0/79 CON 15 for about three seconds while the map was being read. Both restored 70/70 CON 14 before the map opened. “The party traveled 4 hours.” Only one survival roll across the session. 

**2055 · fixed.** “Heal: all hit points restored” and “C'lex'at regains 69 HP from Heal, now 70/70 HP”. No spurious 3d8. SeanBoy's “Cure Light Wounds: 1d8 = [7] = 7” and “Cure Serious Wounds: 2d8 = [6 + 3] +1 = 10” took him from 1 to 8 to 18.

**2054 · not fixed in full. HP fixed.** On dead C'lex'at the three Cure spells and Heal left 0/79 and Dead. “Cure Serious Wounds: C'lex'at is dead -> unaffected”, “Cure Critical Wounds: C'lex'at is dead -> unaffected”, “Heal: C'lex'at is dead -> unaffected”. Heal still cleared Diseased. Light gave just “Cure Light Wounds: 1d8 = [7] = 7” with no explanation on three casts. [On-screen log](lightlog.jpg). On living SeanBoy “Cure Critical Wounds: 3d8 = [1 + 1 + 3] +3 = 8” and “SeanBoy regains 8 HP from Cure Critical Wounds, now 9/83 HP”. I disabled saving, set Jaardoon to 0 HP and Out Cold with setmem, then “Jaardoon regains 4 HP from Cure Light Wounds, now 4/38 HP”. Okay again.

**2049 · Shattered Lands fixed.** Gifts.SAV in the guest room, eight hours by the stone ring. “Ulf rests 8 hours: +3, +5 (CON 20) = +8, now 76/76 HP” and “The party rested 8 hours.” No recovery line for Seneca, still dead at 0/57.

**2056 · fixed.** [White.SAV](../../part-5/White.SAV) gave [one line](egrus.jpg). “Draj's soldiers ran right past me, heading home! I left Teaquetzl because I thought the army would kill everyone. How do I go back now?” Before the battle I used Gifts and startat to reach White Sands at 28,87. [Who are you?](egbefore.jpg) still gave “When the army comes through, it won't matter if you've escaped or not.” The scroll and village choices remained.

Swat's level 4 Blood Flow said “C'lex'at is already dead -> unaffected” on the saving throw, then “Blood Flow: 2d6 = [6 + 5] = 11”. Still 0/79. On a living target “SeanBoy regains 6 HP from Blood Flow, now 7/83 HP”.

**Distant attacks · Shattered Lands fixed in play.** I stopped only the Loader during a Fire Eel fight from Gifts. Railune and T'Sharr still moved, but the eels were hard to pick out. I repeated with [Arena](../../part-3/sl/Arena.SAV), gameclock at 22 and startat Cliff 63,50. With initiative up I terminated only the Loader. Last line “Cermak's turn”. Selected distant Floaters with Cermak, [Cilla](far2.jpg) and [K'ratchek](far5.jpg). I repeated clicks as needed. Cermak took 3 damage, Cilla crossed the gap and took 10, K'ratchek spent movement and the next Floater acted. No freeze.

**2049 · Wake fixed.** [Byfire.SAV](../../part-2/wake/Byfire.SAV), paid room. “Borzak rests 8 hours: +3, +6 (CON 21) = +9, now 25/112 HP” then “Borzak regenerates 9 HP (CON 21), now 34/112 HP”. No recovery line for [Clk'whrr, still Dead at 0/54](restwake.jpg), CON 20..

**2053 · Wake fixed in play.** With saving off I used profset and ravmem to give Meggyn druid level 14 and priest slots. Cast Raise Dead from Use. “Raising Clk'whrr from the dead: d100 = 47, needs 100 or less (CON 20) -> survives”. [1/54, Stuck](wraise.jpg), CON 19. Heal removed all four restrictions, including “No Attacks ends on Clk'whrr”. “Heal: 1d4 = 1: healed to all but 1 of its hit points” and “Clk'whrr now 53/54 HP (+52)”. Used startat to travel from 0x32 to 0x3C at 39,24. Still 53/54, CON 19, no effects, no new roll. No saves after changes.

**2054 · Wake.** HP stayed zero in both games. Wake gave “Cure Serious Wounds: Clk'whrr is dead -> unaffected” and the equivalent for Critical. Light showed only the die twice, as in Shattered Lands. Wake Heal actually said “Heal: 1d4 = 3: healed to all but 3 of its hit points” on a [dead target](healzero.jpg), four misleading results across two loads. Its 1d4 is correct on a living target in Wake.

**Distant attacks · Wake fixed in play.** From [Jcokwasd](../../part-1/rest/Jcokwasd.SAV) I used startat 0x33 at 11,36. Thy'rokh hit a VA Guard for 4. Last line “Terrannus's turn”. Stopped just the Loader. I clicked the enemy across the table with Terrannus, Gerakis and Thy'rokh. Repeated clicks, movement, guards taking turns and damage to three companions. No freeze.

Played by Codex
