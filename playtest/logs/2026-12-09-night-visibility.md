# Moonlight and starlight to hit at night (2026-12-09)

**Under test**: Daaki's pick from *Player's Option: Combat & Tactics*' Limited Visibility, to-hit only: at night under
the open sky any attack by a race without infravision at a target in no light is 1 worse (moonlight), 3 worse from
00:00 to 03:00 (starlight, the Loader's `DN_STARLIGHT` 80h). Branch `claude/night-visibility`, DSCLOG `79d8d4d4`,
DSCLOG2 `b98eda3e` (then, rebased on #684, `726179f5` / `c58c32fb`, NIGHT_HIT reading the tier off the top bits
so neither helper grows: the Shattered Lands shots replayed on it, below). DOSBox 0.74-3, autosave and quick save off, memory edits only, nothing saved.

## Shattered Lands

`tofight.sh 10` (`fountain-user`, the pens' ambush, every foe Paralyzed, Ester's turn), `gameclock.py 21`
(KIT_OUTDOORS 70h), `sheetbyte.py 2 0x18 1` (Ester made human). `buildcheck.py night_hit probe_attacks`: same.

| Step | Seen |
| --- | --- |
| 21:00, Ester shoots the Templar (thing 25, lit by his own lantern: profile 82h) | `THAC0 19, +4 DEX = 15`: no penalty |
| His profile byte written 0 (no light, not lit; `WORLD_PROFILES` at the tail + A46h + 2 x thing), Ester's next shot | the game's THAC0 16: NIGHT_HIT took 1 off (the Loader's line, which still sees him lit, "+3 in bonuses = 16") |
| `gameclock.py 1` (KIT_OUTDOORS F0h), the same unlit shot | the game's THAC0 18: 3 off |
| Jenna (human) shoots him at 01:00 | the game's THAC0 18 against her 15 |

**Replayed on `726179f5`** (rebased): 21:00 unlit, the game's THAC0 16; 01:00 unlit, 18. As before.

Not played: a melee blow in Shattered Lands (Seneca's walk-up was barred); the emulated tests run the built helpers'
`NIGHT_HIT` on melee and shots alike (`test_dsclog`, `test_ravpoison`).

## Wake of the Ravager

`RAV_LOADER=1 sh ravstart.sh`, the dice log by hand (`session.py start ... dsloader dicelog --pid`), `ravclock.py 1`
during the opening talk, then 3 and Return x4 into the Draxans' ambush; the party's HP 250 (`ravmem.py hp=N:250`),
`ravfight.py fight 150`.

| Seen | |
| --- | --- |
| Draxans (human) on Thy'rokh and Gerakis, melee | `THAC0 13, +3 STR, -2 stone, -3 starlight = 15`; the game: needs 17+ against AC -2 (THAC0 15) |
| Gerakis (mul) on a Draxan, melee | `..., -3 Wild Fighting, -3 starlight = 11`; the game: needs 10+ against AC 1 (THAC0 11) |
| Ar'Anda (elf) on a Draxan | no penalty (infravision) |

48 lines with `-3 starlight`, every one matching the game's own needs. Pictures: Shattered Lands at 01:00 (left, the
shot at the unlit Templar), the sequel's ambush at 01:00 (right).

![Shattered Lands and Wake of the Ravager at 01:00](img/2026-12-09-night-visibility.png)

**Learnt**: a one-off byte write to a combatant's `WORLD_PROFILES` byte (the tail's segment at header +1834, then
+A46h + 2 x thing) makes a lit foe unlit for the helper; the Loader writes the byte again only when its own view
changes. In the sequel, `click.py` doesn't reach the opening talk's answers (SL's pointer): keys 3 and Return do.
DOSBox and the dice log stopped by pid after.
