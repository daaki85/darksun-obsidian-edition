# Enter on a foe chosen with Tab (issue 1946, 2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080, DSCLOG 53e2d513 and DSCLOG2 b4259b39. Shattered Lands with the issue's save (three sand howlers), Wake
of the Ravager in the Crypt (area 43h, revenants and Draxans). Hit points were test edits, with quick saves and autosaves off. To shut a square
in, the free squares round it were barred on the live walk map for the length of one blow.

| What was tried | 3.0.4 | With the fix |
| --- | --- | --- |
| Shattered Lands, Tab and Enter, the program stopped and continued in bursts | 2 of 4 presses lost, the fighter idle | 48 of 48 walked or struck |
| Shattered Lands, as it is | about 1 in 17 lost | 49 of 49 |
| Shattered Lands, the nearest square shut in | NO PATH FROM HERE, the fighter idle | 7 of 7 went to another square and struck |
| Wake of the Ravager, bursts | Enter was never lost there | 18 of 18 |
| Wake of the Ravager, the nearest square shut in | (not tried) | 13 of 14 went round. The other time nothing moved, and the log said that the foe couldn't be reached |
| Every square shut in | the reason sometimes missing | the reason each time: 12 in Shattered Lands, 3 in Wake |
| M, U, I, O and L on the map and over their screens, as they are and in bursts | lost in bursts | each opened and closed its screen |

Issue 1954, "can't reach" between blows that land: Tab and Enter pressed all through the blows, Wake of the Ravager, in bursts. 3.0.4's way wrote it
before a blow 3 times in 64 blows, the new way 0 times in 44. At full speed 3.0.4's way didn't write it in 43.

What was learned:

- **The game finds a way nearly always, but asks late**: it picks the free square nearest in a straight line (22339h, Wake 25EE2h) and only then looks
  for a way there. Its pathfinder, run alone over 3,499 pairs of squares, failed twice.
- **Count the map's passes, not seconds**: a blow comes within 2 passes of the map's loop after Enter, which is 0.1 to 1.2 seconds on a free computer
  and up to 12 in bursts. A fixed wait of 1.2 seconds wrote "can't reach" before blows that landed. At rest the loop runs about 220 times a second.
- **The loop can run once more after M** before the overhead map comes up (4 of 40 presses).
- **Reloading the issue's save and stepping up** starts its fight at once, so a new fight takes about 20 seconds.
