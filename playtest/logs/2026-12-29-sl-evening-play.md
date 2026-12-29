# Shattered Lands' second half, other choices, on 3.0.2

Played 2026-12-28 evening to 2026-12-29 01:00 UTC in Recompiled 0.3.2 at 1920x1080 (mod 05ab9afcb). Foes had 1 hit point in most
fights and the party's were kept up; areas were reached with `startat.py`; some pieces of script were run by hand (`--run`). So
nothing here says how hard a fight is, and the ways between the areas weren't walked.

## Played

- Tanelyv, the Blind One's walk and speech, the healing chamber, the School's books, teleport maze and Terror Blade,
  Balkazar's summoning to its end.
- The same half with refusals and hostile answers: the Wyrm's Belly, Undermountain, Dagolar's castle, the caravan.
- Dagolar's tunnels (27h): Mow, Goburnix, the wall of flames, Keldar, the Door of Eyes, both ends of the last fight (the organ's
  light, and the shadows that turn Dagolar into a cauldron of skulls), some of the vat's outcomes,
  four heavy bones on the plate, and a jar of slime on the circle with the book read.

## Found

- **The noted creature** (Balkazar's vrocks, `claude/vrock-dismissal`; three more scenes, `claude/noted-creatures`): a script notes who to
  take off the map, plays a sound or a puff, then takes off "the noted one". Whoever steps aside meanwhile is noted instead, and a
  party member went for good. Take the creature off first, then the puff.
- **Goburnix waited at the flames for good** when he stood more than 7 squares from them (`claude/noted-creatures`).
- **The Blind One's speech was skipped** when he couldn't see the party within 8 squares (`claude/noted-creatures`).
- **The magera's leaders attacked after a polite goodbye** (`claude/magera-thanks`).
- A long name ran over the look page's edge (Recompiled, `claude/look-page-long-name`); 68 slips in the talk (`claude/talk-typos`).
- Left alone: Tanelyv's alignment on the look page; the mixing bowl by Balkazar's bed gives the extract to a figure standing over it; Dagolar
  calls his brother destroyed when Goburnix lags more than about 15 squares behind.

## Learned

- **`startat.py --run` leaves its triggers** round the leader, and they fire again at the next step into one: a question that
  comes back in the middle of a fight may be the tool's. Jump away and back, or reload, before calling it a fault.
- **A follower** walks up only while the party walks, and lags. Go a few squares, wait three seconds, go on. Check where they stand before a scene that
  needs them.
- Distance in a script (80h) is one thing and sight (10h: who, whom, squares) another: 10h fails behind a wall however large the number.
- A box without "Continue" closes with a click, not with 1.
- To use one thing on another, right-click goes round the things a member holds; take the one wanted, then click the other. T needs the
  inventory closed first.
- `killfoes.py` reaches creatures kept in other areas too, so story foes met later may be dead already.
- **A heavy bone goes on the plate, not on the flames**: the plate's outline shows above the arch, and the bone is used on that, from (18,52).
- A thing refused by what it is used on ("You must be near the steam tank") comes back to the pointer when the box closes. Click a member with room
  in their pack to keep it.
- Entering a script in the middle of a list of cases ends in "BAD GPL EXIT": that one is the tool's.
- `fair.py SECS` (project files, tools-sl) lets Computer Control play a fight with nothing weakened.
- Reload before the next test: a party left from the vat's test had lost its things.

## Places in Dagolar's tunnels (27h)

Mow (36,95); Keldar (96,60) and (115,12); the guards (121,80); the Door of Eyes (94,82); Goburnix's room (72,51); the wall of flames
(17,48); the door to Dagolar's room, just south of (17,31); Dagolar (17,27); the organ, about (10,19); the powders (24,3) and
the vat (36,9); the jars of slime (46 to 57,28), the circle (50,30) and the book (52,36).
Dagolar speaks when the leader steps north from (17,31).

## Water

A bowl beside the big oven, about (25,67), and a round basin in the room west of the flames, about (12,44), and the
fountain by the statues north of the Door of Eyes, about (96,66). None was drunk from.
