# 2026-12-23: the enemies' strongest spells, with the Options tab's box off and on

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
