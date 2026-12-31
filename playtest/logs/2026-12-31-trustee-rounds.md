# 2026-12-31: the Trustee's rounds, with and without the Loader's two corners

Build: `obsidian-edition` at 1d4d3242 in DOSBox, two games side by side from `pens-after-arena`, no Loader attached (so
`stuckwalk.py` couldn't help). A: the Loader's copy of the scripts as shipped, with `rounds_pauses`. B: the same without it,
the rounds as the game has them. His step, order, goal, square and way were read from memory ten times a second. Not saved.

## His rounds
- B: 111,42 - 111,87 - 91,87 - 91,42 - 91,87 - 111,87 - 111,42, a full round in 64 seconds (watched for 80), no detour.
- A: steps 1 and 5 are over as soon as they come, so 111,87 is never a goal. From 111,42 to 91,87 he went north to 112,38, west to
  92,38, east again to 100,45, down to 96,50, lost his way there (the order -15: plan again), and only then went to 91,87.
- The script's word variables 2 and 3 read 0, 0 between his scripts in both, never another script's numbers.

## The way to Dinos (flag 52 set in memory, the party at the pens' far north)
- A: at 111,87 he said "Okay, it's open. Don't tell anyone I did this for you!" at once, over the party at the other end of the pens.
- B: he stood at 111,87 at step 7 for as long as it was watched. The party put near him: the door was opened (flag 53) and
  he went on with his rounds.

## What leaves him standing
- The saves here with him on his rounds: his goal is a corner in every one, never x -4943.
- `legcrusher-fountain-user` has him at 91,87 with the order to walk to 91,42 and no way (direction FFh). Read from the save's
  tables; his standing there wasn't watched.
- The same state made in B (the direction held at FFh for 0.6 seconds): he stood at 111,59 for over 200 game seconds (clock 1876 to
  2099), order and goal kept. The same with the Loader attached: he stood at 91,52 for about 30 game seconds, then walked on to his
  goal and the next one, as `stuckwalk.py` means him to.
- `pens-after-arena` was saved while he walked: he walked on at once when it was loaded. A save made in mid-walk isn't enough.

## Not found
What makes him lose his way in a game, and where x -4943 came from (the save it was read in isn't kept).
