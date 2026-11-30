# 2026-11-29: attacks of opportunity, Shattered Lands (first build)

Under test: the attacks-of-opportunity rule (design approved by Daaki 2026-11-29), its first part in
DSCLOG: walking out of an enemy's reach draws its blow. Built on `claude/enhanced-bug-fixes` (the
free attack's handle fix). Save `fountain-user`, Pehtucl's ambush; DOSBox 0.74, the dice log on.

## The game's own free attack, before the rule

- The may-react byte in memory: `(load + 3931h) * 16 + 231h + creature` (the overlay's 348h:231h);
  the turn flags `(load + 37BDh) * 16 + 1D5h + 2 * creature` (bits cleared as actions are used).
- Set by hand on the Templar (creature 30, thing 25). Jenna walked away from beside it: nothing.
  Jenna walked to a square beside it: its blow came (one attack line), the byte went 0, **and its
  turn flags 3FFh -> 0**: the stock free attack spends the striker's whole coming turn.
- The walk routine (1ABAFh) runs as a walker arrives on each square: its walk's +11h (at
  3972h:366h + 1Ch x thing) is then the step just made, 0 north round to 7 north-west (seen: 7 for a
  step north-west), 0FFh before the first step; it is set to the next step after the loop.
- The byte is cleared as each creature's **turn** starts (5778Bh), not the round's.

## The rule

- Each creature's byte filled as its turn starts: Ester (a warrior) 3, the Templar 2, guards 3.
- Seneca, beside the Templar and a Guard, walked one square away: the log said
  `Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)`, then the
  Templar's attack (a hit, 9), then the same for the Guard (2 more), then its blows. Seneca fell
  (0 HP) and the walk stopped there; the fight went on to Jenna's turn.
- The Guard (two clubs) swung both weapons: a character's blow is one swing, so its attack list's
  second weapon is now stopped too (AMMO_TURN zeroes the striker's flags while AOO_ONE; AOO_POST puts
  them back). To be seen in the next play.

## Memory

UMB_KEPT 8,099 -> 8,142 paragraphs (688 bytes), against 8,150 with the test margin: 128 bytes left.

## One swing, fixed (found reading the code)

- SL's AMMO_CAP site (5899Ah) is on the weapon routine's **missile** path only, and only when the
  arrows are fewer than the attacks: the first cut never reached a melee blow. The one swing is now
  the swing loop's own test (58C14h, "cmp ax,[bp-8]", passed once before the first swing too):
  AOO_SWING compares the swings made with 1 while AOO_ONE. The sequel's loop test (5D308h) is
  SF_SITE's already, which does the same. AMMO_CAP is back as it was.

## Wake of the Ravager (DSCLOG2), played

- The sequel's loop (file 237C3h on) tests the groups by bit masks (friends 71h, foes F80h and two
  more pairs), so the rule's site is the distance's test (23997h, 13 bytes) after them: the game's
  "jng" to the blow kept, the flags from the helper. The blow's end 239EAh, the byte's clear after it
  239F6h (NOPs), the turn start 5BAE0h (BX the creature, ES the bytes), the computer's mark 5D933h
  (NOPs). The turn state: load + 3C4Fh, flags +1D8h, made +184h, used +1AEh, facing +5Eh. The code is
  the tail's (TAIL_SITE stubs: the segment had 272 bytes past its margin).
- `ravager-after-ambush`, the thieves' fight (arrow keys Up 8, Right 40, `ravgo.py x 1839 y 1224`,
  answer 2, Space). The bytes as turns started: the party 2, 2, 4, 4, the thugs 4, the thieves 3.
- Terrannus (1 HP), beside two thugs, walked west: `Terrannus walks out of Thug#23's reach: an attack
  of opportunity (3 more this round)`, one swing (a miss), then Thug#26's (a hit), he fell and the
  walk stopped there. The thugs have a class (their 4 blows: a warrior's), so one swing each, though
  each makes three on its own turn (off hand, main, main): AOO_ONE and the flags' zeroing work for a
  two-weapon striker. Their own next turns were whole (three swings each).

## A hang, and the second Shattered Lands play

- The first build of AOO_SWING ended with RETF 2, as some of DSCLOG's sites do: the game froze on an
  Arena Guard's bow shot (the BIOS tick count stood still: interrupts off, as the INT left them). Its
  flags now go into the INT's frame and it IRETs, like AMMO_TURN; the sequel's AOO_TEST the same.
- `fountain-user` again: Seneca, beside three Arena Guards, walked off to backstab the Guard: three
  lines `Seneca walks out of Arena Guard's reach: an attack of opportunity (2 more this round)`, one
  for each guard (creatures 16, 19, 17: each 3 blows, 2 left), **one swing each** (melee, the
  guards' long swords), then her backstab. No hang through the rest of the round, bows included.
- Unit tests: 3,524 passed, 158 skipped, with both games' files.

## Shooting and casting beside a foe (Shattered Lands)

- **A shot**: Lex (bow) beside an Arena Guard with blows left, the attack pointer clicked on the Templar
  six squares off. Dice log: "Lex shoots in Arena Guard's reach: an attack of opportunity (2 more this
  round)", the guard's one blow (a miss), then Lex's two arrows and the Spellarcher's Shocking Grasp on the
  hit. The arrow's own spell (a weapon's spell on a hit) does not provoke a second time.
