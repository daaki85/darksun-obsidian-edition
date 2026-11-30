# For Shattered Lands Enhanced: what we found on your list of the original's bugs (2026-11-29)

*Status: not posted, and whether it is sent is the owner's call ([how it would
go](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/community/README.md#for-shattered-lands-enhanced-2026-11-29)).
A draft for the makers of [Dark Sun Shattered Lands
Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)
(Arkana-Mechanika-Studios), about its `docs/ORIGINAL_BUGS.md` as its public export has it (one commit,
0.9.0), read 2026-11-29: every entry below is named as that page names it. Checked against GOG's
Shattered Lands 1.10, and GOG's Wake of the Ravager where the sequel is named. Facts and DSUN.EXE file
offsets only, in our own words, free to use. The links to our pages are whole addresses, so the text
can be posted as it stands. Our working, entry by entry: [the
report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/enhanced-kept-bugs-2026-11-29.md).*

Thank you for publishing the list. [The Obsidian Edition](https://github.com/daaki85/darksun-obsidian-edition)
is a mod that patches the original program, so a list of its bugs with their places is something we
could use at once, and this note is what we can give back. We took the list as leads only: each of its
37 entries was read again in DSUN.EXE and in the sequel's program, and every fix of ours is written
from the program. None of your code or text is used. The project is credited in our README, on our
page of the game's bugs, in the developers' acknowledgements and in the release notes.

Nothing here asks for a change in how your program plays, which keeps the original's bugs on purpose.
It is about the list: what we read at each entry's place, which entries nothing in the shipped game
reaches, three pairs that are one fault each, the file offsets of the routines the list names by
`sub_...` alone, and nine bugs of the program that the list does not have.

## 1. What became of the 37 entries

| What | Entries | Below |
|---|---|---|
| Fixed in the mod since, from your leads | 10 (nine bugs) | section 2 |
| Fixed in the mod before we saw the list | 4 | section 3 |
| Real, but nothing in the shipped game reaches them | 19 | section 4 |
| Real, and left alone for now | 4 | section 5 |

Each entry is named as the list names it, with its area, so that it can be found there. Every offset
is a file offset of DSUN.EXE, as your `exe 0x...` are; where the list gives a `sub_...` name alone,
section 8 has the file offset we make it. "The sequel" is Wake of the Ravager's DSUN.EXE: the same
engine a year later, so where SSI changed a routine it shows what was meant.

## 2. The nine we fixed from your leads, and what our reading adds

| Your entry | The bug and its place | What we read there | The sequel | How far checked |
|---|---|---|---|---|
| `CombatReactions` (Core/World) | **A free attack's two questions** (the walk's loop, 200B5h; the pushes at 20178h and 20193h) | After the blow the game asks whether the striker has actions left and whether the mover may walk on. It asks the routine that takes a creature's handle (590B2h, your `sub_636D2`), but hands it the combat records' indices (`[bp-0Ch]`, `[bp-0Eh]`); the handles are in DI and SI there. The two numbers differ for every foe in Pehtucl's ambush (an Arena Guard: thing 24, combat record 16). A free attack is rare: the mark that allows one (3931:0231h + the index) is set only when a creature the computer runs ends its turn beside someone with its attack unused (57F1Fh). | The same code (239E1h, 239FCh; its routine 5D7E7h) | Read only: no free attack fired in the fights we played |
| `Work` (Core/World) | **A creature sent to another** (the order, 2081Dh; the second read at 20846h) | Both words of the other's place are read from +669Fh, the Y; the X is +669Dh. The distance only decides whether a creature more than 18h squares away skips its turn's walk (20860h). | The same (2410Eh: +67C7h read where +67C5h is the X) | Read only |
| `Redraw`, both entries (Core/World; `QuickSpellPanel.cs` lines 90 and 123) | **The recent spells' panel** (the routine that redraws it, 55F4Fh; 560B3h to 560BDh) | To dim a psionic power the panel asks "may it be used" (the routine at 5CA10h) of the power's index. The routine that redraws the panel adds the icon's offset first (`add si,0BB8h` at 560B3h), so the `sub ax,8Ah` at 560BDh leaves the index B2Eh too high: BB8h has to come off there. The two other routines that ask get it right: the one that opens the panel (5567Ch, the `sub_5FFBC` your entry names: `sub ax,8Ah` at 558F4h, the icon's offset added after, at 55904h) and the one that takes a click on it (55A7Ch: 55B27h). | SSI mended it: the sequel asks before it adds the icon's offset (5A592h) | Read only |
| `MenuPage` (Presentation) | **A talk menu's paging** (DS:1F0Bh; a new menu at 7D4FFh) | The arrows move the paging count (7DC50h, in your `sub_85A5A`) and nothing sets it back: a new menu resets DS:1F0Ah and its first line (5502h) only. | The same fault in other code: its paging word DS:044Ch (moved at 88BC2h and 88C30h) is never set back, while the first line (6321h) is | Played in DOSBox: in the original, Kurzak's talk paged down once, left and opened again opens one line down |
| `ToHitModifier` (Core/World) | **A halfling's +1 with a sling or a thrown weapon** (the to-hit modifiers, 7C3E9h; 7C4DDh, 7C4F3h, 7C527h) | Three faults, any one of which stops it. It wants a distance over 1Ch, and a distance over 18h squares already ends the turn (57A6Dh). It asks the weapon finder (5900Ah, your `sub_6362A`) to search from index -1, which the finder takes as "none"; every other caller passes -2. And its thrown test is `test 0FFFFh`, true of any weapon. | The thrown test is right (`test 10h`); the distance and the search are as in Shattered Lands (85B2Bh, 85B41h) | Read; the weapon classes run in an emulated test |
| `BeforeRemove` (Core/World) | **Extra Hit Points renewing** (the effect's removal, 7872Fh; the reads at 7878Eh, 787A4h, 787BFh, 787CFh) | Its four reads take `[bp+8]`, the effect's number (45h), for the record's index. Both callers (7662Dh, 766EAh) hold the index in SI, which the routine saves at `[bp-0Eh]`. | SSI mended it: the routine is passed the index (82924h) | Read only |
| `static` (Core/World; `PowerEngine.Gates.cs` line 19) | **A thri-kreen's paralysing bite** (in a hit's retaliations, the routine from 7A539h; the race read at 7A6BAh to 7A6D5h, the test at 7A7A5h) | The attacker's race is read into `[bp-4]` only when it is not a monster (its creature's word +16h is 0), and nothing else in the routine writes that word. So for a monster the test reads what an earlier call left there: a monster may bite so by chance, and a monster thri-kreen may not. | SSI mended it: the sequel tests the race itself (8657Bh) | Emulated |
| `Reachable` (Core/World) | **A spell's area over creatures' squares** (laid out piece by piece from 7586Ah, your `sub_7DFBA`; the test at 7596Ch) | The test asks whether the walk map's answer (1983Bh, your `sub_2443B`) is 1, and its figure bit is 20h, so every square a creature stands on is left out. The spells that lay their area this way: Grease, Wall of Fog, Fog Cloud, Glitterdust, Stinking Cloud, Web, Rainbow Pattern, Solid Fog, Wall of Fire, Wall of Ice, Cloudkill, Wall of Force, Wall of Stone, Entangle, Dust Cloud, Produce Fire, Insect Plague, Quicksand. | The same (7EC06h, `cmp al,1`) | Played: one cast of Stinking Cloud looks the same either way (the cloud drawn, the saves rolled). The difference is in the squares the lasting pieces lie on, which we read and did not see |
| `Labelled` (Core/Frontend) | **A number's label** (651E7h; its end written at 65223h) | The label is copied to 3931:004Bh and its end written at 4Ah plus its length, over its last letter: View Character's "EXP:1234". The routine's one other caller passes an empty label. | The same (6CE37h) | Played in Shattered Lands |

