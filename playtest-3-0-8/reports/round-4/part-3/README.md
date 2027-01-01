# Round 4 · Part 3 · Tend Wounds and spellbooks

Obsidian Edition `e97bdc8092a3a337d99dc20d3323c854c93b3927`  
Dark Sun Recompiled `e375c0d9e2c0693f34422890a3265676f117f546`  
Linux, 1920 × 1080 wide view.

## Wake — incorrect damage and kill attribution

[Gerakis hit a living Earth Elemental](recap/e3damage.png) and its HP fell from 1 to 0. [The recap](recap/e3plus.png) gave Terrannus the damage and the kill. In the [log](recap/gerakis.txt) the elemental still has 1 HP after Terrannus’s punch. This happened in two of three combats, first with [Ar’Anda](recap/wh4.txt) landing the killing hit. The [other combat](recap/control.txt) reported the punch resisted and credited the correct killer.

[Save immediately before](recap/Earth.SAV) · [Terrannus unarmed](recap/e3-pack.png) · [Start](recap/e3-init.png). Select 2, put his sword away, walk north about five steps and attack. Punch in combat, then use Tab and Enter promptly with the next armed member. I staged the elemental and HP before saving, then made no character or foe edits during the reproduction.

[Reported as #2097](https://github.com/daaki85/darksun-obsidian-edition/issues/2097).

## Wake of the Ravager — Tend Wounds

From [WSwap](WSwap.SAV) I made Ar’Anda a half-elf Rescuer (cleric 9, ranger 7) and Terrannus a level 9 Seeker. I set both to 200 HP and WIS 25 and staged short Tyr fights. The weapon test's opening chatchka kill before initiative wasn't a combat round. I used the following fights instead.

| Fight | What happened |
|---|---|
| [Great Feyr and Draxan](wh2.txt), [result](wake-h1.png) | Two rounds. I moved and weakened both enemies. The Rescuer rolled 5 and healed 2d3, then the Seeker rolled 2 and healed 3d3. Ar’Anda 170→182, Terrannus 172→180, Gerakis 211→218. Thy’rokh stayed at 250. |
| [Water Elemental](wh3.txt), [result](wh3-done.png) | After I topped everyone up and weakened the foe, the party took 0 damage. No check or healing. |
| [Earth Elemental](wh4.txt), [before](wh4hurt.png), [after](wh4post.png) | I set Gerakis to Dead, HP 0, and reduced enemy HP to 1. The Rescuer rolled 4 and healed herself 199→200 and Terrannus +3. The Seeker rolled 2 and healed only himself +9, finishing at 172. Gerakis stayed dead at 0. |
| [Fleeing Draxan](wh5.txt), [retreat](wh5pass-end.png), [result](wh5after.png) | I applied Fear in memory, first to an unrelated skeleton in error and then to the Draxan. He ran, but was still in range after six rounds. I placed him 32 squares north. Combat ended in seven rounds with zero kills. Rolls 2 and 9 healed Terrannus 167→176 (+3 and +6). |

## Shattered Lands — Tend Wounds

I used [the cleared fountain from part 2](sl-staged-after.SAV), staged Lex and Jenna as the Rescuer and Seeker at the levels, wisdom and HP above, and put a different foe near them each time.

- [Screamer Beetle](sh1.txt), [finish](sh1-done.png). I set it to 1 HP. No damage to the party, no healing check.
- [Dune Reaper](sh2.txt), [before](sh2hurt.png), [after](sh2post.png). I set Seneca dead at 0 HP, wounded the others and set the reaper to 1. It took another 16 off Lex. The two healers rolled 18 apiece, each giving +4, +5, +5. Lex finished 191/200, Jenna 180/200 and Ester 225/250. Seneca stayed at zero.
- [Tari](sh3.txt). I set Lex to 199 and Jenna to 173, then gave the Tari Fear and passed turns. At the first break after three rounds the Tari was at (53,78). Lex rolled 10, gaining just 1 and giving +5 and +6. Jenna rolled 20 and failed. [Initiative started again](sh3end.png), with the Tari back near the party (62,92). I kept passing. Three rounds later the [second break](sh3again.png) gave rolls 13 and 14 and another +12 each to Jenna and Ester. The Tari was at (53,77), alive. [I could walk away](sh3walk.png). The log combined these into one six-round, zero-kill recap. Each healer rolled once per exit from combat. I saw the immediate restart once in this staged case. I did not confirm a fault.

## Wake — learning, loading and casting

I started from [after the ambush](After.SAV). I used ravkits to make Terrannus a plain level 21 thief and Gerakis a level 21 Shinobi, both with class flags 0400h. I replaced test gear with books from item 58 using the playtest script. The [log](books.txt) calls them scrolls. The item cards say SPELLBOOK.

- **Terrannus** kept [Charm Person](read-charm.png) without rolling. He learned [Color Spray](read-color.png) (41, 7), failed [Wall of Fog](read-fog.png) (70, 97) and couldn't read [Invisibility](read-inv.png) (86). Only [Charm Person remained](after-inv.png).
- **Gerakis** kept [Magic Missile](read-shmiss.png). He couldn't read [Wall of Fog](read-shfog.png) or [Invisibility](read-shinv.png) (92 both times) and failed [Charm Person](read-shcharm.png) (66, 59). I raised INT from 13 to 19 and passed him three different books. He learned [Blur](read-blur.png), [Mirror Image](read-mirror.png) and [Color Spray](read-shcolor.png). I saw no unexplained consumption.
- I added another copy of Color Spray to Terrannus, saved to [slot 6](Books.SAV) and reloaded. He got “YOU ALREADY KNOW THIS SPELL” without a roll. [Before](booksreturned.png) · [After](after-duplicate.png). Both books stayed. The two thieves had their icons but [no](bookuse.png) [slots left](shinlvl.png). I jumped to the Roost, [rented a room](rent.png), jumped to the ring and rested eight hours.
- [Gerakis](blurslot.png) cast [Blur](blurcast.png) for 19 rounds and [Mirror Image](mirrorslot.png) for [seven images](mirrorcast.png). Terrannus [had 2/2](refreshed.png) and [cast Color Spray](colorline.png) in Tyr. It paralyzed Prosser and Thy’rokh. I weakened Prosser from 30 HP to 1 for the finish, so disregard the damage total for that fight.

Played by Codex
