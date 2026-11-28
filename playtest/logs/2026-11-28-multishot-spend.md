# 2026-11-28: a multi-shot spell's slot spent on a cancel or a recast (both games)

**Under test** (branch `claude/ravager-spell-rules-2`): Hold Person (four shots) and the like. The walkthrough's
bug in the sequel: pressing C (or I for a scroll) before the last shot starts the spell again with fresh shots and
never spends the slot. Found while reading the code: a right-click cancel after a shot gives the spender 0, so it
spends nothing either, in both games.

**Shattered Lands** (`loadsave.sh fountain-user`, `dismiss.sh`, `spellsetup.py 2=9 hp=200`; Ester, U, LEVEL to 2,
Hold Person at 176,79, the Templar at 238,128): the first shot paralysed the Templar and the aim stayed up (DS:942Ch
1, the pick 86/kind 1/member 2). U, and C, then opened the USE screen with **every icon crossed out**: Shattered
Lands allows no recast while shots remain. A right-click cancel passed the turn to Jenna.

**The sequel, control** (`RAV_SKIP=ms_setup,ms_spend`; the Draxans' ambush, Thy'rokh made a cleric of 18th with
three priest casts a level; scripts `files/2026-11-28-multishot-*`): Hold Person is the level-2 page's 5th icon of
the second row (pick 88h, game x 251, y 79). One shot (Tab, Return), then C: the USE screen came up with its icons
plain, Hold Person picked again: the shots back to 0, another shot cast. A right-click then passed the turn, and the
level-2 slots stayed 3 (the USE screen: PRI 3/17 next turn). Three Hold Persons cast, none spent. A cast with all
four shots fired spent one (3 to 2).

**The sequel, with the fix**: one shot, C, Hold Person picked again: the level-2 slots 3 to 2 as the recast started
(the earlier cast spent), its shot cast, then a right-click: 2 to 1, the turn to Ar'Anda as in the control. The next
turn a full cast of four shots: 1 to 0, one slot, as before.

**Shattered Lands, with the fix**: one shot at the Templar, a right-click: Ester's next turn the level-2 page said
PRI 8/7 (9 before). **Control** (the spender's five bytes put back in the copy with `PT_AFTER_PREPARE`): the same
steps, PRI 9/7 the next turn, nothing spent. So Shattered Lands had the cancel half of the bug too.

**Not changed**: Shattered Lands crosses the USE icons out after a shot, so no recast there. The sequel keeps its
plain icons: a recast now pays for the earlier cast but can still fire more shots that turn.
