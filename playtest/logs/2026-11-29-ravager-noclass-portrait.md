# 2026-11-29: Wake of the Ravager's creation screen with no class, and the party column's small figure

**Under test**: the sequel's creation screen and party column, DSCLOG2 rebuilt from branch
`claude/ravager-noclass-portrait`, started with `RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh` (stock DOSBox,
Shattered Lands from `$PLAYTEST_WORK/inst` for the pictures). Title menu, CREATE CHARACTERS, NEW.

## What was wrong (the user's reports)

1. With no class picked, the full-length picture was the sequel's own (a man in a purple turban), not
   Shattered Lands' (the user's screenshot, DOSBox-X).
2. A new character's small figure (top of the screen) opened without its outfit until a class was clicked.
3. Mid-game, Gerakis's (half-giant gladiator) small figure in the party column went back to the stock half-giant
   while his inventory painting stayed right.

## Seen

- **The opening** (before the fix): the small figure in the stock black suit while the class was fighter; after
  a click on another class, then fighter again, the fighter's outfit. After the fix: dressed from the first draw.
- **No class, every figure** (fighter clicked off after each portrait click: a portrait click gives the new race a
  class again): all 14 (human, dwarf, elf, half-elf, half-giant, halfling man and woman, mul, thri-kreen) show
  Shattered Lands' own full-length picture ([montage](img/2026-11-29-ravager-noclass-portraits.png)).
- **After DONE** (before the fix): the new member's figure in VIEW CHARACTER's party column in the stock suit, a
  fighter. Memory: the game leaves DS:1429h (the sheet) and DS:142Dh (the creature) on the new member's own sheet
  and creature (7321:0004, 736E:0004, the sheet's class 9, the game's numbering), so SMALL_KEY took the member
  for the one being made and read the sheet's classes as the creation screen's 1-8: none matched, the class-less
  (stock) picture. That stays until the next NEW or EDIT, which is how Gerakis lost his outfit mid-game.
  After the fix: dressed.
- **EDIT** of that member: the creation pointers go back to the screen's own copy (3FF1:0029, 3FF1:006B); the
  small figure dressed at once, fighter off and cleric on shows the cleric, and after DONE the party column shows
  the cleric's outfit ([small figures](img/2026-11-29-ravager-small-figure-dressed.png): EDIT's opening, the
  column after DONE).

Shattered Lands: its party column reads a member by its party slot (DSCLOG's SMALL_FIGURE_FAR) and its creation
figure from the start-up blob, so it has no such stale pointer; its no-class picture was already its own.

No water: no area reached.
