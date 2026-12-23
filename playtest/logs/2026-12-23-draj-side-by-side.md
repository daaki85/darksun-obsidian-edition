# Draj from end to end, by three parties side by side

2026-12-23, Shattered Lands in DOSBox. Three games ran at once, each with its own party, folder and display, from the news in
Teaquetzl to the way home. The question was how hard the chapter is for a party that has won the last battle, and what is
broken on the way. The changes it brought were then played by the same three parties.

## The parties

| Party | Levels | Gear | Hit points |
| --- | --- | --- | --- |
| A | 8 to 10, two classes each | Mostly +1 weapons and armor | 363 |
| B | 8 to 11, two of them with three classes | +1 to +3, few arrows | 376 |
| C | 9 to 12, two classes each, at the XP cap | The best the game gives (Dragonsbane, Ironbulwark, Tanelyv's armor) | 415 |

All fights were fought by the game's Computer Control, so with weapons alone: no spell, scroll or psionic power. The party's hit
points were full before each, but for party B's with Maxtlixoco (312 of 376). What spells change is
[below](#a-party-that-casts-and-small-parties).

## The fights, before and after

"Lost" is the damage taken as a share of the party's hit points. Nobody fell unless it says so.

| Fight | First play | Changed to | Second play |
| --- | --- | --- | --- |
| Maxtlixoco, not weakened | 2 to 8 warriors with him. A: 1%, B: 5%, C: 19% | 2 Elite Guards, 2 Moon Priests and 6 Jaguar Warriors, all who stand near | A: 6 rounds, 53%. B: 9 rounds, 65%, one fell. C: 10 rounds, 50%, one fell |
| Maxtlixoco, weakened by the bowl | A: 2 rounds, 0% | 2 Moon Priests stay with him | A: 3 rounds, 0%. B: 3 rounds, 3% |
| The golem | Alone. A: 11%, B: 0% | 2 Elite Guards with it | A: 3 rounds, 30%, and again in 2, 20%. B: 28%. C: 4 rounds, 23% |
| Last patrol at the grate | 3 guards, 2 warriors. C: 2% | An Elite Guard, 4 Jaguar Warriors, 2 archers, a Moon Priest | A: 3 rounds, 9%. B: 3 rounds, 10%. C: 5 rounds, 14% |
| Ydris's men at the grate | 2 half-giants, 2 house guards. B: 1% | 3 and 3 | A: 4 rounds, 16% |
| Balint's hired knives | 3, 5th level. C: 2% | 7th level, 40 hit points, and they say why they came | C: 3 rounds, 1% |
| Pehtucl in the old pens | With 4 guards. B: 0% | As it was | C: 2 rounds, 0% |
| Stair guards alone | 4 warriors. A: 11%, B: 7% | As it was | |
| Ydris in his study | With 2 half-giants, by night. B: 16% | As it was | |
| Street, gate, post and pen guards, Moon Priests, villa's door | Under 2% each | As it was | C, the door: 1 round, 1% |

The city's guards are the book's 4th level (Veiled Alliance, PDF page 44), so this party cuts them down. That is as it should be:
the alarm costs the talks, not blood. The end is the test now.

## Found and fixed

| Seen in the first play | Now |
| --- | --- |
| Maxtlixoco never cast, and died in two rounds | He and the priests have a templar's list (spell set 7), and the priests did cast Hold Person and Cause Fear. He himself still used his sword: with foes next to him the game's templars do |
| The golem was paralysed by a thri-kreen's bite | `monster kind` 23, as the books give all golems: no poison, no hold, +1 weapons only |
| Pehtucl's 1,000 ceramic came back twice | A death's actions run once |
| The house's door guards stood idle after the bell | They call out and fight |
| The grain opened in silence when Balint died | "The keys to the stores hang from his belt", and his award |
| Izel's award came before her answer | After it |
| Ylakez asked "Have you found anything?" of a party she had told nothing | She sends it to her brother first |
| Ydris still waited for a tally that Izel or Balint had | Two new replies and his answers |
| Guards stood at an empty pen with the old lines | New lines, by day and by night |
| "We'll stop it" to Tlotipec after his friend had let the party in | Left out then |
| "All in one morning", said at night | "They say everybody woke up, all at once!" |
| Hired knives without a word | "There they are! Balint wants his 2,000 ceramic back. We get to keep the rest!" |

Found in the second play:

- **The golem's question came up in a fight**: the weakened Maxtlixoco was dead, his two priests weren't. The golem now waits
  for the priests as well.
- **A captive was missing on the first visit to the old pens** once, the one who does the talking (the creature table was full,
  see [DEVELOPMENT-AREAS.md](../../obsidian-edition/DEVELOPMENT-AREAS.md)). A second visit had him. All four now have his lines.

Two faults of the mod's own came up, and another thread fixes them: Computer Control never ended the turn of an archer without
arrows, and a walk trigger's question could come up in a fight. A third froze the game for good: with the pointer at the
screen's edge in a foe's turn, DSCLOG's `free_look` kept the view's row in BP while the game drew, and Borland's overlay
manager, which walks the saved BPs, went round for ever (three times in Balint's fight and at the grate, never again with BP
left alone).

## Also seen

- The four new wares: the Obsidian Smith asks 54,060 for the Smoking Mirror and 35,360 for the Maca, the Cloak Seller 21,250 for
  the Cloak of Arachnida and 25,500 for the Cloak of Protection. All bought but the first.
- A quick save made and loaded inside the market, the villa and the pyramid: the same people on the same squares, the same
  saved numbers.
- Old pens: Pehtucl; or, once he is dead in the story (fact 218), the frightened templar.
- By day in the robes the temple gate says "Go in, templar."
- Teaquetzl after the bowl was carried down: the pen's captives, the old pens', the garden's, Chimali and Cocoton.

- **On their new numbers** (46, 47 and 48; above they are 17, 23 and 32), with a save from before the
  move: up from the sewers into the market, to the villa and back, to the pyramid and back. The market had its night people,
  then after gameclock.py's 11 o'clock and an arrival its day people, and the smith the same two magic wares at the same prices.

## A party that casts, and small parties

Played after the chapter was changed as above. The end is where a party can lose, so that is what was played with each, and the
way there again for the party of two.

- **Casting**: party B (377 hit points) with its two wizards out of their armor. `castfight.py` cast one spell a turn by a plan
  file, and Computer Control fought on for the rest.
- **Three**: Cromwell, Balthbeorn and Finster of party A (272). **Two**: Cromwell and Balthbeorn (186). Weapons alone.

| Fight | Four, weapons | Four, casting | Three, weapons | Two, weapons |
| --- | --- | --- | --- | --- |
| Maxtlixoco, not weakened | 50 to 65% | Lost without protection. With Stoneskin and Haste first: 7 rounds, 45% | Lost twice | Lost |
| Maxtlixoco, weakened by the bowl | 0 to 3% | Turned by their own preserver, his guards all there: 4 rounds, 15% | With the queen's help: 3 rounds, 0% | With the queen's help: 11%, and again 9% |
| The golem | 20 to 30% | 3 rounds, 21% | 4 rounds, 40% | Lost. Again: 6 rounds, 76%, one fell |
| Last patrol at the grate | 9 to 14% | 8 rounds, 64%, a good third of it from their own Lightning Bolts. Without that spell: 4 rounds, 34% | 7 rounds, 52%, one fell | Lost |
| Ydris's men at the grate | 16% | 5 rounds, 10% | | |

- **Spells don't make the end easy.** The archers and the priests' own spells reach the casters, and a caster hit before its turn
  casts nothing that turn. What wins is Hold Person and Hold Monster on the Elite Guards, and protection cast before the talk.
- **A small party can't fight its way out, and doesn't have to.** Two people did it with 16 points lost to blows, and three with none (the
  bowl itself takes a few more from each): the queen sent the guards away,
  the bowl was turned on Maxtlixoco, they ran from the golem (the captives were already free), and at the grate the market's people
  stood in the guards' way (Balint's grain was open). The queen's trust, the freed captives and the opened grain were set with
  `gameflags.py` for these runs, not played for again. No fight in the chapter changes with the size of the party, as in the rest
  of the game.
- The captives' two priests: 2 rounds, 1 point lost. The four stair guards: 4 rounds, 44 points, with Cromwell out from the first round.

**Found: a member dropped from the party was still there for the Loader.** VIEW CHARACTER's DROP leaves the creature record in its
slot, with a name, and only takes the figure off the map (in Wake of the Ravager too). After the next area change the record's
item lists are numbers of somebody else's items. So the Loader put a Jaguar Warrior's armor right as Cenna's, and two changes later
took Balthbeorn's cahulaks and sling out of his hands and hung them on her: gone for good. It also reported seven of Finster's
things as lost, and had him dance at the start of a fight. Now such a slot counts as empty (`GameData.in_party`). Played again
over three area changes: every item where it was.

Not played: the scene on the stair guards' "There's blood all over you!" line. It needs the high templar dead and the stair guards
alive, and his fight calls them.

No water, jug or waterskin but the market's roofed well.
