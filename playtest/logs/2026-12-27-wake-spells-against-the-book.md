# Test log: nine spells of Wake of the Ravager cast beside the book (2026-12-27)

Codex's report on the spells' texts (branch `codex/spell-descriptions`, `reports/spells-against-descriptions-3-0-1.md`)
named nine to cast. Mod at 931c2ab3a, DOSBox, the Draxans' fight in Tyr: `files/2026-12-27-ravager-spell-casts-start.sh TAG`,
then `...-fight.sh TAG`. Ar'anda an 18th-level preserver, Terrannus a 20th-level priest, the Draxans at 400 HP, held
(`ravkeys.py effect N 69`), and made undead where the spell asks (the sheet's race, +12h, 9; level +1Eh, 3). **Nothing was
changed**: Daaki decides on cards.

Books: the *Player's Handbook* (PH, the core rulebook edition's pages; that PDF is pictures, its page n + 1), the *Monstrous
Manual*, *Earth, Air, Fire and Water* (EAFW), and Wake's own printed manual.

| Spell | Cast | What it did | The book |
|---|---|---|---|
| Control Undead (82) | at an undead Draxan, then a living one | undead: "immune to Control Undead", no save, the slot gone; living: nothing | PH p. 232: 1d6 undead, their Hit Dice within the caster's level, 3d4 rounds + 1 a level; 3 Hit Dice and under get no save |
| Return to the Earth (186) | at undead five squares, two and one away | OUT OF RANGE each time | EAFW p. 86: undead crumble in 3 rounds; those with a spirit in them save |
| Death Fog (70) | over four Draxans and Terrannus | 12d2 (14 to 21 seen) on entering and each turn after, 24 to a held foe, no save; the undead took none | PH p. 222: 1, 2, 4, then 8 a round, no save |
| Restore (224) | on Gerakis, Poisoned (71) and Life Drained (59) | Poisoned ended, Life Drained stayed | PH p. 298: one lost level back |
| Hold Undead (31) | at three undead | two aims, a save each; the third click was the next member's | PH p. 193: 1d3 undead |
| Gaze Reflection (6) | on Gerakis' portrait | Gerakis has it, 20 rounds; the caster doesn't | PH p. 174: before the wizard |
| Sanctuary (125) | on Gerakis' portrait | Gerakis has it, 22 rounds | PH p. 257: the creature touched |
| Delayed Blast Fireball (83) | at the Draxans and Terrannus | 10d6+10 at once, then again on each turn, 37 to 39 rounds: still burning 18 rounds later | PH p. 233: one blast, at once or up to 5 rounds later |
| Summon Shadow (65) | at 9th level | cast in round 8, there at the start of round 24 | PH p. 218: 1 round + 1 a level, or until slain |

## Undead and damage spells

Fireball and Lightning Bolt at a living Draxan and three undead ones together: the living one took 60 each time, the
undead none. In Shattered Lands (`fountain-user`, an Arena Guard and a Templar beside guards made undead), Fireball did 54 to
each alike.

