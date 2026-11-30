# Both games' scripts: a second bug sweep (2026-11-29)

The second pass over the scripts of Shattered Lands (250, GPLDATA.GFF of the GOG release) and Wake of the
Ravager (350), read with the Loader's reader (`dsloader/gpl.py`), after
[the first sweep](ravager-script-bugs-2026-11-28.md) and [the walkthrough bugs](ravager-walkthrough-bugs-2026-11-28.md).
What those found is not repeated here. Two kinds of slip neither pass looked for were swept in both games,
and the owner's private walkthroughs (kibbitz's for Shattered Lands, the two for the sequel, including the
new pages on the keys, Tyr and the Sorrows) were read for what players report; nothing of them is quoted.

Branch `claude/script-bugs-round-two`. Fixes: `dsloader/ravscripts.py` (`CRAFT_CLOCKS`, `chest_disarm`,
`TEXT_FIXES`), `dsloader/ravobjects.py` (`REGION_MENDS`: the Sorrows' bags, with DSCLOG2's copies table) and
`dsloader/scriptfixes.py` (`TEXT_FIXES`). Tests: `test_ravager`'s `test_craft_clocks`, `test_chest_disarm`,
`test_sorrows_bags` and the decode tests over every fixed script, `test_scriptfixes` on Shattered Lands' file, and
`test_start_files` (both games' copies made). Seen in play: the Sorrows' bags. Not seen: the crafts are deep in
the sequel (the earth temple, after the mines), and no save of ours reaches them; the chests (below).

## Fixed

| # | Severity | Where | The bug | The fix |
|---|---|---|---|---|
| 1 | Medium | GPL 225 (Kell), 221 (Elovan), 197 (the hourly clock), 218 (a rest) | Kell's crystal sword (flag 443) and Elovan's drake-claw gloves (flag 444) each take 24 hours, kept in global numbers 60 and 70 and counted down each hour and by each rest. Those are the mines' own numbers: 60 is where the mine cart stands (GPL 81 sets it, 1 to 24; GPL 78 to 82 read it for the stations' menus) and 70 where the lift stands (GPL 96 sets it, 1 to 12; GPL 90 to 93 read it). A ride in the mines while a craft was under way set its hours to a station number (ready early, or up to a day late), and every hour of a craft moved the cart or the lift to another station than the one it stood at; a finished craft left them at 0, no station at all, for a party going back to the mines. The same slip as Xarax's potion clock (the walkthrough bugs' report). | Each craft's hours in a number no script uses: 161 for Kell, 162 for Elovan (the scripts use 0 to 150; the Loader 160 for Xarax, 198 and 199 for the Journal). 25 same-length edits. A game saved with a craft under way finds its new clock at 0, so that craft is ready at once. |
| 2 | Low | Text, both games | Misspellings the first pass's word list let through. | Wake of the Ravager, 19: bullette, "a cazy one", definately (3), donw, "mind flayes", handywork, hurredly, monve, pidgeons, shpere, stais and staris (stairs), tring, "without uyou help", Veilled (3). Shattered Lands, 7: Freindly, Everone, Petucl (Pehtucl), Veilled, three spellings of Teaquetzl (Teaqeatzl, Teaqetzl, Teaqueatzl) and "of out men". |
| 3 | Low | Under Tyr (the Sorrows), region 45h | Three of the bags lying about (map pixels 51,215, 505,1030 and 522,1488) are object 3229, the maze's "bag of money" that GPL 100 asks to be used with (-3206): an item named "Bag", worth nothing, that is neither a container nor coins. Every other bag in the region is a coin bag (910, 30 coins). | The Loader's copy of the region (`RGN0452.GFF`, `ravobjects.sorrows_bags`, opened in its place by DSCLOG2's copies table, bit 512) points the three at 910. The maze keeps its own 3229. Seen in play: the copy opened and the map's things are coin bags, no "Bag" (`playtest/logs/2026-11-29-ravager-sorrows-bags.md`). |
| 4 | Low | GPL 325 (the Sorrows' chests) at 58Bh | The chests' menu checks for a trap with find/remove traps (at 3EAh) but disarms it with **pick pockets** (skill 0). Shattered Lands' disarm (GPL 164 at 5BFh) and the sequel's grate (GPL 9) roll find/remove traps. | Skill 2, same length (`chest_disarm`). |
| 5 | Low | GPL 325 at 6B7h, 6C3h | A chest opens only for a character of strength 15 or more; anyone weaker reads "The lid remains firmly shut." and nothing more, so the thief who has just disarmed a chest finds it won't open, the walkthrough's chest that "can't be opened" after a disarm. The sequel's other tests of strength say why (GPL 313: "isn't quite strong enough"). | The rule kept; the line now ends "; it would take someone stronger to lift it." (a text fix). Not seen in play: a jump into the region left the view broken (the same log). |

## The sweeps

- **Global numbers written in two places of the story** (new): every number set by scripts more than 25 apart
  in the file (the scripts of a place sit together) was read. In the sequel, 60 and 70 above; the rest are
  scratch numbers (1 to 31, set and read within a script), the party's XP award (3), bit sets several scripts share on purpose (57: five scripts set its bits 1 to 16 and three test them; 92: a region's master script and its talk), or one thing's (49, Donno's flask, which GPL 51 empties as its contents are used). In Shattered Lands none: 35, which looks like a search's counter in
  GPL 86, is the villages' alliance count that script works out from the alliance flags; 18 and 20 are
  Balkazar's and the pens' Trustee's.
