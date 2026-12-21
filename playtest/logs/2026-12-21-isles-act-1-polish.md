# Grey Isles Act 1 polish, played (2026-12-21)

The setup: Shattered Lands with the Loader in DOSBox and save `selling-junk-celgor`. The tunnel was reached by a jump, `kalprobe.py 5e7ffe0016000e005d8f00` (the fall: `...70001d8f00`), then the pens' defiler's Talk and Space. Nothing was saved.

## The trapped keeper's box (12,37)

- **Look box buttons:** Use is the third button, but the box's buttons sit lower (y 85, not 68) when the object is near the top of the screen. Read the box's place from a screenshot before clicking.
- **Use needs the leader next to it.** From about two squares away, Use did nothing.
- **Before the fix:** the disarm roll was the clicker's. Gerakis rolled and failed every time. Action 7 then rolled again for the party's best. Once Cilla failed that too, the needle hit Gerakis for 4d6, 13 HP.
- **After the fix:** Cilla, the party's best, rolled 36 against 45 and got "You disarm the trap.". Then came the lid line, 300 ceramic pieces and "The party gains 500 experience points!".
- **Its Look name is "Junk"**, the stock name for searchable scenery.

![The disarm line](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/box-disarm.png)
![The XP line](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/box-xp.png)

## Warning, fall, water, camp

- **Warning:** the line shows when crossing column 60 on the way to the bend.
- **Fall:** stepping onto column 112 (rows 29 to 37) gave "The party gains 3,000 experience points!" once, and level-ups followed.
- **Water:** the jars at (99,60) Look as "Well", and Use gives the stock water line.
- **Camp:** the fire pit at (96,66) Looks as "Fire equipment", and Use rests the party 8 hours. The dice log showed each member's rest.

![The warning](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/warning.png)
![Water](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/water.png)
![The fire pit](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/camp-look.png)

## The overhead map

- **In the Collapsed Tunnel, M doesn't open the map.** The pointer turns to an hourglass, and `memsample.py` shows the heap growing by 82 KB. This happens with the layout from before this polish too.
- **In the slave pens, M opens the map at once.** So the problem is the built map, not the key.

![M in the tunnel](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/2568cfccf110e91ee5e63368b0d6f243ecfb8f9f/pr-1222/tunnel-m-hourglass.png)

## Learned

- **"BAD GPL EXIT" at the jump.** It showed twice in some loads and not in others, with the same layouts. It comes with the jump, not the maps.

## The overhead map, fixed

- **The cause:** M draws picture BMP 20120 + the area from the game's pictures. RESOURCE.GFF has one only for shipped areas: there's none for 1, 19 or 22.
- **The fix:** the Loader now draws one from the built map (`areamap.py`).
- **Checked in play:** M in the Collapsed Tunnel now opens the map window with the tunnel's shape.
- **Not seen:** no party marker showed in this window (not checked on a stock map either).
