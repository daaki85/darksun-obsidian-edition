# The Loader's pages: the game's own pointer, and at once (2026-12-27)

Branch `claude/own-pointer` in both repositories, on `claude/second-patch`. Dark Sun Recompiled on Linux, window 1930x1113 (the picture 1920x1080), saves
`pens-after-arena` (Shattered Lands) and `ravager-after-ambush` (Wake of the Ravager), both games at once on displays of their own.
Filmed at 30 pictures a second; seconds after the click on the game menu's button.

| Page, first opening | Before: the map stood there | Before: page up | After: page up, the menu until then |
|---|---|---|---|
| Keys, Shattered Lands | 0.9 s | 1.2 s | 0.25 s |
| Journal, Shattered Lands | 0.6 s | 0.8 s | 0.5 s |
| Keys, Ravager | 0.5 s | 0.8 s | 0.25 s |
| Journal, Ravager | 0.7 s | 0.9 s | 0.25 s |
| World map, both | not filmed | not filmed | 0.4 s |
| Calendar, both | not filmed | not filmed | 0.3 s |

- The pointer on each page is dot for dot the menu's and the map's, in both games; after the page closes the game's own is where it was.
- Eight openings in a row in each game: each kept the menu until the page (`[page] up` 49 to 229 ms in dsun.log). The menu's Log button opens no page and isn't waited for.
- A pretend controller: Start, the stick to Keys, A, the stick on the page, B; the wide view in Shattered Lands, 4:3 in Ravager.
- 4:3 with the mouse: Shattered Lands' Keys page, up after 0.12 s.
- Not played: Escape during the wait (tests/calendar.c has it), an opening in a fight, a real ROG Ally.
- Found on the way: on a busy computer the Loader wipes the menu's word between two of the window's looks, and the map flashed for 0.1 s.
  The game's own thread notes the click now.
- Water: no new area.
