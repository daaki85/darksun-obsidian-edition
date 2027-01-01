# Round 4 · Part 6 · Full packs, travel, Grey Isles and window exits

Obsidian Edition `e97bdc8092a3a337d99dc20d3323c854c93b3927`  
Dark Sun Recompiled `e375c0d9e2c0693f34422890a3265676f117f546`  
Linux, 1920 × 1080 wide view.

No lost items. I could walk after leaving the windows, and I didn't see a stray item on the pointer. Some ways of leaving a window did nothing, especially the opening key on the character sheet and a click outside most windows. See the table below.

Following up the part 5 inventory pictures on the pinned builds gave two reproducible wide item box faults. I filed [Meteor Metal #562](https://github.com/daaki85/darksun-recompiled/issues/562) and [Rainbow #563](https://github.com/daaki85/darksun-recompiled/issues/563) and added the second pictures to part 5. Both used stock items given in memory.

## Full packs

I filled free pack cells in memory with Baya Leaves in Wake and scale chest armor in Shattered Lands, keeping the original items. I used T, reopened, dropped only filler to free space, and used T again. The saves precede the setup.

* Wake, [Tyr](Tyr.SAV), lower body at 72,93. [All four packs](body6-packs.png) held 12 items each. [Four on body](body6start.png) → [no room for 4](body6full.png) → [same four](body6again.png). [Four spaces](body6space.png) in Thy’rokh's pack, then [all four in it](body6after.png). The [body's](body-containers.txt) mace 166 and ring armor 168, 169 and 167 went into slots 14–17, [before](body6-before.txt) and [after](body6-after.txt), matching the [live log](body-log.txt). [Loot window exits and a step](body6-exits.png).
* Wake, [Templars' offices](Offices.SAV). Jumped to 85,21. [Full](wc6-packs.png). At the grey chest Thy’rokh [found a note](wc6note.png), left on the ground. [Six icons](wc6open.png) → [100 ceramic pieces went into the purse](wc6taken.png) → [the other five still there](wc6reopen.png). I [cleared six slots](wc6-space.png), took the five with T, picked up the [scroll from the floor](wc6paper.png) and put it in the sixth slot. [Pack, 6,200 total](wc6after.png). Fruit, fruit, robes, ring, hat and scroll, records 281 through 276, [matched](wc6-reopened.txt) the [pack](wc6-after.txt). [Log](wc6-log.txt).


* Shattered Lands, the [part 4 party](SL-Map.SAV) and my nine-item chest at 32,22 in the editor's blank Silt Sea map 98. [Four full](sc6-packs.png) → [no room for 9](sc6post.png) → [reopen](sc6again.png). The [original nine records](sc6-chest.txt) and [reopened nine](sc6-reopened.txt) match exactly. Gerakis [took six](sc6partial.png) items when I freed six spaces. He got three suits, Fire Oil, Mist Veil and New Edge. The [remaining three](sc6last.png) matched the [list](sc6-partial.txt). I cycled the pointer too far and hit the chest for 4 with the sling. The [three were still in it](sc6three.png). Cermak had three free slots by then and took them. [Gerakis](sc6g.png), [Cermak](sc6c.png), [all four before](sc6-before.txt) and [after](sc6-after.txt), [log](sc6-log.txt). [Loot exits](sl-loot-exit.png).

## A road to the Mines

From [before the crypt](Travel.SAV) I staged [Humbleton at 120,87](road6b.png) and let the jungle conversation finish. I pressed O, selected [Mines, less than an hour](road6go.png), and pressed Travel. The party [appeared inside](road6where.png) on [level 1, area 0x38](arrival.txt). O put the [current location arrow on Mines](arrmap6.png). The two hours in the dice log belonged to entering Humbleton, before I picked the destination.

## Grey Isles

I jumped with the [party from the fountain](SL.SAV), staged the creatures on open ground, set the party to 260 HP with +5 hand and missile weapons, and removed the setup triggers. These are crops from successive gameplay frames, left to right, sampled about nine times a second. No foreground figure hid either Cliff death.

* Druid's Isle, 75,28. [Placed](grove-a.png) 5008 at 65,29 and 5070 at 84,29. Passed turns. The [wall-walker crossed the clearing](wall-walk.png). The [wood golem walked](wood-walk.png) and [struck Jenna](wood-hits.png) for 10 and 6 in round two, then 10 and 7 in round three. I set both to 1 HP after those swings. Seneca killed both and the [wood golem broke into specks](wood-fall.png). [Four rounds](grove-log.txt). The unprovoked golem farther south did not join in.
* Cliff, 98,25. [Placed](cr6b.png) 20400 at 103,28 and 5356 at 89,26. I reduced both to 1 HP. Ester's first arrow missed. The second hit for 20 and the [obsidian golem fell](glass-fall.png), leaving [a heap of stones](cr6shot.png). Jenna moved clear. Seneca slung for 7 and the [silt horror dissolved](silt-fall.png). [Two rounds](crag-log.txt). No stuck shot.

## Exits

D means the action got back to play. S means it stayed open. M means it went back to the menu. A dash means I found no opening key or applicable control. For full-screen pages I clicked in the bottom margin. On the tabulated pages I used Esc to leave anything still open before walking. I used an empty pointer unless noted. The last panel in each walk strip includes a close view of the pointer.

[Wake starting save](Tyr.SAV) · [Wake keys and Esc checks](wake-windows/escapes.png) · [first steps](wake-windows/probes.txt) · [walk checks](wake-windows/steps.txt)

Wake's first Esc checks of inventory, character, Journal and calendar, and the Done and K checks of Keys shared movement checks in the street. The others have individual steps. I recorded two position references in Wake, sprite corners first, then feet. That accounts for the coordinate shift between logs. On the first Saves strip I missed the small arch and then backed out with Esc twice. The separate arch check used the right spot.

[Wake shop](wake-shop.png). From the Mines I set time to 50,400 ticks and jumped to Tyr 33,62. The Night Trader's arch and Esc each returned to his warning and choices. Goodbye, then walk. Outside left the shop up. There was no separate open-shop key on Keys.

[Wake spell](wake-level.png) and [power](wake-psionic.png). I set Ashara to preserver 2, 4,900 XP and triggered a 200 XP award. On Exit the warning appeared. Cancel returned to the pick. Blur learned, Exit and a step worked. Ulf, staged psionicist 2 at 4,300 plus a 900 XP award, had two picks. I confirmed Exit with both unused. Play and movement resumed. Esc, U and outside clicks left these pickers open. Esc and outside did not dismiss the confirmations either. These were automatic prompts. I didn't test recovery of skipped picks.

[SL spell](sl-level.png) and [power](sl-psionic.png). The same XP setup on Cermak and K’ratchek in area 98. The small arch in the spell warning returned me to the spells, where I picked Blur, then left. I confirmed Exit with two power picks left. The inputs and steps worked as in Wake.

[Celgor](Celgor.SAV) in the pens. I [asked to see his goods](sl-shop.png). Outside stayed in the shop, the arch and Esc each went back to talk, and Farewell let the party walk.

[SL movement records](sl-windows/steps.txt). The four symbols below run left to right in the order **Exit or Done, Esc, opening key, outside**. The Keys screen in Wake stayed open on a margin click and closed on the following Esc. Saves has no single opening key on Keys, so I tried F2 on that submenu as well as on Load. The two inner pages are separate checks. Logs show the response before recovery. In the pictures for each case, “back” is after any extra Esc needed.

Loot in both games had no labelled Done or separate opening key. A click outside or Esc returned to the map. T took what would fit and closed the window. The chest pointer over a container was a context icon. No loot followed it. Keys says T loots and S sells, so I did not treat S as an exit.

The [Wake](https://github.com/daaki85/darksun-obsidian-edition/tree/pr-assets/playtest-3-0-8/reports/round-4/part-6/wake-windows) and [Shattered Lands](https://github.com/daaki85/darksun-obsidian-edition/tree/pr-assets/playtest-3-0-8/reports/round-4/part-6/sl-windows) picture strips are grouped by page.

| Window | Wake | Shattered Lands |
|---|---|---|
| Inventory | D D D S | D D D S |
| Use | D D D S | D D D S |
| Character | D D S S | D D S S |
| World | D D D S | D D D S |
| Journal | D D D S | D D D S |
| Calendar | D D D S | D D D S |
| Keys | D D D S | D D D S |
| Options | D D – S | D D – S |
| Saves submenu (F2) | M M S S | M M S S |
| Save page (F1) | D D S S | D D S S |
| Load page (F2) | D D S S | D D S S |

Played by Codex
