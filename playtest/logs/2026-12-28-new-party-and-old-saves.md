# A new party, the death rules on and off, and 3.0.1's saves in 3.0.2 (2026-12-28)

3.0.2's build of the day (mod 2c01a1c06) on Dark Sun Recompiled at 1920x1080, both games. Foes and members weakened by memory edits where
a fight had to end a certain way; nothing saved after one.

- **New parties.** Four made in each game (human water cleric, dwarf gladiator, half-elf cleric and preserver, human Shinobi): spells, powers,
  specialties, gear and kits as picked; saved and loaded again.
- **The arena's gate spoke too early** (SL, 3 new games of 3): a new party's first step brought "The gate stays shut. Something is still alive out on
  the sand!" before any bout. The line asked flag 16, which is up from "Step forward, into the arena!"; it asks flag 8 now, up while a
  bout's foes live. Played: a new game's first steps and the way out to the first bout are silent, and with flag 8 set the words come.
- **Death rules on.** SL and Wake: "bleeding at -N", a point a round, dead at -10 or at once when a blow reaches it, a cure wakes them, a
  companion's turn ended beside them binds, a won fight wakes the living fallen with 1 hit point, the whole party down brings the defeat window.
  SL's Raise Dead rolled (d100 under 100 for CON 19), took 1 CON and 6 hit points off the most, and left them "Can't Attack" ("No Attack" since).
- **Death rules off.** SL: the fallen lie Out Cold, nobody bleeds or dies over 5 rounds; Raise Dead always works, 1 CON lost, able at once.
  Wake: a lost fight without a line of bleeding; Raise Dead is the game's own (1 CON lost, helpless until a rest), and with the rules on
  it rolls by CON.
- **The log called a raising "regenerates 1 HP"** for somebody of CON 20 or more (Wake's Gerakis; 3.0.1 too): a point back from 0
  is written "(+1)" now, or with the spell's name.
- **Sixteen saves from 3.0.1** (8 a game), loaded and saved in 3.0.1, then in 3.0.2: sheets, items, spells, powers, money and quest
  numbers the same; only clocks, positions and running counters differ.

Learned:

- **`startat.py --run` needs `PLAYTEST_WORK` in its own shell** ("no running game" otherwise), and takes area, column and row though it goes nowhere.
  A flag set and a script called in one go: `--run 1600018d0814073e0003` (global flag 8 up, then GPL 3 at 73Eh).
- **`startat.py` replaces the area's box triggers** round the party: load again before a trigger of the map's own is to be tested.
- **A save from another folder in Wake**: DROP writes that member over a roster place of the same number, so the ADD list changes. A
  copied save's doing, not a fault.
