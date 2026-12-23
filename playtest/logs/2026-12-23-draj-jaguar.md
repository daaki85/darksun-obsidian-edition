# 2026-12-23: Draj's jaguar on film

Under test: the jaguar drawn for the great pyramid of Draj (`art/grey-isles/sl/jaguar`). Wake of the
Ravager's Aurumvorax stood in for it until now. DOSBox, `figfilm.py`, the Loader's build of branch `claude/draj-jaguar`.

**Shattered Lands** (save `pens-after-arena`, `startat.py 48 106 63`, the cage walk under the pyramid)

- It stands at (114, 63) and lets nobody nearer than seven squares. With a Ranger or a Druid in the party: "The jaguar looks at you
  for a long time. Then it turns, and walks back into the dark.", and it is gone. The party has a Druid and a Ranger, so for the
  fight their class bits were taken off in memory (`sheetbyte.py 1 0x12 0x20` and `3 0x12 0x80`: the script reads the bits at
  sheet +12h, not the three classes at +21h).
- Without them: "A jaguar comes out of the dark, its belly flat to the floor!" and the fight. Three attacks a turn (claws 1d3, 1d3, bite
  1d8), THAC0 17, move 15. Killed, it gives 420 XP, and the fight ends.
- `figfilm.py check`: frames 0 to 23 all drawn, each 99% or more of its pixels exact. 24 and 25 (hurt, fallen) are never drawn, as
  for every foe ([why](2026-12-22-figures-on-film.md)).

**Wake of the Ravager** (save `ravager-roost`, `startat.py --rav 53 76 89`, a test layout made from `areas/tyr.json` with four
hostile jaguars and the street's own people out): frames 0 to 23 all drawn, each exact. Wake shows Shattered Lands' picture in its own colours (`wr/colours.json`): its tawny
is more orange, for the game has no steady yellow-brown.

- The log's line "Maxtlixoco gives Blur to ..." on arrival names whoever stands next in the creatures' table. It was there before the
  jaguar ("to Jaguar Warrior", the Draj plays).
- `figfilm.py` checks a figure that Wake takes from Shattered Lands too (it looked for a file in `wr/` and stopped).
- Water: none seen that isn't in ROUTE.md already.
