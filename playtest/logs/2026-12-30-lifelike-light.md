# Walls stop the light, and the ground has slopes (2026-12-30)

**Asked**: bump maps, bloom and reflected light on the tiles, walls that stop firelight in the look and in the night rules, and soft
shadows of things and people (Daaki's cards of 2026-12-30). Recompiled's `runtime/wide_relief.c` and `wide_walls.c` (`DS_WIDE_RELIEF`),
the Loader's `worldlights.sees`; branches `claude/ground-catches-light`, on `claude/moving-shadows`. Dark Sun Recompiled, wide map at 4x, memory
edits only, nothing saved.

| Step | Seen |
| --- | --- |
| Shattered Lands, area 0x0B at 0:30, the leader put on squares round the porch's two wall torches (23,30 and 21,30), their `WORLD_PROFILES` byte read | on the steps and in the doorway (22,30; 21,31; 22,31) 80h, in a light; in the house behind the wall (22,29; 21,29; 22,28) 00, in the dark, though as near |
| Wake, area 0x32 at 0:30, the room at 12,44 with its candle at 10,36 | in the room (9,35; 9,36; 8,36) 80h; behind its wall (9,33; 10,33; 9,34) 00 |
| The porch as the party comes near and its door opens | the shut door is lit by the torches; once it is open the room behind it stays dark |
| A lantern carried round the reeds of area 0x12 and a stall of Tyr's (0x32 24,34) | people, reeds and the stall throw shadows; the stall's cloth is dark from behind and lights up as the lantern comes round to its front |
| The time for the light, a picture in area 7 with a lantern | median 2.1 ms with all of it, 1.0 without; a whole picture 7.2 and 5.3 |

**Not played**: a fight at night on this build. The helpers' reading of the byte in attacks is that of
[2026-12-09](2026-12-09-night-visibility.md), unchanged.

**Learnt**: in a tool that reads Wake's memory call `ravlog.apply_layout()` before `find_data_segment`, or the region and the map of ways read
as noise. Jump to an area by day and set the night there: a jump at night from the pens doesn't take. A key held in `--input` is one step;
write one press a step.
