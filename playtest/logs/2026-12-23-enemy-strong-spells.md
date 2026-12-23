# 2026-12-23: the enemies' strongest spells, with the Options tab's box off and on

Two plays: [every caster on a test map](#every-caster-on-a-test-map), then [the late fights in their own places](#the-late-fights-in-their-own-places)
when the box was made to start ticked.

## Every caster on a test map

Under test: branch `claude/enemy-strong-spells`, the games' own casters placed by a test layout (Shattered Lands' area 17, Wake's
64), their sheets unchanged but for 250 hit points, the layouts removed afterwards. Saves `selling-junk-celgor` and
`ravager-roost`, the party at 400 and 900 hit points in memory, never saved. The computer played the casters, and the party only
ended its turns. Each cast was read from the creature's own count going down (PLAYTESTING-FIGHTS, "A creature's spells").

| Who | Box off | Box on |
|---|---|---|
| Shattered Lands: Dakaren and the Druid, two of each | six casts in a minute, all Hold Person | Flame Strike on the first turn, 6d8 (29 and 22 seen), save for half: all eight they had, two a caster, in the first minute |
| Wake: Defiler and Raenika (level 14 wizards) | fifteen casts in 75 seconds, no Chain Lightning, though each had two of it counted | Chain Lightning, 10d6 (35 and 32 seen) |
| Wake: Lord Warrior | the same fight: none of his four strongest | Meteor Swarm, Chain Lightning, Prismatic Spray, Incendiary Cloud, two of each |
| Wake: Templar, Zorani, Jumah, Draxan (level 15 templars) | not watched on their own | Firestorm, Blade Barrier, and Flame Strike as before |

- **Ticked in the middle of a fight in Wake**, the same Lord Warrior who had cast only his smaller spells cast Meteor Swarm on his next
  turns. In Shattered Lands the casts are dealt out at a creature's first turn, so one already in a fight waits for its next.
- **Four templars together cast little**: the game's aim takes off the friends in a spell's area. Two of them, apart, cast
  Firestorm at once.
- `ravdice.py` now follows the box, as the Loader's window does.
- **On Dark Sun Recompiled the same**, the box on, with no build or list of its own (the Loader writes the game's memory): Dakaren
  and the Druid cast Flame Strike on their first turns, and Wake's Lord Warrior cast Chain Lightning, Meteor Swarm, Prismatic
  Spray (Petrified on three of the party) and Incendiary Cloud within a minute.

## The late fights in their own places

Played before the box was made to start ticked: do the late fights get too hard? Under test: the same branch with the box
ticked from the start, `RAV_STRONG=0` for the same fights with it off. Four Wake games side by side, each from `ravager-roost`
with the party `ravstage.py` makes of it (levels, hit points and gear of that point in the story), never saved.

**What the Lord Warrior's spells do.** The last battle, its other creatures taken out, the party standing still with its hit
points put back after every blow:

| Hit points taken from the whole party by one cast | Box on (17 turns) | Box off (16 turns) |
|---|---|---|
| Meteor Swarm | 75, 47 | |
| Chain Lightning | 64, 69 | |
| Incendiary Cloud | 22, then 3 to 8 a turn | |
| Prismatic Spray | 3 | |
| Fireball | 108, 103 | 43, 45 |
| Cone of Cold | 63, 52 | 77, 63 |
| Ice Storm | 68, 43 | 73, 30 |
| Lightning Bolt | 35, 27 | 82, 68 |
| Magic Missile | 19 | 17, 16 |
| **All his turns** | 813, 48 a turn | 514, 32 a turn |

None of the new spells hits harder than his Fireball. He does more with the box on because he has more big spells to go through
before he is down to Magic Missile.

- **Prismatic Spray** takes 1 to 4 hit points and petrifies for no time at all: "Petrified ends" comes a moment after it is
  given, and everyone acts on. The record's time (spell 90, +04h) is 0d1 + 0, as Level Drain's was before it was mended.

**The last battle played to its end** (Computer Control, or the two fighters played with Tab and Return at the Lord Warrior
first, and potions of Heal for whoever is low, each costing its turn). A party that comes straight in fights every creature at once
and lost each time, box on or off: Computer Control alone, one play each way; the fighters by hand with 0 to 14 potions, three
plays on (rounds 5, 9 and 10) and two off (rounds 5 and 7), a third off stopped in round 10 with two standing.

So the rest were played as the walkthrough does it, **the six elementals of the other gates killed first**, the fighters by hand
and 14 potions:

| Box | How it ended | The Lord Warrior |
|---|---|---|
| On | **won**, 18 rounds, all four standing | dead in round 3 after 3 turns, none of the new spells |
| On | **won**, 18 rounds, Ar'Anda dead | dead in round 2 after 1 turn |
| On | lost, 32 rounds | dead in round 1 after 1 turn |
| On | lost, 67 rounds, skeleton warriors left | dead in round 4 after 4 turns: Meteor Swarm, Prismatic Spray; 52 hit points in all |
| On | given up in round 41, Gerakis swallowed by the Tarrasque | dead in round 16 after 14 turns: Meteor Swarm twice, Incendiary Cloud, Prismatic Spray; 151 hit points |
| On | lost, one standing in round 18 | alive for 17 turns: all four new spells; 414 hit points |
| Off | **won**, 21 rounds, all four alive | dead in round 5 after 5 turns, 46 hit points |
| Off | **won**, 20 rounds, Ar'Anda dead | dead in round 3 after 3 turns, 56 hit points |
| Off | **won**, 21 rounds, Thy'rokh dead | dead in round 4 after 3 turns, none |
| Off | lost, one standing in round 10 | dead in round 5 after 5 turns, 83 hit points |

- **The last battle can be won with the box on**: two of six plays, against three of four with it off. How it goes hangs on how soon
  the Lord Warrior falls: in both wins he was dead by round 3. Left alone he casts all his spells. The Tarrasque and the six
  skeleton warriors (280 hit points each) did most of the rest, and lost one play in which he never cast a spell.
- These are few plays, by a script that never casts a spell by choice, rests or runs. They show that it can be won, not how often a person would.
- **Raenika's garden** (the fighters by hand, three plays on, one off): she was dead in round 1 each time, before her turn in the
  three with the box on. Computer Control alone lost to the garden with the box off. The garden's own Incendiary Clouds, Fireballs and Walls of Fire do the harm there, with the box off too.
- **The Volcano Core's level 15 templars** (one kept alive for 20 turns with the box on, two fought with it off): blows, and with the
  box off a Flame Strike; no Blade Barrier or Firestorm with the party beside them. A templar alone in the open cast Firestorm at once on the test map.
- **The Crypt's Jumah** wasn't fought: the view stayed on another part of the map after the jump. He is a templar of the same level, hit points and spells as the Volcano Core's.
- **Dakaren in Shattered Lands** (his own 37 hit points, on the test map, `temple-saved`'s party): dead in round 1, before his turn.
