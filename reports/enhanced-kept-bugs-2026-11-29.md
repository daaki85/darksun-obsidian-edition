# Shattered Lands Enhanced's kept bugs, checked against our fixes (2026-11-29)

[Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)
(GPL-3.0, v0.9.0, its public export of 2026-11-28) is a hand-written C# rewrite of DSUN.EXE 1.10. It reproduces
the original's bugs on purpose and lists them in its `docs/ORIGINAL_BUGS.md`: 37 entries (34 faults of the
original by our reading: three pairs of entries are one fault each, [below](#their-entries-by-name)).
We used that list as leads only. Each entry was read again in GOG's DSUN.EXE (and in Wake of the Ravager's), and
every fix here is our own, written from the program. None of their code or text is copied.

A note for its makers, drawn from this report, is kept with the notes for OpenDS and yuan-ti:
[community/2026-11-29-enhanced-kept-bugs.md](community/2026-11-29-enhanced-kept-bugs.md) (a draft, not sent). It
sets every entry beside its name on their page, and [what their rules ask of such a
note](community/README.md#for-shattered-lands-enhanced-2026-11-29) is with it.

How their names map onto the program: their `exe 0x...` is a file offset of DSUN.EXE. Their `sub_...` names
are an overlay-dependent load address, which a far call reaches through the overlay stubs (selector table
at segment 4137h; the stub's `CD 3F` entries; the overlay's code at the root's end, 52EA0h, plus the stub
header's dword plus 10h). In the root a `sub_...` name is the file offset plus AC00h; each overlay has a shift of
its own. Their segments are the file's own: the selector table's word at byte offset 348h is 3931h, so our
348h:4Bh is their 3931:004Bh.

## Summary

| | Entries | What |
|---|---|---|
| Already fixed by the Loader | 4 | most PSP, roster DELETE, the party's thief skill roll, Bless/Aid's measure |
| Fixed now | 8 (7 bugs) | free attacks, orders on a creature, the recent spells' panel (two entries), talk menu paging, a halfling's +1 at range, Extra Hit Points' renewal, the thri-kreen bite's race test |
| Real, but never reached in play | 19 | each checked at its call sites or against the game's data |
| Left as they are | 4 | never seen to matter, and a fix needs new code |
| Fixed at the user's word | 2 | area spells over creatures' squares, the EXP label (PR after #395) |

## Already fixed by the Loader

| Their entry | Where | Ours |
|---|---|---|
| A psionicist's most PSP adds a WIS bonus from DS:11A0's record | the level-up check | the "most PSP" fix (GAME-BUGS.md, found by yuan-ti) |
| The roster's DELETE ignores the scroll | 54AC1h | `roster_delete`, both games. Their entry's second point, the file left open when no chunk holds the id (the jump at 54B66h, past the close at 54BB5h), is real and left alone |
| A party thief skill roll always goes to the first member | 801BDh | `party_best`, both games (from yuan-ti's notes) |
| Bless/Aid's "enemy beside" test passes the X word twice | 7B03Dh | `bless_from_cell`, both games (from yuan-ti's notes) |

## Fixed now (branch `claude/enhanced-bug-fixes`)

| Bug | Shattered Lands | Wake of the Ravager | Seen |
|---|---|---|---|
| **A free attack** (an enemy beside a creature that walks away strikes it; the walk's loop at 200B5h) then asks the handle-taking actions routine (590B2h) about the combat records' indices. That is another creature's turn record wherever handle and index differ, as they do for every foe in Pehtucl's ambush (Arena Guard thing 24 is creature 16). | `free_attack_striker` 20178h, `free_attack_mover` 20193h: `push di` and `push si` | the same at 239E1h, 239FCh (its routine 5D7E7h is the same code) | Statically only. The mark that lets an enemy react (348h:231h + index) is set only by the computer's turn end, when the creature still has its attack (57F1Fh). In the ambush the guards shot from range and none got the mark. |
| **A creature ordered to go to another** measured its distance to the square (Y, Y): both words read from +669Fh | `order_target_x` 20846h | `order_target_x` 2410Eh (+67C7h made +67C5h) | Statically. The distance only decides whether a creature more than 18h squares away skips its turn's walk. |
| **The recent spells' panel** (55F4Fh, the routine that redraws it) dims a psionic power by asking about the power plus its icon's offset. The routine that opens the panel (5567Ch, their `sub_5FFBC`) and the one that takes a click on it (55A7Ch) ask rightly, of the power's index (558F4h, 55B27h) | `recent_psionic` 560BEh: `sub ax,0BB8h` | not needed: the sequel asks before adding the icon (5A592h) | Statically |
| **A talk menu's paging** (SL DS:1F0Bh, the sequel's 044Ch) is never set back, so a new menu pages from where the last one left off | `menu_page` 7D4FFh: the new menu sets it to 0 | `menu_page_up` 88BC2h, `menu_page_down` 88C30h: each move starts from the menu's first line (6321h) | SL: Kurzak's talk, paged down (1F0Bh 1), Goodbye, talked again: 1F0Bh 0 at the open. The sequel: Reyhan's talk opens and closes as usual; the paging is held by an emulated test (`tests/test_menu_paging.py`). |
| **A halfling's +1 with a sling or a thrown weapon** (AD&D's rule; race 6 in the to-hit modifiers, 7C3E9h) was never given: the test wanted a distance over 1Ch (an attack is never made past 18h squares, 57A6Dh), asked the weapon finder (5900Ah) to search from index -1, which it takes as "none" (every other caller passes -2), and its thrown test was `test 0FFFFh` (any weapon; the sequel's is `test 10h`) | `halfling_range` 7C4DDh (a distance over 1, a shot, as the ranged test after it), `halfling_weapon` 7C4F3h (-2), `halfling_thrown` 7C527h (10h): a thrown weapon, or one that shoots with no ammunition flag (the slings), gives +1, a bow doesn't. **Since 2026-11-30** (the user's rule) the +1 is the sling's and the staff sling's alone, by the item type of the weapon of the attack, read from the attack set-up's frame: `halfling_sling` 7C4E7h and `halfling_sling_types` 7C4FCh take the place of `halfling_weapon` and `halfling_thrown` | `halfling_range` 85B2Bh, `halfling_weapon` 85B41h (its thrown test already right); since 2026-11-30 `halfling_sling` 85B35h and `halfling_sling_types` 85B4Ah in `halfling_weapon`'s place | Statically and by `tests/test_enhanced_fixes.py` (since 2026-11-30 each game's own block run patched, every item type); the dice logs and the shown THAC0 (`game.halfling_shot`) count it. Seen in a fight in both games 2026-11-30 ([the log](../playtest/logs/2026-11-30-halfling-sling.md)) |
| **Extra Hit Points renewing** (effect 45h's removal, 7872Fh) read its count from the record at index 45h, the effect's number | `extra_hp_record_*`: its four reads of `[bp+8]` made `[bp-0Eh]`, the record's index, which both callers (7662Dh, 766EAh) hold in SI and the routine saves | not needed: the sequel is passed the index (82924h) | Statically |
| **A thri-kreen's paralysing bite** (power BDh, 5th level up, in a hit's retaliations, 7A6BAh) tested a race read only for a non-monster: for a monster the word was stale | `kreen_bite_race` 7A6BAh (the race read for every attacker, the skip of a non-thri-kreen person as before; the jump after it stays the poison patch's), `kreen_bite_test` 7A7A5h (a byte compare) | not needed: the sequel tests the race itself (8657Bh) | Emulated (`tests/test_enhanced_fixes.py`) |

**A lesson from the sequel's first try:** at 883A0h (the menu's opening) the patch moved a `mov ax,480h`, and the
talk then froze. That segment is fixed up as the overlay loads, so the fix-up landed on the wrong bytes. A patch
may move a DS offset, but never a segment immediate. The fix moved to the paging code, which has none.

## Real, but never reached in play

| Their entry | Why it never matters |
|---|---|
| The area rectangle's corner swap (59969h) | Its only call (75C44h) passes a creature's place minus and plus its width, so x1 is never above x2. Their `VisibleBox` entry is the same routine and the same call (2 entries). |
| A window list lookup given a null window (2BEF6h) | Always answers 1; the other answers are dead code |
| A script text decoder that shifts instead of rotating (C50Bh) | The installed scripts don't use that encoding |
| A menu with no enabled item asked forever | Reached in play by two talks, found 2026-12-30: Asim Drac in the sequel and Kalinin ([log](../playtest/logs/2026-12-30-stuck-talks.md)); both mended, and such a talk closes now (`menu_command`). This row said before: only by the endgame talk out of story order |
| A script context's stubs recursing until 16 contexts overflow | The same: only out of story order |
| A GIVE to a handle past the catalog | Script 62 at 5749 only (their `GPL 62:5749`; a decimal place, the script being 8,288 bytes long), out of story order |
| The sound driver's voice and sequence paths (the start routine, 37093h), gated by a test no device type passes: for a sound of type 4, 6 or 7 the word at +32h is asked whether it is 0 and then whether it is 3 (371A9h, 373C7h, 374A1h) (2 entries: the paths, and the test) | No sound in the game takes them. "Fixing" them would play sounds SSI never shipped working. |
| A sound's balance sent as controller 7 (37793h; the `push 7` at 37842h, where the default balance's `push 0Ah` at 37825h is right) | Its one caller in the whole program (37463h) is inside the second of those paths, behind the same test |
| A skill check's item bonus (item 7D5h on the legs: moving silently sure, hearing noise not), its two lists passed the wrong way round (80425h) | No item 2005 exists in the game's data (DEVELOPMENT-CONTENT.md), so a fix would change nothing |
| An unarmed first blow's weapon type a stale local (58019h) | The leftover is the same every time (5Ch, a heavy type, by Enhanced's records), so an unarmed thief never backstabs: AD&D's rule (a backstab wants a weapon) |
| Renaming an actor's effects renames every owner above the old handle (77336h) | Nothing calls it: its only way in, 598h:CFh, is called nowhere |
| A combat walk's cost read below its table for direction -1 (59106h) | The byte read is 0 for every combat handle (all below 256): a step with no direction costs nothing, as it should |
| printf: "%n", a left-justified field's padding, a string's precision (3 entries) | The game's formats (both games) use none of them: only `%d`-style numbers and `%.2d` |
| A picture's frame removal losing 1 from a 64 KiB size's low word (sub_5E2AD: the routine at 5379Dh, the `sbb word [si],0` at 539ABh that should take the high word) | Only a size of 64 KiB plus 0 to 3 bytes: no resource of the game's or the mod's is |
| Wrapped text whose last word is too wide for a line (14F9Bh) | No word in the game's or the mod's texts is that long |

## Left as they are (4)

Each is cosmetic or has never been seen, and a fix would need new code (a DSCLOG site), so we leave them until one shows in play.

| Their entry | Where | Why we leave it |
|---|---|---|
| A use-with item's second key compared on the list's first node only | 9720h | Only the flags of what an object offers; the walk isn't told which list it is on |
| The active window after a redraw is the bottom one | 2C313h | No case seen where it matters |
| An action menu already open is not moved to the place asked | DS:9CDCh | Cosmetic |
| The trigger pool full: a packet overwrites the node the walk stopped at | CD25h | Only with the pool full, never seen |

## Fixed at the user's word (2)

| Their entry | Where | The fix |
|---|---|---|
| An effect trail's exception for a square with a figure never applies (the test is for 1, the bit is 20h). The "trail" is how a spell's area is laid out piece by piece: Grease, Wall of Fog, Fog Cloud, Glitterdust, Stinking Cloud, Web, Rainbow Pattern, Solid Fog, Wall of Fire, Wall of Ice, Cloudkill, Wall of Force, Wall of Stone, Entangle, Dust Cloud, Produce Fire, Insect Plague, Quicksand (their visual rows' type 0, 2 or 3; 1 is a burst) | 7596Ch (the sequel 7EC06h) | `area_over_figures`: the test is for 20h, so the area is laid over creatures' squares too (Daaki's choice on our advice to leave it, 2026-11-29) |
| A label's terminator written one byte early ("EXP: " shown "EXP:1234") | 651E7h, the end at 65223h (the sequel 6CE37h) | `label_end`: the end after the label. Its only other caller passes an empty label |

The other bugs left alone are listed for later work in DEVELOPMENT-INTERNALS.md ("The game's bugs left alone"),
with what a change would have to do to reach each.

## Two later entries (2026-12-08)

Their list gained two entries on 2026-12-08 (no release; their HEAD d3b852b). Both were read again in both games'
DSUN.EXE, the same way as the rest. Both are real in both games, and neither is reached by anything the game or
the mod does, so both join [the bugs left
alone](../obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone) and nothing was patched.

| Their entry | Shattered Lands | Wake of the Ravager | Why it never matters |
|---|---|---|---|
| The huge memory move (their `sub_20B8F`, exe 15F8Fh) takes 2 from its 32-bit length and returns on a borrow, so a move of 1 byte does nothing; a picture's frame removal that has 1 byte to move leaves it | the move 15F8Fh, called by the frame list's append (53640h) and removal (5379Dh) | the move 184BFh, the removal 57E0Dh | The removal's one caller (72F1Ah; the sequel 7B70Dh) takes a picture's frames off its end down to the first, and the bytes it moves are the frames before the last. The smallest frame of any picture is 5 bytes: every BMP chunk of the game's files, and of the Loader's copies, was read (Shattered Lands 2,870 pictures in the mod's copy, the sequel 4,726; a move of 1 byte needs a frame of 1). |
| A shop opened with a thing that is not a creature (their `sub_7536B`, the inventory's opening, and `sub_8AE3A`, the cells' numbering at DS:9408h) gives the six trade cells their handler but never numbers them, so they keep the last shop's numbers (or 0, item 0) | the opening 6C1ABh: the creature test (type 2 at 360h:0C36h) at 6C435h numbers the cells (8347Ah, which first sets all six to FFFFh); any other thing only sets the merchant (DS:179Ch) to 9999 | the same at 7BC90h, the cells at DS:9B7Ah (cleared at 906E7h), the merchant DS:1A30h | Only a script's SHOP (command 24h, the handler 0A962h) opens the inventory with a thing (every other caller passes 9999). All of them were read: Shattered Lands' 8 (the mod's copy adds one, script 218's scroll seller) name objects 106, 107, 228, 233 and 234, all creatures (a 58-byte creature record), or the talk's other party (137,39); the sequel's 13 name objects 142, 153 and 323, creatures, the talk's other party, or a clone of a creature object (320 to 325) made just before the SHOP. |

Their other news that day: a note in their own options code that a key's "seen" mark shares its word with the
spell list's last (DS:9CDCh, the word of the action menu already open, above: nothing new for us), and a test
that runs their package as on a player's machine. The mod has the like: the start-up tests on the real files
(`tests/test_start_files.py`) and the Windows runner that plays both games through the Loader.

## What else they can give us

- **Their routine map** (`docs/source-map/map.csv`): every one of the 1,861 routines, with its place in DSUN.EXE.
  It is a finding aid for our own reading. We use the facts in it, never their code.
- **Their oracle method**: recorded inputs and results of the original's routines, replayed against the rewrite.
  Dark Sun Recompiled could check its relifts the same way.
- **Licences**: Enhanced is GPL-3.0 and Dark Sun Recompiled is MIT, so only facts go from theirs into Recompiled. The
  mod is GPL-3.0 too, but we write our own fixes all the same.

## Their entries by name

Their page was read again on 2026-11-29, after this report was written, and each entry set beside its name there
(the note carries the names). The page has a table of areas and counts (37 in all), then the entries by area, each
named by the C# routine that reproduces the bug, with its file and line and every coordinate of the original that
its comment names.

| Area | Their entries, in their order | Here |
|---|---|---|
| Content | `Remove` | never reached |
| Core/Audio | `SetVolumes`, `Start`, `FmPathOpen` | never reached (`Start` and `FmPathOpen` are one fault: the paths and their test) |
| Core/Characters | `RaisePsionicPoints` | already fixed |
| Core/Frontend | `DeleteSaved`, `Labelled`, `RedrawWindows`, `State` | already fixed; fixed at the user's word; left; never reached |
| Core/Scripting | `Menu`, `SetContext`, `ReadBytes` | never reached |
| Core/Text | `Format`, `Pad`, `Pad` | never reached |
| Core/World | `Rewrite`, `Work`, `AreaCollectors`, `Resolve`, `ToHitModifier`, `SpendMoves`, `CanHold`, `Walk`, `Open`, `CombatReactions`, `Redraw`, `Redraw`, `BeforeRemove`, `Reachable`, `static`, `VisibleBox`, `NearbyOthers`, `Check`, `AdjustBonus`, `Insert` | `Work`, `ToHitModifier`, `CombatReactions`, the two `Redraw` (one fault), `BeforeRemove` and `static` (the thri-kreen bite) fixed now; `Reachable` fixed at the user's word; `NearbyOthers` and `Check` already fixed; `Walk`, `Open` and `Insert` left; the rest never reached (`AreaCollectors` and `VisibleBox` are one routine) |
| Presentation | `DrawWrappedText`, `MenuPage` | never reached; fixed now |

What the second read corrected here: the sound entries' places (above), the script place 5749 (decimal, not
5749h), and the count of faults. Their `sub_...` names that come with no file offset, as we make them: `sub_5E2AD`
5379Dh, `sub_421F9` 375F9h, `sub_71419` 67E29h (it opens the roster's file), `sub_6362A` 5900Ah, `sub_636D2`
590B2h, `sub_5FFBC` 5567Ch, `sub_2443B` 1983Bh, `sub_7DFBA` 7586Ah, `sub_85A5A` 7D9BAh, `sub_82929` 7A539h.

## Thirty-one later entries (2026-12-10)

Their 0.9.3 (2026-12-08) and 0.9.4 (2026-12-09) builds took the list from 39 entries to 70 (HEAD cf9e3ce). 0.9.4 also
added a "Classic or Fixed" choice for new games, where Fixed corrects 46 of the original's bugs. The new entries were
set beside our own lists, and the ones we had no record of were read again in both games' DSUN.EXE. One of the 32
new names, `static` in the area collectors, is the old corner-swap entry under another name. That leaves 31.

**28 we had already found and fixed**, most of them through yuan-ti's notes, the Preserver Engine (OpenDS issue
#33) or our own plays. Each fix is in [GAME-BUGS.md](../obsidian-edition/GAME-BUGS.md), with its state in the sequel:

| Their entries | Ours in GAME-BUGS.md |
|---|---|
| `PsionicBonusPastTable` | a character's most PSP (the bonus tables too short) |
| `MaterialPenalty` | View Character's DAM line with a weak material |
| `UnusedSlot` | graphics disappearing in a busy area (the 300 picture slots) |
| `ShotsLeft` | an archer's pointer after a shot |
| `AmmunitionLimit` | an archer whose quiver runs dry |
| `ForgottenEffectOwner` | Share Strength (a maintained power on someone else) |
| `RightCancelCommits` | spells of several shots, cancelled after the first |
| `EquipsBeforeFirstRound` | the game's people's weapons and armour |
| `TrackAt` | a fight's music (not needed in the sequel: its music is the CD's) |
| `ShowsBlowCount`, `ShownBlows` | the DAM lines of a hasted or slowed character |
| `CountWeightAt` | random monsters (`monster_count`, 80CD8h; DEVELOPMENT-CONTENT.md) |
| `PurchaseCost`, `OfferShown` | a stack bought in a shop past 65,535; a stack sold in a shop |
| `Run` (attribute recalculation) | items that raise or lower an ability score |
| `SideRestoredOnEnd` | a berserk or confused party member |
| `PowerCondition` | the preserver's Dispel Magic (not needed in the sequel) |
| `AbsorbDiseaseAddsStrength` | Absorb Disease |
| `GateCountsArmorDown` | Armor |
| `MirrorImagesMayStop` | Mirror Image |
| `EnergyContainmentStops` | Energy Containment |
| `ScareSaveFlags`, `ScareDeniesSave` | Scare's save |
| `AskedSaveFlags` | Negative Plane Protection |
| `SavePasses` | "can't save" |
| `FearFlags` | Cloak of Bravery |
| `PoisonKills` | resting while poisoned |
| `CanUseSkills` | a New character's thief skills |

**1 we had already handled with a rule of our own.** `ArmorCorrodes` (acid on armour reads the special-power byte
where weapons read the plus) is the game's own number in [items against acid](../obsidian-edition/ITEMS.md#items-against-acid):
a worn piece with no power is lost at once, one with a power never. The mod's [items saving against
acid](../obsidian-edition/FEATURES.md#items-saving-against-acid) (always on, both games) gives each item AD&D's save
by material, or the game's number where that is easier. So a piece with a power stays safe with the mod. Enhanced's
Fixed mode makes armour save on its plus instead. Ours stays as it is.

**2 entries are new to us, and they are one bug.** `XorLine` and `XorPixel`: the game's exclusive-or drawing (the
line 166B5h and the point 16B58h, their `sub_212B5` and `sub_21758`; the sequel's 18BE5h and 19088h, the same code)
sets only the map mask to the point's plane before `xor es:[di],ah` (16967h, 16993h, 16B0Bh, 16B2Fh; the sequel's
18E97h, 18EC3h, 1903Bh, 1905Fh). It never sets the read map, so the byte read is plane 0's, the group's first pixel.
A point in columns 1 to 3 of a group of four becomes that pixel exclusive-ored with the colour, and drawing the same
line again does not erase it. The four-line box at 2E8E4h (its two calls at 2EB5Ah and 2ED6Bh) and two more calls
of the line (2EB07h, 2ED19h) use it. No such leftover has been seen in our plays or reported. A fix would need new
code in the VGA routines, so it joins [the bugs left
alone](../obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone) and nothing was patched.

Nothing new was found for the mod to fix: every bug on their new list that matters in play was fixed here before.
