# Thri-kreen bodies kept in the arena from one visit to the next (2026-12-04)

The user's find (Recompiled, 2.20.4): two dead thri-kreen lay in the arena at a later bout, though
the human foes' bodies were gone. Under test: what clears the bodies, and the fix
(`gamepatch`'s `bodies_cleared`, `bodies_search`, `bodies_round`). Build: `obsidian-edition` at
9de918f (after 2.20.4), then branch `claude/kreen-bodies-arena`. Save `pens-after-scar`
(arena count 5: the champions' bout), DOSBox, autosave and quick save off. `bodywatch.py` (new)
logged the map's bodies throughout.

## What clears the bodies (before the fix)

1. `arenatrip.sh` from `pens-after-scar`, then `walkto.py 504 360`, `viewto.py 504 360` and a click at
   (144, 145): the Announcer and the champions' bout (the trip's last walk stopped at (488, 216) and
   (488, 392) in two of three runs: walk to (504, 360) again before the click).
2. `arenawaves.sh`: the bout won (`fightout.sh`). Bodies: six Dead Bodies (1101) and the Tohr-kreen's
   (2666: Bone Kreenfang +1, the chatkcha, Chitinward and its arms).
3. Waited on the platform after answering N: "These gladiators wish to fight again!" and a second bout
   (Dune Reapers). **All seven bodies were still in memory and drawn at its start**: the game clears
   nothing between bouts of one visit. (The party lost that bout: game over.)
4. Second run: champions' bout, then a second bout from dawdling ("The patience of the citizens of
   Draj is not infinite..."), won, its thri-kreen leaving a second 2666. `leavearena.sh` to the pens.
   The arena's kept things in `DARKRUN.GFF` (SAVE 2527, 8400 bytes): **object -2666 twice, -1101
   never**. So the game drops every Dead Body as the party leaves an area, and the kreen bodies were
   kept: at the next visit they are the only bodies there, as the user saw.
5. The code (DSUN.EXE file offsets): the only "push 0FBB3h" (-1101) is in the routine at 69DA2h,
   called first thing by the area change at 69487h (694B2h): for each thing of object -1101 among the
   first 320 (the finder A0:0922h stops at 140h) whose +0 & 7 is below 6, the delete B8:0909h.

## The fix in play

6. The patched build (`DSUNLOG.EXE` at 69DA2h: `5589e55068d001...`), the same trip: the champions'
   bout won; `bodyitems.py`: the Tohr-kreen's body (2666) holds Bone Kreenfang +1, the Obsidian
   Chatkcha, Chitinward +1 and Chitinward Arms +1 (lootable until the party leaves).
7. `leavearena.sh`: the map's bodies went from seven (six 1101, one 2666) to none as the area changed,
   and the arena's SAVE 2527 holds neither -1101 nor -2666.

Not done: the return to the arena on the fixed build (the saved state shows nothing is brought back);
Dark Sun Recompiled (the routine's code changed in place: its lifted program needs the patched bytes).

Water: nothing new (the arena: none).