- **A cast**: Lex's Shocking Grasp (USE, the first wizard icon, a click on the foe) beside the Templar:
  "Lex casts in Templar's reach", the blow, then the spell. Beside two Arena Guards: both struck, one each,
  then the spell went off.
- **A shot then a cast in the same turn** at the same foe: the cast drew nothing (the guard had struck Lex
  already this round: one blow a foe per round, as for steps).
- **Plain melee**: an attack beside a foe (distance 1) never provokes and plays as ever (Ester, Jenna,
  Seneca's swings).
- **Not seen in play**: a shooter or caster dropped by the blow (its shot or spell then lost) and the
  computer's archers shooting from beside the party (no archer stood beside a member in five rounds).
  The computer's attack call passes the attacker's combatant number, as the walk's does, so the same
  code serves both.

### An hour lost: start.sh does not assemble the helper

After the shot site went in, the party's melee attacks did nothing at all. A fix to the site's flags
"did nothing" and a counter put in the site never counted: the game was running the `DSCLOG.EXE` built
before both. `start.sh`/`loadsave.sh` patch the game afresh but do not run nasm; `buildcheck.py` compares
memory with `dos/DSCLOG.EXE`, so it passed on the stale build. Found by reading the live site table: its
entries for the new routines were 23 bytes off the build map's. The first build's own bug was real (a melee
blow, distance 1, left the compare's flags of `cmp si,1` for the game's JNZ, so ZF set: no attack); the
built fix plays right. The guide's start step now says to run nasm first.

## Shooting and casting beside a foe (Wake of the Ravager)

- The sequel's attack routine (1BCEFh linear) has SL's test of the attacker's turn flags at 20F3Eh (file):
  site 119 (a free one; 107 and then 108 at first, each taken by another fix before this merged), AOO_SHOT, the distance in [BP+0Ah] (not SI as in SL). The cast:
  PROBE_CAST (its own vector, 80585h) calls the tail's AOO_CAST first; the cast routine is overlay code, so
  the game's calls run in a frame the overlay manager can fix up (as SL's OVR_FRAME); a lost spell returns
  through the routine before's "pop di / pop si / leave / retf" (8057Ch). A weapon's spell on a hit is known
  by the cast's way back (the hit routine's, 5D2D1h, 29B1h in its overlay: the stubs at 4671h put the
  overlay's start at file 5A920h), not a flag. The spells that provoke: under EBh (wizards' and priests'),
  and the mod's new ones (320-327). All the code is in the tail but the site's 6-byte stub and 17 bytes in
  PROBE_CAST (the segment is the tight part: PR #403).
- `ravager-after-ambush`, the thieves' fight: Ar'Anda's turn with both thieves beside her, Chill Touch
  (USE, the second icon, a click on the thief: `ravfight.py cast` missed twice, the view scrolling between
  its read and its click; clicked by hand from a fresh `ravfight.py state`): "Ar'Anda#0 casts in Thief#17's
  reach: an attack of opportunity (2 more this round)" and Thief#18's the same, one dagger swing each (the
  thieves have a class), then the spell. The party's melee (`ravfight.py tabfight`) as ever.
- **Not seen in play**: a shot provoking in the sequel (no one in this party shoots), and a caster dropped by
  the blow.
