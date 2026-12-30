# A press on the log, Prismatic Sphere's name and Prayer on a summons (2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080, DSCLOG 890a77cf and DSCLOG2 b8f439e0. The saves and steps are those of the issues. HP, caster
levels and slots were test edits, with quick saves and autosaves off.

| Issue | Before | After |
| --- | --- | --- |
| Recompiled 497, a press on the log walks the party | Wake, the big log, 12 other programs busy: 2 of 14 presses walked the party. Shattered Lands: 0 of 44 | Wake: 72 of 72 held, 10 of 10 in a fight with Move still 12. Shattered Lands: 14 of 14 |
| 1939, the sphere under the wall's name | `magic resistance 25% vs Prismatic Wall` | `Grt Fire Elem magic resistance 25% vs Prismatic Sphere: d100 = 69 -> not resisted` |
| 1943, Prayer on the party's elemental | `Terrannus gives Prayer to Grt Fire Elem: -1 to hit and saves` | `+1 to hit and saves`; its attacks `THAC0 5, +1 Prayer = 4`; a damage roll of 3 took 4 HP |

What was learned:

- **A slow computer without load**: stop and continue the program in short bursts (SIGSTOP, SIGCONT). 27 to 47% of the map's passes were then late,
  where 26 busy programs gave only a few. (L, Tab and the M, O, U and I keys judged by time too,
  until [issue 1946](2026-12-30-enter-on-a-chosen-foe.md).)
- **While a save loads**, 21 presses where the log stands told the Loader nothing, so its size stayed as it was.
- **Sides in Wake** (creature +15h): the party 0, what it summons 4, foes 7. A rule that asks "the same side?" has to take 4 for 0:
  `friend_or_foe`, Mass Charm and now Prayer (834BEh gives a thing's side so).
- **A fight in the Crypt**: `startat.py --rav 0x43 7 87`, then walk to the grate just south. Three revenants come, or, when they don't, listen at
  the grate and go down through the niche behind the party to the Draxans. A jump to column 70 leaves the view on another room.
- **Guard with G** passes a member's turn without the END MOVE window, so the summons gets to act.
