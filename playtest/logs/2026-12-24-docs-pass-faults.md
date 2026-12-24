# 2026-12-24: the faults in the docs pass's pictures

DOSBox 0.74 with the Loader's patched game, branch `claude/docs-pass-faults`. Nothing saved.

| Where | Before | With the fix |
| --- | --- | --- |
| Shattered Lands, a new fighter's weapon window, the pointer over five weapons in turn | The names pile up under the slots | One name at a time, nothing left of the last |
| Wake of the Ravager, the same window | Faint marks of the last name | Clean |
| Wake's creation, a psionicist, KITS, M-WARRIOR; taken back; another kit | THAC0 and AGE gone until something else is clicked | Both stay, the hit points and PSP rolled again; both figures drawn |
| Shattered Lands, `selling-junk-celgor`, the Cliff's west door to the Far Sands, the pointer at 60,160 during the way | An hourglass at 60,160 for good, until the view scrolls | None. The same with `startat.py far-sands 122 56`, three visits |
| Wake, area 37h at 44,44, 122,60 and 101,88 | not tried | The view and the pointer as they should be |
| `pens-after-arena`, Gerakis's bone long sword made +2 (`itemplus.py 20 2`) | An orange and white edge | A blue one |

**How the hourglass was found.** The game draws on a hidden page (page 1) and copies from it. The hourglass was on that page too, so it came back with
every copy. A logger in the routine at 2475Fh (1DF3:142F) showed rectangles such as (192,79)-(320,170): their right edge one past column 319, for which
no page can be made, and the way out for that case skipped the pointer's removal. It takes a map's right edge in view, so it's seen after the Far Sands'
east door and seldom elsewhere.

**Not seen again:** the tan patch in a fight's status box and the second look pointer on the map, each seen once by the docs pass. The second pointer was
near a view's right edge and may be the same fault; the patch isn't explained.
