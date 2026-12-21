# 20 December 2026 · From the Elven Slavers to the cave-in

I used two disposable Shattered Lands installations in DOSBox. Starting
with a private copy of fresh-sl, I raised each active class's current and
previous level to 8 offline in SAVE 6. Equipment, spells, XP and HP were
those of the starting save. This tests the route, not encounter balance.
No save or temporary access script ships with the maps.

With quick saves and autosaves off, I used PT_NO_EDIT=1 for combat. My
temporary pens trigger took the party to (122,40) in 20. For the speaker
tests I used (49,34) in 10 and (68,27) in 7. Right twice from the pens
used the saved rectangle at (106,19). In each disposable save I pointed
its SAVE 37 entry at the corresponding prepared GPLI row. Adding extra
rectangles to MAS 41 alone did not refresh that save's triggers.

## Full maps

These editor screenshots show all 128 × 98 squares, including the blocked
ground around each route. The 2× views show the editor's trigger outlines.
The four floaters mark spawn positions. They only appear in play at night.

| Area | Full map, 2048 × 1568 | Playable route at 2× |
|---|---|---|
| 19 · Far Sands | [Full map](img/2026-12-20-isles/map-far-sands.png) | [Stones and crossings](img/2026-12-20-isles/route-far-sands.png) |
| 1 · Cliff | [Full map](img/2026-12-20-isles/map-cliff.png) | [Shore and hunting ground](img/2026-12-20-isles/route-cliff.png) |
| 22 · Collapsed Tunnel | [Full map](img/2026-12-20-isles/map-collapsed-tunnel.png) | [Lamps and cave-in](img/2026-12-20-isles/route-collapsed-tunnel.png) |

## Check area

The editor found no other issues. Counts include the four party members.
The Cliff budget includes the four creatures created by the trigger.

| Map | Peak / 276 | Draw rows / 1,250 | Pictures / 300 | Store bytes / 741,376 |
|---|---:|---:|---:|---:|
| [Far Sands](img/2026-12-20-isles/check-far-sands.png) | 8 | 10 | 20 | 52,748 |
| [Cliff](img/2026-12-20-isles/check-cliff.png) | 11 | 13 | 35 | 79,868 |
| [Tunnel](img/2026-12-20-isles/check-collapsed-tunnel.png) | 13 | 18 | 41 | 74,014 |

## Walk

1. From the [east edge](img/2026-12-20-isles/edge.png), crossed (126,40)
   and arrived at (43,50) on 19. Walked east along row 50 to 1 and
   on to 22. No floaters by day. The Cliff retained RDAT 1's song 18,
   the same as the shore in 2.
2. Look at (58,49) showed the [Old Watcher](img/2026-12-20-isles/spirit-look.png)
   with 36 HP, AC 0, THAC0 13, 50% MR and a +1 weapon requirement.
   Chose [the first answer](img/2026-12-20-isles/old6.png), asked about
   [the lamps](img/2026-12-20-isles/old7.png) and heard about
   [the fall](img/2026-12-20-isles/old8.png). Set the clock to 54000
   for 23:00. The lamps cast blue pools under the roof. Read the
   [sign](img/2026-12-20-isles/sign.png) at (75,50). The east end
   stops at the rubble. No crossing to a later act.
3. Walked back west past the lamps. Entered the Cliff at (75,50).
   Four [floaters](img/2026-12-20-isles/flock.png) appeared together
   at column 68. Words 147–150 read 1, 1, 1, 1. With fightout.sh
   the party killed all four in a round, dealing 85 damage and taking
   none. West to the Far Sands and past the moonlit stones, then
   [out at (123,40)](img/2026-12-20-isles/return.png). Restored the
   clock to its pre-test reading before stopping. No saves after edits.
4. After tidying the sand and shore tiles I repeated the eastbound
   walk and set the clock before entering the hunting ground at column
   48. [Four again](img/2026-12-20-isles/new-flock.png). Three rounds,
   78 damage dealt, three taken. The log included Psychic Crush. Continued
   east into the [lit tunnel](img/2026-12-20-isles/night-text.png).
   I reset the test clock to 23:00 for each timed shot.
5. No drinking water, loose jugs or skins. The tunnel jars are scenery.

| Day | 23:00 |
|---|---|
| [Far Sands](img/2026-12-20-isles/sands-final.png) | [Stones](img/2026-12-20-isles/sands-23.png) |
| [Cliff](img/2026-12-20-isles/cliff-final.png) | [Shore](img/2026-12-20-isles/cliff-23.png) |
| [Tunnel](img/2026-12-20-isles/tunnel-day.png) | [Orbs](img/2026-12-20-isles/orbs.png) |

## Speakers and removal

Both speakers roam before the party can reach them. In separate test
copies I jumped over the wandering registrations at MAS 10 +86h and
MAS 7 +4Ah. Bare filler bytes caused BAD GPL EXIT in a discarded test.
A jump to the next instruction worked. Both stock talk registrations
ran normally. The campaign itself leaves the wandering orders intact.

* [Laussa](img/2026-12-20-isles/laussa-menu.png), option 1, gave
  [directions](img/2026-12-20-isles/laussa-answer.png). Space returned
  to her menu.
* [Algernon](img/2026-12-20-isles/sage-menu.png), option 3, explained
  [the lights](img/2026-12-20-isles/sage-answer.png). Space returned
  to his second menu, with the question on 2.
* Removed the three layouts and restarted from before each visit.
  [Laussa](img/2026-12-20-isles/stock-laussa.png) offered the three
  stock choices. At [the same east square](img/2026-12-20-isles/stock-edge.png)
  the leader stood at (2024,648), still in 20. The disposable command
  also compared every GPLDATA chunk with a clean Loader start.
