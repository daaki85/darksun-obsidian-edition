# Day and night on the map: first play check (Shattered Lands)

Build: branch `claude/map-day-night` (PR #497), DOSBox 0.74, save `pens-after-arena` (the slave pens, region 29h).

The pens aren't in `stealth.OUTDOORS`, so the Loader leaves the pass off there. The tint was written by
hand with `nightprobe.py 0` (midnight) and `nightprobe.py off`.

| Check | Result |
|---|---|
| The map at midnight, standing | Floor, walls, figures and things blue and dim; the braziers' flames and the items' green glints stay lit (cycled colours) |
| The menu button and the pointer | Their own colours |
| Walking two steps, the view scrolling with the party | The whole new view tinted, no strip left untinted, no flicker seen in the captures |
| The game's menu box (USE) over the night map | The box in its own colours, the map behind it tinted ([picture](../reviews/night-tint/menu-over-night.png)) |
| Day against midnight, the same view | [picture](../reviews/night-tint/pens-day-vs-midnight.png) |

Found by the whole test suite before this play: an earlier build of the branch read the floor shadows'
span count through CS instead of GS in the tail (a slip while moving the night pass's own variables to
CS), so the floor shadows went wrong. Fixed before this play.

Tools: `hostbase.py` finds the guest's RAM by DSCLOG's header when the BIOS date at FFFF5h is gone
(seen this day on DOSBox 0.74: F000:FFF0-FFFF written over); it checks the candidate by 640 KB at
0:0413h, since DOSBox also keeps a copy of DSCLOG.EXE as read from disk.

Still to check: a fight's boxes, a rest at night (the clock moves 8 hours, the view redraws), fire and
lightning spells, the Loader driving the light in an area under the open sky, and the pass's speed.

Water: nothing new (the pens' water is in ROUTE.md already).
