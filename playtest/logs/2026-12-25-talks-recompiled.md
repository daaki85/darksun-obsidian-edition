# 25 December 2026 · The rebuilt talks on Dark Sun Recompiled

**Under test**: Shattered Lands on Dark Sun Recompiled (lists `ds1o-d1ce379f`), four copies of the game, one to a group of talks. Times are UTC.

## Round 1, by hand, 24 December 23:09 to 23:48 (`claude/eleven-talks` at b0b7be01)

Every talk was tried in odd orders: refused and come back to, left halfway, with a full pack, with somebody dead, after a load.
No line was wrong and no function was missing. Three faults, all fixed in c4efd5fd:

- Kalkin asked again and again for a letter the party had denied taking.
- Letter 2 was handed over without its gem beside a refused letter 3.
- The secret kept for the patriarch didn't make the shaman know the party.

Right, among the rest:

- **Toma** with a full pack and all four a level short: 3,000 XP once, the level windows, then the cord offered again once there was room.
- **Izel** killed with the tally in hand: Ydris or Balint still takes it, for 5,000 XP or 2,000 ceramic.
- **The patriarch** pays his 650 once, also after a load, a talk left halfway and the matriarch's death.
- **The chief** speaks first when the party comes back, and his 800 ceramic and 4,000 XP come once.

The program ended by itself once, after a load. That was the original game's own bug: [the exit mark](2026-12-25-exit-save-mark.md).

## Round 2, a scene for each state, 25 December 00:20 to 02:47 (the mod at f5a7e7ec, whose talks are those of 8e6f3138)

The scene player of [the eleven talks](2026-12-24-eleven-talks.md) set each person's flags, items and hour, arrived afresh, picked the
replies and compared each line in the dice log with the layout. About 1,100 lines were compared, many of them several times.
**None was wrong, and no function was missing.** 220 of the eleven talks' 279 lines came up in this round:

| Who | Lines met |
|---|---|
| Izel, Kurzak, Kalkin | 32 of 32, 13 of 13, 24 of 36 |
| The Old Watcher, Toma | 31 of 42, 26 of 32 |
| The merchant's daughter, the captain, the Giant Chief | 6 of 13, 12 of 16, 20 of 22 |
| Dirssa, Kivssan's spirit, the shaman | 15 of 21, 17 of 17, 24 of 35 |

The other 59 are mostly first greetings and side questions. Many of them were met in round 1, which kept no count, and all but the
Watcher's one were seen in DOSBox the day before.

What the player marked as different was its own doing each time: a cord still in the pack, a full pack, a menu read too early.

## The lines of Codex's second writing review (PR 1590)

Seen in the game, on Recompiled: all the lines somebody speaks, and the two about the tunnel's crate.

- Draj: Ylakez's two, the captives in the market and the pens, Cuetzal, Chimali, Tionaca's three, and the messenger in Teaquetzl.
- The Isles: Hadra, the old pilot on both isles, the gardener, the house agent, the ssurran and Laussa.

**Not seen** (no talk reaches them): Alagorn's words on the Chitinward's arms and the Maca; the two answers at the elven evenings, too poor and
the quiet moons; the notes of the Chitinward Arms, the Warden's Arms, the Warden's Legs and the Messenger's Scroll; and the combat log's
two, a miss by the Cloak of Displacement and Prismatic Spray that can't blind.

## Learned

- The pointer that stood still had run into the display's corner: `click.py` brings it back now.
- `startat.py` within one map is no new visit, and nobody is rolled. Go to another map first.
- On the Cliff a jump leaves Sister roll (n156) set, and Hadra doesn't come: set n156 to 0 and go out and back.
- Toma lies on the ground beside the skimmer; that is his picture, not a fault.
- Creatures behind the party take no look: move the party a few squares off first. Laussa walks only while the walk arrow is up.
- Four games ran well after the container's restart, and badly before it. Look at `uptime` before starting the fourth.
