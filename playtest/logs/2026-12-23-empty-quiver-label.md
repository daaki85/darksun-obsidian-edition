# The chance to hit from a stack of no arrows (issue #1368)

**Under test**: branch `claude/empty-quiver-preview`, `quiver.loaded`: which chance the label shows with the attack
pointer on a far enemy when the bow's stack in the quiver holds none. The Loader of `obsidian-edition` (622b3498) beside
the branch's, each attached in turn to the same fight. Counts set in memory; nothing saved.

**Why it hardly shows in play**: both games' routines that take ammunition (Shattered Lands 58D61h, the sequel 5D4A8h)
remove a stack from the quiver with its last arrow, so a stack of none comes only from an edited or damaged save.

## Shattered Lands

`sh tofight.sh 0` (`fountain-user`, Ester's 41 arrows made 0 before the ambush), her turn, the Templar at screen
(240, 134). He is held by the tool, so every label was "Hits" until his Paralyzed effect was taken off in memory.

| Arrows in the stack | Label before | Label after |
|---|---|---|
| 0 | `10+ (55%)`, the bow's | `11+ (50%)`, the long sword's |
| 1 | `10+ (55%)` | `10+ (55%)` |

A click with the attack pointer and a stack of 0: the dice log's `Message: Out of ammo`, no shot, the pointer the walk arrow
again, Ester where she stood with Move 12 and the turn still hers. The same with the stack taken out of the quiver. The
walk arrow's click then walked her toward the Templar (Move 6 left).

## Wake of the Ravager

`RAV_LOADER=1 sh ravstart.sh`, Gerakis given a Wooden Bow and arrows before the fight (`ravsetitem.py 14 700::2 13
701::1:N`), the party's HP 250, the Draxans' ambush, his turn.

- **The sequel shoots from a stack of none.** N = 0 from the start, nobody beside him: `Gerakis hits Draxan#26 for 5 (19 vs
  13+)`, "Out of arrows" over him, the stack still 0. The same with 24 made 0 on his turn, after a Draxan's blow of
  opportunity. The routine counting ammunition (5D3BAh) answers 999 for a type without bit 3 of its first byte, and the
  sequel's attack is made with the arrows' type (6, flags 02h), not the bow's (18, flags 0Ah).
- So the bow's chance is the right label there. A first version of the fix, the same for both games, showed `7+ (70%)`, his
  hand weapon's, for a click that shot at 13+. The final one shows `13+ (40%)`.
- With no stack in the quiver the attack pointer is barred on a far foe, no label shows and a click does nothing.

## Water

No new area in either game.
