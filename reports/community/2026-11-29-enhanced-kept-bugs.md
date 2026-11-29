# For Shattered Lands Enhanced: what we found on your list of the original's bugs (2026-11-29)

*Status: not posted, and whether it is sent is the owner's call. A draft for the makers of [Dark Sun
Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)
(Arkana-Mechanika-Studios), about its `docs/ORIGINAL_BUGS.md` as its public export has it (one commit,
0.9.0). Checked against GOG's Shattered Lands 1.10, and GOG's Wake of the Ravager where the sequel is
named. Facts and DSUN.EXE file offsets only, in our own words, free to use. Our working, entry by
entry: [the
report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/enhanced-kept-bugs-2026-11-29.md).
**Before it is sent:** the list could not be read again on the day this was written (GitHub limited
the fetch), so its entries are named here by their places and in our words. Set each beside the list's
own heading first (section 6 most of all). The links to our pages are whole addresses, so the text can
be posted as it stands.*

Thank you for publishing the list. [The Obsidian Edition](https://github.com/daaki85/darksun-obsidian-edition)
is a mod that patches the original program, so a list of its bugs with their places is something we
could use at once, and this note is what we can give back. We took the list as leads only: each of its
37 entries was read again in DSUN.EXE and in the sequel's program, and every fix of ours is written
from the program. None of your code or text is used. The project is credited in our README, on our
page of the game's bugs, in the developers' acknowledgements and in the release notes.

## 1. What became of the 37 entries

| What | Entries | Below |
|---|---|---|
| Fixed in the mod since, from your leads | 10 (nine bugs) | section 2 |
| Fixed in the mod before we saw the list | 4 | section 3 |
| Real, but nothing in the shipped game reaches them | 19 | section 4 |
| Real, and left alone for now | 4 | section 5 |

Every offset below is a file offset of DSUN.EXE, as your `exe 0x...` are. "The sequel" is Wake of the
Ravager's DSUN.EXE: the same engine a year later, so where SSI changed a routine it shows what was
meant.

## 2. The nine we fixed from your leads, and what our reading adds

| The bug and its place | What we read there | The sequel | How far checked |
|---|---|---|---|
| **A free attack's two questions** (the walk's loop, 200B5h; the pushes at 20178h and 20193h) | After the blow the game asks whether the striker has actions left and whether the mover may walk on. It asks the routine that takes a creature's handle (590B2h), but hands it the combat records' indices (`[bp-0Ch]`, `[bp-0Eh]`); the handles are in DI and SI there. The two numbers differ for every foe in Pehtucl's ambush (an Arena Guard: thing 24, combat record 16). A free attack is rare: the mark that allows one (348h:231h + the index) is set only when a creature the computer runs ends its turn beside someone with its attack unused (57F1Fh). | The same code (239E1h, 239FCh; its routine 5D7E7h) | Read only: no free attack fired in the fights we played |
| **A creature sent to another** (the order, 2081Dh; the second read at 20846h) | Both words of the other's place are read from +669Fh, the Y; the X is +669Dh. The distance only decides whether a creature more than 18h squares away skips its turn's walk (20860h). | The same (2410Eh: +67C7h read where +67C5h is the X) | Read only |
| **The recent spells' panel** (55F4Fh; 560BEh) | It dims a psionic power by asking "may it be used" (4F8h:2Ah) of the power with its icon's offset still in it: `sub ax,8Ah` where BB8h has to come off. | SSI mended it: the sequel asks before it adds the icon's offset (5A592h) | Read only |
| **A talk menu's paging** (DS:1F0Bh; a new menu at 7D4FFh) | The arrows move the paging count (7DC50h) and nothing sets it back: a new menu resets DS:1F0Ah and its first line (5502h) only. | The same fault in other code: its paging word DS:044Ch (moved at 88BC2h and 88C30h) is never set back, while the first line (6321h) is | Played in DOSBox: in the original, Kurzak's talk paged down once, left and opened again opens one line down |
| **A halfling's +1 with a sling or a thrown weapon** (the to-hit modifiers, 7C3E9h; 7C4DDh, 7C4F3h, 7C527h) | Three faults, any one of which stops it. It wants a distance over 1Ch, and a distance over 18h squares already ends the turn (57A6Dh). It asks the weapon finder (5900Ah) to search from index -1, which the finder takes as "none"; every other caller passes -2. And its thrown test is `test 0FFFFh`, true of any weapon. | The thrown test is right (`test 10h`); the distance and the search are as in Shattered Lands (85B2Bh, 85B41h) | Read; the weapon classes run in an emulated test |
| **Extra Hit Points renewing** (the effect's removal, 7872Fh; the reads at 7878Eh, 787A4h, 787BFh, 787CFh) | Its four reads take `[bp+8]`, the effect's number (45h), for the record's index. Both callers (7662Dh, 766EAh) hold the index in SI, which the routine saves at `[bp-0Eh]`. | SSI mended it: the routine is passed the index (82924h) | Read only |
| **A thri-kreen's paralysing bite** (a hit's retaliations, 7A6BAh; the test at 7A7A5h) | The attacker's race is read into `[bp-4]` only when it is not a monster (its creature's word +16h is 0), so for a monster the test reads a stale word: a monster may bite so by chance, and a monster thri-kreen may not. | SSI mended it: the sequel tests the race itself (8657Bh) | Emulated |
| **A spell's area over creatures' squares** (laid out piece by piece from 7586Ah; the test at 7596Ch) | The test asks whether the walk map's answer (1983Bh) is 1, and its figure bit is 20h, so every square a creature stands on is left out. The spells that lay their area this way: Grease, Wall of Fog, Fog Cloud, Glitterdust, Stinking Cloud, Web, Rainbow Pattern, Solid Fog, Wall of Fire, Wall of Ice, Cloudkill, Wall of Force, Wall of Stone, Entangle, Dust Cloud, Produce Fire, Insect Plague, Quicksand. | The same (7EC06h, `cmp al,1`) | Played: one cast of Stinking Cloud looks the same either way (the cloud drawn, the saves rolled). The difference is in the squares the lasting pieces lie on, which we read and did not see |
| **A number's label** (651E7h; its end written at 65223h) | The label is copied to 348h:4Bh and its end written at 4Ah plus its length, over its last letter: View Character's "EXP:1234". The routine's one other caller passes an empty label. | The same (6CE37h) | Played in Shattered Lands |

