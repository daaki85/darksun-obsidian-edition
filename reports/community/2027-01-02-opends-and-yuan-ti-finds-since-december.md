# For OpenDS and yuan-ti: two corrections of ours, and what we have found since 21 December (2027-01-02)

*Status: not posted. Checked against the stock GOG files: Shattered Lands 1.10 (DSUN.EXE, 611,408 bytes, sha256 `7bbd84f1…`) and
Wake of the Ravager (DSUN.EXE, 634,416 bytes, sha256 `ce02ee1f…`). Every address is a file offset in that game's DSUN.EXE. Scripts
are named by their GPL number and the offset in it, in hex. What OpenDS's `engine-findings.md` and `known-bugs.md` (at 60e9553) or
yuan-ti's notes (at fc321e5) already have is left out.*

Each item says how far it was checked. **Played** means that the fault itself was seen in play, in DOSBox or in Dark Sun Recompiled,
which runs the same program. **Read** means that it was read in the program or the scripts, even if our mend for it was played.
Who found it is named where it wasn't us.

## Two things we had wrong

**1. The Trustee's rounds (Shattered Lands, GPL 8): Arkana is right.** We said that two of his pauses have no corner and keep a
stale one. They do have one: the switch on number 20 ends in an `orelse` whose default sets (111, 87), so steps 1 and 5 get it. The
interpreter agrees (compare 0xA765, if-compare 0xA7CD, or-else 0xA830). Played without our change, he walks (111,42), (111,87),
(91,87), (91,42), (91,87), (111,87) and back in 64 seconds. Our change did harm and is gone: he skipped the corner at (111,87), and
opened Dinos's door with the party far away. OpenDS was right to withdraw `fix.ds1.trustee-rounds`.

