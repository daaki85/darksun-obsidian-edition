# 2026-12-22: the area editor's Walls and Scatter, walked in both games

Under test: `claude/more-brushes` (`areawalls.py`, `arearuins.py`, `areascatter.py`). One trial layout for each game, SL
area 17 and Wake area 53: four brick walls with a breach and a wall across, three rooms and passages on open
ground, plants and stones scattered round them. Started with Test from here at 12:00, saves `pens-after-arena`
and `ravager-after-ambush`, from (19, 30) and from (50, 18).

- **Brick.** The walls stop the party from both sides. The breach and the gap in the wall across let it through. Shade
  falls south-east and turns with each end. A follower can overlap the end of a wall, in both games alike.
- **Dungeon, first try: the party walked out through the south walls** in Wake, by the arrow keys. Those squares are
  open in the games too, with solid rock behind. On open ground nothing was behind them.
  Fixed (`areawalls.close`), then played again in both games: the arrow keys held against the south walls of the west
  room and of the long passage, and the side walls, move nobody.
- **Scatter.** The pieces stand on their feet, off the walls, and the fire rings stop the party.
- Not played: Dark Sun Recompiled, the passage's east room in the second Wake run.
- Water: none new.
