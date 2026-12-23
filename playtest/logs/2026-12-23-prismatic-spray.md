# 2026-12-23: Prismatic Spray with its seven rays (Wake of the Ravager)

Under test: branch `claude/prismatic-spray`. Up to three games beside each other, each with a work folder, a display and a copy of the
mod's folder and the kit of its own. All edits in memory, nothing saved.

## Ar'Anda casts it

Tyr's street, the Draxans' fight. Ar'Anda (preserver 18 and the spell known, in memory) cast it on her turns; the Draxans' hit
points were put back to 400 and the party's to 250 before each cast. The ray's d8 was forced in the helper's memory for most casts,
so that each ray was seen, and left to the game for the first four.

| Ray | Seen |
|---|---|
| Red, yellow | 20 and 80 points on Draxans held by Paralyzed (no save, as the game has it for them) |
| Green | three saves, 20 points each |
| Blue | saved three times; failed: `turned to stone`, and the Draxan has no turn from then on |
| Indigo | saved (d20 14, 16 and 17 against 12) |
| Violet | failed twice: a Draxan of 400 hit points gone and its XP given, and Terrannus, standing in the cone, gone too |
| An 8 | two rays, a red and a green |
| Blindness | Terrannus (7 hit dice) blinded 4, 5 and 8 rounds, with no save; the Draxans, of more hit dice, never |

- **The cone strikes friends too**, as the game's areas do: Terrannus beside a Draxan got a ray of his own each time.
- **The USE screen** shows the new description whole (written again since, below), and the panel in Short says `A blue ray strikes Draxan#26`.

Two faults the play found, mended before the rest:

1. **The green ray did 40 points to a Draxan and never killed**: the game's loop hands the damage's kinds on from a copy of the record on its
   stack, so "death" in the record itself was not seen. The row goes into the copy too now.
2. **A Draxan turned to stone went on fighting.** The game gives Petrified and takes it off after a fight, but no code asks for it:
   only Paralyzed is tested. Three of those tests take Petrified as well now.

Then, with the party's saves made impossible (40 in memory), Terrannus was turned to stone and driven insane by two casts, and so was a
Draxan. Terrannus had no more turns. The Draxans killed in memory, the fight ended: Petrified and Confused both came off him, and his
blindness ran on.

## The Lord Warrior casts it

`ravager-roost`, `ravstage.py end`, area 0x44, the last battle. His other weights were put to nothing and his casts kept at nine, so
that he cast only this, the party under no control but to end its turns:

- **With its own saves** the party of that stage (needing 5 to 8 against most rays, before bonuses) came through the first cast, four
  indigo rays, unharmed.
- **With its saves made impossible**: stone took Ar'Anda, Thy'rokh and Gerakis out at once, and the rounds then went by with Terrannus
  alone; insanity on the next cast; the violet ray sent all three away; the green one killed Terrannus: YOUR PARTY HAS BEEN DEFEATED.
- **His own side is struck too**: the Tarrasque (saved), a fire elemental, skeleton warriors. Their magic resistance is rolled for each
  ray, and the undead are immune to the insane one, as the game has it.

From the four's own saves, without bonuses, one cast that catches all four costs the party a member 29 times in 100 (poison or the violet
ray), and each is hurt for 17 or 18 on the average, less than his Fireball does.

**The last battle played to its end**, as in [the enemies' strongest spells](2026-12-23-enemy-strong-spells.md): the other gates'
elementals gone first, the two fighters by hand, 14 potions.

| | How it ended | The Lord Warrior |
|---|---|---|
| 1 | **won**, 16 rounds, all four standing | dead in round 9; Incendiary Cloud and Meteor Swarm, no Spray |
| 2 | lost, 62 rounds, the Tarrasque and skeleton warriors left | dead in round 2, none of the strongest spells |
| 3 | **won**, 18 rounds, all four standing | dead in round 14; the Spray twice: 20 points on Thy'rokh, 60 on Gerakis, Ar'Anda saved against stone; Incendiary Cloud, Meteor Swarm |
| 4 | **won**, 35 rounds, Ar'Anda down | dead in round 23; the Spray twice: Gerakis saved against insanity, then took 40; Chain Lightning, Incendiary Cloud, Meteor Swarm |

The Spray cost the party no one in four battles. The one defeat had none of his strongest spells in it.

## A creature turned to stone and whoever walks past it

The attacks of opportunity asked only for Paralyzed and Afraid, so a Draxan of stone would still have struck. With `AOO_BARRED` in
the helper, in the Draxans' fight: Petrified given to all four in memory, Terrannus walked away from two beside him and no one
struck. Taken off again, Ar'Anda walked away from one: `Ar'Anda#0 walks out of Draxan#21's reach: an attack of opportunity (2 more
this round)`, and the blow.

The USE screen's box holds the new description whole, on seven lines. A second right-click, on the open box, says UNKNOWN for any spell
(Bigby's Clenched Fist the same): the game's own, a left-click closes the box.

## On Dark Sun Recompiled

A build with this helper, its entry lists clean in round 1. The last battle, the Lord Warrior casting only the Spray: every ray but the
green on the party in four casts, with its own saves. The blue one turned Thy'rokh to stone, with no more turns.

The battle played out there too (`ravplay.py`, as above): won in 22 rounds with Gerakis alone standing, Incendiary Cloud and Meteor Swarm the
worst of it. The Spray once: Gerakis took 20, and **the violet ray sent Thy'rokh away** (a 6 on the save, 8 needed). Six attacks of
opportunity were struck. No missing function in the program's log.

A creature gone to another plane still lies in the game's list, and a later Chain Lightning on it made Gone into Dead (5CC5Ah: any
damage to a creature with no hit points left sets its state again). The game's own, after Disintegrate too.
