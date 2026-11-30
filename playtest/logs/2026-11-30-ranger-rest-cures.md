# Test log: a ranger's cure spells at a rest, both games (2026-11-30)

Under test (branch `claude/ranger-rest-cures`, commit 4e066afc): DSCLOG's RP_RANGER and DSCLOG2's RP_PRIEST (AH),
which give a ranger its casting level in the rest's pass (REST_PRE), so that a ranger with priest slots left
casts its cures on the party before the night, as a cleric and a druid do.

## Shattered Lands (`loadsave.sh rest-no-call-user`, the Loader, the dice log on; quick saves and autosaves off; nothing saved)

The user's "rest no call" save: the party (Cromwell fighter/preserver, Balthbeorn fighter/druid, Finster
fighter/cleric, Cenna fighter/thief, all 3rd level) by the fire room's ring (screen 205,120 with the camera
1728,736), flag 497 set, so a rest brings no call from Kurzak and rest after rest can be made. `buildcheck.py` OK
(the helper in memory is this build's).

Test edits (memory only, about 03:03 to 03:07 UTC): Cenna made a 9th-level ranger (`kitset.py 3 13 9 0`, her class
flags 0200h with `sheetedit.py 3 flags=0x200`, her known byte for Cure Light Wounds 01h with `knownbyte.py 3 71 1`,
as the two priests' is); hit points and the priests' slots with `setmem.py`. Each rest: `resthere.sh 205 120` (the
eye on the ring, a slow press, the walk arrow back); the helper's bytes with `restvars.py`.

1. **The game gives the ranger its slots.** A first rest with nobody wounded: "Cenna is now a 9th level Ranger
   (air)", THE PARTY RESTS, and her priest slots after it are 2 of 1st level (WIS 22 adds none). The helper's
   `rp_level` reads 0, 3, 3, 2 (the druid's and the cleric's 3rd level, the ranger's 9 less 7) and `rp_best` 3
   (the ranger's level not counted for the rest's own free cures).
2. **The ranger alone with cures left** (Cromwell at 5 of 29, the two priests' slots emptied):
   - "At rest: Cenna casts Cure Light Wounds on Cromwell (1st-level slots: 1 left)", "Cure Light Wounds: 1d8 = [3]
     = 3", "Cromwell regains 3 HP from Cure Light Wounds, now 8/29 HP"
   - "At rest: Cenna casts Cure Light Wounds on Cromwell (1st-level slots: 0 left)", 1d8 = 5, now 13/29
   - then the night: "Cromwell rests 8 hours: +3, +5 (CON 19) = +8, now 21/29 HP"; her two slots are back after it.
3. **Everyone wounded, every caster's slots as the rest filled them** (hit points 1, 1, 1 and 2): 14 casts. The
   druid's two Cure Serious Wounds and five Cure Light Wounds, the cleric's five Cure Light Wounds (a fire
   cleric, it has a 4th-level slot but not the druids' Cure Serious Wounds), then "At rest: Cenna casts Cure Light
   Wounds on Cromwell (1st-level slots: 1 left)" and "... on Balthbeorn (1st-level slots: 0 left)". So a cure is
   cast by the first member in party order who has it, a ranger in its turn. After the night 29/29, 38/38, 30/31
   and 27/31.
4. **A Seeker** (`kitset.py 3 13 9 3`): the same two cures on Cromwell; `rp_level` 0, 3, 3, **4** (9 less 5), and
   the rest then gives her the Seeker's slots, 2 of 1st and 2 of 2nd level.
5. **A Justifier of 9th level** (`kitset.py 3 13 9 2`; it has no spells before 10th), with the Seeker's four slots
   still on her and Cromwell at 5 of 29: no cast at all, `rp_level` 0, 3, 3, **0**, and her slots are 0 after the
   rest.

6. **A ranger made on the creation screen knows its cures** (`start.sh`, no save: CREATE CHARACTERS, NEW in
   slot 1, FIGHTER unpicked and RANGER picked, the sphere left at AIR, DONE, three psionic powers, a weapon; about
   03:09 to 03:12 UTC). A new ranger is 3rd level and has no slots yet, but its known bytes are already marked as
   a priest's are: `known.py 0` lists Cure Light Wounds (71), Cure Blindness or Deafness (94) and Cure Disease (96)
   among its sphere's spells, the raw byte for 71 is 01h. So the rest's test of the known byte needs nothing
   more for a ranger, and the edit in 1 to 5 (the byte set by hand on a thief turned ranger) made what the game
   itself makes.

## Wake of the Ravager (`ravload.sh ravager-roost`, as the Loader starts it; `ravdice.py` with `RAV_NO_SAVES=1`; nothing saved)

The build: DOSBox started 03:12:52 UTC, after dos/DSCLOG2.EXE was built (03:00:28); `ravtail.py` finds the tail
where the header says and its tables as built, and the rest's routines in memory (REST_PRE, RP_PASS, RP_PRIEST,
RP_FIND, RANGER_DROP, RANGER_MOST, 48 bytes each) are the built file's. The party in the save: Ar'Anda (an elf
preserver/psionicist/thief, 1 of 48 hit points), Terrannus (a human earth cleric of 7th, dead), Thy'rokh (a
thri-kreen fighter/druid of 6th and 7th, 59 of 75) and Gerakis (a half-giant gladiator of 7th, 32 of 165).

The way to the ring: the look pointer on Reyhan (game 150,128), 1 (rent a room), 3 (one night), 4 (goodbye),
Space; a right-click for the arrow; 6 (the leader alone on the map); `ravroute.py 1976 1420` (through the
corridor and the second doorway, six clicks), Up 4: the leader beside the ring at 1968,1348, the camera 1728,1256,
the ring at game 270,110.

Test edits (memory only, 03:19 UTC): Gerakis made an air ranger of 9th level (`ravkits.py set 3 0x40 5 13`,
`levels 3 9`, `flags 3 0x200`: the dice log says "Gerakis is now a 9th level Ranger (air)"), his 1st-level priest
slots 2 (the new `ravmem.py slots=3:1:2`: what a 9th-level ranger has, and what the rest gave him again afterwards),
Thy'rokh's hit points 5 (`hp=2:5`).

7. **A rest with everyone wounded** (03:20 UTC; the look pointer on the ring's right edge, game 276,112; the
   screen dims and comes back). The helper's `rp_level` reads 0, 0, 7, 2 (Ar'Anda no priest, the dead Terrannus
   not counted, the druid's 7th level, the ranger's 9 less 7) and `rp_best` 7. The dice log, in order:
   - "At rest: Thy'rokh casts Cure Serious Wounds on Gerakis (4th-level slots: 1 left)" and "(... 0 left)":
     2d8+1 = 7 and 15
   - Thy'rokh's six Cure Light Wounds on Gerakis ("1st-level slots: 5 left" down to "0 left")
   - **"At rest: Gerakis casts Cure Light Wounds on Gerakis (1st-level slots: 1 left)"**, 1d8 = 4, and
     **"(1st-level slots: 0 left)"**, 1d8 = 8: the ranger in his turn, after the druid before him in the party
   - then Ar'Anda's Cellular Adjustment, 14 times, on Gerakis and Thy'rokh (93 PSP left down to 28): the 24
     casts a rest allows (2 + 6 + 2 + 14)
   - "Message: THE PARTY RESTS", and the night: Ar'Anda +5 (now 6/48), Thy'rokh +8 (27/75), Gerakis +9.
   After it Gerakis has his 2 slots of 1st level again and the druid 6, 6, 4 and 2: the game's own rest fills a
   ranger's slots, as in Shattered Lands. The dead Terrannus cast nothing (his slots 5, 5, 3, 1 untouched).
   Every cure went to the member with the most hit points missing (Gerakis, 133 down), so Ar'Anda at 1 of 48 got
   only the night's 5: the rest's order as it was before this change.

The play stopped here (the work was handed to another session, 03:22 UTC). **Not played in the sequel:** a rest
with the ranger as the only healer (the druid's slots emptied first, `ravmem.py slots=2:1:0 slots=2:4:0`), and a
Seeker or a Justifier there; the tests cover both (tests/test_ravrest.py: every ranger class, kit and level 1 to
30, the order, Cure Disease). The game, the dice log and the watchdog were ended by pid; nothing was saved.

## Learned

- **Shattered Lands: rest after rest.** `loadsave.sh rest-no-call-user` and `resthere.sh 205 120`: no call from
  Kurzak, so a rest test needs no fresh load between rests. `restvars.py` (`--rav` for the sequel) reads the pass's
  `rp_level` and `rp_best` after a rest.
- **A ranger for a rest test, Shattered Lands**: `kitset.py M 13 LEVEL KITBYTE` (13-16 the ranger by sphere; the kit
  byte 0 plain, 1 Stalker, 2 Justifier, 3 Seeker), `sheetedit.py M flags=0x200`, `knownbyte.py M 71 1`; one rest
  then gives it its slots (a 9th-level ranger 2 of 1st level, a Seeker 2 and 2) and the next rest has it cast.
- **A ranger for a rest test, the sequel**: `ravkits.py set M 0x40 RACE 13`, `ravkits.py levels M 9`, `ravkits.py
  flags M 0x200`, and its slots with `ravmem.py slots=M:1:2` (or a first rest); the game's own test of who can cast
  a spell answers for a ranger with no known byte to set. Keep the kit byte's 40h on one of the game's own party
  (the Loader's mark that it made the member ready).
- **The Roost by `ravroute.py`**: after the rent, 6 (the leader alone) and `ravroute.py 1976 1420` walks the
  corridor and the second doorway in six clicks; Up 4 puts the leader beside the ring (1968,1348; the ring at game
  270,110 with the camera 1728,1256; the look pointer on its right edge, 276,112, clear of the leader). With the
  whole party shown (5) the members stand over the ring and a look reaches a member, so look with the leader
  alone. Inside the room the two doorways' squares read 40h on the walk grid and `ravroute.py` says NO ROUTE:
  walk out with the arrow keys first (Down 11 to the corridor), then `ravroute.py 1746 1364` back to Reyhan (the
  look pointer on him at game 152,100 from there).
- **More nights**: Reyhan's "I want a room for more than one night" (1, then 2) asks how long: 2 one night, 3 two
  days, 4 a week, 5 at least a month. Not tried: whether each paid night gives another rest at the ring (one night
  gives one, and a second look takes the ring away).
- **`ravtail.py` said DIFFERENT for `large_dice`** on a good build: its compare ran from the table to RAV_XP, and
  the tail's code between them has variables of its own now (the formation's and the page buttons'). The compare
  ends at the table's end (EL_CLICK) now. To check code in memory, compare a routine's bytes with the built file
  (this play: 48 bytes each of the rest's six routines).
- **The sequel's dice log names Cellular Adjustment's healing "Cure Light Wounds"**: after the psionicist's casts
  the hit point lines read "Thy'rokh regains 10 HP from Cure Light Wounds" (the name of the last cure spell kept).
  The Loader's line, there before this change; not fixed here.
- **Water** (for the resting idea): nothing new. The pens' fire room and the Roost's rented room have none.
