# Draj, evening of 2026-12-28

Build: 3.0.2 / 0.3.2 (mod 05ab9afcb, Recompiled 91f9b52), wide view 1920x1080, started through the Loader's own code.
Party: mul druid/fighter, elf preserver/thief, half-giant cleric/psionicist, thri-kreen ranger, levels 8 to 11.
**No lost save, no lost item and no stopped game.** Draj is our own addition, so there is no original to compare its story with.

## Finds, worst first

1. **A dead companion hides whoever stands behind them** (seen once, then the same in DOSBox). After the night fight in Citlali's store the half-giant lay
   dead beside her in the doorway. The game doesn't draw a body for a dead companion, but clicks still land on them, so clicking Citlali
   opened the dead half-giant's page instead of her talk. She can be reached after leaving the area and coming back; her robe was given then.
   Original: very likely the same. It happens with the mod in DOSBox too, and the click search is the game's own. Not tried in the untouched original.
   Again: load draj/saves/citlali-behind-the-dead.SAV and click her with the eye. Not mended.
2. **A dead companion stands upright after a change of area** (every time I looked, in two areas). They stand where the party arrived, on their feet, and stay behind when
   the others walk off. The untouched original draws them the same way. Pictures: draj/dead-half-giant-stands.png, and draj/dead-half-giant-original.png from the original. Save: draj/saves/dead-half-giant-stands.SAV. Not mended.
3. **People of both ambushes at the grate started inside a house** (every time). One of Ydris's guards, and a guard and the priest of the last patrol, stood by a bed and a
   cradle behind the wall. **Mended** on `claude/draj-evening-mends`: they come from the well now. Pictures: draj/patrol-in-the-house.png and
   draj/patrol-mended.png, draj/ydris-guard-in-the-house.png and draj/ydris-mended.png. Save: draj/saves/before-grate.SAV, then leave the market and come back.
4. **"Your packs are full" when three packs have room** (Ular's collar). Only the speaker's pack is looked at. Ular keeps the collar till somebody
   with room asks for it, so nothing is lost. **Mended**: "Your pack is full." Picture: draj/packs-not-full.png. Save: draj/saves/before-jaguar.SAV.
5. **Two wrong names in the talk log** (every time). The Moon Priest who shouts at the Green Test was "Portrait 223", and the killer who shouts in Citlali's
   store was "The visionary". **Mended** on the same branch.
6. **The old pens' guard doesn't notice the empty cell** (seen once). After a thief let all four captives out, the guard beside the cell still says
   "Still here? The templar's in the guard room." Pehtucl does notice. **Mended** (b276b7bfb): "The cell's empty! Somebody has to tell the templar, and it won't be me."
7. **Wrong colors for a moment on entering an area** (2 of 2 looks, market and pyramid). The new map shows in full color, goes dark red, then fades in, about
   a second in all. Picture: draj/arrival-flash.jpg. Not compared with the original.
8. **Guards shouted at a caught thief from the blank stone portrait** (every time, about half of Draj's guards, priests and jaguar warriors). Those
   without a talk of their own had no face. **Mended** on the same branch, seen on a guard and a Moon Priest. Picture: draj/guard-has-a-face.png. Again: try a
   pocket of the right-hand guard at Izel's door, and be caught. The three captives beside the one who talks, the neighbors, the drinker, the pupils, the
   giants, the count's guards and the Elite Guard by the basin still show the stone, since no portrait is theirs.
9. **The sick wizards don't notice that their leaders are dead** (seen once). After the party killed Chimali, Cocoton and Nauhyotl in the pyramid, a sick wizard
   whose pocket was tried shouted "Cocoton! They're robbing the sick!" The other one has no line for it either and still asks for soup (read in the layout). Again: be
   caught picking Chimali's pocket in her rooms by the pyramid's kitchen, win, then try the wizard at (28, 95). **Mended** (b276b7bfb): one says "You killed our friends!", the other calls "Help!" instead of Cocoton.

## My own slip, put right

- The first version of the mend for find 3 (commit 05f68de1a) moved four people without refreshing the recorded area numbers, so `test_areanumbers`
  failed. The branch's tip has it right (b276b7bfb now), and that is the one to take.

## Taken back

- Find 3 of 2026-12-27, the flat gray half-giant. It came again for under a second on a sick wizard. The game lights whoever is under the pointer, and
  that is the likely cause, but I could not make it happen on purpose.

## The finds of 2026-12-27, looked at again

- The high templar's fight ends only with his death now, and the turned bowl leaves him 24 of 100 hit points. Both mended (1 play).
- The silk crates say "Crate" now. In a save that visited Draj before 3.0.1 the two in Citlali's store keep the old word "Chest"; nothing else depends on it.
- Not looked at again: the old table of saved numbers in DRAJ.md.

## Played, and nothing else wrong seen

- **Pyramid:** the high templar's death. The golem and two Elite Guards: the hurt party lost straight after the templar, then won from full health in 7 rounds
  with the elf dead. The captives freed. Rest at both fire rings. **The high templar at full strength**, the bowl left alone: won in 6 rounds with two down at
  the end. The bowl was then broken in one play and carried off in another. The four warriors on the stair: 5 rounds, nobody down.
- **Endings at the grate:** the crowd, Ydris's men, the last patrol. **The serf's ending** in Teaquetzl, the freed people there, the Journal.
  With the bowl carried off, Chimali and Cocoton live there, and she offers the Green Test there.
- **Old pens:** the lock, the key, Pehtucl's price, threat and fight, Kurzak, Pehtucl and Count Kalkin locked up. **The white jaguar**, caught with the net.
- **The Alliance attacked:** three dead in 5 rounds, nobody of the party down.
- **Green Test, every ending:** Ohtli spared (5 rounds) and killed by the rule (8 rounds, nobody down); Chimali's ring; her real spell,
  taught by the elf or read from two scrolls.
- **Stolen silk, all four endings:** the night fight won in 10 rounds with the half-giant dead, Citlali's robe, the bodies taken away; Ydris's side; both pay;
  the templars. The fruit seller, the weaver and the bartender know what happened to her store.
- **Count's letter:** Count Kalkin and his two guards beaten in 5 rounds, nobody down, and the letter given to Izel.
- **A thief's hand:** a pocket picked, and a hand caught by Izel, the fruit seller, a guard and a priest. Each shouts and fights.
- **The obelisk:** the gem from the templars' chest makes it hum, and Llod's Rod travels there. **Tlotipec's** night school.
- **Villa:** the count's guest bed gives a full rest.

## How it was played, and what that hides

- Every area was reached with the test tool's jump, and the hour was set by hand.
- Story marks set by hand: the grain opened, the house robbed, Izel's letter, Pehtucl killed before, the count helped, and the collar not yet given (for the mend).
- Hit points were filled from memory before the golem's second try and some other fights. The dead were raised from memory twice. The mended ambushes, the high templar and the count were fought as they are. Foes were never weakened.
- The caught thief's dice were forced to fail. Llod's Rod was put in the pack by hand. In the last three silk endings some marks were set by hand after a talk
  was played, because a save made with a talk open doesn't take. For the bowl's trips the party's hit points were filled first.
- Fights were on Computer Control, so they say little about how hard a player finds them.

## Not reached

- The sewers' fire ring: my party jumped past the ratmen's toll that puts it there. It was rested at in the game on 2026-12-24.
