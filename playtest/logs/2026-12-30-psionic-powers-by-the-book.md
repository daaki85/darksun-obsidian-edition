# Nine psionic powers by the book (2026-12-30)

Under test: `claude/psionic-powers-by-the-book` (`dsloader/psionicbook.py`). Powers, hit points, PSP, scores and held foes were set in memory and
nothing was saved. The book is *The Complete Psionics Handbook*.

**Shattered Lands**, DOSBox, the fight at the fountain (`fountain-user`). **Wake of the Ravager**, Dark Sun Recompiled at 1920x1080, the fight in
the soldiers' house (`ravager-after-ambush`, then `startat.py --rav 0x32 94 8`).

| Power | Shattered Lands | Wake of the Ravager |
| --- | --- | --- |
| Synaptic Static, p. 91 | Both sides roll. Some powers came through, some were disrupted, and its user could use none | 3 of Gerakis's powers inside it: 1 came through, 2 were disrupted |
| Energy Containment, p. 52 | 10 rounds. A Fireball did nothing to two who saved | 10 rounds. Two Fireballs and a Lightning Bolt saved against with the d20 doubled, no damage |
| Mind Bar, p. 88 | Domination: a 28 stopped it, an 89 did not | Domination: 71 and 57 stopped it, a 97 did not |
| Control Body, p. 43 | The Templar fought on at -6 | The Draxan failed the save and changed sides, "at -6 to hit" |
| Life Draining, p. 52 | 26 of 28 hit points and a roll of 3: 29 of 28, the extra one for an hour | 247 of 250 and a 2: 249. 249 and a 5: 254 |
| Graft Weapon, p. 60 | +1 to hit and +1 damage in the log and in the sum | On, 10 PSP |
| Project Force, p. 41 | Saves against breath: 2 of 4 hit points, and 2 of 2 | Saves against breath, needs 12 and 13 |
| Ballistic Attack, p. 42 | Rolled to hit, a miss | Rolled to hit (THAC0 17, +4 DEX), a hit for 3 |
| Inertial Barrier, p. 46 | An arrow of 8 lost a 3. Others did nothing. Ester, more than 3 yards away, took it all | Fireballs of 5d6: 18 less 14 and saved, 2 hit points. 20 less 17 and saved, 1. 23 less 15, 8 |

**Faults found by playing, all mended:**

- The barrier rolled "15d0" for an arrow. The damage routine is reached through a far entry in both games, so the attack's frame is one hop further
  out than the emulator's test had it.
- The dice log missed the barrier's roll when the call back crossed two overlays (the overlay manager's stub, `CD 3F`).
- Project Force's save used the column for petrification in Shattered Lands. That game turns the spell's save kind into a column with a table at
  DS:1E75h, and none of its kinds gave breath: kind 2 does now.
- An older drain's extra hit points came again with each later one: 230 of 250 and a 4 gave 237 (the 3 of the drain before). After a
  spell's case the game gives what every Extra Hit Points effect on the target is worth, new or not. A watch on the hit points' word in
  gdb, on Recompiled, named the routine. Now it is asked for only when a drain gave some.
- The extra hit points stayed after the hour: only Aid's went. The helper takes Life Draining's off too.
- A second drain put a new effect in the old one's place, so 256 hit points became 252: adding this effect makes the hit points the most plus its
  amount. The amount holds what was over already now, up to 10.
- The sequel's names for these effects are different, so its log said nothing about what they do (`ravlog.SAME_EFFECTS`).

**Learned:**

- Five spells at once with a barrier roll twice the dice. At caster level 20 the log's ring overflowed ("7 rolls came too fast to record") and gave a
  hit point loss to the wrong spell. At level 5 every number agreed.
- Life Draining needs a foe right beside its user: OUT OF RANGE from 2 squares.
- The sequel's Kalaobuta casts Blade Barrier and Firestorm in this fight, and whoever is hurt can use no power that round. Hold everyone first (effect 69).
- Shattered Lands on Recompiled, 1920x1080, with the last build: Energy Containment lasts 10 rounds, and Seneca at 19 of 21 drained 6 from an
  Arena Guard: 25 of 21 (2 heal, 4 are extra). After a second drain in DOSBox: 26 of 28 and a 4 gave 30, then a 1 gave 31.
- A click on an effect's picture on the Effects screen ends that effect.
- After both changes, Shattered Lands on Recompiled, Jenna with 24 hit points: 22 and a 3 is 25 (1 extra). 15 and a 5 is 20 with that effect on.
  25 and a 4 is 29 (5 extra). The clock past the hour: 24, "Extra Hitpoints ends on Jenna".
- And in Wake of the Ravager, Ar'Anda with 250: 249 and a 3 is 252 (2 extra). 230 and a 6 is 236 with that effect on. 255 when the hour
  is over: 250.
- Left as it is: a drain of 1 by someone with CON 20 or more reads "regenerates 1 HP" in the log.
- **A watch on a value**: `gdb -p PID`, `watch *(short*)ADDRESS` (the memory's base from `live.py`'s `g.base` plus the linear address), with `bt`
  in its commands. The program's functions carry their addresses in their names.
- **Mind Bar at 75** (Codex's review of PR 1941): both games resist on a d100 under the number, so 75 stopped 74 in 100. The code asks for 76 now.
  Played again: Shattered Lands in DOSBox stopped Domination on 47, 29, 4 and 43, and 81 got through. Wake of the Ravager on Recompiled stopped
  it on 14, 48, 44, 43, 47, 57 and 12, and 92 got through. Rolls of 75 and 76 were run through both programs' code in the emulator (`test_mind_bar_rolls`).
- The wide view no longer moves by itself: a target off the screen needs H, or Center in the game menu, before the aim. A tool that reads the
  program's symbols needs a new `nm` listing after each build ("target off screen 1 1" was an old one).