- **yuan-ti still has the old claim**: the Trustee's row in section 5 of `.github/instructions/ref_notes_from_obsidian.md`.
- **He can still stop for good**, for another reason (OpenDS's issue #18, site R). His order to walk stays while his direction is
  0xFF, "no way", and nothing plans the way again. One player's save has him like that at (91,87), on his way to (91,42). Played: put
  in that state in memory, he stood for over 200 game seconds. **What makes him lose the way in a real game we don't know.**

**2. Acid Arrow does burn again each round (Shattered Lands): OpenDS and the Preserver Engine are right.** Section 2 of
[our note of 21 December](2026-12-21-opends-ledger-contradictions.md) said that nothing calls the burn at a round's start. We had
missed a second place: the start of a creature's turn calls 0x781AB from 0x577CE. It asks for effect 1 (0x781CD), rolls 2d4
(0x781D3) and does the damage (0x78201). Played in the unmodified game: with Acid put on two party members in memory, each lost 2 to
8 points as each of their turns began, two turns in a row ([the play](../../playtest/logs/2027-01-02-acid-in-the-unchanged-game.md)).
Wake of the
Ravager does the same: its turn-start routine (0x81841) tests for the effect at 0x81D34, rolls the 2d4 at 0x81D48 and does the damage
at 0x81D85. Played there with our mod running but its changes to Acid taken out: four burns from a level 9 caster, one as each of the target's
turns began ([pull request 2119](https://github.com/daaki85/darksun-obsidian-edition/pull/2119)). Two things follow in both games: a
target that has yet to act in the round of the cast burns once more than the *Player's Handbook* gives (one round for every three caster
levels), and one that gets no turn, such as a paralyzed one, doesn't burn at all (that last was played in Shattered Lands only, with our mod).

## Both games

| | What happens | Shattered Lands | Wake of the Ravager | Checked |
|---|---|---|---|---|
| 3 | **The game quits after a save or a load.** SAVE in EXIT: SAVE GAME? sets a mark, "quit when done". Leaving the save window by EXIT or Escape never clears it, so the next save or load, however much later, ends the program. This probably explains OpenDS's known-bugs 2.4, "Saves but exits" | The word DS:54FE, set at 0x6177D and 0x7173A, read at 0x74D33 | The byte DS:627C, set at 0x67FE1 and 0x79D65, read at 0x7DF0F | Played, both, followed by a load |
| 4 | **Chests lose what you put in them.** A map has room for 272 things (numbers 48 to 319). When it runs out, a loop drops things out of sight, a chest too, and the chest is made again with its first contents. Perhaps also behind known-bugs 3.3 (1) and (2) | 0x242AC | 0x27D09 | Played, both |
| 5 | **Two keys pressed close together can freeze the game.** The keyboard interrupt's guard against a second key is tested but never set (the test's mask is 0) | 0x35608 | 0x39E1E | Played, both, with DOSBox slowed down. Rare at normal speed |
| 6 | **A script's harm to the whole party changes after a death.** The amount is read again for each member, from a place that the death's own scripts write to | 0xA45A | 0xD01E | Played in Wake (the Upper Mines' gas of 50 took 223 from each of the others). Shattered Lands read |
| 7 | **Computer Control goes off by itself** when an effect ends. In Shattered Lands only the end of Berserk, Charmed, Confused or Afraid does it, in Wake the end of any effect | 0x788C3, creature byte +0x21 | 0x82A6E, creature byte +0x18 | Played, both (Afraid; Protection from Evil) |
| 8 | **After DUAL a human keeps the old class's skills**, though both manuals say that they are lost until the new class passes the old. The routine that gives a character's level in a class doesn't ask | 0x5D504 | 0x61CAC | Played, both (thief skills). The psionic check and the druid's saves read |
| 9 | **Magic resistance is 1 in 100 short.** It works only if the d100 is under the number, not at it | 0x79BEE | 0x66EF0 | Read |
| 10 | **Part of a pile laid down by a script (command 2F)**: the item's number and the field to change are swapped, so the pile isn't made smaller. ElWardoLoco's lead | 0x6A894 (calls at 0x6A981, 0x6A9B3) | 0x7350E (0x735FD, 0x7362F) | Played in Wake: 1 of 3 gems fell, all 3 stayed in the pack, and the pack's list ran on into another member's things |
| 11 | **A dead member with CON 20 or more** gets hit points back at a rest, and stays Dead | 0x228CA | 0x265A4 | Read |
| 12 | **An item held while you pick up another** lands at (y, y), not (x, y): the same coordinate is used twice | 0x5EEC6 | 0x6338D | Played, both |
| 13 | **A talk can have no reply to choose**, and the game is stuck in it. Arkana's list had named the routine | Kalinin, GPL 208 at 0xC3D, once the party has killed both groups of his travellers | Asim Drac, GPL 57 at 0x62D, "I've got some questions." while he begs for mercy | Played, both (Kalinin's flags set by hand) |

## Shattered Lands

14. **Two druids never cast Flame Strike.** The look-up in a creature's spell list treats the spell's number as signed (`cbw` at
    0x5DCDF), so a spell above 127 is never found. Flame Strike is 131. Played: Dakaren and a Druid, two of each, cast six spells in a
    minute, all Hold Person. With the look-up mended they cast Flame Strike on the first turn.
15. **Experience for a kill** is divided by everybody in the party, the dead too, but paid only to those on their feet and on the
    party's side (0x592B2, 0x6B817). The other parts are lost. Read.
16. **"Do you plant the seed?"** (the Sand Oasis, GPL 109 at 0x801): the No skips the two prints that let the box close, so the game is
    stuck there. Played in the unmodified game too.
17. **Toonuu never takes his price** for the salt (GPL 65 at 0x805): the script takes away a number of another kind, which is always 0.
    Played with the script's commands alone, not his whole talk.
18. **Balkazar's vrocks** (GPL 162 at 0x62): the script notes the vrock to remove, plays a puff of smoke, then removes whoever is
    noted. If a party member steps on a trigger square meanwhile, that member is noted instead and taken off the map for good. The same order
    stands in GPL 49 at 0x51C, GPL 90 at 0xC9B and GPL 9 at 0x109, where we never saw it go wrong. Read.
19. **The magera leaders' thanks** (GPL 215 at 0x176A and 0x1804): a polite goodbye after Balkazar's death leads to the first
    meeting's goodbye, "You're going nowhere!", and the whole warren attacks. Played.
20. **Goburnix at the wall of flames** (GPL 47 at 0xB46 and 0xC14): from more than 7 squares away he stands still for good and keeps asking
    the party to step aside. Played.
21. **The Wand of Metal Detection** (GPL 85 at 0x143 to 0x2C0) never points anywhere. It measures from itself, and in a pack it has no
    place on the map. Its four tests for the direction are wrong as well. Read.

## Wake of the Ravager

22. **The undead take no harm from any damage spell.** The immunity test's mask (0x84835) covers nearly every kind of damage. Played:
    Fireball and Lightning Bolt did 60 to a living Draxan and nothing to three made undead in memory. In Shattered Lands the undead are
    burned like the rest.
23. **A missed magic arrow leaves its power behind.** After a miss the arrow's plus is cleared but not its spell (0x5D3BA), so the next
    blow that lands casts it, whoever strikes. **ElWardoLoco's find.** Played with an Arrow of Binding, three times.
24. **Six strong spells that enemies never cast**: Chain Lightning (69), Prismatic Spray (90), Incendiary Cloud (93), Meteor Swarm
    (105), Blade Barrier (208) and Firestorm (222) have no weight in the table that the computer picks by. Played for Chain Lightning, the others
    read.
25. **Spells that can't work as their records stand** (73 bytes each, numbered from 0). All played:

    | Spell | In its record | In play |
    |---|---|---|
    | Sand Spray (160) | Range -2, a cone 1 long | OUT OF RANGE everywhere |
    | Return to the Earth (186) | Range 0 | OUT OF RANGE everywhere |
    | Improved Slow (75) | The target is a wall, with no width | The slot is spent and nobody rolls a save |
    | Control Undead (82) | The undead are marked as immune | "Immune" on the undead, nothing on the living |
    | Psionic Dampener (48) | No time | Nothing |
    | Crumble (193) | No damage dice | Nothing |
    | Channel Stench (130), Symbol of Pain (229), Symbol of Persuasion (230) | Range 0, -2 and -2 | Can be cast only at the caster's own feet |

    Restore (224) takes off Poisoned (71) where Life Drained (59) is meant. Played: with both on, Poisoned ended and Life Drained
    stayed.
26. **Large awards overflow.** An award is a signed 16-bit number. The Elder Brain's 100,000 (GPL 91 at 0x13EE) is paid in a loop, but
    each time round pays all that is left, and every member **loses** 42,144. The giants' village's 200,000 (GPL 118 at 0x1D19) pays 3,392.
    Played, both.
27. **The Tarrasque's death scene is over too fast to see.** It has 33 pictures, each followed by a wait of 400 ms (0x89ED4, 0x89FD8,
    0x8A050), but the delay routine (0x64FA) counts as if the timer ran at its usual rate. The game runs it at 1000 Hz, so the wait is over in
    about 15 ms. Played in DOSBox: about 7 of the pictures can be seen. The Elder Brain's breaking tank has the same wait (0x8A2E2).
28. **Raise Dead's chance is 1 in 100 short** (`jl` at 0x667DD), as in item 9. Read.

Our plays are logged in [`playtest/logs/`](../../playtest/logs/README.md), and every mend is in
[GAME-BUGS.md](../../obsidian-edition/GAME-BUGS.md) with who found it.
