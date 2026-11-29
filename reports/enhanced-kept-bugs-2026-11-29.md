# Shattered Lands Enhanced's kept bugs, checked against our fixes (2026-11-29)

[Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)
(GPL-3.0, v0.9.0, its public export of 2026-11-28) is a hand-written C# rewrite of DSUN.EXE 1.10. It reproduces
the original's bugs on purpose and lists them in its `docs/ORIGINAL_BUGS.md`: 37 entries (36 bugs, one listed twice).
We used that list as leads only. Each entry was read again in GOG's DSUN.EXE (and in Wake of the Ravager's), and
every fix here is our own, written from the program. None of their code or text is copied.

How their names map onto the program: their `exe 0x...` is a file offset of DSUN.EXE. Their `sub_...` names
are an overlay-dependent load address, which a far call reaches through the overlay stubs (selector table
at segment 4137h; the stub's `CD 3F` entries; the overlay's code at the root's end, 52EA0h, plus the stub
header's dword plus 10h).

## Summary

| | Entries | What |
|---|---|---|
| Already fixed by the Loader | 4 | most PSP, roster DELETE, the party's thief skill roll, Bless/Aid's measure |
| Fixed now | 5 (4 bugs) | free attacks, orders on a creature, the recent spells' panel (two entries), talk menu paging |
| Real, but never reached in play | 10 | each checked at its call sites |
| Still to judge | 18 | intent unclear, or a fix needs new code |

## Already fixed by the Loader

| Their entry | Where | Ours |
|---|---|---|
| A psionicist's most PSP adds a WIS bonus from DS:11A0's record | the level-up check | the "most PSP" fix (GAME-BUGS.md, found by yuan-ti) |
| The roster's DELETE ignores the scroll | 54AC1h | `roster_delete`, both games |
| A party thief skill roll always goes to the first member | 801BDh | `party_best`, both games |
| Bless/Aid's "enemy beside" test passes the X word twice | 7B03Dh | `bless_from_cell`, both games |

## Fixed now (branch `claude/enhanced-bug-fixes`)

| Bug | Shattered Lands | Wake of the Ravager | Seen |
|---|---|---|---|
| **A free attack** (an enemy beside a creature that walks away strikes it; the walk's loop at 200B5h) then asks the handle-taking actions routine (590B2h) about the combat records' indices. That is another creature's turn record wherever handle and index differ, as they do for every foe in Pehtucl's ambush (Arena Guard thing 24 is creature 16). | `free_attack_striker` 20178h, `free_attack_mover` 20193h: `push di` and `push si` | the same at 239E1h, 239FCh (its routine 5D7E7h is the same code) | Statically only. The mark that lets an enemy react (348h:231h + index) is set only by the computer's turn end, when the creature still has its attack (57F1Fh). In the ambush the guards shot from range and none got the mark. |
| **A creature ordered to go to another** measured its distance to the square (Y, Y): both words read from +669Fh | `order_target_x` 20846h | `order_target_x` 2410Eh (+67C7h made +67C5h) | Statically. The distance only decides whether a creature more than 18h squares away skips its turn's walk. |
| **The recent spells' panel** (55F4Fh) dims a psionic power by asking about the power plus its icon's offset | `recent_psionic` 560BEh: `sub ax,0BB8h` | not needed: the sequel asks before adding the icon (5A592h) | Statically |
| **A talk menu's paging** (SL DS:1F0Bh, the sequel's 044Ch) is never set back, so a new menu pages from where the last one left off | `menu_page` 7D4FFh: the new menu sets it to 0 | `menu_page_up` 88BC2h, `menu_page_down` 88C30h: each move starts from the menu's first line (6321h) | SL: Kurzak's talk, paged down (1F0Bh 1), Goodbye, talked again: 1F0Bh 0 at the open. The sequel: Reyhan's talk opens and closes as usual; the paging is held by an emulated test (`tests/test_menu_paging.py`). |

**A lesson from the sequel's first try:** at 883A0h (the menu's opening) the patch moved a `mov ax,480h`, and the
talk then froze. That segment is fixed up as the overlay loads, so the fix-up landed on the wrong bytes. A patch
may move a DS offset, but never a segment immediate. The fix moved to the paging code, which has none.

