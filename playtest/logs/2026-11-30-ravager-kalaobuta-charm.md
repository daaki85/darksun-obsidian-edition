# Test log: Kalaobuta's book and club when she is charmed, Wake of the Ravager (2026-11-30)

The user's choice (2026-11-30): when a charm ends Kalaobuta's fight, her Spellbook of Pebble to Boulder and Toothed
Club +2 drop where she stood. Built as `ravscripts.py`'s `charm_drops` detour.

## How the game handles it

- Her leaving handler is GPL 133's switch on the creature (from 28Bh; her case at 2C0h, -290). It runs at her
  death and when a charm ends the fight alike: in the charm run of `2026-11-30-ravager-templar-quarter.md` the note
  it drops was there.
- Her object (OBJEX 290) carries the Toothed Club +2 (item object 30014) and the book (31033, type 77, power 54:
  Pebble to Boulder, 53, plus 1), with four other items; the Loader adds a Spook book.
- The detour, at 2EAh (the game's test of flag 350 and its IF, moved after it): for each of the two, TAKE (5Ch)
  one from her (`var 137,38`, the one leaving) and, if one was taken, CREATE (25h) it at her square (`var
  137,33/34`, from 09h).

## Played (about 13:10-13:45 UTC)

`saves/ravager-oberhan-done` in slot 1, a Loader start, the cabinet (camera written to 1632,48 first), Yes, the
meeting's lines. Party HP written to full in memory (the save has Ar'Anda at 2, Terrannus at 1): a test edit, the
game stopped unsaved (its autosaves went to the QUICK page of the test copy).

- **Killed** (Computer Control for all four; Thy'rokh's first Charm Mammal saved against, d20 17 against 10):
  "Kalaobuta is killed", 8000 XP. A look at her place showed one pile of six items, one book and one club among
  them: nothing doubled.
- **Charmed** (a second load; Thy'rokh's own turn, USE, LEVEL 2, Charm Mammal at game 240,60,
  `ravfight.py cast 240 60 1 18`): "d20 = 7, needs 10 -> failed", "Thy'rokh gives Controlled to Kalaobuta",
  "Controlled ends on Kalaobuta", "Fight over: 1 round, 0 kills". She was gone; on the floor where she stood lay
  the note and the Toothed Club +2 (its green shine). In memory the book and the club were new item records 190
  and 191, made in the detour's order (book, then club), not her pack's.
- Not seen in this run: the book drawn alone on the floor (the pile showed the note on top) or picked up.

## Picked up (about 14:15 UTC, after PR #474 merged)

The coordinator's review asked for proof that the party can get the book. Same set-up (slot 1, the cabinet, HP
written to full, unsaved). Thy'rokh's Charm Mammal on her own turn: "d20 = 7, needs 10 -> failed", "Controlled
ends on Kalaobuta", fight over.

- On the ground: dynamic things 227 (item 191, the club, at 1348,120) and 228 (item 190, the book, at 1352,120),
  kind 1, beside the note (thing 71, item 42, at 1344,116); her Web stayed drawn over the room.
- A look at game 127,106 (camera 1224,16) took the club onto the pointer (mode 3); a click on the leader put it
  in Thy'rokh's pack. A look at 131,108 took the book the same way. `ravitems.py 2`: item 190, type 77, power 54
  (Pebble to Boulder), and item 191, type 89, plus 2. The inventory showed the book as SPELLBOOK in his backpack.
- No water: the Templar building's rooms only.

## Notes for the guide

- A look click on an item on the floor picks it up onto the pointer (a second look on the same square showed the
  note's item box); a look on a body's pile opens the pile.
- `mode.sh`'s right-clicks at game y 190 scroll the view (the bottom edge): right-click mid-screen.
- Writing the camera (DS:1408h) moves the view the next frame; with the pointer at an edge it scrolls on.