- A Ravager waiter for this: /tmp scratch `ravadj.py SECONDS WHO` (a member's turn with an enemy's feet a
  square from its own: the records at DS:67BBh + 25h n, +0Ah/+0Ch the feet; the combatants at the
  selector's +0C33h, 3 bytes each, 2 a fighter).

## The upper memory rule, DOSBox 0.74 (Shattered Lands)

- `fountain-user`, the rebased build: `memaudit.py` shows UMBPLUS.COM's block from CA00h, a 9-paragraph scrap,
  DSCLOG's MCB at CA0Ah (4,513 paragraphs), the overlay buffer at DBACh, 1,502 paragraphs (24 KB) free, the
  see-through tables at E99Ah and the music pool at ED10h: UMB_ROOM is now F000h - CA0Ah (the user's choice:
  count the room the Loader really gets). The step rule (Lex out of the Templar's reach) and `fightout.sh` to
  the fight's end played as before, with the TAIL_GO moves (whirl_pick, ib_charges, sell_key, label_put).
- Recompiled (another thread's reading, SL with the mod, built from 47d0cd75): its upper memory beside the
  helper is 8Ch paragraphs, so the overlay buffer, the music pool and the see-through tables all get none
  (OVR_GIVEN and GHOST_SEG 0): as before this rule; the recompiled build gives the helper room next.

## The threatened squares (both games)

- Shattered Lands, `fountain-user`, Jenna beside two Arena Guards and the Guard: R shows the squares in reach,
  every one red (a walk anywhere leaves them). The walk arrow on a square two west: "3 attacks of
  opportunity" over Jenna. The walk there: three "walks out of ... reach" lines, three blows. After it, the
  squares light again (the three have struck her this round).
- Wake of the Ravager, `ravager-after-ambush` (the dice log by `ravdice.py`: `ravload.sh` attaches none, and
  R does nothing without it), Thy'rokh beside a thief: the squares red but the few still beside the thieves,
  "2 attacks of opportunity" on hovering one; the walk drew exactly those two blows. The sequel's squares are
  now drawn by the tail (SQUARES_T; the segment had no bytes past its margin).
- The test scene's LIST_SEG (2000h) lay inside DSCLOG's tail once the image passed 64 KB plus the tail: it
  moved to 2800h (`test_dsclog_drawing.py`).

## PO:CT's other two: a shot only in the round its threat began, and bare-handed attacks (both games)

- Round 2, Jenna beside the Guard since the round began (AOO_START had both squares): her bow shot at an Arena Guard
  far off drew no blow (the Guard had 3 blows left). The first-round limit works.
- Round 3, Jenna's hands bared by a memory edit (slots 255): her attack on the Guard drew nothing, and she still swung
  her swords. Two findings: AOO_BARE's result was inverted (a stray CMC: fixed), and the game's attack list reads the
  held list (+0Ah), not the slot byte, so a faithful bare-handed test also empties that list.
- Rebuilt, reloaded. Round 3, Lex beside two Arena Guards since the round began; Lex's hands emptied (memory: the hand
  weapon's slot 255 and the held list +0Ah unlinked), attack on one guard: "Lex fights bare-handed in Arena Guard's
  reach: an attack of opportunity" twice, one sword swing from each guard (both missed), then Lex's two punches (no
  weapon in the attack lines). Lex's weapon put back after; nothing saved.
- Not seen: a punch at an unarmed human-like foe (no such foe here), a shot in the round its threat began.
- Wake of the Ravager, `ravager-after-ambush`, the thieves' fight: AOO_START filled from round 2 (each creature's
  square at the round's start, read from the tail). Gerakis (a mul, one class) beside Thug#26, his hand weapons' slots
  set to 255 by a memory edit, Tab + Return on the thug: "Gerakis#3 fights bare-handed in Thug#26's reach: an attack
  of opportunity (3 more this round)", the thug's one club swing, then Gerakis's attacks (still with his sword: the
  game's attack list reads the held list, which this edit left). Weapons put back; nothing saved.
- `ravfight.py attack` (walk onto the foe) beside a foe did nothing twice (the held list emptied as well) and then
  said NO PATH FROM HERE: Tab + Return is the way to attack there. Whether an emptied held list makes a sequel
  character punch is not known (those two tries never reached the attack).
- No shot in the sequel (no one in this party shoots).
- 2026-11-30, rebased on #429, #430, #438 and the rest: sites 108 and 109 were taken (EF_ICON, PSP_HOVER), so the
  sequel's AOO_SHOT moved to site 119. Played again: Terrannus beside Thug#26, hand weapons' slots 255, Tab + Return:
  "Terrannus#1 fights bare-handed in Thug#26's reach: an attack of opportunity (3 more this round)", the thug's one
  swing, then his attack. Weapons put back; nothing saved.

## On the recompiled program (2026-11-30)

The program built from darksun-recompiled's `claude/aoo-helper-entries` (recompiled #38), with the mod at
obsidian-edition 159305b4 (DSCLOG 581705f4, DSCLOG2 61f3e097), and the dice log on.

- The convergence runs (`converge_mod.sh`) came out clean in both games, but loading `fountain-user` stopped at
  `no function at BD2FD`: PAGE_SETUP's way back from `call tail_go / dw ROUTINE`, a stub kind no run reached. The
  first fight then missed `B9DB7`, AOO_BARE's WORN_ALL visit (`mov word [cs:we_visit], .item`), on an Arena
  Guard's shot. The program's build now finds both kinds from the helper's source (recompiled #38).
- Shattered Lands, `fountain-user` after the fix: Jenna (68,94) beside an Arena Guard, `squarewalk.py 66 94`:
  `Jenna walks out of Arena Guard's reach: an attack of opportunity (2 more this round)`, the guard's swing
  (a hit, 8). No missing function in the fight.
- Wake of the Ravager, `ravager-after-ambush` (`ravload_recomp.sh`, then `ravgo.py y 1224`, `ravgo.py y 1232 x
  1839`, answer 2, Space), the thieves' fight: turns ended with `ravfight.py end` until Thy'rokh's started beside
  foes; the walk arrow two squares down-left: three "walks out of ... reach" lines (two thieves, a thug), one swing
  each. No missing function.
- `ravload_recomp.sh`'s clicks went nowhere (the menu stayed up) until the window was focused and the X pointer put
  over it; the script now does both before its clicks.
- Nothing saved.