## Real, but never reached in play

| Their entry | Why it never matters |
|---|---|
| The area rectangle's corner swap (59969h) | Its only call (75C44h) passes a creature's place minus and plus its width, so x1 is never above x2. Their `VisibleBox` entry is the same routine and the same call (2 entries). |
| A window list lookup given a null window (2BEF6h) | Always answers 1; the other answers are dead code |
| A script text decoder that shifts instead of rotating (C50Bh) | The installed scripts don't use that encoding |
| A menu with no enabled item asked forever | Reached only by running the endgame talk out of story order |
| A script context's stubs recursing until 16 contexts overflow | The same: only out of story order |
| A GIVE to a handle past the catalog | GPL 62 at 5749h only, out of story order |
| The sound driver's voice and sequence paths, gated by a test no device type passes (2 entries) | No sound in the game takes them. "Fixing" them would play sounds SSI never shipped working. |
| A voice sound's balance sent as controller 7 | Only for voice sounds, which never play |

## Still to judge (18)

| Their entry | Where | What a fix would mean |
|---|---|---|
| A halfling's +1 at range never given (the item index read from before the attack list) | 7C4C0h | The clause is garbled: race 6, "distance" above 1Ch, then template flags. A fix would be a new rule, the PHB's +1 for halflings with slings and thrown weapons. That is the user's call. |
| Extra hit points (effect 45h) renewing from the effect record at index 45h, not the one removed | 7872Fh | Needs the removed record's index, which the routine isn't given: new code |
| A skill check's item bonus (item id 7D5h in slot 6) never found: the two lists passed the wrong way round | 80425h | Which item is 7D5h? Until we know, a fix may change nothing. |
| A retaliation's "race 8" test reading a stale word | 7A6D5h, 7A7A5h | Monster retaliations on contact: intent unclear |
| An unarmed first blow's weapon template a stale local | 58019h | Our thri-kreen claws fix already sets what an unarmed blow is; check whether anything else reads it |
| An effect trail's "occupied cell" exception never true | sub_7DFBA | Would let some trails pass occupied cells: a rule change |
| Renaming an actor's effects renames every owner above the old handle | 77336h | Unconfirmed in play by them too |
| A combat walk's cost read from below its table for direction -1 | 59106h | The value is 0 for handles below 256 |
| A use-with item's second key compared on the list's first node only | 9720h | Only if a later use-with node has a second key: check the game's data |
| A creation-sheet label's terminator written one byte early | 3931:004Ah | Which label? Check on the creation screen |
| The active window after a redraw is the bottom one | 2C313h | Check where it shows |
| An action menu already open is not moved to the place asked | DS:9CDCh | Cosmetic |
| The trigger pool full: a packet overwrites the node the walk stopped at | CD25h | Only with the pool full |
| Wrapped text whose last word is too wide runs past its end | 14F9Bh | Only with such a word |
| printf: "%n" printed as "n"; a left-justified field padded with the letter; a string's precision ignored (3 entries) | the formatter | Only if the game's formats use them: check its strings |
| A picture's frame removal losing 1 from a 64 KiB size's low word | sub_5E2AD | Memory bookkeeping, only for resources of 64 KiB or more |

## What else they can give us

- **Their routine map** (`docs/source-map/map.csv`): every one of the 1,861 routines, with its place in DSUN.EXE.
  It is a finding aid for our own reading. We use the facts in it, never their code.
- **Their oracle method**: recorded inputs and results of the original's routines, replayed against the rewrite.
  Dark Sun Recompiled could check its relifts the same way.
- **Licences**: Enhanced is GPL-3.0 and Dark Sun Recompiled is MIT, so only facts go from theirs into Recompiled. The
  mod is GPL-3.0 too, but we write our own fixes all the same.
