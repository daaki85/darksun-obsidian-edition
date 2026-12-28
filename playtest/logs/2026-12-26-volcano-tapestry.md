# The volcano's tapestries, and the monsters that stop fighting

**Under test**: branch `claude/volcano-tapestry-warning` made from `obsidian-edition`, Wake of the Ravager 1.10 in DOSBox 0.74 with
the Loader's patches. Memory edits throughout, autosave and quick saves off, nothing saved over.

## The trap (the stock scripts)

- The temple's own tapestry (GPL 218 at 9DCh and 9F9h; region 3Eh, square 53,15), used while flag 437 says the volcano is
  erupting, sets flag 397 (ABAh) and takes the party to the archives in Tyr (region 33h).
- From then on the archives' tapestry (GPL 163 at 4C3h) leads to region 3Fh, where master script 63 starts GPL 189: a slab in the lava,
  40 hit points off each member every ten seconds, jokes about the heat and no way off.
- The crypt's door needs the four relics, not the volcano's flag 333, so the story can go on without going back (read, not played).

## The warning, played

Save `ravager-roost`, flags 437 (erupting) and 479 (the tapestry is active) set by `startat.py --run`, long number 13 at 14000, then
`startat.py --rav 0x3E 54 20`.

| Step | Seen |
|---|---|
| Look at the temple's tapestry, the green hand | "The volcano is erupting! If you leave now, the temple is lost. Do you really want to leave?" with Yes and No |
| No | The box closes, the party stands in the temple; the tapestry asks again when it is used again |
| Yes | "The tapestry glows, and you are enveloped in a bright light.", then the archives |
| The archives' tapestry (number 85 set to 544 and its look trigger put on by script), Yes to the game's own question | "Searing heat pours from the tapestry. You hear magma bubbling on the other side! Do you really want to step through?" |
| No | The box closes, the party stands in the archives |
| Yes | The slab in the lava, "Uh oh... The volcano has erupted!" |

Flag 397 was never set by hand: leaving set it, so the whole way into the trap is played. Leaving with no eruption is checked by
`test_tapestry_warnings` alone.

## The monsters that stop fighting

A review of the first release tells of monsters that stop fighting for good. The routine that says whether a fight goes on (5DC24h)
answers no while no living member stands on the party's own side (creature record +15h, 0).

- Save `ravager-after-ambush`, all four members' side set to 1: a shot at a miner took 13 hit points (80 to 67), and he stood
  there; no fight began. The sides back at 0, the same shot: the fight began, the miner on side 7.
- The side byte is in the save (the `SAVE` 5 chunk, 42 records of 31h bytes), so a game saved so would stay so (read, not played).
- SSI's 1.02 patch took charm and fear off at the fight's end. No way there was found in 1.10.

## The mines' lift, up to the first level

Players tell of NO PATH FROM HERE after riding the lift back up. The ride's own move (GPL 268 at 3CEh: region 38h, square 6,6) was run
from level 2: the party stood in front of the shaft, walked to the tunnel in the east and was asked whether to enter it. Every member led in
turn walked off, the one placed in the shaft too. Not reproduced. The ride itself, by the button and the winch, was not played.

## Learned for the next play

- **A pointer near the picture's edge scrolls the view by itself**, right-clicks too: (60, 200) sent the view across the map. Click at (160, 170).
- **A tapestry wants its reader to face it**: the leader north, one step Up before the green hand.
- **The item box opens where there is room**, left or right of the thing: take a picture before clicking its hand.
- `startat.py --rav --run` answers NOT MOVED, as it should: the commands ran.
- **The first drive into the Volcano Core took over half a minute** behind the loading picture. Wait before calling it a hang.
- `gameflags.py` does not read the sequel's flags (all 0): set them with `--run`.
- `ravload.sh` stops no earlier game: with two running, the tools can read the old one.