- Wake's immunity routine (8451Ah) at 84835h: `test word [bp+0Eh],7FDh`, on a target of race 9. The word is the spell's
  damage kinds (its record's +1Ah), and 7FDh is every kind up to 400h but 2 (fire). Nearly every damage spell also carries 200h, so
  it is stopped too, Fireball (202h) included.
- Shattered Lands' own (7A345h, 7A34Fh) tests 100h (draining) and 1 (poison) alone.
- `immunity.py` has Shattered Lands' tests for Wake as well, so the dice log says nothing when such a spell is stopped.
- Race 9 in Wake's OBJEX.GFF: Giant Skeleton, SkeletonWarrior, Revenant, Shadow, Soulshard. The Zombies are races 1, 6 and 7.
  A summoned shadow's race is 14, so spells hurt it.
- The game has a list of its own beside the rule, by the class byte (+0Fh; the kinds at DS:2588h): Giant Skeleton 07FFh, the
  Skeleton Warrior 093Dh (poison, cold and draining in it, not fire, acid or lightning), the other three none.
- *Monstrous Manual*, Skeleton: fire does normal damage, cold none. Giant skeleton: fire can't harm it, lightning does full
  damage, cold half. PH, Wall of Fire: undead take twice the damage.

## Whether a mend works

Bytes of the spells' records changed in the Loader's RESOURC2.GFF after the start (it's written anew at each start):

- **Control Undead**: the 4 of +11h's word off (4204h to 4200h: "marked 4", which the undead ignore) and +7's time unit
  D8F1h (for ever) to 3Ch (a round): an undead Draxan was Controlled for 23 rounds (18 + 3d4), side 0, and struck the other
  Draxans on its turn. A living one stayed unaffected.
- **Restore**: +19h from -71 to -59: Life Drained ended, Poisoned stayed.
- **Return to the Earth**: +1 from 0 to F0h (Control Undead's range): "gives Returning to the Earth" (86). The Draxan
  stood there unharmed until it ended 20 rounds later. The one routine that asks for 86 (86092h) removes its owner when the
  fight ends, so dust after 3 rounds needs code.
- **Delayed Blast Fireball**: with its time (+4, +5) at 0 it still burned the next round. Its area (+18h) is 31h, Fireball's 0Bh:
  not tried yet.
- **Aims**: the record's first byte, shifted right by 2 (Hold Person 4, Hold Undead 2, Control Undead 1).

## Mended, and played again

Daaki chose all seven (six for Wake, Hold Undead for both games). Played on Dark Sun Recompiled in its wide view (1920x1080) on
real undead, and before that in DOSBox on Draxans made undead. Wake: the forest's four Skeleton Warriors (area 0x44, `startat.py --rav
0x44 11 53`), their 90% magic resistance set to 0 for the play. Shattered Lands: the four zombies of area 0x27 (`startat.py 0x27 95 95`,
Return at their line).

| Spell | What it did now |
| --- | --- |
| Fireball | 60 to each held Skeleton Warrior, two killed; the living take theirs as before |
| Lightning Bolt (DOSBox) | 60 to a held undead |
| Control Undead | three Skeleton Warriors in one casting, 25 and 26 rounds; they attacked the fourth. In DOSBox a living Draxan: "is not undead" |
| Return to the Earth | the fourth fell at the start of the 4th round, with 47 HP left; 4,000 XP shared. A living Draxan: "is not undead" |
| Hold Undead, both games | three aims, each with its save |
| Death Fog | 1d8 each turn, 8 to a held one |
| Delayed Blast Fireball | 70 to each held one, one blast, nothing burning the next round |
| Restore | Life Drained gone; in DOSBox Poisoned stayed |

- One turned to dust leaves the same body lying as any other death, as the game's own Disintegrate does.
- Death Fog can hurt twice in the round it is cast: as it lands and at the creature's own turn. From then on once a round.
- The bit for "only the undead" was first 40h in a spell's +11h word, which marks the spells that can be dodged (`test_dodge` found it:
  Fireball would have spared the living). It is 400h now, which no spell has and nothing in the program tests.
- Escape shuts a spell's page and the USE window together. A second Escape opens the game menu, and the fight waits behind it: G there
  still says GUARDS. It looked like a stuck turn for a while.
- The tools' clicks on the wide view: the map is drawn 3 times its size at 1920x1080 and the windows 5 times (window x*5 + 160, y*5 + 42 with
  the guide's 320x200 places).

## Learned

- A caster hurt this round has their icons crossed out. Get them out of a burning area first.
- The LEVEL button steps only through levels the caster knows a spell of. Hovering an icon names it at the foot of the window.
- Death Fog takes two clicks, a corner and the one across from it.
- `ravstart.sh` took 97 seconds from a fresh copy: give it 150.
- A foe moved by `placefoe.py` in Shattered Lands isn't drawn, but an area spell hits it.

Water: none new (the same street).