## 3. The four we had already fixed

Each was read in the program before your list came out, so the list and our reading bear each other
out there.

| Your entry | The bug and its place | What we read there | The sequel |
|---|---|---|---|
| `RaisePsionicPoints` (Core/Characters) | **A character's most PSP** (the level-up check) | The WIS bonus is read through DS:11A0h, the creature on the creation screen, not from the character. | The same |
| `DeleteSaved` (Core/Frontend) | **The roster's DELETE** (54AC1h) | DELETE takes the row clicked alone, where ADD takes the row plus how far the list is scrolled, so with the list scrolled another character is deleted. The entry's second point holds too: with no chunk found the routine leaves by the jump at 54B66h, past the close of the file at 54BB5h. That one we have left alone. | The same (its code at 5917Bh). Played there: with 11 characters and the list scrolled, the character above the one chosen was deleted |
| `Check` (Core/World) | **A thief skill rolled for the whole party** (801BDh; the jump at 80201h) | The pick keeps the lower, unsigned, of a best that starts at 0. None is ever lower, so the first member rolls: `jna` where `jge` is meant. | The same (8C60Eh) |
| `NearbyOthers` (Core/World) | **Bless and Aid's "enemy beside"** (7B03Dh; the push at 7B086h) | The routine pushes the X (+669Dh) twice; its first push should be the Y (+669Fh). | The same (its routine 86638h, the push at 86687h). Played there with the fix: Bless left out the two party members in melee and blessed the other two |

