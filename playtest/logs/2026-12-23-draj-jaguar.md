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

**The second films, the same day.** Daaki saw it vanish for a frame or two in Wake, and asked for more of its length from the
front and the back.

- **The vanishing** was the filming's. The first Wake film moved the one jaguar by writing its place in memory. The game drew it at
  its old square until it struck. In a new film with nobody moved (three jaguars and the game's own Psurlon, object 441, all placed by the
  layout) it is in every one of 1,800 grabs of the fight while its square is in view, message boards and damage splashes aside.
- **The black shape** in Shattered Lands, one to three grabs as its turn begins, is the game's signal: the Sand Howler (object 166), in
  the same fight, goes black the same way. Wake paints the party's member yellow instead.
- **The length**, front, back and side in pixels: Sand Howler 19x34, 18x34, 53x25; Strine 28x36, 27x34, 51x29; Wake's giant insect
  (picture 3917) 36x31, 33x50, 50x32. The jaguar's side is 58x21, 44 without the tail, but it stood only 26 high from the front and the back. Now
  it is 20x30 and 24x30: the head is low, the back rises behind it, and the rump is darker, with a dark edge behind the ears.
- Shattered Lands: a fight at `startat.py 48 106 63` (strikes) and at `48 92 57` (walks, in the passage). Every pose but the two
  no fight shows was drawn, and the check's low scores are poses behind a member.

- The log's line "Maxtlixoco gives Blur to ..." on arrival names whoever stands next in the creatures' table. It was there before the
  jaguar ("to Jaguar Warrior", the Draj plays).
- `figfilm.py` checks a figure that Wake takes from Shattered Lands too (it looked for a file in `wr/` and stopped).
- Water: none seen that isn't in ROUTE.md already.
