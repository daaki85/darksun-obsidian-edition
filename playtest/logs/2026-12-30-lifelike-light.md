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

**Fights at midnight** (the same evening, with the shadows drawn from outlines, before the spot under the feet; nothing saved)

| Fight | Seen |
| --- | --- |
| Shattered Lands, `arena-celgor-user`: the first bout won, with `LIGHT_EQUIPMENT` written alone (a light to look at, not to the rules) | the light follows the bearer, foes outside it are dark; every blow has `-3 starlight` |
| the next bout, the leader wearing a lantern (`wearlight.py 0`) | Sligs, a Daggoran and a Defiler in its light are struck with no penalty by the same people; stopped in its third round |
| Wake, a new game's ambush, the Draxans in the soldiers' house, stopped with one of them left | their torch lights the room and stops at its walls; the one who steps into the doorway is dark. `-3 starlight` against those in the dark (Terrannus, Thy'rokh and the Draxans), none for Ar'Anda, an elf |
| A lantern carried in area 7 and by a stall of Tyr's (0x32 22,40), filmed before and after | shadows began 1 to 4 dots from the feet; now a dark spot lies under them and the shadow starts there |

The picture of a foe behind a wall and the byte of its thing were not compared at one moment in a fight, only on the porch and in the room above.

**Learnt**: in a tool that reads Wake's memory call `ravlog.apply_layout()` before `find_data_segment`, or the region and the map of ways read
as noise. Jump to an area by day and set the night there: a jump at night from the pens doesn't take. A key held in `--input` is one step;
write one press a step. `startat.py` too: an hour of night set
before the party has left the pens brings the arena's call, so wait about six seconds after the move. `LIGHT_EQUIPMENT` written by hand
(`lightprobe.py A B C D`) lights the picture alone; for the rules somebody must wear the light.

## The street at night from inside a house (`claude/street-dark-from-indoors`)

Midnight, 4x, nothing saved. `startat.py` by day in Shattered Lands, then the hour; Wake's new game stands in the inn.

| Place | Seen |
| --- | --- |
| Shattered Lands 0x0B, 22,24 (in the house) and 22,33 (before its porch) | before: all amber, then all blue. Now the room is amber and the yard blue in both |
| 0x03, 63,58 and 48,60; 0x0D, 44,19 (70,41 partly under a text box) | the same; the islands' few floor tiles counted as roofs (`INDOOR_TILES`) show no patches |
| Wake 0x32, 108,85 (in the inn) and 108,79 (the street behind it), midnight; 17:30 and 18:30 inside | the same; the street shows blue through the windows, the house across it amber through its own |
| In through the inn's door (101,80, eight steps down), filmed at 30 pictures a second | before, street and room changed color together as the leader came in; now neither changes, no flash |

**Learnt**: leave twenty seconds after the hour is set in Shattered Lands before a picture (at six the light has not settled). Its walls are ground tiles: two squares of
C0h in the map of ways, and the wall's top on the row above, whose low four bits are not 0.
