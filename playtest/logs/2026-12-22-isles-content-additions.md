# 2026-12-22: the Isles' new sounds, first words, helpers and returning foes

The additions from [the comparison with the stock maps](2026-12-22-isles-content-check.md), on local
layouts made on the map branches of PR 1276 and PR 1290 (PR 1295; the builder's share is PR 1291). Shattered
Lands only, DOSBox, saves `selling-junk-celgor` and `pens-after-arena` (Gerakis, K'ratchek, Cermak, Cilla),
moved with `startat.py`. Memory edits, never saved: saved numbers with `gameflags.py`, the hour with
`gameclock.py`, foes at 1 HP (`fightout.sh`). After the village, the 35% rolls stood at 100 in the play copy.

## Faults found and fixed

- **A second trader each visit.** An `every` roll placed its whole group again beside those still alive: 2, then
  3 market traders; 10 silt runners. Now each one is placed only when SSI's distance says 999 (dead or gone).
  After the fix: one trader over three visits, and a trader or foe killed comes back. The trader has a flag of
  his own now, so a dead one stays dead.
- **`attacked`, not `hurt`**: 65h runs on a miss too. A giant's "They hit me!" after a miss became "The little
  people want to fight! They want to fight ME!".
- **"Portrait 188 is Silt Spawn"**: the dice log named the giant chief after a creature 43 squares away, the last
  one a script had started on. A talk with replies now names nobody farther off than the screen.
- **"Junk"**: the Look box's name for bone heaps and chests. Now "Animal Bones" and "Chest".
- Two maze finds stood behind pillars, and a horned skull was called a halfling. Moved, and the words changed.

## What was played

| Map | Seen |
|---|---|
| Merchants' isle (36) | The trader calls out by day ([img](img/2026-12-22-isles-content-additions/market-trader-calls.png)); his shop: robe 40,000, great sword 500, lotulis 150, double spear 25, trikal 24 ([img](img/2026-12-22-isles-content-additions/market-shop.png)). At night four floaters on the shore and no trader. |
| Village (16) | The shaman speaks first. Striking a villager, even a miss: "Hunters! The unscaled are killing us!" and four fight. Two villagers' talks to the end. Five runners in the west lane by day ([img](img/2026-12-22-isles-content-additions/village-lane-runners.png)). With Pens freed set: "It was us.", 1,000 experience points, the fanfare. |
| Outpost (24) | The captain and the pens' guard speak first. The daughter struck: "Mother! Mother, they're killing me!"; killed: "In the next room, the matriarch screams."; then the matriarch: "You killed my daughter...." |
| Druid's isle (25) | Four floaters on the shore at night ([img](img/2026-12-22-isles-content-additions/druids-shore-night.png)). |
| Giants' isle (37) | Four silt spawn at the shoal. The chief speaks first. One giant struck: two giants and the herder fight, the chief does not. |
| Ruins (12) | Four silt spawn in the street by day, three floaters at night once the yard's flock has been met. The false daughter speaks first ([img](img/2026-12-22-isles-content-additions/ruins-false-daughter.png)). |
| Maze (21) | The prisoner speaks first. Both chests' traps disarmed by Cilla, the money and the mirror told; the bones' fruit taken, or put back by a leader with a full pack ([img](img/2026-12-22-isles-content-additions/maze-bones.png)). |

**The fanfare** heard in the recording: sound 53 matches at r 0.986 as the notice opens; sound 26, for
comparison, at 0.031.

**The rest**: Garr's "Don't touch the salt. It's sold already...." on the Far Sands. In the copies the game ran
on, the packs of Kel (107), Melkor (233) and Jark (106) hold none of the five things the trader sells.

**The black door**, now leading to 21:(118,12): walked through from the ruins, the party stands at the maze's stair.

## Not played

The other sounds (the same instruction), the outpost's and the shaman's 4,000 and
Kivssan's 3,000 notices, the tunnel's lamps, the new Journal quests, and all of it in Wake of the Ravager.
