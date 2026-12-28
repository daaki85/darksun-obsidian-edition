# The rest of the creation playtest's finds, played again, 2026-12-27

Dark Sun Recompiled built from `claude/creation-leftovers` in both repositories (from `claude/second-patch` b20430adb and 0e1346c).

## Played

| Test | On 3.0.1 as playtested | Now |
|---|---|---|
| Wake, four preservers made one after the other in one visit; Shattered Lands, one: the memory left (`heapcheck.sample`) | 24 to 26 KB less after each | 260,832 bytes before and after all four; 217,824 before and after the one |
| Both games, 4:3 (`DS_WIDE=0`), a preserver made, then NEW, RANGER, EXIT, ADD, clicks where STORE and RECALL stood, EXIT | the given-up character joins, in Wake over a finished one | nothing happens, the roster is the same chunk by chunk |
| Wake, a preserver who learns Reflected Image and two more of the mod's 1st-level spells, then another | the second knows them unasked, and isn't offered them | offered all 17; the byte of the mod's spells (sheet +3Fh) C8h for the first, 0 for the second |
| Shattered Lands, `pens-after-arena`: Cermak dropped, NEW, a human preserver, 6 spells, 4 powers, then four clicks on the ground | the hidden die rolls, 18 to 276 hit points, nobody walks | the party walks to each, 14/14 stay |
| Shattered Lands, a cleric of EARTH, CRUSADER, long sword | a wooden club | an obsidian long sword, 1D8 |
| Wake without the mod, a fighter | AC -40 on the screen, -4057 on the sheet | AC 7 and 2 |
| Shattered Lands without the mod, a fighter | right | AC 8 and 4, as before |

## Not played

- A true neutral Battle Mage who stood as CHAOTIC EVIL later (seen once): not seen again, cause unknown.
- A scroll above the caster's level: that it can be cast once the level is reached is read from the code and the book, not played.

## Learned

- The unmodded game's class list takes the second click, not the first, after NEW.
- In mid-game the creation screen stands in the 4:3 picture's place in the wide view: PRESERVER at (1492, 272), P-KINESIS (1456, 576), DONE (1524, 956)
  in a window of 1920 x 1080. The pick windows stand where they do on the wide screen.
