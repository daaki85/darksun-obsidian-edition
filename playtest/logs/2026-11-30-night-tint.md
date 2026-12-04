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

## Speed (2026-12-01)

`framerate.py 20` in the pens (walking back and forth, DOSBox 0.74 at the test's fixed 35,000 cycles), the
Loader's own switch off in settings.json so it left NIGHT_ON alone, the pass set by `nightprobe.py 0` / `off`:

| Pass | Frames shown a second | Left undrawn by steady pace |
|---|---|---|
| off | 19.0, 20.9, 19.1, 20.9 | 0.0-0.3 |
| on, a byte at a time | 18.2, 18.8, 18.5 | 2.2-2.7 |
| on, four bytes at a time (as built) | 18.9, 18.7 | 2.0-2.1 |

About one to two frames a second fewer while walking, and steady pace skips about two. Reading and writing
four bytes at a time changed little, so the screen's reads and writes aren't the whole cost: a full view is
about 160,000 instructions of the pass, near 5 ms of 35,000 cycles.

## Fireball and Lightning Bolt at night (2026-12-01)

From `fountain-user` clicked into the ambush, autosave and quick save off in settings.json (memory edits
followed), `spellsetup.py 0=9 2=9 hp=200 27 32`, `hp.py 150`, the others' turns passed with Tab + Return
until Lex's, `nightprobe.py 0` before each cast; a burst of Ctrl+F5 captures 0.06 s apart.
Lightning Bolt's casting glow, the bolt and its violet burst, the Fireball and the damage stars all in their
own bright colours over the night map: they are drawn after the map's walls and things, outside the pass
([six frames](../reviews/night-tint/spells-at-night.png), [the Fireball's burst](../reviews/night-tint/fireball-burst.png)).
The aiming ring's beads and a target's black flash (the game's own, by day too) as by day.

To look at again: the first capture after the USE screen closed showed a strip of day-coloured tiles along
the top of an otherwise night view (Fireball's burst, its first frame), and once a 640x400 capture of a
garbled screen; the next capture was whole. Both came as the USE screen gave way to the map; not seen in
play otherwise. Whether they show with the pass off too isn't known yet.

Tried again (2026-12-01): four USE-screen closings in the same fight, pass off, on, off, on alternately, 12
Ctrl+F5 captures 0.05 s apart after each (a scratch script; Jenna's turn came up, not Lex's, so no Fireball
was cast): every capture whole, no strip and no 640x400 frame either way. The strip lay where the USE
screen's top bar (its flames and title, y 0-12) had been, so the likeliest cause is the game putting back
the map under that bar from a copy taken before the pass ran, for one frame, before its full redraw; Codex
saw one black frame there on DOSBox-X instead (review of #497). Not seen in play at the game's own speed.


## Wake of the Ravager at night (2026-12-01)

The sequel's pass (DSCLOG2's `NIGHT_SITE`, site 127 then, 128 since the purse pointer took 127 (2026-12-04 merge), after the same walls-and-things routine's six calls)
from `ravload.sh ravager-after-ambush`, `nightprobe.py 0` (the Loader not running: the table by hand).
The street, the shop and the party at midnight; the map button, the USE screen and the message box in
their own colours ([day, midnight, walked south with a message, the USE screen](../reviews/night-tint/2026-12-01-ravager-night.png)).
The view scrolled with the party and stayed tinted.

Found there: by RGB alone the grey street's light grey went to one of the sequel's dark violets (10,5,16),
so the whole street looked violet at night. The nearest colour now also weighs green against red and
blue (`nighttint.HUE`): the street goes to dark blue-greys and keeps its texture (a stronger weight
flattened it). The pens in Shattered Lands, checked again with it, as before
([day and midnight](../reviews/night-tint/2026-12-01-pens-night-hue.png)).

## Ptar's cave keeps its colours (2026-12-01, Codex's review of #497)

Codex found Humbleton's map (the sequel's region 1) taken whole as under the sky, Ptar's cave with it: the cave
is that map's west corner (x 0-23, y 0-56), reached by its mouth at (73, 83) with no change of region. Drawn
from RGN001's `MAP ` chunk, the cave's floors are tiles 132-177 and no other part of the map uses them; the
Loader now reads the region's map from its file (the game's own map pointer is set only in a fight) and keeps
the pass off on those floors. Shattered Lands' maps with buildings (stealth's `INDOOR_TILES`) go the same way,
from each RGNxx.GFF's `RMAP`. Tyr's map in the sequel stays all under the sky: its shops' floors are the
same dirt tiles as its yards.

Played: `ravload.sh ravager-roost`, `ravjump.py 1 73 86`, the steps of `files/2026-11-28-ravager-to-ptar.sh`,
the Loader's test (a scratch probe: `NightTint.under_sky` on the live game) at each place: the forest at
(74, 87) and the mouth at (74, 83) under the sky, Ptar's cave at (20, 20) not
([the forest, the cave](../reviews/night-tint/2026-12-01-ptar-cave.png)).

## After the merge of 2026-12-04 (the purse pointer took site 127)

The 2026-12-04 merge of obsidian-edition moved the sequel's pass to site 128 and Shattered Lands' to NS_IMAGE+147
(after the purse pointer and the shops' sites). Played on #497 in DOSBox 0.74: the pens at midnight in
Shattered Lands and the after-ambush street at midnight in the sequel, both tinted, fires and the
interface as before ([both](../reviews/night-tint/2026-12-04-after-merge.png)).

Found on the way: with the Loader's dice log running (`loadsave.sh` starts it), `nightprobe.py HOUR`'s table
lasts only until the Loader's next pass, which writes the game clock's hour back (in the morning pens, a table
of near day colours): capture within half a second, or stop the dice log first. The sequel's `ravload.sh`
starts no Loader, so there the table stays.

Water: nothing new (the pens' water is in ROUTE.md already; the sequel's street after the ambush has none seen).

The [midnight check on the full #572 stack](2026-12-04-day-night-stack-midnight.md) includes the carried, fixture and NPC light pools.
