# Flesh Armor by the power check (2026-12-30)

Under test: Flesh Armor for characters without psionicist levels, on `claude/flesh-armor-roll`. The power (number 16) was taught in memory, and hit
points and PSP were raised, so nothing was saved but one quick save made for the purpose.

**Shattered Lands, DOSBox** (`fountain-user`, a fight of five rounds):

| Who | Roll, needs | Armour |
| --- | --- | --- |
| Jenna | 16, 17 or less | AC 3 |
| Ester | 13, 15 or less | AC 3 |
| Lex | 5, 16 or less | AC 6 |
| Seneca | 16, 16 or less: the power score itself | AC 2 |

- The game's own AC on the inventory page follows it. Ester's was 1 with nothing kept, 1 with AC 9 kept (the armor worn is better), -3 with AC 3 and
  -4 with AC 2. As a psionicist of the 5th level (set in memory) AC 5 counted, whatever was kept.
- The upkeep took 4 PSP a round and the armour stayed the same.
- `pens-after-arena`, out of a fight: Gerakis rolled 7, AC 5. Saved (`qsave.py`), the kept number changed in memory, loaded: AC 5 again.

**Wake of the Ravager, DOSBox** (`ravager-after-ambush`, then the thieves' fight): Thy'rokh rolled 3, AC 7; Gerakis 6, AC 6. Ar'Anda, a psionicist of the
6th level, rolled 8 and got AC 4 by the level. The armour stayed the same for three rounds.

**Dark Sun Recompiled at 1920x1080, both games**: Jenna rolled 1, AC 9; Ester AC 5; Seneca's 20 failed. In Wake Gerakis rolled 4, AC 7, the same
three rounds later. No `no function` in either log.

The description, the Effects screen (FLESH ARMOR (AC 5)) and the dice log gave the same AC everywhere.

Learned:

- `setmem.py power=M:16` teaches Flesh Armor in Shattered Lands. In Wake the known powers are at DS - 96F0h + 9CDh + 22h a member + the power, 2 for known.
- On Recompiled at 1920x1080 the USE screen's kind button is at window 915,900, its icons at y 340, x 1040 on, 95 apart.
- `killfoes.py` in the fountain's fight leaves a fight whose turns don't end: load again instead.
- After `ravload_recomp.sh`, `session.py start` can refuse the dice log over an old pid file. Start `widedice.py` with `setsid nohup`. Attached in the middle
  of a fight it writes no "'s turn" line for some turns, so read whose turn it is in the info box.