## 3. The four we had already fixed

The roster's DELETE we had found ourselves. The other three had come to us from
[yuan-ti](https://github.com/CalvinRodo/yuan-ti)'s notes and were checked in the program, so your list
and theirs bear each other out there.

| The bug and its place | What we read there | The sequel |
|---|---|---|
| **A character's most PSP** (the level-up check) | The WIS bonus is read through DS:11A0h, the creature on the creation screen, not from the character. We would add that the bonus tables stop short of the top scores: INT 22 gives nothing, INT 23 to 25 give 20 to 24 too many, WIS 23 to 25 give none and CON 23 to 25 give 0 to 2. | The same |
| **The roster's DELETE** (54AC1h) | DELETE takes the row clicked alone, where ADD takes the row plus how far the list is scrolled, so with the list scrolled another character is deleted. | The same (its code at 5917Bh). Played there: with 11 characters and the list scrolled, the character above the one chosen was deleted |
| **A thief skill rolled for the whole party** (801BDh; the jump at 80201h) | The pick keeps the lower, unsigned, of a best that starts at 0. None is ever lower, so the first member rolls: `jna` where `jge` is meant. | The same (8C60Eh) |
| **Bless and Aid's "enemy beside"** (7B03Dh; the push at 7B086h) | The routine pushes the X (+669Dh) twice; its first push should be the Y (+669Fh). | The same (its routine 86638h, the push at 86687h). Played there with the fix: Bless left out the two party members in melee and blessed the other two |

## 4. The 19 entries that nothing in the shipped game reaches

Each is real in the code. We give the reason nothing reaches it, since a test of the running original
cannot show these.

| The entry, by its place | Why nothing reaches it |
|---|---|
| The area rectangle's corners swapped wrongly (59969h), and the `VisibleBox` entry | One routine with one call (75C44h), which passes a creature's place minus and plus its width, so x1 is never past x2 |
| A window list lookup given no window (2BEF6h) | It always answers 1; the code for its other answers is never reached |
| The script text decoder that shifts where it should rotate (C50Bh) | None of the installed scripts uses that encoding |
| A menu with no line enabled, asked forever (B265h, CB5Bh) | Only by running the endgame talk out of story order |
| A script context's stubs recursing until 16 contexts overflow (A744h) | The same: only out of story order |
| A GIVE to a handle past the item catalog (GPL 62, 5749h) | The same |
| The sound driver's voice and sequence paths (two entries; 37093h, 37793h), and a voice's balance sent as controller 7 | A test that no device type passes stands before them, so no sound in the game takes them |
| A skill check's item bonus with its two lists the wrong way round (80425h, 80530h) | The bonus is for item 2005 worn on the legs, and the game's data has no item 2005 |
| An unarmed first blow's weapon type a leftover (58019h; `[bp-4]`, read at 58322h) | The leftover is 5Ch every time, a heavy type, so an unarmed thief never backstabs: what AD&D's rule gives anyway |
| Renaming a creature's effects renames every owner above the old number (77336h) | Nothing calls it: its one way in (598h:CFh) has no caller |
| A combat step with no direction reads below its cost table (59106h) | The byte read is 0 for every combat handle below 256, so the step costs nothing, which is right |
| The formatter: `%n`, a left-justified field's padding, a string's precision (three entries) | No format string in either game's program has `%n`, a `-` flag or a precision on `%s` (they are plain `%d`, `%u`, `%s`, `%c` and the like; the fullest are `%10lu`, `%03d` and `%.2d`) |
| A picture's frame removal losing 1 from a size's low word (your `sub_5E2AD`) | Only for a size of 64 KiB plus 0 to 3 bytes, and no picture of the game's is that size |
| Wrapped text whose last word is wider than a line (14F9Bh) | No word in the game's texts is that wide |

## 5. The four left alone

Real, and reachable in principle. We have not seen one matter in play, and a fix would need new code,
so they wait.

| The entry, by its place | What we know |
|---|---|
| A use-with object's second key compared on the list's first node only (9720h) | It decides only which objects offer USE WITH; we have found no case where it shows |
| The active window after a redraw is the bottom one (2C313h) | No case seen where it matters |
| An action menu already open is not moved to the place asked (DS:9CDCh) | Cosmetic |
| The trigger pool full: a new trigger overwrites the node the walk stopped at (CD25h) | Only with the pool full, which we have never seen |

## 6. Two pairs of entries that came to one place each

By our reading, two of the entries are about the recent spells' panel and both come to the one
instruction at 560BEh, and the rectangle's entry and the `VisibleBox` entry are one routine (59969h)
with one call. If either pair is meant as two separate faults, we found only one of them, and would
like to know the other.

## 7. More of the original's bugs, none of them among the 37

In case they are of use for the list. All are in the program itself (the scripts' bugs are another
list), each has a place, and the ones marked "seen" were seen in the running original. Where one came
to us from yuan-ti's notes it says so; each was read in the program. What each does in play is on [our
page of the game's bugs](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/GAME-BUGS.md); every fix, with its offset, the bytes it
expects and a comment on what the game does there, is in `PATCHES` of
[`gamepatch.py`](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/dsloader/gamepatch.py).

- **The saving throw's last compare is unsigned** (the routine 79A71h; `cmp al,[bp-1]` / `jae` at
  79BBAh). The modifiers' -100 for "can't save" (Chaos, Cloudkill, Color Spray, Scare below 6th level)
  makes a negative total that reads as 156 and up, so those throws always save. Seen: Arena Guards
  "unable to save" against Cloudkill took half its damage.
