# Idle animation art, for review

Every figure that moves while it stands, in both games, as the mod draws it at
`claude/joined-2-22-0`, commit `f229308a`. They show only on Dark Sun Recompiled.

- `beasts/`: wyvern, mastyrial and jaguar, one sheet a game. Each row is one full round in order; the first cell,
  "stood", is the still picture from before.
- `sheets/`: people and the other creatures. `sl` is Shattered Lands, `wake` is Wake of the Ravager.
  `people`: the games' own; `isles`: the Grey Isles' and Draj's; `classes`: the party by race and class;
  `weapons`: the party with weapons.
- `loops/`: the same figures moving at the game's own speed (24 frames a second). The party's films hold every second
  class figure and every third weapon figure.
- `scenes/`: the running game at 1920x1080. The titles on the films were added afterwards.

Reading a sheet: "5028 House Guard" is the picture's number and who uses it. Under each cell: the side, the place in the
round, the frame's number in the picture (#19) and how long it shows. West is east mirrored. For people, frame 1 is
the still picture from before and the round is 1, 2, 3, 2. The thin line is the ground as the game reckons it; where it
crosses the legs, that is how the game's own picture stands. All are enlarged without smoothing.
