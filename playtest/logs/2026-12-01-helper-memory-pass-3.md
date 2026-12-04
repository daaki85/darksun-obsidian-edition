# Helper memory pass 3: the moved routines in play (2026-12-01)

Under test: branch `claude/helper-memory-pass-3` (PR #537): 33 DSCLOG routines through TAIL_GO, 31 DSCLOG2
routines through TAIL_CALL. DSCLOG rebuilt from the branch; `buildcheck.py` OK (127 vectors at their handlers,
tail kit_names as the EXE).

## Shattered Lands: fountain-user's ambush

`loadsave.sh fountain-user`, the speech clicked away, `PT_NO_EDIT=1 fightout.sh 120`: the fight to its end, "Fight
over: 8 rounds, 6 kills; the party dealt 247 damage and took 53", 85 attack lines in the dice log (GAME_DIE,
NOTE_SHOT, MISSILE_REAR, AOO_SQUARE, STATS_FOR among the moved routines on that path). No STUCK or GONE.

## Shattered Lands: Kalzith's shop (CHA_PRICE)

`loadsave.sh selling-junk-user`, `openshop.sh`: the shop's prices drawn, then the same with the old DSCLOG.EXE
(origin/obsidian-edition's) in place: the two screens the same, price for price (1, 9000, 5000, 24, 6000...).

## Wake of the Ravager: the Draxans' ambush, the Loader's way

`RAV_LOADER=1 ravstart.sh`, the opening talk (3, Return x4), the party up the street (`ravclick.py 160 45`),
`ravdice.py` with `RAV_STEALTH_ROLL=1 RAV_NO_SAVES=1`, `ravfight.py fight 300`: 343 dice-log lines, 95 attack
lines, Draxans killed, the party standing at the end of the 300 s (three foes left inside the house: ravfight's
walk stops at the door, as the guide says).

## Also

The emulator tests skip without unicorn (`pip install unicorn`, DEVELOPMENT.md): this run's first suites skipped
them and CI found two to bring level (`test_gear_hold` read GEAR_HOLD's bytes in the segment; the SL strikers'
test set no TAIL_SEG). With unicorn: 3,699 passed.

Water: no new area.