- **Scare allows no save.** Its record's save byte (4222Fh) is A0h, the "a save is allowed" bit clear,
  so the throw fails at its first test and the level rule and the race test behind it never run. That
  race test asks for a priest whose race is 3 and is 4 (79FEAh). Seen: no save rolled. (From yuan-ti's
  notes.)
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
- **Absorb Disease** (power 147) runs on into Strength's handler (79446h into 79470h), so the
  psionicist gains 1d6 STR. (From yuan-ti's notes.)
- **Cloak of Bravery's +4 against fear** asks for a flag in the spell's record (100h of its +11h word;
  the test at 7B140h) that no spell has. (From yuan-ti's notes.)
- **Negative Plane Protection** saves as against Vampiric Touch, which allows no save, so it stops
  nothing (7A7E9h). (From yuan-ti's notes.)
- **An archer's pointer** shows "can't shoot" after a shot that kills, with shots left. The pointer's
  missile test (1D5AEh; the compare at 1D657h) wants an attack count of 0, where the attack routine
  (5883Ah) lets another go while the count is under 63h.
- **How many of a random monster come** (REQUEST 8, 80BE4h): the search leaves SI one past the slot it
  found, so the divide at 80CD8h takes the next slot's strength.
- **A rest kills the Poisoned** even after the free Neutralize Poison of a druid of 7th level or more.
  The members' effects are read (8075Dh) before the free cures are cast (809A2h), and the kill (80963h)
  goes by that copy. Seen.
- **A fight's music level** is read with the creature's word index where the levels are bytes
  (`shl bx,1` at 62FC0h), so any creature but the region's first gets another's level. (From yuan-ti's
  notes.)
- **The picture cache's 300 slots** (25FA6h) are given back only when a region loads. With all of them
  taken a new picture is not drawn: the sequel's "graphics disappear during play" is the same.

## 8. On reading the places

Your `exe 0x...` offsets are file offsets, the same as ours, which made the list quick to follow. An
entry that gives only a `sub_...` name took longer: that is a load address, which depends on the
overlay, and we reached it through the overlay stubs. A file offset beside each name would save the
next reader that step.

Our pages for anything above: [the game's bugs, fixed](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/GAME-BUGS.md) (what each
does in play), [how the fixes work](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md), and [the bugs we
leave alone](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone). Corrections
are welcome as an issue on our repository.
