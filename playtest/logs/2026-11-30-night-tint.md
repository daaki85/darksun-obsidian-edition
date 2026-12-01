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

## The clock driving it: the fountain ambush (save `fountain-user`)

With the pens in `nighttint.OPEN_SKY` (the user's choice; RGN29's map has no roofs on its cells), the Loader
itself drew the pens at night: the save's clock reads 3,204 s, 00:53 on the first day (the game's clock starts
at midnight). Pehtucl's speech box over the night map in its own colours
([picture](../reviews/night-tint/fountain-speech-0053.png)); the fight (`PT_NO_EDIT=1 sh fightout.sh 120`,
done after 26 passes) with the status box and the EXIT GAME? box in their own colours
([picture](../reviews/night-tint/fountain-fight.png)). Blood and the red figures stay reddish at night: the
palette has no dark blue-reds, so a red's nearest stays a dark red.

Also found: the wall tops' colours 249-255 stayed in day colours; only 0-15 and 240-248 cycle, so every
other colour is now tinted.

## Two rests at the fire ring (save `pens-fire-count4`, 2026-12-01)

With `nighttint.START` (the clock's 0 is 08:00 to the light, the user's choice), the fire room at clock 1,460 s
(08:24 to the light) in day colours; a rest at the ring with the look pointer (restalarm.sh's click):
clock 30,279 s, 16:24, a touch warmer; a second rest: 59,079 s, 00:24, the room blue. Each time the
Loader redrew the view on its own as the rest ended ([picture](../reviews/night-tint/two-rests.png)).

Still to check: fire and lightning spells, and the pass's speed.

Water: nothing new (the pens' water is in ROUTE.md already).
