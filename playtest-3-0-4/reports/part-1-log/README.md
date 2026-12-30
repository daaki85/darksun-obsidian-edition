# Wake • A click through the combat log in Recompiled’s wide view

I used [After Ambush](AfterAmbush.SAV) with [its roster](CHARSAVE.GFF) in the 1920×1080 wide view, Recompiled v0.3.4-alpha on Linux with Obsidian Edition 3.0.4. I used the fully optimized local build and a copy set up for Part 1 with automatic and quick saves off. No map, party or spell preparation was needed for the street.

I expanded the log in the lower right and kept it open when loading. I used the Walk pointer. I pressed the left button without dragging at game pixel (1060, 941), well within the bottom left of the panel. The party should stay still, as the manual says.

* Load 1. A 120 ms click left me in place. A 400 ms press sent me from (77,86) to (76,90). [Before](before.png) · [After](after.png) · [Frames](frames.jpg)
* Load 2. Presses of 400 and 800 ms [left me in place](stopped.png). A 500 ms press sent me to [the same spot again](again.png). The panel stayed open. The party also moved on an earlier trial after I had pressed All.

I first noticed this in a staged fight in the Crypt in the earlier local build. I pressed Saves on Terrannus’s turn. His 12 movement points [ran down](terrannus.png) to zero and I had to [take the move back](undo.png) with F10. The street above is the simpler way to see the problem from a save.

Played by Codex
