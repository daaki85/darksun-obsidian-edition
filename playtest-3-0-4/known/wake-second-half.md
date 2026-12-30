# Wake of the Ravager, second half: 28 December, evening

Played 20:29 to 01:07 UTC in Recompiled's wide view, on 3.0.2 (mod 05ab9afcb, Recompiled 0.3.2 alpha), with a party of four high-level members from the earlier playtests.
Pictures are in `wake-second-half/pictures/`, saves in `wake-second-half/saves/`. The .jpg pictures are the wide screen at half size.

**No lost save, no lost item, no stopped game.** Two rewards took or lost a great part of their XP. Both are the original's own faults, and both are mended.

"Mended" below means: on branch `claude/elder-brain-pays` (head 1c9e6ceed, on 7649410ae, no pull request), for the release after 3.0.3.

## Finds, worst first

| | What the player sees | How to see it again | Original? | State |
|---|---|---|---|---|
| X1 | The Elder Brain dies, the text says "the party receives 100,000 Exp!", and every member LOSES 42,144 XP. `elder-brain-exp-before-after.png` | Load `underdark-before-brain-dies.SAV` and finish the brain | Yes | Mended: 100,000 each |
| X2 | The giants' village saved from the insects: the script awards 200,000 XP, 3,392 come. `X3-village-mended.jpg` | Script 118 at 1D19h | Yes | Mended: 200,000 each |
| D1 | An earth drake buries a member. The fight is won, and "Suffocating" stays on her sheet. In the next fight she "TRIES TO ESCAPE!" with no drake there and loses a point of CON. Only a rest ends it. `D1-suffocating-wide.png` (before), `D1-after-drakes-mended-wide.png` (after) | Load `underdark-drakes-killed.SAV` and open Ashara's sheet | Yes: the game's list of what ends with a fight leaves it out | Mended, and played with the drakes and the golems |
| L1 | On the way out of the Underdark, Melody waits in Luckout with four companions to scan the party for brain eaters. She never calls out when the party walks up; spoken to, the whole talk works. `L4-melody-by-car-wide.png` (silent, after a real ride in the ore car), `L7-melody-calls-out.png` (mended) | Load `old-digs-out-of-underdark-melody-waits.SAV`, go down into the Underdark and up again, then go to Luckout | Yes: her call is set before she is put on the map, so it is lost | Mended: "Hold it right there!" as the party comes near. Once she has spoken she doesn't call again, played too |
| M1 | King's House, the messenger templar, threatened: his key goes to the leader without a word. `M1-no-answer.jpg` | Threaten him with room in the pack | Yes | Mended: "Here, you can have my key -- just don't hurt me!" `M1-mended.jpg` |
| U1 | Underdark cells, from the laboratory's south rooms: the slaves are little signs reading "mine3 plcr hus". `U1-husks.png`, `U1-tombstone-box.png` | Stand in the laboratory's south rooms and look at the cells | The picture is the original's. Only the wide view shows it | Mended: nothing is drawn there. `U1-mended.jpg` |
| W1 | Ulf holds Promere's Hammer. Change pages in the inventory by the portraits, and a yellow scrap "er" stays at the window's left edge until the window is closed. `W1-er-scrap.png` | Load `underdark-hammer-taken.SAV`, wield the hammer, open the inventory, click another portrait | Not looked at in 4:3. Likely the end of the long name "Promere hammer", as it doesn't come with the axe | Left |
| C1 | Dead skeleton warriors, laboratory guards and arena giants lie on flat green patches. `C1-green-bodies.png` | Any of those fights | Known (find 31), more places | Left |
| P1 | The leggings of Promere's Armor are called "Chain Armor". `P1-promere-leg.jpg` | The chest in the hammer's cave | Yes | Mended. Leggings already in a save keep the old name |
| G1 | Granger's death: "pulls the knife from his chest and plunges into the miner's throat!" | Refuse the test in the laboratory | Yes | Mended |
| G2 | "Durny inserts in the key into the lock" | The laboratory's safe | Yes | Mended. `T2-inserts-the-key.jpg` |
| G3 | "the magic in the sword refuse to let it be destroyed" | Throw El's Drinker into the forge | Yes | Mended. `T1-refuses.jpg` |
| C2 | The Cosmic Scepter's note says "its magic answers a command word". It is for the runes at the gates | Info on the scepter | Ours | Left: needs a new line |
| K1 | Four different keys are all called "Key", and a wrong one at a door is refused without a word | The Underdark, before the brain's door | Yes | Left |
| C3 | Tiny, in the full dice log: "?" for a script's effect and for the brain's jar; the rocks of the cave-ins are "Trash". Names vary: "Mindflayer" and "Mind Flayer", "Int.Devourer" and "Int. Devourer". "Leave the underdark?" has a small letter | Full log on | Partly | Left |
| A1 | After the arena fight two guards stand still and do nothing | The arena | Likely yes | Left |

## Works right

- **The Cosmos**: from the portal to the last fight, the four gates, the scepter, Aravinda, the Tarrasque that comes back.
- **The Underdark**: laboratory, arena, the three keys, the Elder Brain, drakes, golems, Promere's armor (chest) and hammer (100,000 XP).
- **The forge**: Promere's Hammer reforges El's Drinker into Jasmine.
- **The two cave-ins** broken open with the hammer, "Leave the underdark?" and the autosave after it.
- **The Old Digs**: the mind flayers' ambush, the secret door, down and up again.
- **Melody's scan and her talk** to the end, "Oops!" included. Refused twice, she is sorry, one of her companions says the party is clean, and the talk goes on. No fight. `L6-refused.jpg`
- **The ore car** between Luckout and the Old Digs, both ways, also after a visit to the Underdark.

## Played with help

- **Weakened foes**: the arena (second try), the Elder Brain (second try), the Cosmos' last fight. In the check of D1's mend, the drakes at the end and the golems from the start.
- **Fair fights**: laboratory, hub, passages, gate guards, drakes (Shandra died), golems, the Old Digs' ambush. The party was healed between fights, and had raised hit points in some places.
- **By script or jump**: the two rewards paid again on the mended build, El's Drinker put in the pack, the arrival in the Old Digs after the mine chase, the walk between the two cave-ins, the way to Luckout, the texts of G2 and G3.
- The ore car: its switch at Luckout was set by flag, and the visit to the Underdark before the ride was a jump. The mended call was played by a jump to Luckout and a walk up to Melody.
- The rewards were seen with a party of four only.
- The new name of P1 was read from the running game's item list, not on screen.

## Not played

- What follows if the party attacks Melody.
- The lever that sets the ore car's switch at Luckout: how to use it was not found.