## 4. The 19 entries that nothing in the shipped game reaches

Each is real in the code. Two of them say as much on the list (`State`, `ReadBytes`); for the others
we give the reason nothing reaches them, since a test of the running original cannot show these.

| Your entry | What it is, and its place | Why nothing reaches it |
|---|---|---|
| `AreaCollectors` and `VisibleBox` (Core/World) | The area rectangle's corners swapped wrongly (59969h) | One routine, as the list says, with one call (75C44h), which passes a creature's place minus and plus its width, so x1 is never past x2 |
| `State` (Core/Frontend) | A window list lookup given no window (2BEF6h) | It always answers 1; the code for its other answers is never reached |
| `ReadBytes` (Core/Scripting) | The script text decoder that shifts where it should rotate (C50Bh) | None of the installed scripts uses that encoding |
| `Menu` (Core/Scripting) | A menu with no line enabled, asked forever (B265h, CB5Bh) | Only by running the endgame talk out of story order |
| `SetContext` (Core/Scripting) | A script context's stubs recursing until 16 contexts overflow (A744h) | The same: only out of story order |
| `CanHold` (Core/World) | A GIVE to a handle past the item catalog (your GPL 62:5749) | The same |
| `Start` and `FmPathOpen` (Core/Audio) | The sound driver's three paths behind a test that nothing passes (37093h; the test at 371A9h, 373C7h and 374A1h) | Each path, for a sound of type 4, 6 or 7, asks whether one word is 0 and then whether the same word is 3. No sound in the game gets past that |
| `SetVolumes` (Core/Audio) | A balance sent as controller 7 (37793h; the `push 7` at 37842h) | The routine has one caller in the whole program (37463h), and it is inside the second of those paths, behind the same test |
| `AdjustBonus` (Core/World) | A skill check's item bonus with its two lists the wrong way round (80425h, 80530h) | The bonus is for item 2005 worn on the legs, and the game's data has no item 2005 |
| `Resolve` (Core/World) | An unarmed first blow's weapon type a leftover (58019h; `[bp-4]`, read at 58322h) | The leftover is the same every time (5Ch by your records, a heavy type), so an unarmed thief never backstabs: what AD&D's rule gives anyway |
| `Rewrite` (Core/World) | Renaming a creature's effects renames every owner above the old number (77336h) | Nothing calls it: no far call, near call or pointer in the program leads to it |
| `SpendMoves` (Core/World) | A combat step with no direction reads below its cost table (59106h) | The byte read is 0 for every combat handle below 256, so the step costs nothing, which is right |
| `Format`, and `Pad` twice (Core/Text) | The formatter: `%n`, a left-justified field's padding, a string's precision | No format string in either game's program has `%n`, a `-` flag or a precision on `%s` (they are plain `%d`, `%u`, `%s`, `%c` and the like; the fullest are `%10lu`, `%03d` and `%.2d`) |
| `Remove` (Content) | A picture's frame removal losing 1 from a size's low word (the routine at 5379Dh; the `sbb` at 539ABh) | Only for a size of 64 KiB plus 0 to 3 bytes, and no picture of the game's is that size |
| `DrawWrappedText` (Presentation) | Wrapped text whose last word is wider than a line (14F9Bh) | No word in the game's texts is that wide |

## 5. The four left alone

Real, and reachable in principle. We have not seen one matter in play, and a fix would need new code,
so they wait.

| Your entry | What it is, and its place | What we know |
|---|---|---|
| `Walk` (Core/World) | A use-with object's second key compared on the list's first node only (9720h) | It decides only which objects offer USE WITH; we have found no case where it shows |
| `RedrawWindows` (Core/Frontend) | The active window after a redraw is the bottom one (2C313h) | No case seen where it matters |
| `Open` (Core/World) | An action menu already open is not moved to the place asked (DS:9CDCh) | Cosmetic |
| `Insert` (Core/World) | The trigger pool full: a new trigger overwrites the node the walk stopped at (CD25h) | Only with the pool full, which we have never seen |

## 6. Three pairs that are one fault each

By our reading the 37 entries are 34 faults of the original:

- **`AreaCollectors` and `VisibleBox`** are one routine (59969h), as the list says.
- **`Start` and `FmPathOpen`** are the three paths and the test that shuts them: one fault, seen from
  both ends.
