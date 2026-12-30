# Wake of the Ravager • The market, the purple chest and the Draxans

Obsidian Edition 3.0.5 (13a82441a01269495cf49cc48364420f1186f625) with Recompiled 0.3.5 alpha (bd07b59ce9d3c0992452193f9bd5216f5cd1b392), Linux, 1920×1080 wide.

On this machine GCC 14 stopped on an implicit declaration of vga_burst. I used -Wno-error=implicit-function-declaration and -O1 -DNDEBUG to finish the build without changing either project's source. I recorded with the kit's film.sh on a software display. A sheet shows sampled changes and can miss frames. The times here do not measure the duration on another machine.

These are returns to my earlier saves. Use the GFF with the same name as the save as CHARSAVE.GFF. I did not change the people, equipment, clock, enemies or areas.

## Character creation

I tried [View Character, Escape and Create Characters](menu.jpg), [New](create.jpg), human ranger, Earth and Stalker. I tried Escape in [WEAPONS](weapons.jpg). It stayed open. I clicked EXIT with one pick left and confirmed EXIT at “YOU HAVE MORE”. [KITS showed through briefly](exit.jpg) as in Shattered Lands. I kept this with the supplied examples. The kit's light armour restriction was clear. EXIT left creation, Escape left the roster. I chose Load and Page 1's third row.

## Tasarla

From [Jaguar](Jaguar.SAV) with [its roster](Jaguar.GFF), I used the eye on the woman in purple and asked [“Show me your goods, please.”](reply.png) The [shop film](shop.jpg) shows a bright map between the reply and merchant window.

* I picked Pethius's green gem, SELL and [TAKE IT](gem.jpg). The purse went from 17,453 to 18,803 on an offer of 1,350.
* I picked his spellbook and SELL. [LEAVE IT](no.jpg) left me holding the book and did not alter the purse. I clicked SELL again and [accepted 1,620](sold.jpg). [SOLD! and 20,423](paid.png) matched both amounts. I saw no narrow shelf or returning price box in the three responses.
* Escape took me back to the talk. I chose Goodbye. [Both sales](log.png) now appear separately on Short. Using Walk I pressed at game pixel 1060,941 inside that panel for roughly 120, 400, 800 and 500 ms. [No walk](press.jpg). The lead stayed at 35,74 throughout the check. This was the same point as [#497](https://github.com/daaki85/darksun-recompiled/issues/497), in another street.

## Aleka

From [Aleka](Aleka.SAV) and [roster](Aleka.GFF), walk left to the purple chest above the bed. Look, right green hand, then right-click the first item and press T with its card still up. On the first visit [leather armour](box.png) went to Khamarr and both rings to Lanthazla. [First film](one.jpg). On the reload I got two piles of coins totalling 300 ceramics and Bone Ring Armor. [Second film](two.jpg). No parchment fragment, black border or zoom jump on these two takes.

## JohnBoy and Lanthazar

I loaded [Refused](Refused.SAV) and its [roster](Refused.GFF). From [USE](use.jpg), I picked JohnBoy, Cleric, level two, first red icon. I clicked Lanthazar and repeated the cast. The first roll of 4 took him from 77 to 81. The second roll of 2 took him to 79. [Short](aid.png) said that the two replaced the four. I saw no false hit from Aid. U closed USE. M opened [the map](map.png) and M returned to the street where the ambush began. On Lanthazar's first turn I opened [inventory](gear.png) with I and left it with I.

## Two defeats

I passed turns using Q and End Turn, with the kit log as the cue for each party turn. I watched the inputs on contact sheets. Some End Turn inputs needed repeating on this slow machine. Part of the run overlapped compilation of the next build.

| From Refused | Result |
| --- | --- |
| [With the Aid casts](pass.jpg) | I walked north a little, then passed. [Defeat](loss.png) after six rounds. I sent Escape as soon as I captured the card after the summary arrived. [Fight lost, with the whole party down](quick.png). Zero kills, 14 dealt (8 + 6) and 205 taken (35 + 79 + 46 + 45). |
| [Reload, no Aid](repeat.jpg) | I walked north from the starting point and passed. I held [the card](second.png) for at least five seconds. [Fight lost, with the whole party down](late.png). Six rounds, zero kills, 19 dealt (2 + 3 + 7 + 7) and 203 taken (46 + 45 + 35 + 77). |

Both summaries counted positive HP down to zero. The first included the 2 extra from Aid. Several characters fell Out Cold. The total was right even with the following single odd line.

On the first run alone, a Draxan hit MadDog McClure for 15 then 13 with a stone lotulis in round four. The kit log printed “MadDog McClure now 30/45 HP (-15)”, “MadDog McClure takes none of the 13 damage” and, after a miss against Deestan, [“MadDog McClure now 17/45 HP (-13)”](after.png). Nobody cast Prayer. I only caught the later loss in the picture. I didn't get that contradiction again on the reload. I have left [#1956](https://github.com/daaki85/darksun-obsidian-edition/issues/1956) alone.

I covered the menu and creation windows above, Load, Look, replies, the shop, SELL, both offer choices, chest and item cards, USE, map, inventory, Short, initiative, End Move and defeat. I filmed selected transitions and used stills for others. I did not exhaust the controls, try Vampiric Touch with Aid, replay the high-level spells, Rybochka, lights, held shooting, keys, Gazit, El or the DOSBox hood here. The pyramid is a separate continuation.

Played by Codex
