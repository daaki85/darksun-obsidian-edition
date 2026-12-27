# Shapeshift played in Shattered Lands (2026-12-26)

The druid's Shapeshift button, on branch `claude/druid-shapeshift`, played while it was being built. The jaguar, the six
kits and the [balance](2026-12-26-shapeshift-balance.md) have logs of their own; [both games' plays](2026-12-26-shapeshift-plays.md) are the building
thread's.

## Set up

- Three DOSBox games side by side, each with its own checkout, work folder and display (:55, :56, :57), driven by one
  Python class ([it](files/2026-12-26-shapeshift-drv.py)). `loadsave.sh pens-after-arena`; autosave and quick save off; nothing saved.
- The druid: Cermak (member 2, or K'ratchek, member 1) made an earth druid with `kitset.py`, 300 hit points for all four.
- The fight: `startat.py 0x29 104 21` with a Dune Reaper (object 149) put down, which starts the slave pens' whole fight. The
  foes were given 400 hit points and Paralyzed, so the turns stay the party's.
- Before and after each step the creature, the sheet, the picture, the item lists, AC, effects and changes used were compared.

## What was played

| Step | Build | Result |
|---|---|---|
| Wyvern at 7: the change, healing, turn over | bd81564e8 | right: AC 3, Move 24, "SHAPESHIFT (3 LEFT)" counts down |
| Its bite (2d8) and sting (1d6) | bd81564e8 | once a round each |
| Its poison | bd81564e8 | save or die: held foes with 288 and 393 hit points died at once |
| Casting as a beast | bd81564e8 | refused, BEASTS CAN'T |
| The change back; a fall; a win | bd81564e8 | creature, sheet, picture and items as before |
| F1, save and load after a fight | bd81564e8 | the same druid, the changes used kept |
| A fourth change | bd81564e8 | refused: "Cermak can't change shape again today." |
| Two druids beasts at once, one turned back | bd81564e8 | right |
| The area left in the fight | bd81564e8 | **fault 1**: somebody else's items, the druid's own lost, STR and DEX 25 |
| The same, both ways (0x05 to 0x29, 0x29 to 0x05) | 6e74179fe | right: turned back first, own chatkcha and scores |
| Flame Blade in hand | 16b31d0c8 | it ends, then the change goes through; nothing left behind |
| Animal Affinity and Body Weaponry running | 16b31d0c8 | both stay and cost PSP; they change the first attack only |
| Bless ending on the beast | 16b31d0c8 | scores and gear right after the change back |
| Strength cast on the beast | 16b31d0c8 | STR 12 to 13; 20 after the change back; 19 when it ended |
| Gear with STR 24 and DEX +2 | 6e74179fe | **fault 3**: 19/18 after the change back, not 24/20; **fault 4**: the beast had 17/14, not 12/12 |
| The button with the Loader closed | d9d4f2701 | **fault 5**: the turn is spent and nothing happens, twice of two |
| Strength ending with the Loader closed | d9d4f2701 | right |
| A fall by a real hit and a win, with Strength on | d9d4f2701 | sheet 19/18, creature 24/18, as before the change |
| Mastyrial at 12 | d9d4f2701 | AC 0, Move 15, two pincers, bite, sting and 30 poison, once a round each; back right |
| Standing on guard as a mastyrial | d9d4f2701 | 3 hit points back every round (163, 166, 169) |
| Hit by Legcrusher's club as a mastyrial | d9d4f2701 | none of the 14 damage |
| The new sound (83) | d9d4f2701 | on the change and the change back, `soundmatch` r 1.000 both times |
| An item put in a beast's hand, or pack | d9d4f2701 | refused, BEASTS CAN'T |
| The druid's square after the change back | d9d4f2701 | the beast's own; walks on in all four directions |
| Web under the wyvern | 6e74179fe | crossed: kind 1Ah, the flying wyverns', isn't touched by spells on the ground |
| The same | 650f7c85a | held (kind 2): the save failed, "Stuck on Cermak" |
| Gear with STR 24 and DEX +2, Strength cast and ended between, Loader on and closed | 650f7c85a | right (faults 3 and 4): the beast 12/12, the druid 24/20 back |
| The button with the Loader closed, both ways | 650f7c85a | right (fault 5): turn, shape and changes kept |
| The change standing still in the Far Sands | 650f7c85a | **fault 6**: nothing drawn, mastyrial and wyvern, until the first step |
| The same: still, after each way, against a wall, step 22h with frame 0Fh set by hand; and the change back | 5f01efcf2 | drawn at once each time |
| A druid 9 / cleric 7 | 5f01efcf2 | Turn Undead and Shapeshift side by side; as a beast the change back alone, on both pages |
| A power or Turn Undead aimed, Escape, then the change | 5f01efcf2 | the turn stays, and a click makes the beast try to cast (the log: "Cermak can't cast Life Draining there") |
| The same | e7158e729 | the aim is dropped: turn over, walk arrow, a click walks |
| Mastyrial's healing and clubs with its own kind (10) | e7158e729 | 3 hit points once a round (200 to 221 in seven); "crushing weapons can't hurt a mastyrial"; Dune Reapers hurt it |
| The sting on foes not held | d53e258ee | Legcrusher 21 and 15 against 13 saved, 6 died |
| `STING_SAVES` set to 4, then 10, in a copy | d53e258ee | "+4 a druid's sting" shown and counted; 2 + 10 = 12 against 11 saved |
| A wild wyvern's stings (object 160) with it set | d53e258ee | no bonus, on the party or on the changed druid |
| A fall by a real hit, by a wild sting, and the fight's end | d53e258ee | "falls and is no longer a wyvern"; scores and picture back |
| Computer Control, an unchanged druid made to cast ([below](#learned)) | 4af8ad2d0 | casts Flame Strike and Dispel Magic |
| The same as a mastyrial | d53e258ee | **casts Flame Strike**, twice in five turns |
| The same as a mastyrial and as a wyvern | 4af8ad2d0 | no cast in six and five turns; its own attacks |
| Dark Sun Recompiled at 1920x1080 | d9d4f2701 | change, attacks and change back; two films with sound. Sound 83 is there under the music, 5.5 s in |
| The change animation: wyvern (7), mastyrial (12), jaguar (Shapeshifter, 2), there and back, by Cermak (a man), Cilla (a woman), K'ratchek (a thri-kreen) and Gerakis given the mul's figure | e25ad4edd | 1.09 to 1.14 s each; the turn passes once, the Shapeshifter keeps it; no jump at the last frame |
| Two members with the same figure (300), both wyverns at once | e25ad4edd | both change, both come back |
| Hasted (effect 22, set by hand), there and back | e25ad4edd | the same; two bites and a sting in the turn after |
| Computer Control set 0.3 s into the change | e25ad4edd | the change ends, the wyvern fights by itself; its change back was not played |
| A Dune Reaper's hit felling the druid in the foes' turns right after the change | e25ad4edd | "falls and is no longer a wyvern" |
| Every foe killed 0.3 s into the change | e25ad4edd | the fight ends, the druid is itself; of the scores only PSP differs (regained) |
| The druid at the view's left edge (walked there), at the right and top edges (the view moved) | e25ad4edd | drawn as far as the edge, nothing astray |
| A save in slot 2, slot 1 empty | f3223a968 | **LOAD stays gray** with the row picked |
| The same | e25ad4edd | LOAD lights up and loads it |
| Load window, slot 2 alone: Down, LOAD | be374c122 | loads slot 2 |
| Saves in 2 and 5: Down three times, Up three times | be374c122 | 2, 5, stays on 5; then 2, 5, 2 |
| An empty page: Down, Up, a click on LOAD | be374c122 | LOAD stays gray, nothing happens |
| A save made with the plain figures (`game_dir` taken out of settings.json by `PT_AFTER_PREPARE`), loaded with the mod's, filmed at 50 frames a second | c4681854f | the party **up to 14 pixels off, right and down**, for 0.6 s as the map comes up |
| The same | 25c2319aa | right from the first frame (place + foot point = the feet, for all four) |
| A save made and loaded with the mod's figures | both | the same records; the first full frame is the same to the pixel |

Not played: powers and items under Computer Control; the waylaid banner's ambush (another thread's).

## On Dark Sun Recompiled

The program at `claude/shapeshift-helper-room` 6395e8f with the mod at 311593176, at 1920x1080 on the Far Sands. `dsun.log` had no "no
function", "Stack overflow" or "fatal" line in any of it.

| Played | Result |
| --- | --- |
| Wyvern, mastyrial and jaguar, there and back by the button, by the same four druids | 1.27 to 1.40 s each; the turn passes once, a Shapeshifter keeps it |
| Two wyverns at once with the same figure | both change, both come back |
| A Dune Reaper's hit felling the druid after the change | "falls and is no longer a wyvern" |
| Every foe killed 0.3 s into the change | the fight ends, the druid is itself |
| Computer Control set 0.3 s into the change | the wyvern fights by itself, and changes back by the button after |
| Two long fights, the foes free, all four druids changing and attacking by turns | 51 changes in 19 rounds, none refused, the longest 1.4 s |
| At 4:3: two rests at a ring, a talk, a shop, a sale, a power | right |
| At 4:3: Cure Light Wounds on a portrait in the USE window | heals, but **SPELLS LEFT stays 5/5** until the page is changed; DOSBox says 4/5 at once. An older program (ce2da4b) has it too |
| Walked, then changed in the same turn, back the turn after, three times (mod 31a9c15a3), and the same in DOSBox | the druid stands on the same spot each time, to the pixel |

Not played there: Haste, the view's edge.

## Learned

- **A monster's kind (creature +16h) brings more than its poison.** Kind 0Bh, the mastyrial, has bit 17 as well: 3 hit points
  back a round (782A3h asks for the bit, then 5B8:8Eh with 3), and crushing weapons do nothing to it. Both are in the book
  (Terrors Beyond Tyr, PDF p. 69). Kind 1Ah, the wyvern, has bit 1: spells left on the ground don't touch it. `monsters.MonsterTables(...).defences(kind, False, True)` says what a kind gives.
- **Bless does not make the game work the scores out again; Strength does.** For a test of worn gear cast Strength. The item's
  power byte is +0Fh (FAh STR to FFh CHA) and its amount +0Eh: 18h is "at least 24", 2 is +2.
- **A foe's talk box stops the fight** ("Help! Somebody sound the alarm!"), and no key closes it: click it.
- A creature's list heads (+08h, +0Ah, +0Ch) are numbers in the table of things, not item numbers; the links inside a list are item numbers.
- In the inventory the hand cells are at y 92 and the pack's first cell at (192,28), in the 320x200 numbers `click.py` takes.
- **Computer Control and a party member's spells.** The game reads members 0 to 3's own row of known spells (DS-B56h, 168h + member x 8Ah
  + spell; 5DCF6h), and picks only one whose high four bits are above 0 (5A418h). They are 0 in `pens-after-arena`, and nobody has seen it cast for the party. Write
  91h there and it does. It also asks INT above 9, no ally in the spell's area, foes' hit points above half the spell's weight, and the foes'
  hit points in all to be at least half the party's (5A552h). [The script](files/2026-12-26-shapeshift-computer-cast.py)
- **Segments in the program's overlays are places in a table**: `mov ax, 2E0h` in the file is entry 2E0h of the table that FBOV's second number
  points at (its first word is the segment, 37BDh). Read as a segment it is somebody's code, and a write there spoils the game.
- **Escape during an aim leaves the aim up**, and Guard then ends no turn. A right click drops it and passes the turn.
- **Under music, match a sound with its spectrum evened out** (divide by the recording's own, smoothed): plain correlation gave 0.2 anywhere,
  this one peaked at the change in both films, at 8000 Hz.
- **A second `session.py` program under `dice.pid`** (a test's own copy of the log) stops the next `start.sh`: "already points to an unmanaged process".
  End it by its pid and remove the file.
- Hit points written back every pass hide the hits: the log says "takes none of the 6 damage". Write them only when they run low.
- `np.correlate` made `soundmatch.py` take over a minute for four seconds of sound. An FFT gives the same r at once.
- **The view moved by hand** (DS:1178h) must be a multiple of 8 across: at x 1642 a change drew slanted streaks over the floor, at 1640 and after a real walk none.
- **"Can change shape only once a round"** leaves a window that takes the next clicks. A Shapeshifter keeps its turn, so press G before the change back.
- **The wide program's title comes late**: `click.py` says `pointer (0, 0)` until the menu is up, so press LOAD SAVED GAME until it says anything else, and make
  the window small (330x273) first: at the big size the clicks miss.
- `startat.py` crosses to another map only outside a fight, and its script has room for one foe there ("the jump is longer than the script").

**Water.** No new area.
