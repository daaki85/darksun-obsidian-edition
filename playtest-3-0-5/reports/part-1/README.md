# Part 1 • First play and older saves

I used Dark Sun Recompiled 0.3.5 alpha at 58426fadace860e719d15cdf09a5a8c02f82f69b and Obsidian Edition 3.0.5 at c2eabd3accf9bc8067608536ff6b54391d682609 on Debian 13. The 3.0.5 kit came from fdcbc4ff47b237cd9f3f40f780af0cf00dadc10c. I used separate play copies of the two private GOG installations, Xvfb and the software renderer. GCC 14 stopped at an implicit declaration of `vga_burst` in runtime/bios.c, line 459. I continued with `-Wno-error=implicit-function-declaration` and left the sources unchanged.

## Upgrade setup

I downloaded and started the 0.3.4 alpha Linux tarball. Neither zenity nor kdialog was present. I clicked the missing Wake entry and returned to the same picker, as the Linux instructions describe. I put copies in game/ds1 and game/ds2 and restarted. All six entries appeared. I chose the Wake mod and Build It. The 3.0.4 editor created and saved area 98 from Silt Sea north.

GitHub run [52749666378](https://github.com/daaki85/darksun-recompiled/actions/runs/52749666378) had a 175,701,405-byte Linux archive. The workspace transfer limit was 32 MiB and the temporary download returned HTTP 403. For a separate local check I built the 0.3.5 picker with GAME_BUILDS=none, staged its builder and pinned mod and reused the bundled compiler tools, Python and SDL from the older Linux download. This does not verify distribution of the 0.3.5 package.

I played Wake in 0.3.4, spoke to Acar after the psurlons, took his thanks, said goodbye and made [Thanks.SAV](Thanks.SAV) in slot 7. The starting save for this scene had a helped party. See [Acar](woacar0.png), [his thanks](wothanks0.png) and [the editor](mapdone0.png).

I placed the two versions side by side and chose [New version](upgrade0.png) in the [new picker](newpick.png). It reported 11 files copied. Both named Wake saves, journal.jsonl, quests.json and area 98 compared byte for byte. The only settings.json change was the path to Recompiled. I did not test a named Shattered Lands save in this transfer. I opened [the build choice](newbuild0.png) and chose Not Now. For the following play I used the two compiled games through the 3.0.5 kit's wide/go.sh and recorded input with wide/film.sh at 1920 × 1080.

## Shattered Lands

I made Khamarr, a human preserver with Telepathy and no kit. Store kept 105 points through a lower roll and Recall brought them back. I chose spells and powers and added Garn, Aticus and Deestan. The main menu inventory was wide, the spell learning text stayed clear of the sheet and I could read the attributes. I saw no obvious flash behind the spell picks. I didn't check all the weapon choices.

Celgor won. The [end of the exhibition](slend0.png) credited 2,750 XP to each spectator, including a 250 bonus each. The summary said 7 rounds, 3 kills and no damage dealt or taken by the party. This is the 3.0.4 observation about unearned experience. F1 during the exhibition didn't offer a save.

I saved at the gate with F1, cancelled the exit once, quit through F3 and loaded [Khamarr.SAV](Khamarr.SAV) from the title. [All four were there](slcurrent0.png). M brought the map up and closed it. I walked south through the opening and called the first wave. Tab and Enter sent Khamarr to a slig for 3 damage and [Deestan followed for 14](slbattle6.png). Garn missed and the sligs hit back. I used the kit's automatic combat command after the opening exchanges.

I loaded three older saves via F2.

- [#1930](https://github.com/daaki85/darksun-obsidian-edition/issues/1930) passed with Finster. Two hits rolled 3 and 8 against the balcony announcer. The [log](slward3.png) explained why he took none of the 11. The ward message agreed.
- [#1916](https://github.com/daaki85/darksun-obsidian-edition/issues/1916) passed with the Celgor save. Look showed 45/45 HP. I chose the friendly reply then Show us what you have. Gerakis sold the bottom right wooden club, his money went from 85 to 86, and [the map log](sltrade3.png) recorded the item and 1 ceramic piece. The next speech started cleanly with “Anything else?”.
- I used pens-fire-count4 for a [rest at the fire](slring2.png). After [eight hours](slring3.png) Gerakis had 54/54 HP, K’ratchek 19/19, Cermak 45/45 and Cilla 15/15.

## Wake of the Ravager

I used CREATE CHARACTERS to assemble [a party](wteam12.png) with Clk'whrr, Meggyn, Zontorra and Borzak. [The main menu inventory](wnew3.png) used the wide layout. I asked the [woman in Tyr](wveiled0.png) what she'd seen. The preserver died, I picked Zontorra's species enemy and four Draxans attacked. F1 said I couldn't save during combat. F3 offered only Quit or Cancel. I cancelled.

I used the kit's Tab and Enter controls. The bottom right [log covered much of the fight](wsecond0.png) here at the south end of the map. I could [see the melee](wact0.png) with it hidden. Borzak's first two hits took a Draxan from 70 to 51 then 36. Clk'whrr paralyzed another with a bite. Meggyn died after an attack of opportunity when she moved away with 4 HP. I had been trying to hide the log during the fight and can't say which input sent her walking.

The four Draxans went down in seven rounds. I counted 70 + 70 + 70 + 60 = 270 HP lost by the Draxans, 65 + 48 + 45 = 158 lost by the party. The summary agreed. Borzak alone accounted for 210 damage. [The reward](wresult0.png) led into [Zontorra's expertise choice](wresult2.png). After that I walked into the room to the west and [saved](wquit2.png) as [Tyr](Tyr.SAV).

## Quit in both games

F3 then Quit showed a broken picture before the game closed. Shattered Lands repeated the balconies [at the save point](slquit2.png) and [again](slquitb4.png) after [reloading it](slquitb2.png). Wake repeated sections of the [room in Tyr](wquit4.png), including [a second copy of the characters](wquit5.png). I also saw a [scrambled picture on quit](woquit20.png) in the 0.3.4 Linux build with Wake 3.0.4.

[Recompiled #506](https://github.com/daaki85/darksun-recompiled/issues/506) has the steps and both saves. The games closed normally. I saw no save damage.

## Wake reloads and older saves

The load from the title restored [the room and the party](wback5.png), with Meggyn dead and Zontorra at 18/83. I closed the inventory with I.

- [#1915](https://github.com/daaki85/darksun-obsidian-edition/issues/1915) passed on two F5 presses in Oberhan’s office, [before](wkey4.png) and [after H](wkey6.png). The quick page gained slots 1 and 2 and both files were present. No sound toggle.
- [#1925](https://github.com/daaki85/darksun-obsidian-edition/issues/1925) passed. I dragged the view south with the middle button, used the eye and got [Dhukkar at 21/21](wdlook0.png), the same as in the log. Escape and H returned me to the party.
- [Recompiled #497](https://github.com/daaki85/darksun-recompiled/issues/497) passed standing in the street after the ambush. Holding the click in the lower left of the log, [changing Short to Detail](wlog23.png) and holding another click left the party where it stood.
- In the Jaguar save I asked Tasarla for her goods and took [1,350 for the gem](wtasshop3.png). The purse went from 17,453 to [18,803](wsell0.png). I turned down 972 for a one-use scroll and returned it to the pack. The [sale appeared in the log](wbeds1.png). The offer disappeared and flashed back on both answers in [Wake](wsell.jpg) and after taking Celgor’s offer in [Shattered Lands](sltrade.jpg). Recompiled #503 wasn't listed as fixed in this build.
- At the Veiled Alliance I walked to the fire beside the beds, chose [Rest for eight hours](wale33.png) and saw the clock go from 11:11 to [19:11](wrested0.png). All four were already at full health.

- [#1931](https://github.com/daaki85/darksun-obsidian-edition/issues/1931) passed in Wake. On my second load of Refused I opened Use before the ambush. JohnBoy cast Aid on Lanthazar five times. U closed Use. The [last roll](waidlog4.png) replaced 7 with 2, leaving 79/77 HP. The log explained the replacement. I did not recheck this in Shattered Lands.

## Limits

I used separate saves for reaching the merchants and fires. I didn't clear the arena or travel from the beginning of either game to all of these scenes. I used the kit's combat controls, including automatic control for part of the arena wave. I didn't increase the party's stats. I didn't get through every exit method and button. I did not reproduce the staged Prismatic Sphere resistance roll (#1939) or the summoned elemental under Prayer (#1943). I didn't compare either DOS original. I saw no crash, lost item, damaged save or story block in this sample.

Played by Codex
