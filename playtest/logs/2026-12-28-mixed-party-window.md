# A mixed party through 3.0.2's new things, talks and windows (2026-12-28)

3.0.2's build of the day on Dark Sun Recompiled, 1920x1080, with the dice log. *Shattered Lands*: a human thief, a Stalker, an elf fighter and fire
cleric, and a human cleric who was a preserver, in armour, made by [a script](files/2026-12-28-mixed-party-save.py) from `rest-no-call-user`
(level, hour and hit points of its own). *Wake*: `ravager-arslan`. Nothing saved after an edit in memory.

**Right, as seen:**

- **Night.** The thief's Night Vision roll was made and told, the Stalker had no need of one, the foes shot at −3 under the stars.
- **Priest spells in armour.** The wizard page crossed "NO SPELLS IN ARMOUR", and Flame Strike went off from the same armour.
- **Falling.** A point a round, the fallen awake with 1 hit point after a win. A ten-round fight was lost with two dead at −10: the defeat window, then the
  main menu.
- **Raise Dead on four dead** ([script](files/2026-12-28-dead-in-save.py)): CON one lower, the survival roll, no act before a rest. It is the same after a save
  and a load, and a rest at the fire ring frees them.
- **Level-ups** to thief 9, and of a party of casters (the script's `PARTY=mages`): a preserver to 8 and a fighter/preserver to 7 and 8 in the round the last
  foe fell. CHOOSE A SPELL came three times, one after another, no page empty, a learned spell gone from the next one; then the autosave.
- **The autosave, F5, F9, and 25 loads in a row** between three places of the slave pens.
- **Talks and windows of both games, filmed at 30 pictures a second** (Celgor and his shop, Stitches; inventory, character, USE, EFFECTS, area
  map, game menu): each opens whole, with no empty box before it.

**Mended:**

- **"Can't Attack" ran over the next portrait** in SL's sheet windows. The status is "No Attack" now.
- **A raising or a rest's cure of 1 hit point** was logged as "regenerates 1 HP" for a member of CON 20 or more.
- **The party walked out of the picture** by the arrow keys while the pointer rested on one row of the map (found by the play of SL's end): the
  leader stood 8 dots over the game's own 320x200 view, step after step, and the picture asked only for a leader inside it. Tried again
  in both games: it follows.

**A lead, not explained:** once, after three loads in a row in one area (SL's slave pens), the picture stayed at the place before the load, some
800 dots from the party, till H. The 25 later loads were right.

**An idea:** between two boxes of one talk the map is bright for about 0.1 s before the next box dims it again.

Learned:

- **Places in the wide windows** (a window of 1930x1113): USE's portraits (515,350) (770,350) (515,650) (770,650), the type button (925,925),
  LEVEL (1150,925), spell pictures from (1045,370) 95 dots apart, the way out (1500,925); a shop's way out (1555,1010).
- **The fire ring** of `rest-no-call-user`: the eye on one of its stones (1672,640), then answer 1.
- **Escape on the bare map opens the game menu**, and in a fight a second one asks EXIT GAME?: a fight that stands still may be a test's own key.
- **The numbers in Wake's inventory need the dice log**: without it the weapons' THAC0 is "-" and the total is the sheet's own.
- **A crossed-out eye or sword** on somebody is out of the party's sight, behind a wall: walk to their room first.
- **A made-up member's most hit points** are worked out again at a level from the dice alone (the sheet's +0Ah): set it with +8, or the most falls.
- **Two logs at once**: the dice log of one game stops that of another from the same folder. End *Wake*'s before *Shattered Lands* starts.
- **To see every change in a film**: `ffmpeg -vf mpdecimate`, then a montage of what is left.

## Wake: the portal in the King's House (18:00 UTC)

Played from the second-half thread's save beside the portal, on Recompiled, after its find of the missing word.
Take a rune up in the inventory, press I, and click its own stone: water and air on the two upper stones, fire on the
left foot, earth on the right one. On another stone the rune stays in the hand and nothing is said. The last line reads "As Ulf adds the final
element of earth to the portal's magical field", and the award "Each party member receives 50000 experience points!".

## Shattered Lands: Balkazar's stop (18:10 UTC)

From `temple-open`: `python3 startat.py 0x0D 82 85`, answers 1, 1, 2 ("Very well. I'll join you."), click Balkazar by the mirrors, Enter
through his lines, 2 ("Let's go! Onward to the temple!"). The party stood in the temple for good. The map stops, no key answers, the clock and the
sound run on. How it was found, for the next stop: `gdb -p PID -batch -ex "thread 2" -ex "bt 12"` a few times. The same routine each time
(20CD9h, the animation step) says where it goes round, and `x/8xw (char*)&g_cpu_state` gives the registers (SI: 6694h + 32 x the figure).
Balkazar's record had script 0 with no steps in memory, and at 0:2 lay A0h. DOSBox's 0:2 has no such bit, so there it went on.

### The same scene won (19:20 UTC)

`itemplus.py` made the party's weapons +3 (the fire elementals need +2) and `HEAL=1 sh fightout.sh` fought. After the win Balkazar speaks again and offers
to try once more. The second summoning brings the same four, and after them the talk comes back. "I'm leaving!" is refused. Nothing stops.
CHOOSE A SPELL can come up as the last elemental falls, and `fightout.sh` stands still there: pick a spell by hand.
A `fightout.sh` left running sends Tab and Return to the next window named Recompiled, and chose EXIT in the other game's title menu. End it first.

## The final mod files in DOSBox 0.74 and DOSBox-X 2025.02.01 (19:30 to 20:00 UTC)

- Shattered Lands (`temple-open`): load, a walk, Balkazar joined, his summoning, the fight won (test weapons, foes at 1 HP), his talk after it. Both.
- Wake of the Ravager (`ravager-after-ambush`): load, a walk, the thugs' talk, the street fight won with no edits, the fallen awake at 1 HP. Both.
- In 320x200 Balkazar stands off the screen: a click on the floor at (262,148) is near enough, and he begins by himself.
- Ubuntu's DOSBox-X 2024.03.01 plays, but has no memory file: no dice log, and the mod's Tab and Enter do nothing.
- Not tried: saving in either.
