# The druid's beasts as figures, in both games (2026-12-26)

The pictures `dsloader/beastforms.py` gives a changed druid, before the button could be played on Dark Sun Recompiled: Shattered
Lands' (SL) jaguar, wyvern and mastyrial, Wake of the Ravager's jaguar, wyvern, mastyrial and fire drake. Branch
`claude/shapeshift-figures`, 18d04a94d. The numbers were written in memory; the button had no part in it.

## Set up

- **As creatures** (their own scripts), Wake in DOSBox: four stock creatures given the pictures by a change to the test
  copy's `beastforms.from_files`, round the party in a forest (area 64) and Tyr (53), peaceful and hostile.
- **On a druid**, both games on Recompiled at 1920x1080, today's `obsidian-edition` helpers: four Thugs in Wake's area 70
  (`ravager-roost`, Thy'rokh), four Ssurran in SL's area 50 (`pens-after-arena`, K'ratchek). The party was held at 150 hit points and the
  foes at 90. Nothing was saved.
- Test layouts, scripts and films were scratch work. The cut films are in the project files, `druid-forms/figures-in-game/`.

## A picture alone keeps the druid's own moves

A map thing keeps the animation script it was loaded with. Given only a beast's picture, the druid went on with the thri-kreen's
steps: the fire drake showed the wrong frames, the others stood a little off their square. What to write, with FFFFh to the
picture's slot and the flags' bit 0 set:

| | SL, DS:6694h + 20h x thing | Wake, DS:67BBh + 25h x thing |
|---|---|---|
| the picture (its slot) | +18h (+0Fh) | +19h (+10h) |
| the script, less its number until the game loads it | +15h | +16h |
| the script's next step | +17h | +18h |
| scripts loaded, 9 bytes each, how many use it first | DS:6450h | DS:6577h |

- The number turns into a slot (0 to 63) at the thing's next frame. The negative number comes back by itself now and
  then (the slot let go, it seems), so read both.
- The old slot's count is to be lowered first (SL 24EF7h, Wake 28B38h). With that done, the counts after every change back were
  the ones before.
- A step's flag 1 is a jump: the next step is that record's byte 0. Flag 2 ends the script. (SL 256D9h to 25967h, read, not played.)

## What was seen, with the beast's own script

- **Every pose**: standing, walking and attacking to all four sides, each beast in both games. Some came up in the fight, the rest by
  asking for each of the script's 36 slots in turn.
- **The change and back**, 14 changes: the picture swaps between two frames, nothing of the larger one stays behind.
- **A hit**: the red splash and its number over the beast, both games.
- **A fall as a beast**: SL's jaguar lies down; SL's wyvern and mastyrial stay on their feet (script 2's fallen step names a frame they
  lack). In Wake the jaguar lies down, the wyvern and the mastyrial freeze in a strike (no fallen step, as Wake's own beasts).
- **A fall with the own shape put back**: right only if it comes back before the game sets the fallen step. Written some hundredths
  of a second later, with step 0, the druid stood at 0 HP (three of five falls). In time, it lay down as itself (both games).

Not seen: the fire drake's fall as a beast, and all of this with Shapeshift's own helpers on Recompiled.

## For the next one

- Asking for a script's slots by hand moves the thing over the map. Putting its place back each time leaves pieces of the old
  picture on SL's sand: the test's doing, none came up in the fights.
- **Thy'rokh fights by himself** in `ravager-roost`: he walks and strikes before a script's click lands. Take another member to steer.
- **Whose turn it is** (SL DS:4979h, Wake DS:426Dh) also names a member who strikes at a passing foe or from GUARD. Q, then E (END
  TURN) for the others keeps it to real turns.
- A click on the member's own figure opens END MOVE. Tab and Return attack without one.
- The party fell in the first fight: hold the hit points before the jump into the area, not after.
