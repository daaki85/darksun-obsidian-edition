# Night falls with the party on the map: the tribe's village and Draj's market (Codex's issue 1512)

Build: branch `claude/night-folk-arrive` (the `dusk` lanes), SL in DOSBox, save `selling-junk-celgor`, then
`startat.py`. Quick saves and autosaves were off; no save was made (memory edits: the clock, n189).

## The tribe's village (area 16)

1. `gameclock.py 12`, `startat.py tribe 30 57`. `gameflags.py n183 n184`: n183=0 (day), n184=15 (the four visit
   bits; bit 4, Night rolled, clear). `whereis.py`: Dirssa, the champion, the shaman and the villagers only. No
   lane watch, no fire mask, no Kivssan (the runners' 35% didn't come).
2. `gameclock.py 20`: n183=1, and still nobody new: the fault as Codex found it.
3. `route.py 728 920` east over the lane at column 38: n184=31 (Night rolled set). The fire mask stood at
   (1336, 776), square 83,48, and the lane watch at (232, 920), square 14,57, both far off screen.
4. `gameclock.py +10` (06:00): n183=0, nobody gone yet. `route.py 488 920` back west over the lane: n184=15, and
   the fire mask and the lane watch were gone.
5. `gameflags.py n189=1` (Met the Druid, memory only), `gameclock.py 19`, east over the lane again: Kivssan at
   (712, 408), square 44,25, with the other two.

## Draj's market (area 46)

1. `startat.py market` at night (21:00): n219=1055, bit 10 (Night rolled) set by the arrival. Out: the night watch,
   the pen watch, the deserter and the drinker, Xicotencatl, Cuetzal.
2. `gameclock.py +12` (09:00): nobody changed. `route.py 1816 1464` east over the lane at column 110: n219=31
   (bit 10 clear). The night's people were gone, and the ten day guards, Izel, the smith, the fruit and cloak
   sellers, the hungry woman, the potter and the slave were out. Everyone ungated (Ylakez, the weaver, the
   bartender, the dyer, the captives) stayed where they were.

Not played: a lane crossed in a fight. Its script is all inside the game's own "no fight is on" test, the same as
a trigger that asks or rests (tests/test_dusk.py decodes it).

Water: none new (both maps were played before).
