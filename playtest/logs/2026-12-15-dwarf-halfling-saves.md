# 2026-12-15 · Dwarves' and halflings' saving throws, both games

**Under test**: branch `claude/dwarf-halfling-saves` (DSCLOG `RACE_SAVE` and `CON_SAVE`, DSCLOG2 `RACE_SAVE`,
`RACE_POISON` and `CON_SAVE`, `SAVE_BASE` no longer storing the warriors' bonus). Dark Sun's rule (Tables 9 and
11): a dwarf or halfling of any class adds its bonus by CON (+1 at 4-6 ... +5 at 19-21, a dwarf's +6 at 22 and
up) against rods, staves and wands, wizard spells and poison; CON's adjustment not added then. The lead came from
the Preserver Engine's list of quirks (`DwarfSaveBonusByGroup`).

The helpers built from the branch (nasm, the EXEs the same as the commit's). Autosave and quick saves off
(memory edits below). Nothing saved.

## Shattered Lands (`fountain-user`, Pehtucl's ambush)

- Loading: the dice log's first line was `Seneca's saving throws worked out again: PPD 9 to 13, RSW 11 to 14, PP
  10 to 12, BW 12 to 16, SP 12 to 15.` Seneca is a halfling thief 3 / fighter 2: the fighter group's stored saves
  had the racial bonus taken off; now the Handbook's.
- The Templar (combatant 25) made a dwarf with CON 17 in memory (`foeset.py`-style edit: sheet race +18h 2,
  creature CON +24h 17); DSCLOG's rules_hi FF3Fh (CON as in AD&D on).
- Ester (priest) cast **Hold Person** (priest's, 86) on him: `d20 = 16 +1 Ring of Protection = 17, needs 12`: no
  racial bonus, `race_save_count` unchanged. Right.
- Lex (preserver) cast **Hold Person** (wizard's, 30): `d20 = 3 +1 Ring of Protection +4 dwarf CON 17 = 8, needs
  12 -> failed`; `race_save_count` 1 to 2 (the site gave the +4).
- (Lex's Scare earlier: the Templar saves automatically, its level; the count rose to 1, Scare a wizard spell.)
- A Guard (combatant 42) made a halfling with CON 21. Ester walked beside him and cast **Poison** (priest's, 119,
  the poison kind): the first touch missed; the second hit: `Guard's saving throw vs Poison from Ester
  (paralysis/poison/death): d20 = 19 +5 halfling CON 21 = 24, needs 13 -> saved`; count 2 to 3. A priest's spell,
  but poison: the bonus counts (+5, a halfling's most).
- Pictures: project files `preserver-engine/dwarf-saves/wizhold.png`, `sl-poison-panel.png`.

## Wake of the Ravager (new game, the Tyr ambush, `RAV_LOADER=1 ravstart.sh`)

- The Draxans (one sheet, 16) made dwarves (race 2; CON 20 their own): `ravfoeset.py 26 race=2`.
- Terrannus (earth cleric) cast **Hold Person** (priest's) on a Draxan: `d20 = 13, needs 13 -> saved`, no bonus,
  DSCLOG2's `race_save_count` 0.
- On the Draxans' turns Thy'rokh's bite (special attack 305, the thri-kreen's paralysing poison): `Draxan's saving
  throw vs special attack 305 from Thy'rokh (paralysis/poison/death): d20 = 19 +5 dwarf CON 20 = 24` (count 1,
  `con_save_count` 1: CON's adjustment left out).
- Ar'Anda (preserver) cast **Fireball** on them: three Draxans `+4 DEX 20 dodging +5 dwarf CON 20` (d20 9, 6 and
  8: totals 18, 15, 17 against 13), each **saved, half damage** (10 of 21, 8 of 17, 10 of 21). Without the +5,
  the 6 and the 8 would have failed: the game itself added it. Count 1 to 4. The party's own saves (an elf, a
  human, a thri-kreen, a half-giant) had none.
- Picture: `preserver-engine/dwarf-saves/rav-fireball.png`.

## Not met in play

A rod, staff or wand's save (no such item at hand in either fight): the emulated tests cover it (the bonus on save 2
whatever the spell). The sequel's second saving-throw routine (no spell) met only through the bite above.

## Learned (in the guide)

- A cast that leaves the aiming pointer up holds the turn in Shattered Lands: `pointer.py walk`, then G.
- The sequel's dice log has no turn lines; Hold Person keeps aiming for more targets (a right-click ends it); a
  DOSBox window that opens away from 0,0 needs moving and a click before ravclick works.