- **Global flags written in two places** (new): none a slip; the low flags shared across the story are scratch
  flags, and the others are one event's signal to another place (the mind flayers' 202, the tapestry's 182).
- **Typos**: every string through a larger word list (wamerican-large and wbritish-large). Left as written:
  the dialects ("lookin'", "Mebbe", "themuns", the miners' and gangs' talk), the yuan-ti's hisses, the run-together
  words of the sequel's GPL 75 victim, cries, the sequel's names and Dark Sun's words (avangion, kaisharga,
  mekillot), the first letters printed apart ("eady", "eems", "ired"), "antionism" (the word meant isn't sure),
  "reparte'" (written so on purpose) and "brittling" (meant).

## Shattered Lands: the flag pairs the first pass left

Its list of flags set and never read beside flags read and never set, each read now:

- **84 and 89** (GPL 12, GPL 16, GPL 18): 89 is the maze's first cursed prisoner's "met" flag, read by his talk
  (GPL 16 at 29h) and by the treasure question (GPL 12 at 473h, GPL 18 at 6D5h: any of 89, 90, 91); the other two
  prisoners set theirs (90 at 6C6h, 91 at BDCh) as they first speak, but his first talk sets nothing. Setting it
  there would send his next talk to "You said you would get me out of here!" and his attack, even while he
  follows the party, so where it was meant to be set isn't clear: left. 84 (GPL 12 at 90Dh, the Serpent's story)
  is read nowhere: a leftover.
- **237 and 238** (GPL 50, 51), **272 and 276** (GPL 62), **550 and 552** (GPL 143, 144), **587 and 588** (GPL 159,
  160), **688 and 689** (GPL 194, 195): in each pair one flag is tested and nothing sets it, the other set and
  nothing reads it, but the two are in different talks or scenes, so neither is plainly the other misnumbered; what
  was meant to set the read one is not in the scripts. The lines they hide (GPL 143's second greeting, "I'm
  sorry I'm still not looking very good"; GPL 194's "The queen's mages were asking about Prince Clikk-tunk! as
  well"; GPL 62's other answer at the desert's edge) are left as the game has them, as the sequel's are.

## The walkthroughs: what is not the scripts

- Shattered Lands' ability score items working while carried and the final battle's stages: already mended
  ([GAME-BUGS](../obsidian-edition/GAME-BUGS.md)) or left out on purpose ([the OpenDS cross-read](opends-cross-read-2026-11-16.md));
  the Wyrm Temple's magera appearing again and again and the Swiftbite chest: still untraced there (OpenDS wants
  a play capture); the lava domes' gems lost when several land on one square: not looked into.
- Wake of the Ravager's trapped chests in the Sorrows that won't open after a disarm: they are a script's after
  all (GPL 325, its use handler, which a first look missed): fixes 4 and 5 above. The rest of it reads right: the
  first use rolls whether the chest is trapped (about 8 in 10) and keeps the answer in the chest (its field 7: 1
  trapped, 10 found, 99 none or disarmed); a failed disarm sets the trap off 9 times in 10 (the script's random
  numbers run 0 to N); a trap set off leaves the chest trapped for the next time, and the chest then opens with
  one random item, against four for a chest opened safely. A skeleton's bones shifting into a wall: the
  walkthrough itself says the GOG release doesn't do it.
- The "Bag" item: fix 3 above.
- **Bloodletter** (the Sorrows' sword): its record has no power at all. The clue book
  says it makes its wielder easier to hit (4 points of armour class) while in use, and the Sorrows' books tell of
  its curse; the game has no item power for armour class, so it would be new code, and it makes the sword worse.
  The owner chose the curse (2026-11-29): DSCLOG2's CURSED_AC makes the AC of whoever holds it in a hand 4 worse,
  no worse than 10, at the AC function's end (PROBE_AC, with the kits' AC), which the inventory's AC and the
  attacks read alike. Seen in play: Ar'Anda's AC 4, 8 with it in a hand, 4 again without
  (`playtest/logs/2026-11-29-ravager-bloodletter-curse.md`). Test: `test_ravprotect`'s `CursedTests`.
