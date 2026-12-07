# Test log 2026-12-06: Bestow Curse until Remove Curse ends it (Shattered Lands)

Under test: branch claude/bestow-curse-until-removed (bestow_curse_until_removed, remove_curse_ends_curse,
dispel_skips_curse_*, bless_keeps_curse). Save fountain-user, autosave and quick_save off.

1. loadsave fountain-user; DSUNLOG.EXE has the patches (7871B 8c05, 79320 eb479090, 79922 0c00, 79545 the new
   handler, 42C77 f1d8). dismiss, spellsetup 0=9 2=9 hp=200 26 103 104, every foe Paralyzed (foeset eff=34), panel hidden.
2. Ester's turn: Seneca's side 2/2 and Paralyzed in memory, Bestow Curse (level 3, 194,97) on Seneca: landed.
   effects.py: `Effect(owner=3, caster=2, id=12) secs None | Cursed`: no timer (the game's own was 0 rounds).
   Seneca's side and Paralyzed put back.
3. Lex's turn: Dispel Magic (level 3, 176,59) on Seneca: the log rolls for Seneca's Detect Invis and the Templars'
   Paralyzed (all dispelled), **none for Cursed**; effects.py: Cursed still on Seneca.
4. Seneca's own turn passed (round 2): Cursed still there (the game's own ended by now).
5. Ester's turn: Bless (level 1, 176,59) on the party, the Templar moved away first: `Ester gives Blessed to
   Seneca` and the others; effects.py: Seneca Blessed (6 rounds) AND Cursed: **Bless no longer ends the curse**.
6. Turns passed (the Q/E loop ran on to round 21: Q is Seneca's hide, so passto.sh was used after): Cursed still on
   Seneca all the way, Bless long gone (6 rounds).
7. Ester's turn, round 21: Remove Curse (level 3, 176,97) on Seneca's portrait (112,108): the log `Cursed ends on
   Seneca`; effects.py: nothing left on Seneca. **Remove Curse ends the curse.**
8. Stopped: watchdog, DOSBox and dice log by pid. Nothing saved (autosave, quick_save off).

Passing turns: Q is a thief's hide in shadows in Shattered Lands, not END MOVE; a Q/E loop stuck on Seneca's
turn (E opened the Effects screen). passto.sh N (panel hidden) passed to Ester.

## What was seen

- Bestow Curse's Cursed has no timer and stays past the target's own turns (19 rounds here).
- Dispel Magic rolls for every other effect on the target and none for Cursed: the curse stays.
- Bless puts Blessed on beside the curse: the curse stays.
- Remove Curse ends it (`Cursed ends on Seneca`).
- Wake of the Ravager: not played. Its four patches (remove_curse_ends_curse_rav, dispel_skips_curse_*_rav,
  bless_keeps_curse_rav) and the record were checked against its DSUN.EXE by emulation (tests/test_manual_spells.py,
  with DSUN_WOTR): the Remove Curse handler ends Cursed (22) and puts STR back, the Dispel loop skips 22 and still
  rolls for others; the Bless switch's table read at the module's base (its Blessed 9 and Cursed 22 bit tests match).
