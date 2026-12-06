# 2026-12-06 The arena's tied-up prisoner: "I'm <name>" no longer goes round in circles

**Under test:** `scriptfixes` Repair(5, 0x701) (branch `claude/arena-prisoner-name-loop`), from Daaki's recording
on Recompiled's wide view: talking to the arena's Tied-up Prisoner (Semyon, before water), the reply "I'm Gerakis"
only brought another of his four mumbles, "I... I... who are you?" among them, and stayed in the menu.

**The game's bug** (GPL 5, the GOG file): the mumble routine at 65Eh picks one of four lines (RAND 3); the "who
are you?" line sets the talk's flag 6 (6CEh), which offers the `<name>` reply in the menu at 5BFh. The reply's
branch (701h) only called the mumble again (`13 065E`, then a return) and never took flag 6 off, as every other
one-off reply of his does (7, 2, 5 at 81Ch, 844h, 84Ah). The fix: flag 6 off, then his own "Uuunh.... I'm so
thirsty... help me!" (the PRINT at 6D8h), and back to the return (704h). The built copy decodes so
(`GPLDATA=../obsidian-edition/dos/GPLDATA.GFF python3 dec.py 5 701 704`: a jump to 1AF4h, there the clear, the
PRINT, a jump to 704h).

**The play** (DOSBox 0.74, the Loader's build of the branch, save `arena-celgor-user`, Daaki's party):

1. Loaded at the arena's gate (488, 168). The prisoner (combatant 43) is in the east, between the two red rocks,
   about map (728, 376); the bone fence west of him: walkto.py stops at (536, 232).
2. `viewto.py 700 330` showed him; the look pointer's eye was red on him from there: the dice log said NO LINE OF
   SIGHT (the bone fence), not bare floor.
3. A walk click at screen (120, 170) took the party round to (568, 392) and started the Announcer and the first
   bout (Daaki's save is from before it). `arenawaves.sh`: DONE after 8 turns, "Go back to the pens".
4. With the party beside him: `pointer.py look`, a slow press on his figure (foepos.py's point, 4 left and 10 up),
   the Look box, its first button (box's left + 12, the figure's y + 24: 198,118 with him at 160,94) talks.
5. First talk: "Uunh... help.... Water... just a little....", no name reply; Goodbye ("Unnhh."). Second talk: "I...
   I... who are you?" and the menu "1. I'm Gerakis 2. Should I untie you? 3. Where can I get water? 4. I'll free
   you! 5. Goodbye." Key 1: **"Uuunh.... I'm so thirsty... help me!"**, and the menu without the name (four lines).
   Picture: [img/2026-12-06-prisoner-name-reply.png](img/2026-12-06-prisoner-name-reply.png). Goodbye, DOSBox
   stopped by its pid.

Slip: a loop of mine passed menu text to `xdotool key` (my sed picked the "> Goodbye." line), so letters reached
the game and U opened the USE screen; Escape closed it. Pass only a digit.

No memory edit; the game's autosave after the bout wrote the QUICK page's slot 6 in the test copy only.

Water: none seen in the arena (the prisoner wants it; the walkthrough's pot of water is carried in).
