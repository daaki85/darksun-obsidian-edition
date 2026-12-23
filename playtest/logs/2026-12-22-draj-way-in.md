# Draj: the way in once the war is won

2026-12-22, Shattered Lands in DOSBox from `pens-after-arena`, Draj's layouts
([now in `areas/sl/`](../../obsidian-edition/areas/sl/DRAJ.md), then in a folder of their own) copied into
`areas/sl/` for the play and taken out after it. The win was faked in memory (`gameflags.py 138=1`, autosave off,
nothing saved), so the last battle itself and a save from after it weren't played.

## With the war won

| Step | Seen |
| --- | --- |
| Teaquetzl, by the gate | The village's own people give their thanks as before. The serf stands at (57, 86) and speaks first. His replies open one after another, and he doesn't start again once heard out. |
| Sewers, the green pool | The question comes up. Yes climbs to the market, with the first-time line. |
| Market, the grate | The question comes up. Yes climbs down to the sewers. |
| Market, the east alley | To the villa and back. |
| Market, the north gate | To the pyramid and back. |
| Market, the Golden Moon gate | The guards' line, and no way through. |
| Arena | No announcer, no bout, the line about the empty stands. The corridor leads to the pens. |

## With the war not won

| Step | Seen |
| --- | --- |
| Teaquetzl | The gate guard's own "Halt!" talk to its end. No serf at (57, 86). |
| Sewers, the green pool | Nothing happens. |
| Arena | A bout starts at once, as in the game. |

## Found and fixed

- An arrival line put in a trigger under the arrival square never showed: a trigger fires when the party walks into
  it, not when a move sets them down inside it. The line now comes before the move.
- An exit strip on a map's last row can't be reached: the party stops a row or two short. The strips are two rows up.
- The serf told the party that no guards watch the drain, but the fields still have six after the war
  ([seen that morning](2026-12-22-draj-maps.md)). He now tells them a few still do.
- Flags set while a save was still loading were lost.

## Water

The market has a roofed well (30-36, 60-65). It does nothing yet.
