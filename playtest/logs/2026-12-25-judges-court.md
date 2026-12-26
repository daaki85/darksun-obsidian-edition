# 25 December 2026 · The judge's court in the Curse Ruins

**Under test**: `claude/ruins-meorty` (pull request [#1608](https://github.com/daaki85/darksun-obsidian-edition/pull/1608)), Shattered Lands in DOSBox, up to three games at once.
Parties made from `temple-saved` with experience given by the game's own award (`mkparty.py`), quick saved in the court before the
tomb was opened, and every scene started again from that save. The talk's words and the squares they stand on changed after the first plays; the last films are of what ships.

| Scene | Party | What happened |
|---|---|---|
| a. The fight, twice (Computer Control) | level 7 | Won both times. 5 rounds, 195 damage taken, Cromwell down at 1. Then 4 rounds, 121 taken, nobody down, Finster at 5 |
| b. Lost (after mercy, nobody healed, Computer Control) | levels 5 and 6, at 25, 55, 36 and 34 hit points | Defeated (the rounds were not noted). YOUR PARTY HAS BEEN DEFEATED came by itself, a click led to the main menu, and a save loaded from there |
| c. Fled on the leader's turn (`startat.py`, to the merchants' isle) | levels 5 and 6 | The fight was still on there and ended with the first turn passed. Back in the ruins the judge and all eight guards stood where they were left |
| c. The same, back in the ruins | the same | The party stepped round the guards in the doorway. At six squares the judge spoke of the flight, and the fight went on. Judge and all eight guards fought, all died, the tomb was empty after, the Journal finished |
| c. Fled again (the old save's party) | levels 5 and 6 | The first blow was struck at a peaceful guard in the doorway: the judge and all eight joined at once. Won in 7 rounds, 164 taken, two members at 1 |
| d. Mercy | levels 5 and 6 | Three hits of 1 to 10 for each member: 20, 17, 17 and 26 lost. The judge lay down. Search, No: nothing. Search, Yes: "I told you not to touch my staff again", and the fight |
| d. Mercy with a member at 5 hit points | the same | He fell to 0 and got up at 1 before the next hit. Nobody died, and the talk ended as usual |
| e. Escape | level 7 | Nothing at the replies. It clicks each line on, and the ten blows ended as usual |
| f. Struck first (the judge put on the map by `startat.py --run`: the talk never leaves him standing) | level 7 | Eight guards rose at once, and only once. An attack click with an empty bow ("Out of ammo") is enough. Won in 5 rounds, 147 taken |
| g. The helm, and No to the staff | levels 5 and 6 | Helm in the pack, judge at rest. With Helm asked set, the Druid says "I see you've got the helm. Now I need earth, water, wind and fire." |
| h. The judge killed, the tomb not searched | level 9 | Won in 3 rounds, 52 taken. Number 220 bit 2 set. Journal: open after the lid's picture, finished after mercy and after the judge's death, each with its own line |
| h. The judge killed by no blow (at 1 hit point, with Acid Arrow's burn put on him in memory) | levels 5 and 6 | "Judge dead" is not set and the Journal stays open. The next search of the tomb sets it, says it is empty, and the Journal finishes |
| i. Loot | level 9 | The body holds Last Word and Judge's Collar, and T takes them. Cromwell's blow with the staff made its victim save against Bestow Curse (saved) |
| i. The shop | Gerakis (CHA 14), the pens' defiler | He gives 38,160$ for Last Word and 10,800$ for the collar |
| j. An old save (made with `origin/obsidian-edition`, the tomb already opened) | levels 5 and 6 | Loads. The next search shows the judge, the lid and the question, then the talk |
| k. Saved after mercy, loaded | levels 5 and 6 | Seen and spared held, hit points as saved, and the tomb asked "Take the staff, after what you were told?" |

**What the judge did**, counted from each fight's dice log (the first return fight's log was lost when that game was started again; its last
two rounds were read from the screen output):

| Fight | Powers | Staff: blows, hits | Curse: saves asked, failed |
|---|---|---|---|
| a, first (level 7) | Project Force failed (17, needs 16) | 5, 5 | 4, 2 |
| a, second (level 7) | Life Draining worked, 5 | 4, 4 | 4, 2 |
| h (level 9) | Mass Domination worked (3, needs 13); Cenna saved | 2, 1 | 1, 0 |
| f (level 7) | Mass Domination failed twice; Domination worked, Finster saved on a 20 | 2, 2 | 2, 2 |
| c, second (levels 5 and 6) | Life Draining 2; Domination twice; Project Force 7, which felled Cromwell | 3, 3 | 2, 1 |
| c, first (levels 5 and 6) | Life Draining, by its effect on him; Mass Domination worked (9, needs 13); **Cromwell failed his save and changed sides** | not counted | not counted |

- The staff does 11 to 16 a blow. The game's score for a power is his CON or WIS less the power's own number: 16, 15, 15 and 13 here, not 15 for all.

**Faults and oddities**

1. **Tab found nobody while the first member was dominated** (mended in the same pull request: `rings.party_side`). Mass Domination put Cromwell (member 0) on the judge's side. Tab then opened the
   game's menu instead of choosing the judge, who stood beside Cenna. The attack pointer still hit him. `rings.enemies()` counts as foes those on
   another side than member 0. Checked with the function itself on the records of a
   finished fight (the test filled in the hit points and the sides): nobody dominated, 9 foes. Member 0 dominated, none. Member 3 dominated, 9.
2. **The party is paid for its own dominated member.** Balthbeorn's opportunity attack struck the dominated Cromwell (20 damage at 5 hit points:
   Dead). Balthbeorn, Finster and Cenna got 3,260 each at once, bonus included, within a point of Cromwell's own 23,724 shared out as a foe's are.
3. **Computer Control stood still once**, in one of three struck-first fights: Cromwell's first turn went on for over two minutes and the game rolled
   dice without end. Space gave him back, and he had run north with Move 0. Turned on again it stood still again. Q, then E, ended the turn, and the fight went
   on. Not seen in the two others, so the cause is open.
4. **The judge was drawn as a solid black shape** once, in the first return fight, for at least a minute and a half to its end. Not seen again in
   fourteen filmed fights: a count of black points a second shows only the instant in which the game draws a foe black as its turn begins. It
   probably stuck there. The cause is open.
5. **The guards stand in the doorway after a flight.** They come up two abreast before a gap two squares wide. The party got past them both times, once with the arrow keys
   (one free square) and once with a walking click. Not tried: guards on both squares of the gap itself (36 and 37, row 40).
6. The collar is gold in its note and in the words for the body, but its name reads "Metal Judge's Collar".

**Learned**

- A place for somebody who talks: 6 rows or more under the top of the view, or the talk's box hides him (it covers the top 68 of the 240 rows).
- `startat.py --run` leaves its triggers round the leader. With a script that places somebody, each later step on one places him again, and turns
  him friendly again. Run it far from the place of the test, then jump there.
- `talkpick.py` wants a reply word for word, its last mark too. A script's own award (`mkparty.py` here) stops at 32,767 a step: give more in steps.
- The Isles' night turns palette numbers 216, 217, 30, 31 and 52 blue and leaves 219 green, so eyes that must glow at night are drawn with 219.
- `loadsave.sh` on Dark Sun Recompiled loads any quick save copied to `saves/NAME/` as SAVE01.SAV with that game's CHARSAVE.GFF and DARKSAVE.GFF.
- A play tool of one's own that finds its window by `--class dosbox` misses Dark Sun Recompiled's (`--name Recompiled`), and its picture starts at 5,28.
- `killfoes.py` leaves the dead standing at 0 hit points, so `gone` never holds after it.
- The tomb's Look box stays open after its Use and holds up a quick save: Escape did not close it, a click with the eye on bare floor did.

**The last places, played again.** The judge at (36,37) stands in full view under the talk's box, and the guards rise in a ring round the
court. With the party on his square he takes the nearest free one. Computer Control played every fight:

| Party | Fights | Rounds | Damage taken | Members down |
|---|---|---|---|---|
| level 7 | 10, all won | 3 to 8 | 98, 127, 139, 142, 188, 202, 216, 219, 236, 330 | 0 to 3 |
| level 9, the judge made to use Mass Domination | won | 2 | 97 | 0 |
| level 7, on Dark Sun Recompiled | won | 4 | 154 | 0 |

**On Dark Sun Recompiled** (its `main` of the day with this build's helper, no change to the program): the tomb, the question, the judge's talk, the guards and the fight
all came as in DOSBox, and its log names no missing function.

**Not played**: a flight by the real tiller (the leader was moved by `startat.py`, which uses the same kind of trigger), the whole helm quest with its four jars,
and a party made only of low levels at full strength from the start. Who hits first with a real blow, not an empty bow, was not tried either.

## The second drawing of the judge and his guards (branch `claude/judge-art-second-pass`)

Daaki asked for the figures to be held against the game's own art, and they were drawn again: the judge on the robed man (1563 / 1564), the guards on
the man in mail (1484 / 1485), with a new portrait and a new picture for Last Word. In DOSBox, with a build of the branch:

- **Every picture**: `figfilm.py --every` (new) had the judge and a guard play all 26 of theirs in the court. Each was on the screen pixel for pixel, 100 percent.
- **Two whole fights** by Computer Control with the level 7 party. Both won in 4 rounds, all 9 foes dead: the party took 148 damage in one and 171 in the other, and nobody died.
- **After Daaki's look** the hand on the staff was drawn again (the shaft had looked held behind it), with a lighter face, clean folds on the fallen judge
  and gray legs on the guards. All 26 pictures of both again on the screen, 99 to 100 percent, and one more fight won: 3 rounds, 126 damage taken, nobody dead.
- **His arm from behind** was drawn once more, as he changed hands when he turned his back and the hand lay on his robe the wrong way round.
  He holds the staff in his left hand now, front and back, with the arm behind the robe, and the back of his head is plain cloth (its gold band
  and dark dots looked like a face). All 26 pictures again on the screen (`figfilm.py check` stops at the first grab
  past 98.5 percent, so 99 there is no fault).
- **After a last lookover**, by three readers who had not seen the drawing: the guards' arms and leggings shared one gray and melted together in the blows
  (gray arms, dark breeches and brown boots now), the eyes of both hardly showed (they glow now), and both had weak pictures for hit and fallen (drawn new).
  All 26 pictures of both on the screen again, and one more fight won: 4 rounds, 9 kills, 128 damage taken, nobody dead.
- **By eye**, enlarged: no stray pixel, no jump between two pictures, the staff in the hand in each one, and the portrait right in the talk's box.
  A guard was solid black for an instant as his turn began, as the game's own foes are.
- **Not played**: the new pictures in Wake of the Ravager, which has no judge. Its colors were only looked at on sheets (the staff and the collar can cross).

## The guards made stronger, and more DEX for both

**Under test**: `claude/stronger-court-guards`. The user asked for the guards "a little stronger" and a higher DEX for both. Guards: level 7,
37 hit points, THAC0 13, DEX 16 (AC 4). They were level 5 with 28, 15 and AC 6. The judge: DEX 17 (AC -3; it was 0). The level 7 party
of the quick save above and one of level 9, Computer Control, one film and one dice log a fight. (These tables first counted the level 9
fights as level 7's. Set right the same day.)

| Guards and party | Fights | Rounds | Damage taken in the fights won | Members down |
|---|---|---|---|---|
| level 5 (the ten above, and seven more filmed for the new drawing), party of level 7 | 17, all won | 3 to 8 | 98 to 330, 175 on average | 0 to 3 |
| level 7, with fists, party of level 7 | 6: 5 won, 1 lost | 4 to 6 | 160, 174, 197, 213, 290: 207 on average | 0 to 2, and all four in the one lost |
| the same, party of level 9 | 3, all won | 3 or 4 | 96, 147, 191: 145 on average | |

- **The fight lost**: Domination took Cenna (5 on the die and 4 for WIS 22, 13 needed) for five rounds. Cromwell and Balthbeorn fell, she struck Finster down, and
  the domination ended with two guards and the judge left. The game began a new fight at once with everybody at 1 hit point, and it was over in its third round.
- The party still hits a guard on a 2 or 3 with its best weapons, and the judge on an 8 or worse. Two good hits no longer always kill a guard.

**The swords.** The user picked an old obsidian long sword for each guard (item 1013): two blows of 5 to 11 a round for 5 to 10, and eight swords that
a shop buys. The same party and quick save again:

| Guards and party | Fights | Rounds | Damage taken in the fights won | Members down |
|---|---|---|---|---|
| level 7, with swords, party of level 7 | 12: 11 won, 1 lost | 4 to 8 | 142, 186, 200, 213, 217, 250, 253, 256, 264, 267, 280: 230 on average | 0 to 2, and all four in the one lost |
| the same, party of level 9 | 3, all won | 3 to 5 | 74, 168, 182: 141 on average | |

- The dice log names the weapon ("attacks Cenna with Obsidian Long Sword (1d8)", "1d8 = [2] -1 obsidian +4 STR 18"). Obsidian takes its usual 2 off the hit and
  1 off the damage (1 at least before STR), so a guard strikes less hard with the sword than with fists. Counted over all the fights above:

| Level 7 guards | Blows | Hit | Damage a hit | Damage a blow, misses counted |
|---|---|---|---|---|
| with fists | 261 | 64% | 7.7 | 4.9 |
| with swords | 503 | 49% | 8.0 | 3.9 |

- **The fight lost** went the same way as the one with fists: Domination took Cenna for five rounds, early on.
- **The pictures in the game**: `figfilm.py --every` had a guard take all 26 poses, and each was the drawn one, pixel for pixel. The first film gave only 0.95 to 0.98:
  the light of noon turns color 28 (the bright edge of the party's obsidian sword) into steel gray (214). The guards' blade uses 27, which stays
  dark glass at every hour.
- A dice log oddity, there before this: "Court Guard's special effect on Cromwell: d10 = 1, works on a 1 -> it works". The game rolls this d10 at every hit by a creature
  with a kind and then checks the kind (bit 25, disease). The guards' kind (19) hasn't the bit, so nothing happens, whatever the line says. Fixed the same day (pull request #1622).

## STR 19, a shield, and DEX 18 for the judge

**Under test**: `claude/court-guard-numbers` (pull request [#1624](https://github.com/daaki85/darksun-obsidian-edition/pull/1624)). The user asked for STR 19 for the guards with a shield or a second
sword (DEX 16 or 17), and DEX 18 for the judge. Both ways were played on the same two quick saves, Computer Control, then a smaller court:

| Guards | Party | Fights | Rounds | Damage taken in the fights won |
|---|---|---|---|---|
| eight, sword and shield, DEX 16 (AC 3) | level 7 | 10: 6 won, 4 lost | 5 to 8 | 213, 246, 246, 273, 299, 303: 263 on average |
| the same | level 9 | 3 won, one of them in a second fight | 4, 5 | 202, 234 |
| eight, two swords, DEX 17 (AC 3) | level 7 | 3: 1 won, 2 lost | 5 | 240 |
| the same | level 9 | 4 won, one of them in a second fight | 3 to 5 | 161, 217, 267 |
| six, sword and shield | level 7 | 10: 9 won, 1 lost | 4 to 10 | 173, 188, 224, 243, 245, 245, 290, 329, 334: 252 on average |
| the same | level 9 | 2, both won | 3 | 125, 183 |

- **The user picked eight with the shield**, with these numbers in view.
- **A second fight**: when everybody is down or dominated at once, the game ends the fight and starts another in the same breath, the fallen back
  at 1 hit point and the dominated free. The judge keeps his wounds. A level 9 party won both of these.
- Counted over the fights above, a guard's blow hits half the time for 11 to 12. Eight guards with shields strike 34 times a fight, with two swords 39.
- The game's armour class: the judge's -4 and the guards' 3 are in the dice log ("target AC -4", "target AC 3"). Struck from behind a guard has 6.
- A guard's sword can break. One then struck with "Wooden Broken Weapon (1d1)" for 8.
- **The pictures in the game**: `figfilm.py --every` had a guard with sword and shield take all 26 poses. Each was the drawn one, pixel for pixel.
- **Six guards** were tried on the quick save of the eight: two were killed from outside as the first round began. A changed map can't be tried on a save
  made inside it (the game stops with an error on loading). It needs a save made before the Isles, and `startat.py curse-ruins 38 38` from there.
- `startat.py` says "did not step" while a talk is open. `temple-saved` stands beside the prisoner in his chains, who may start one: end it first.
