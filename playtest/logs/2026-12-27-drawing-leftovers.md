# 27 December 2026 · The last drawing faults: two on a square, lava, the menu button, windows' scraps

**Under test**: branch `claude/drawing-leftovers` of both repositories, for the release after 3.0.1, in Recompiled at 1920x1080 beside the same
without the mends. The finds: 64, 72, 81, 82 and 83 of the playtests' list. Nothing saved after a memory edit.

| Where | What was done | Without the mend | With it |
|---|---|---|---|
| Wake of the Ravager, the Underdark's way in, a fight in the map's lower right corner | the fight fought | it goes on behind the combat log | the log stands at the left till the map can scroll |
| Wake, lava at night | `ravclock.py 0` | dark patches in it | glows as one |
| Wake, the ground after a picture that hangs from its point | looked at | a thin line of dots | none |
| Wake, Tyr | Kalak's statue, two stairs | cut | whole |
| Wake, `ravager-roost`, area 32h (108, 9), (104, 7) and (105, 7) | a fight begun by a script as the leader steps (`startat.py --rav 0x32 108 9 --run ...`) | 2 of 13 fights began with two members on one square | 7 fights, none |
| Shattered Lands, `pens-after-arena`, the guard in the pens attacked, one member put on another's square while the talk is open | the fight begins | both stay there till their turns | the second stands on a free square beside |
| Both, the menu button | a click, Escape, the pointer elsewhere | the flames stay | gone |
| Both, creation, a fighter with P-METAB, DONE | PICK A PSIONIC POWER, the pointer on a power | dark gray words on black | light ones |
| Both, View Character | "1.5x1D8+13" | ends at the frame; one more digit runs over it | six dots of room more; creation's own DAM line where it was |
| Wake, Hadro's digging dwarf (script 267, `--run 140001010b`), reply 1 | the talk box | the game's box, wide and torn at its right end | our box, with the last words |
| Shattered Lands, Salt Oasis (21h, 24, 64), the game menu opened again and again by the tree | dots of the window's outline counted from `DS_WIDE_DUMP` | 1 of 11 with a bright piece of the tree beside the frame | 0 of 40 |
| Shattered Lands, the Skull Temple (`startat.py 0x28 120 54` from `pens-after-arena`), on the build joined with `claude/keys-windows-words` | Alt held | the drains' rings above and left of them | round the drains |
| Wake, the mine's wheel room (38h), the same build | Alt held | the wheel's and the pick's rings beside them | round them |
| Both, a fight's start on that build, with the followers' patches in it | Wake (108, 9) and (104, 7); Shattered Lands `pens-after-arena`, and `pens-after-scar` with the party packed in the passage by the gate | | nobody shares a square |

Not played: a fight's start with people following the party (the followers' own log has one).

**Left, once each and not seen again**: an empty message bar at Linara's door; one-color pieces beside PICK A WEAPON SPECIALTY after a fight and behind USE
(the same cause as the tree's, by the look of the pictures). **Left, the original's own by reading, not compared in DOSBox**: bodies over walls, the miner who
turns green, dead flayers that look alike, umber hulks and night feyrs with no body, and Chaya's fire in Cedrilte, whose cold picture stays until the party rests there.

## Learned

- **View Character's DAM line and the creation screen's have places of their own**: the table at DS:0FAAh (Wake 123Ch) is creation's alone. A first try moved that
  one, and "AC: 10" lost its zero under the D. Look at every screen that prints the line.
- **A script of a talk can be run anywhere**: `startat.py ... --run 14 0001 NNNN` calls script NNNN's start, so a talk is seen without its person. A script that
  returns by 15h in `--run` leaves the box open for good.
- **A fault at the moment a window opens** needs the window opened tens of times at uneven waits, with something moving under its corner.
- **Alt's name can stand under its thing in the middle of the wide picture**: a name within 40 rows of the top of the game's own 320 x 200 view
  goes under, as the helper reckons it, since a click on the name goes there (`put_as_helper`). Not a fault of the rings.
