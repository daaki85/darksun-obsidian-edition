# 2026-12-22: our creatures in the arena

Under test: `claude/arena-new-creatures` (`dsloader/arenafoes.py`), Shattered Lands in DOSBox. Save `pens-after-arena`
(levels 2 and 3), autosave and quick save off. The visit count was set in the pens (`setcount.py N`), the party
healed (`healparty.py`), then sent straight into the arena.

- **The second trip's fight** (count 1), nothing changed on the foes: two silt runners stand with the two Renegades and
  the two Wild Muls. `npcgear.py`: one holds a Bone Polearm and an Obsidian Javelin, the other nothing. Attacked with
  Tab and Return alone, the party won in 2 rounds with nobody down and 14 hit points lost in all (Cilla ended at 2 of
  15). Neither silt runner got a blow in. The next wave came and was beaten too.
- **A random wave** (count 9): a Floater came among Strine, Thri-kreen, a Sand Howler and others. With the foes at 1 hit
  point and the party healed each turn the fight ended as it should: DONE, the Announcer's next line, the level-ups.
- **The big monsters** (count 17): the wave starts as before. This draw had none of ours (four in five don't).
- **All eight at once**, in a test copy only (`PT_AFTER_PREPARE`, `arenafoes.PAIR` set to all of them): the Silt Runner,
  the spearman, the Soldier Kank, the Erdlu, the Silt Spawn, the Floater, the Wall-Walker and the Giant walk, turn,
  strike and fall in the right colours (the party was healed each turn). The spearman strikes with the polearm for 1d10
  and throws the javelin, and both lie on his body. The Floater stays back and uses Psychic Crush each turn, the
  Wall-Walker attacks three times, the Giant hits for 2d8+8.
- **Claw, claw, bite** (the same day, the Isles' new silt runner numbers): the second trip's fight again, the party passing its
  turns. The bare-handed runner attacks three times a turn, hit Gerakis for 1d3 with a claw and for 1d6 with the bite,
  and crosses the sand in one turn (movement 48). The spearman hit for 1d10 with the polearm.
- **Dark Sun Recompiled** (its `main` built with this branch's mod, `DS_WIDE=0`): the second trip's fight, passed for a round and
  then won with the foes at 1 hit point (HEAL=1 `fightout.sh`). Both silt runners cross the sand, the bare-handed one makes its
  three attacks. A random wave (count 9, one pick in two ours in this copy) brought three Floaters among a Guard, a Tohr-kreen,
  a Strine and others: they use Psychic Crush, and the wave ends with the Announcer's line.
  The big monsters (count 17, the same copy) came with four Wall-Walkers; that fight was only looked at. No "no function" in its log.
- Water: none new.

**Learned: any visit's arena fight in under two minutes, with no call from Kurzak.** From `pens-after-arena`:
`setcount.py N`, `healparty.py`, `startat.py 0x2A 30 14`, `walkto.py 504 360`, then click (144, 145) and the Announcer's
boxes until `state.py` says `fight_on 1`.

**Learned: Tab, then Return only if the dice log has a new "Chosen with Tab".** With no foe to choose, Return opens the
game menu and the fight waits (`passn.sh 1` instead).

**Learned: `loadsave.sh` on the program with `DS_WIDE=0` starts a new game.** Its two blind clicks at (160, 120) reach the title's
menu there, and the second picks START GAME: put the pointer at (15, 255) for them. With the wide view on it loads, but
`walkto.py` misses the bone wall's gap in a 320-wide window.
