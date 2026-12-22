# Test log: Kalaobuta's fight after a reload, Wake of the Ravager (2026-11-30)

Asked: after a title-menu load of a save made between Oberhan and the curtained cabinet in Tyr's Templar
building, the portal (GPL 300) moves the party into the meeting room but the view stays at x 1632 and
Kalaobuta's fight never starts, in the stock game too.

## Cause

- Every save slot keeps its own view limits: CHARSAVE.GFF's chunk `GREQ` N for slot N (9 bytes: x0, y0, x1, y1
  in pixels and a byte). A title-menu load reads the slot's GREQ (file 7DA4Fh) into DS:14D7h after the region's
  own load (MAS 50) has set the whole map.
- The doors into the building's east wing (GPL 21 at 789) set the limits to the wing's (1632,0)-(2048,784).
  The cabinet's portal (GPL 300, 5Eh at 411h) moves the party west to the meeting room (x 88 squares, 1408 px)
  and sets nothing, so with the wing's limits the view can't follow and the meeting's lines never come.
- Why it worked in one play and the save loaded in slot 1: in the session that made the save the limits were
  the whole map, and `saves/ravager-oberhan-done`'s CHARSAVE has the whole map in GREQ 1; slot 4's GREQ was the
  wing's.
- Shown by memory: a slot-4 load, DS:14D7h written with the whole map (`0000 0000 0008 2006`), then the portal:
  the view went to 1240 and the fight ran.
- Every other script that moves the party within a region (GPL 9, 15, 16, 18) calls GPL 21 at 789, which sets
  sector, limits and centre: the portal is the one slip.
- Shattered Lands has no GREQ and no request 33 (view limits): nothing like it to port either way.
- Not the cause: the party's spread and gather (DS:13FAh, the mod's PARTY_LOAD/PARTY_GATHER/SPREAD_TICK).

## Fix

`ravscripts.py`'s `portal_view` detour: before the move, GPL 300 sets the region's sector 0 and whole-map limits
(MAS 50's request 34 and 33, as entering the region does), then jumps back to the view's unfreeze.
`test_ravager.py`'s `test_portal_view` checks the repaired script.

## Seen in play (about 05:50 UTC)

`saves/ravager-oberhan-done` (new) copied into SAVE04, a Loader start, the title menu's LOAD SAVED GAME and slot
4 (Return: the LOAD button stayed grey), the camera at (1632,48) as before. The cabinet looked at and used twice,
Yes (1): the view moved to (1240,0), "Spies! Gripnens, kill these intruders!", Kalaobuta's answer, and the
fight began (her Web on the party, the party's turn up). DOSBox stopped there, unsaved. The meeting room's
roofs drew right.

## Charm

Not changed: the mod doesn't touch Controlled (only Berserk's side, `berserk_add`/`berserk_end`). A charmed foe
leaves when the fight ends without dropping its items; for Kalaobuta that is the sequel's only Pebble to
Boulder book and her Toothed Club +2. A fix is put to the user.

## Notes for the guide

- `ravload.sh` copies the save into SAVE01 with that save's CHARSAVE, whose GREQ 1 may come from another slot's
  play: a load in another slot can behave differently.
- The Aurumvorax's fight needs the party to walk up to its door first; a load alone doesn't start it.
- No water: the Templar building's rooms only.
