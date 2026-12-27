# A made character's numbers, both games, 2026-12-27

Dark Sun Recompiled in the wide view, two programs side by side with the same clicks: 3.0.1 as it stood, and one built from the branch
`claude/sheet-fight-numbers` in both repositories. The finds are the character creation playtest's.

## Played

| Test | Before | After |
|---|---|---|
| Shattered Lands, human gladiator on the creation screen | EXP: 4000 (9000) | EXP: 4500 (9000) |
| Shattered Lands, Arena Champion with its shield, View Character's DAM and the inventory's | the kit's +1 left out | the attack's damage |
| A new psionicist made a cleric by DUAL, both games: the other four saves | the old class's (Wake RSW 13, PP 9, BW 15, SP 14) | a 1st-level cleric's (14, 13, 16, 15); the hit points stay |
| The same in Shattered Lands, View Character's AC | 5, where the inventory has 4 | 4 in both |
| That cleric an Elementalist with WIS 18 or 20, 1st-level slots | 3 | 4 |
| Domination on the USE screen | 0 PSP | 3 (a Titan Mind in Wake 5, its telepathy 2 dearer) |
| Bless in a fight | "6 from the dice; dice 6d1", said four times | "lasts 6 rounds (at any caster level)", once |
| Project Force | the roll, 1, and 4 taken | the roll, "plus the target's AC", and what was taken |
| Wake, a new Twin-blade | bone arms and legs, the second sword 2 worse (T10 and T12) | leather, both swords the same (T11 and T11) |
| Wake, a new psionicist's or ranger's bow | "+1 Arrow 0.5x1D6+1" | "Bow 3x1D8" (the ranger's) |
| Wake, a Titan Mind at a rest at the Harbinger's Roost | Cell Adjustment 5 PSP each (the playtest's) | 3 each, 20 of them |
| Wake, a bow in a save that stands behind its arrows (made so by a memory edit) | "+1 Arrow 1D6+1/1D6+1 0.5" | "Bow 1D8/1D8 2" as soon as the Loader sees it, on the map |
| A rest with hit points above the most (Aid's; set by a memory edit), both games | they stayed for good (the playtest's Aid, 20/17) | "the 146 HP above the maximum are gone, now 54/54 HP"; the others heal as before |
| Both games, the expanded combat log | the foes under it can't be pointed at; another foe's chance shown | they can, and the chance is the foe's under the pointer |

## Not played

- A multiclass ranger's XP, and the damage lines of a Battle Dancer, a Wilderness Avenger and Wild Fighting: read from the
  code and in the unit tests (`tests/test_line_kits.py`).
- Cell Adjustment at a rest in Shattered Lands, and the Arena Champion's damage line in Wake: the same rule in both helpers, unit tests.
- A saved bow behind its arrows in Shattered Lands: the same pass there, unit test.

## Learned

