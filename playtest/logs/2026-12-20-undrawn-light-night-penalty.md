# A light off the draw list and the night penalty (2026-12-20, issue 1162)

**Under test**: Codex's issue 1162. The Loader took every loaded map light as a light source for NIGHT_HIT
(`worldlights.profiles`: any thing with a light picture and a cache slot), while the helpers draw a light only for
a thing on the game's draw list (`WORLD_COLLECT`). A light off the list was then dark on the map but still lifted
the night's -1 (moonlight) or -3 (starlight) for a target beside it. The open question was how the draw list
behaves in play: if it held only what is on screen, a filter on it would let panning decide a shot. The fix went in as
#1193 (`worldlights.listed`, the same rule, from the thread on the seven GitHub issues; its read-only survey is
[2026-12-20-unlit-wick.md](2026-12-20-unlit-wick.md)); this play made the case by hand in both games and tried the
same rule on branch `claude/undrawn-light-night-penalty` (closed as its duplicate, #1195). Helpers unchanged (DSCLOG/DSCLOG2 as built on `obsidian-edition`), autosave
and quick save off, memory edits only, nothing saved.

Tools: `drawlights.py` (new: the lights the Loader counts against the draw list, `--watch` for changes),
`unlist.py` (new: takes one thing off the draw list and puts it back), `lightprobe.py`.

## The draw list in play

| Game, place | Seen |
| --- | --- |
| SL, `pens-after-arena`, `gameclock.py 23` | 415 entries, y 14 to 1535: the whole region. The three braziers (picture 870) and an NPC's lantern counted |
| SL, `viewto.py` across the pens (camera 1512,240 to 448,992), `--watch` | 415 entries the whole time; no light ever off the list. More lights got profiles as the view passed them (a wick, picture 206, at 1338,1143; candle 208; tripods 532), and kept them after the view moved on |
| SL, `tofight.sh 10` (the fountain ambush) at 23:00, then `killfoes.py` and G | 419 entries (the foes added) through the fight and after it; no light off the list |
| Wake, `ravager-after-ambush`, `ravclock.py 23`, the leader walked up the street | 875 entries, y 43 to 1553 (877 in the Roost): the whole map; the Caravan Master's lantern (thing 20) on it throughout |

So the draw list is the region's, not the view's, in both games: requiring a light to be on it cannot let the view
decide a shot. What does depend on the view is the picture's cache slot: a light whose picture the game has not
loaded yet (slot FFFFh: never near the view since the area loaded) has no profile until the view comes near, and keeps
it after. The helpers draw nothing for those either, so the map and the penalty agree there; it was so before this
change. No live case of a loaded light leaving the list was found: Codex's case needs a memory edit.

## Before the fix: the case by hand (Shattered Lands)

The party moved in memory under the left brazier (thing 248, `teleport.py 1612 296 1512 240`); `lightprobe.py`:
standing in a light `[0, 45, 256]` (Gerakis, thing 0). `unlist.py 248` took the brazier off the list (415 to 414):

| | Seen |
| --- | --- |
| On the map | the brazier gone and its pool with it: the party dark |
| `lightprobe.py` | things with a light `[217, 248, 251, 256]`, standing in one `[0, 45, 256]`: Gerakis still counted lit, so a shot at him would have had no night penalty |

![Brazier on the list, then off it: the Loader still counts Gerakis lit](img/2026-12-20-unlisted-brazier-before.png)

## The fix

The Loader now reads the draw list (SL's far pointer DS:6690h and count DS:1F72h, Wake's DS:67B7h and DS:264Eh) and
gives no profile to a thing that is not on it, fixtures and NPC bearers alike (#1193; played here with the same rule
from #1195).

| Game | Seen with the fixed dice log |
| --- | --- |
| SL, the same brazier off the list | things with a light `[217, 251, 256]`, standing in one `[256]`: Gerakis no longer lit. Put back (`unlist.py --restore`): `[0, 45, 256]` again |
| Wake, the Caravan Master's lantern (thing 20), the party moved beside it in Uhubito's shop | on the list: standing in one `[1, 2, 3, 20]`. Off it: the bearer and his pool gone, nobody lit. Back: `[1, 2, 3, 20]` |

![Shattered Lands with the fix: off the list, nobody lit](img/2026-12-20-unlisted-brazier-after.png)

![Wake of the Ravager with the fix: the lantern bearer on the list, then off it](img/2026-12-20-unlisted-lantern-ravager.png)

Not played: a shot's THAC0 itself; the helpers' NIGHT_HIT reading the lit bit was played on 2026-12-08
([logs/2026-12-08-lit-target-shots.md](2026-12-08-lit-target-shots.md)) and is unchanged. The Crypt's candle
stands (Wake) were not reached: `ravjump.py`'s check refused the Loader's script copy (fixed, below), and the second
try's talk did not move the party.

**Learnt**:
- The draw list holds the whole region in both games; a light's profile waits for its picture's cache slot, which
  fills as the view first comes near (logs/2026-12-09's "0 while off the draw list" was the slot, not the list).
- Walking at night in the pens brought the guards' "trying to escape" alarm; moving the party in memory
  (`teleport.py`) under a brazier did not.
- `ravjump.py` compared Reyhan's talk to the stock script up to byte 345, but the Loader's own paid-night fix changes
  bytes 294-305: the check now stops at 285. A talk already run is cached: jump before the first talk with Reyhan.
- No water seen (the pens' hall and Uhubito's shop).
