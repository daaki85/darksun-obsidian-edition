# Kurzak and the pens' main door: the arena choice kept (2026-11-29)

**Under test.** The user's find in the game: with Mirlon's gem given, Kurzak always led the party to
the left door on the way to Pehtucl, even when they knocked and asked for a fight. The scripts: the
door's menu (GPL 137 at 1554h) only sends for Kurzak, whichever of "Summon Kurzak! I want to
fight!" or "Let me in! Mirlon sent me." is picked, and his arrival (GPL 141 at 7EDh) asks flag 512
(the gem given) or 498 (Mirlon coming along), not the reply. The fix (`scriptfixes.py`): each door
reply sets the game's number 137 (`MIRLON_SENT`: 1 for Mirlon's, 0 for a fight), and Kurzak asks
that in place of flag 512.

**Build.** The branch's Loader (`claude/kurzak-arena-choice`), DOSBox 0.74 with the dice log;
`dec.py 141 0x7ED` on the built `dos/GPLDATA.GFF` showed the test reading `var 135, 137`, and
137 at 16CCh a jump to the detour. Window 320x240.

**Save.** `pens-kurzak-door`. Script: [files/2026-11-29-kurzak-door.sh](files/2026-11-29-kurzak-door.sh)
(REPLY, then the number 137 to start from).

## Steps

1. Walked through Kurzak's door to (1592, 600): the door stayed open (number 91 still 4). On to
   the east passage, (1816, 728): the door shut, 91 = 6 (it waits for everyone at row 39 or
   below). Back to (1592, 584), below the door.
2. Flag 512 set in memory (Mirlon's gem given; no save made after).
3. Look pointer on the spiked gate (95, 42), the Door box's green button (163, 80): "This is the
   main door to the slavepens." and all four replies
   ([picture](img/2026-11-29-pens-door-menu.png)).
4. **Reply 3, "Take me to the Arena! I want a fight!"**: "Enter the arena?" Yes/No at once, no
   Kurzak (the game's own: flag 509, GPL 137 at BC5h). Answered No; 509 put back to 0.
5. **Reply 1, "Summon Kurzak! I want to fight!"** (number 137 was 0): "I'm on my way, slave!",
   walk pointer back, and within a minute Kurzak: "So, you're ready for another fight, are you?
   Follow me to the arena, slave." Number 91 = 9: **the arena, with flag 512 set** (the game took
   them to Pehtucl's way here).
6. Reloaded, steps 1-3 again, **reply 2, "Let me in! Mirlon sent me."**: number 137 0 -> 1, "I'm
   on my way, slave!", then Kurzak: "Come on then, don't stand around." Number 91 = 12, 13 = 2:
   **the way to Pehtucl**, as the game's.
7. Reloaded, steps 1-3, with number 137 set to 1 first (as if Mirlon's reply had been given
   before), **reply 1**: 137 -> 0, and Kurzak's "So, you're ready for another fight..." (91 = 9).

8. **Mirlon coming along** (the coordinator's ask): reloaded, steps 1-2 with flag 498 set too
   (Mirlon following; the run's `FLAGS=498=1`), number 137 at 0. The door's menu offers only "Let me
   in! Mirlon sent me." and "Ah, nothing." ([picture](img/2026-11-29-pens-door-mirlon-along.png)):
   the game hides the fight replies while he follows. Reply 1, Mirlon's: 137 -> 1, "I'm on my way,
   slave!", then "Come on then, don't stand around." (91 = 12, 13 = 2): the way to Pehtucl, as the
   game's. (Flag 498 alone would take that way too: Kurzak's test keeps it.)

**Result.** Only "Mirlon sent me" opens the way to Pehtucl; asking Kurzak for a fight takes the
party to the arena, and the Mirlon deal (flag 512) stays for a later knock.

Water: none new (the pens' hall and east passage only).

**Learned** (in ROUTE.md's slave pens): how the main door shuts and opens its menu, its four
replies and where they lead; `gameflags.py` shows and sets the game's flags and numbers.