- The wide creation screen by hand: it needs `DS_WIDE_CREATION` (the Loader's `creationinfo.write`) before the program starts, and
  `PT_WIDE_SHEETS=1` for the kits' list and the inventory's numbers.
- A made party in Wake reaches the Harbinger's Roost without the walk: win the first fight, `startat.py --rav 0x32 109 87`, two
  right-clicks for the look pointer, Reyhan's 1, 3, 4, then `startat.py --rav 0x32 122 86` and the look on the ring.
- An older program needs the image of the mod it was lifted from: `tools/build_image.py` with that mod's folder and `--out` a folder
  of its own, given with `DSUN_BUILD`.
- The whole test suite with a display: `.github/scripts/run_tests.py`, a process a file. Under one long pytest run two area tests opened
  the Loader's own message windows and waited for a click.

## The new log lines against the writing guide

Bless's length, Project Force's sum, the Twin-blade's leather and the rest's lost hit points are lines of the log, nobody's talk. Read
against all 21 checks: 1 to 3, 5, 6, 8, 9, 11, 12, 14 to 18 and 20 pass (5: "armour" as the log and the inventory spell it already); 4, 7,
10, 13, 19 and 21 are about speakers, replies and lore, and there are none.

## Second round: the crossing into Wake, and another portrait's menu

In Dark Sun Recompiled, 1920x1080, the party of `temple-saved` (one copy with Finster set Dead in the save's own record) and that of `fountain-user`
taken into a fresh roster by `ravtransfer.transfer`.

| What | Seen |
|---|---|
| Three parties in one roster, places 24 to 35, a fourth refused before the question | ADD lists all sixteen |
| A dead member | VIEW CHARACTER says -10/53 Dead (it said Animated) |
| EDIT NAME on Lex before START GAME | "Rex brings 39 ceramic pieces", the purse 285 with Finster's 246, and the story; the third party's Finster brought his own share |
| The scale legs in the inventory | BONE SCALE ARMOR (it said RING ARMOR) |
| A right-click on another portrait in the inventory, both games | the sheet's birthday, class, kit and damage stay the shown member's |
| A sword put in the chest's place of `ravager-fayina`'s Gerakis (a memory edit, not saved) | it hides the armour, as in the find; the Loader puts it in the backpack |
| Terrannus (human cleric 7, scores set to 18) made preserver by DUAL in Wake | CHOOSE A SPELL four times, the picked ones gone from the list; EXIT at the fourth, then EXIT: Grease given for it, the last of the game's own four not known yet. Known bits 0, 2, 7 and 10 |
| Ar'Anda's dagger moved to the backpack's first cell, still in the list of held things (a memory edit: what the game does with a new thief's spare dagger) | WEAPONS lists it (Dagger 1D4+3); a second after the Loader's pass it is gone from the list, the dagger where it lay |
| VIEW CHARACTER, STR set to 1 (Ar'Anda's Shadowseeker in Wake, Gerakis's long sword in Shattered Lands) | "DAM: 1x1D8-3", "DAM: 1.5x1D8-3"; Terrannus's still "1x1D8+8" |
| Terrannus's saves after the DUAL, the Loader attached, and attached again | a 1st-level preserver's both times |

**Found on the way**: with the Loader attached, Terrannus's saves after the DUAL went from a 1st-level preserver's (14/11/13/15/12) back to the 7th-level
cleric's (7/11/10/13/12): `savemend.py` works a loaded party's saves out as the game's routine did before `dual_saves_sleep`. It now leaves out a class that
sleeps, and so does SAVE_BASE where both classes are of the rogues' group (a psionicist made a thief). Both helpers change.

**Learned**: EDIT NAME on the title menu's board doesn't write the roster (the CHAR keeps the old name): only the creature's number (+6) ties a member to its
place. With the menu of another portrait the game sets the inventory's member (Wake 3F11h:B44h) some 20 ms before the menu's window is in the list, and prints
that member's damage lines at once. After START GAME the black picture with the orb stays up for a minute or more before the keys count.

The leftover files of a play in the test folders fail tests that have nothing to do with it: `DARKRUN.GFF` in `inst` (test_codex_995, test_grey_isles when it is
taken away during the run) and `RAVITEMS.GFF` in `rav`, which `ravtransfer.transfer` writes (test_ravager's test_copy_made). Take them away before the suite.

**Left**: Tab's number before a backstab counts the target's AC as the Loader reads it; what the helper adds (a cloak, a kit) is known only after the first attack
on that foe, so the first number can be one off (`game.attack_ac`'s note).

The new lines of this round (the Loader's transfer windows and its report, "X's Longsword is put away in the backpack (it lay over the armor)", "Terrannus is now
a 1st level Preserver") against the 21 checks: 1 to 3, 5, 6, 8, 9, 11, 12, 14 to 18 and 20 pass; 4, 7, 10, 13, 19 and 21 are about speakers, replies and lore, and
there are none.

## Third round

- **"Stack overflow!" (Wake)**: SAVE and LOAD share the ADD list's scroll; after a scrolled ADD list the save list began past its
  end. Mended by `roster_scroll`, seen before and after. Shattered Lands opens SAVE whole after a scrolled ADD list.
- **A new preserver's memory**: with `cr_done_board` nothing more is kept. Wake in play 44 to 43 blocks, main menu 132 before and
  after; Shattered Lands in play 49 to 41 blocks, main menu 137 before and after.
- **STORE and RECALL under ADD**: they do nothing there in either game at the main menu, and CHARSAVE.GFF stays the same.
- **Starting weapons**: Wake: Mind Warrior short sword +1, water Crusader axe +1 (its picture shows), fire Seeker long sword +1.
  Shattered Lands: Crusader bone mace, Mind Warrior bone short sword. Its Seeker wasn't played.
- Start-up tests 7 passed on 01f03928d. The whole suite has not run since the join.

### The turn that stops taking orders after a free attack: NOT found (paused 14:15Z)

- Not reproduced in about 70 free attacks on the party in Wake (the finder's save SAVQ09, most forced by a script). Not tried
  in Shattered Lands.
- Seen each time: the blow falls with the mover at rest between two steps, the order (3F49h:8A3h + 13h a slot, type 13h) stays,
  and the walk goes on.
- Ruled out by a test: the view moved away from the walker (the game brings it back).
- Best guess, unproven: 1FD6Bh leaves early while the current thing's flag 20h (a step under way, DS:67BBh + 25h a slot) is set,
  so neither a step nor the next turn is taken, though GUARD and END TURN are heard. That fits every symptom. What would leave the
  flag set is not known. Setting it by hand (to 38h, then 39h) ran the walk into bad values and a black screen, so that test says nothing.
- Next: on the next stuck turn read that flag, the order, 3F49h:373h-374h + 1Ch a slot, and the turn flags (3C4Fh:1D8h).

## Fourth round

### The turn that stops taking orders: found and mended (both games)

- **Cause.** The main loop moves the figures' steps on only with the walk arrow up (Wake: pointer mode DS:1440h = 1, the tick's argument at
  2034Ah; Shattered Lands: DS:11B8h, 1CBC4h), but in a fight it starts a walk's next step whatever the pointer is. A right-click in the middle
  of a step froze the member there, and a member in a step (flag 20h) takes no order. Free attacks and clouds had nothing to do with it: they
  make the walk longer. The finder's memory dumps showed it: mode 4 while stuck.
- **To repeat it**: order a walk in a fight, right-click as the first step begins. Stuck at the first try in both games on the old build.
- **Mended** (`walk_goes_on`): Wake five walks of five finished, Shattered Lands one of one. Outside a fight nobody begins a new step while the
  eye or the sword is up (slave pens, a guard on his round, 8 s each; Wake 12 s each).

### An Animated member (Wake)

- Set by memory on SAVQ09's party (status 5, -10 hit points): no turn in a round, left standing as the others walk, moved along by a change of
  area; Cure Serious Wounds gave 12 points and left them Animated; Raise Dead said "Cannot raise" and spent the slot. The same member set to
  Dead (7) was raised.
- Neither program writes the status outside the creation screen's picker, and no script of Wake's writes a creature's status field.
- **Mended** (`ravtransfer.dead_again`): a save made with the member Animated, loaded with the new Loader: Dead, and the log's line.
- The log's line, "Dag came from Shattered Lands dead, but was listed as Animated. Dag's status is Dead now, so Raise Dead works.", against the 21
  checks: 1 to 3, 5, 6, 8, 9, 11, 12, 14 to 18 and 20 pass; 4, 7, 10, 13, 19 and 21 are about speakers, replies and lore.

## Fifth round

The scripts of both games reckon an expression left to right, brackets first, with no order of operators: `clock > last + 20` is
`(clock > last) + 20`, always true; `near < 8 or far < 8` is `((near < 8) or far) < 8`. A command's own argument is an expression too, so a
distance (op 80h) that is compared must stand in brackets, or the comparison goes into its last argument.

### Alhena's test at the snakes' nest (Wake)

- Save beyond-tyr/alhena-stuck; talk, 2, 2, 2, Yes. Before: "Get over here!" nine times in a row, a key each, no end. After: once, the party walks
  to her, "We're here. Step forward and ring the bell.", the bell's page, its green button, and the fight with the snakes begins.

### The Wand of Metal Detection (Shattered Lands)

- Slave pens, wand by `giveobj.py 0 30120`, gold (1387) put by `startat.py --run` with command 25h. Before: "does not point to anything" at 7, 4 and
  3 squares. In the wand's script 38 is the user, 39 the wand (place 0, 0), 40 what the last distance found; a distance of a thing to itself is 999.
- After: gold four squares west, "pointing to the west"; steel (1014) five south and one east, "pointing to the south".

### Alt on people kept as items

- Wake, region 39h: Kimindi at 7,34 and Slobogan at 47,3 ringed and named. Shattered Lands, slave pens: the Trustee on the rack, put on the map.
- Their own item names are "Voicetube" (all of Wake's) and none, or "Helm".

### The miner in The Gaunt (Wake, 26,69)

- First talk free. Second: 7,000 to 6,970. The pick failed (3 or less needed): the curse, nothing back. With the script's test of the roll turned
  round in the running copy, for a sure success: "Ulf recovers 30 from the unsuspecting miner", and 7,000 again.

### Looked at and left

- GPL 216's man has a talk by the kitchen ("Come to get some food, have you?") no party can reach: his test is wrong, but no script puts him there.
- Alhena's jann guards attack her in her challenge, in the original too: they stay on side 4 as she becomes an enemy (side 7).
- SL GPL 66 6Dh, 110 1h, 137 F4Ch, 207 424h and Wake GPL 64 53h and 73h have the same slip of brackets. What a player would see is not known.
