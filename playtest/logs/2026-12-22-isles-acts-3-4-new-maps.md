# Grey Isles Acts 3 and 4 on the new maps (2026-12-22)

PR 1313's branch, played in DOSBox on the merged maps: Druid's isle 25 (PR 1305), giants' isle 37
(PR 1309), curse ruins 12 (PR 1311) and the fear maze 21 (PR 1315). Start: `selling-junk-celgor`
plus flags and `startat.py` (a save made inside an Isles map breaks when another Isles map
changes: the area builder numbers scripts in list order). No game saved after a memory edit.

## What was played

- **Druid's isle**: the golem bows to Cilla (Preserver/Druid/Thief), +3,000 XP; the grove, another
  3,000; the Druid's whole talk; the brambles open; the Old Pilot sails to the giants.
- **Giants' isle**: pyre lit, the chief calls the party up; the cove fight; the chief's thanks
  (800 ceramic pieces, 4,000 XP); the gardener's talk. The cove fight stalled for 40 rounds before
  this PR (the silt spawn had the Dagolar slime's defences); after it, 2 rounds, 8 kills.
- **Curse ruins**: the landing line; the west yard's spawn ambush (1 round, 6 kills, no "can't
  hurt it" line); the daughter's call ("We left you at home with your mother.") and the masks'
  fight (2 rounds, 6 kills); the black door with the signet and relic word set, down to 21:(118,12).
- **Fear maze**: the scratched words at the stair; the first wrong turn, back to the first room,
  and the old pilot's false face (1 round); the second wrong turn and the matriarch's false face
  (1 round); the right turns through the four rooms to the cells (3,84); the prisoner's "Come with
  us." ("He hurries ahead into the dark..."); the dark hall's five masks (won); the crack behind the
  stair (needs Dark hall) down to (119,50); the binder's stand; the black glass and the mirror,
  which opens; the ruler's talk, unbound, with his court (5 rounds); his fall, the 15,000 XP, and
  the way out to the ruins at (64,24).

![The matriarch's false face](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/432f24926423e4e654a7da5be220e3b59457b306/pr-isles-run-fixes/maze-matriarch.png)
![The dark hall's masks turn](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/432f24926423e4e654a7da5be220e3b59457b306/pr-isles-run-fixes/maze-hall.png)
![The binder's stand](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/432f24926423e4e654a7da5be220e3b59457b306/pr-isles-run-fixes/maze-binder.png)
![The mirror opened](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/432f24926423e4e654a7da5be220e3b59457b306/pr-isles-run-fixes/maze-mirror.png)

## Found

- **The binder was refused by a full pack** in this test save ("You can't carry any more! You put
  everything back."), so the ruler's "Look at this." did not show and the fight was the unbound
  one. The stand's word stays clear on a refusal, so a party can make room and come back. The bound
  fight (AC 2) was played on the staged maps on 2026-12-22 (logs/2026-12-22-isles-ruins-and-maze.md).
- **The stand's Look name is "altar"**, the borrowed picture's name. Left for the Look-name list.
- **The ruler's talk has no Goodbye**: every way out of it starts the fight. That is the design.
- **Level-up pick windows in a fight stop `fightout.sh`**: pick an icon, EXIT, EXIT on "You have
  more", then run it again.
- **Water**: none seen in the ruins or the maze.
