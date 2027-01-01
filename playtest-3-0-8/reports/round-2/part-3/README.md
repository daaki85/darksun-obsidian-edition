# Round 2, part 3 · Area Editor

Obsidian Edition 3.0.8 `2b0613434abffe1edef120071db8a46e3fbe7bcb`  
Recompiled 0.3.8 alpha `82b2de8b0823b2d824d156b5bee8c8efbee788a2`  
Linux, 1920 × 1080 wide. Fresh build after deleting the game and transfer build directories.

I used a disposable copy and the editor UI. I couldn't find it in the Loader's Options, including For developers and New content. The guide points to Area Editor.bat beside the Loader. I launched its Python entry point on Linux. File → New map → Start blank made sense once I knew to dismiss Map numbers. I kept the free numbers it offered, 98 and 91. Ctrl-drag, the grid and Undo were easy to discover in the bottom bar.

I needed the guide to find Ready-made. Story and Objects looked plausible. Scripts with nothing selected said to select a placement. Only after placing a person and selecting them did I see Ready-made. An entry in Story that says what to select would help. The box for the ambush was straightforward to draw. Choosing a new key didn't place it. The hint helped me put it on the ambusher through the Contents list. Wake's first item picker sat on “Reading the mod's items...” for roughly a minute during native compilation. It did finish.

I opened the shipped Cliff layout, painted a rock and undid it. The tile reverted and the file matched the original. Wake's Map numbers listed only free slots, and this revision ships no Wake layouts in areas/. I painted a tile on the original Forest map and undid it there instead.

Both blank maps have a rectangular courtyard. The quest giver stands on the west side, the shopkeeper to the south, a trigger across the middle and a locked chest to the east. I used the editor's test plan from square 30,25 with the wide playtest launcher.

**Shattered Lands, area 98.** Loaded Risen and walked in the courtyard. Accepted the Wind Druid's request. The Warren Chief sold Jaardoon an Obsidian Dagger for 10. Crossing the east strip showed “You walk into an ambush!” and started combat with one Silt Runner. SeanBoy killed it in one round. “You cannot open it” before looting. Took Chest Key from the body, put it in Jaardoon's pack and got “You open the chest.” Took the Obsidian Great Sword and returned west. No second ambush. “Here it is” removed the sword, raised cash from 29,986 to 30,036 and gave 262, 275, 250 and 500 XP. I quit without saving.

**Wake, area 91.** Loaded Jcokwasd and walked into the courtyard. Took Aravinda's quest and bought an Obsidian Dagger from Magnolia for 10. The Guard ambushed us. Two rounds, 50 dealt, none taken. “You cannot open it.” Then “Ar'Anda takes Chest Key”, “You open the chest” and “Thy'rokh receives Obsidian Short Sword +2”. Handed it over for 50 (8,365 → 8,415). XP 182, 550, 262 and 550. Crossed back without a second ambush. Reloading the original save reset the test and the ambush worked again. Both input saves matched byte for byte after quitting.

**One log fault.** In the first [Guard fight](guard.jpg) a single failed save gave both “Paralyzing attack lasts 2 rounds (dice 2d4 = [1 + 1])” and “Paralyzing attack: lasts 3 rounds unless saved against (1d4 = [3] = 3)”. On replay the Guard died before attacking. Combat ended before I could distinguish the durations.

[Shattered Lands](slcourt.jpg) · [Reward](slreward.jpg) · [Wake](wcourt.jpg) · [Reward](wreward.jpg)

Played by Codex