- **The two `Redraw` entries** are one fault, in the routine that redraws the panel. The list gives no
  place for that routine: it is at 55F4Fh in the file (the icon's offset added at 560B3h, the `sub
  ax,8Ah` at 560BDh), which should be `sub_6088F` in your numbering. The `sub_5FFBC` of the first
  entry, which asks for the power itself as the entry says, is 5567Ch.

## 7. Nine more of the original's bugs, none of them among the 37

In case they are of use for the list. All are in the program itself (the scripts' bugs are another
list), each has a place, and the ones marked "seen" were seen in the running original. What each does
in play is on [our page of the game's
bugs](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/GAME-BUGS.md);
every fix, with its offset, the bytes it expects and a comment on what the game does there, is in
`PATCHES` of
[`gamepatch.py`](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/dsloader/gamepatch.py).

- **The saving throw's last compare is unsigned** (the routine 79A71h; `cmp al,[bp-1]` / `jae` at
  79BBAh). The modifiers' -100 for "can't save" (Chaos, Cloudkill, Color Spray, Scare below 6th level)
  makes a negative total that reads as 156 and up, so those throws always save. Seen: Arena Guards
  "unable to save" against Cloudkill took half its damage.
- **Armor spends a charge wherever a spell or a blow lands on its wearer** (7A557h), as well as where
  damage is taken (79A3Eh).
- **A psionicist ending a maintained power** (5CEBDh) removes each of its effects by the psionicist and
  the effect's handle, not by the creature the effect is on. Share Strength stays on the one it was
  shared with, and another effect of the psionicist's goes. The loop also walks all 192 slots, not only
  the live ones (their count is at DS:1E24h).
- **The preserver's Dispel Magic** (spell 26) puts "No spell use" (effect 50) on all it catches: its
  record's effect byte at 422C9h. The cleric's Dispel Magic has none.
- **Cause Serious Wounds and Cause Critical Wounds** roll 2d9 and 3d9 (their records' dice at 42DACh
  and 42F8Ch), where the Cure spells heal 2d8+1 and 3d8+3.
- **An archer's pointer** shows "can't shoot" after a shot that kills, with shots left. The pointer's
  missile test (1D5AEh; the compare at 1D657h) wants an attack count of 0, where the attack routine
  (5883Ah) lets another go while the count is under 63h.
- **How many of a random monster come** (REQUEST 8, 80BE4h): the search leaves SI one past the slot it
  found, so the divide at 80CD8h takes the next slot's strength.
- **A rest kills the Poisoned** even after the free Neutralize Poison of a druid of 7th level or more.
  The members' effects are read (8075Dh) before the free cures are cast (809A2h), and the kill (80963h)
  goes by that copy. Seen.
- **The picture cache's 300 slots** (25FA6h) are given back only when a region loads. With all of them
  taken a new picture is not drawn: the sequel's "graphics disappear during play" is the same.

## 8. On reading the places

Your `exe 0x...` offsets are file offsets, the same as ours, which made the list quick to follow. A
`sub_...` name is a load address: in the root it is the file offset plus AC00h, and each overlay has a
shift of its own, so we reached those through the overlay stubs. For the names the list gives with no
file offset beside them, these are the offsets we make them, in case they save the next reader that
step:

| Your entry | The name | In the file |
|---|---|---|
| `Remove` | `sub_5E2AD` | 5379Dh |
| `Start` | `sub_421F9` | 375F9h |
| `DeleteSaved` | `sub_71419` | 67E29h |
| `ToHitModifier` | `sub_6362A` | 5900Ah |
| `CombatReactions` | `sub_636D2` | 590B2h |
| `Redraw` (the first) | `sub_5FFBC` | 5567Ch |
| `Reachable` | `sub_2443B`, `sub_7DFBA` | 1983Bh, 7586Ah |
| `MenuPage` | `sub_85A5A` | 7D9BAh |
| `static` | `sub_82929` | 7A539h |

Two small things on the page itself. One entry's name reads `static` (Core/World,
`PowerEngine.Gates.cs` line 19), which looks like the word before the name. And where our pages write
a far address such as 348h:4Bh, the first number is the one an overlay's code carries before it is
loaded: 348h is your segment 3931h.

Our pages for anything above: [the game's bugs,
fixed](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/GAME-BUGS.md)
(what each does in play), [how the fixes
work](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md),
and [the bugs we leave
alone](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone).
Corrections are welcome as an issue on our repository.
