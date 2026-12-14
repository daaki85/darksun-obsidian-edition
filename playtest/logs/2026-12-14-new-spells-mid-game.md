# The New spells box ticked in play, in both games (2026-12-14)

**Under test**: a lead of the audit of 2026-12-13 (`reports/audit-2026-12-13-round-two.md`, "Left for
Daaki", item 2), expected from the disassembly and not seen until now: Wake of the Ravager started with
the Options tab's New spells box unticked, the box then ticked in play. The helper's rule followed the
box at once, but the copy of the game's files, made as the game starts, has no record, icon or text for
the new spells. Daaki's decision of 14 December: play it, and if it is real, guard it, in both games.
Then the guard (branch `claude/new-spells-next-start`): the same steps again, and the next start.

**Builds**: the mod at `obsidian-edition` after its pull request 804 (dc4831ab): part 1 on that code as it
is, parts 2 and 3 with the branch's guard, part 4 (Shattered Lands, which the branch does not change) the
same either way. DOSBox 0.74-3 (apt's) with GOG's configuration, as the kit starts it. Both games' files
are the kit's (`$WORK/inst`, and a copy of `$WORK/rav` as `$WORK/ravNS` so the shared folder's roster and
saves stay as they were). The Loader's window is the real one (`python3.12 -m dsloader view --pid PID` on a
display of its own, 1280x1024), and the box is ticked by a click in it, so the rule reaches the game by the
window's own code. Every edit is in memory and nothing was saved (`autosave` and `quick_save` off in
`settings.json`). Times are UTC.

**Result**: the lead is real in Wake of the Ravager. With the rule on over a copy without the new spells,
the USE screen lists a slot for each new spell its member knows, with no picture; the slot's name is a
stray character read from the interrupt table, its description says UNKNOWN, and it can be picked up and
aimed, which answered OUT OF RANGE, NO TARGET or YOU WERE HIT. Nothing was cast, nothing crashed and
nothing froze here; the numbers such a slot reads are the first bytes of memory, which depend on where the
program is loaded, so another machine or emulator can read other numbers. With the guard the same steps
change nothing in the game, and after the next start with the box ticked the new spells are listed with
their icons, names and descriptions and one was cast. Unticking in play still takes the new spells off the
lists at once. Shattered Lands has no such hole: the same steps there list the new spells at once, with
icons, names and descriptions, and one was cast.

## 1. Wake of the Ravager before the guard (00:31 to 00:50)

**The start, with the box unticked.** `settings.json` with `"new_spells": false`, then
`RAV_SETTINGS=1 RAV_STDOUT=1 sh ravload.sh ravager-after-ambush $WORK/ravNS` (00:31:16 to 00:32:06; DOSBox
pid 1013). `RAV_SETTINGS=1` is new in the kit: the copies are made with the Loader's saved switches, as the
Loader's own start makes them, and it says what they leave out: "new_spells, priest6_spheres, ww_draw,
ww_gate, ww_setup". The copy of the game's resources (`dos/RESOURC2.GFF`, 8,061,042 bytes) has no DATA 320
to 336, no ICON 21320 and up, no SPIN 321 and up; a copy made with the box ticked has them (8,078,970
bytes). The window attached at 00:32:35; DSCLOG2's rules word (`helpervars.py rules`) is 64453 (FBC5h: the
new spells' bit, 20h, clear).

**A party that knows them.** Ar'anda (Preserver 6 / Psionicist 6 / Thief 7), the leader, was given the six
new wizard spells' sheet bits, as a wizard who learnt them in an earlier game has them
([`2026-12-14-new-spells-sheet.py`](files/2026-12-14-new-spells-sheet.py) `teach 0 0xF8 0x80`, 00:35:25).
With the rule off her 1st-level page is her own four spells (the picture's left half).

**The box ticked in play** (00:36:13, a click on the box in the window's Options tab): `settings.json`
says true and the rules word is 64485 (FBE5h) at once.

![The wizard's 1st-level page before and after the box was ticked, with the Options tab's box](files/2026-12-14-new-spells-rav-before-guard-wizard.png)

- U (00:36:24): her four spells have moved down to the second row. The first row is five slots with no
  picture, one for each new 1st-level spell (DSCLOG2's `ns_listed` read 10 after it; 0 before the tick).
- The pointer on a slot frames it; the bar at the bottom shows no name, and a "9" appears left of it, at
  the screen's edge. A right-click opens a scroll that says UNKNOWN. A left-click picks the slot up as a
  spell: the pointer becomes the barred aim. A click on Ar'anda herself: "Message: OUT OF RANGE" in the
  Loader's dice log; on the ground: "Message: NO TARGET". A right-click puts the aim away.

![A slot with no picture: the stray 9, the scroll saying UNKNOWN, the barred aim](files/2026-12-14-new-spells-rav-before-guard-slot.png)

- **Where the name comes from**: the game reads a spell record its file lacks through a null pointer, so
  the record is the first bytes of memory, the interrupt table
  ([`2026-12-14-new-spells-ivt.py`](files/2026-12-14-new-spells-ivt.py)). The record's 20h bytes read
  `f92aa201 08007000 08007000 08007000 6a2ba201 072aa201 882aa201 601000f0`, and its name, at +20h, is
  `0C 04 E4 39 B5 00`: INT 8's vector (39E4:040C here) and the start of INT 9's. The "9" is its fourth
  byte (39h), the high byte of that handler's segment. The record's first four bytes are INT 0's
  vector (01A2:2AF9 here). Both change with where DOS and the program sit in memory.
- **An air cleric** (00:39:43): Terrannus made an air cleric of level 12 (`ravlevel.py set 1 1500000 1
  1,0,0 12,0,0`, his casts by [`2026-12-14-new-spells-casts.py`](files/2026-12-14-new-spells-casts.py)
  `1 5,5,4,3,2,2,1`). His 6th-level page has a slot with no picture left of Sunstroke: Whirlwind's. The
  same stray 9 and the same UNKNOWN, beside Sunstroke's own name and description.

![The air cleric's 6th-level page: the blank slot and Sunstroke, each under the pointer and right-clicked](files/2026-12-14-new-spells-rav-before-guard-cleric.png)

- **In a fight** (00:44:59, Tyr's thieves: `ravgo.py y 1224 x 1835 y 1253 x 1841`, answer 2, Space). On
  Terrannus's turn in round 1 a click on his blank slot answered YOU WERE HIT in the bar (a thief had hit
  him that round). In round 2, on Ar'anda's turn, a blank slot was picked up and aimed at a thief beside
  her: "Message: NO TARGET", her casts left as they were (4, 2, 2) and DSCLOG2's `ns_casts` still 0.
  Nothing was cast. The watchdog's log and the game's `STDOUT.TXT` stayed empty: no crash, no freeze.

![The fight: YOU WERE HIT, the wizard's page in round 2, the aim at a thief, the dice log's messages](files/2026-12-14-new-spells-rav-before-guard-fight.png)

- **Unticked again** (00:49:38): the rules word is 64453 at once and both pages are as before the tick.

## 2. Wake of the Ravager with the guard (01:05 to 01:08)

The same start with the box unticked (01:05:24 to 01:06:13, DOSBox pid 7524, the same line of parts left
out), the window attached, the rules word 64453, the same two edits (01:06:37). The dice log now asks the
file the game runs on before it sets the rule (`ravlog.rules_over_copy`), and that copy has no record for
the new spells.

**The box ticked in play** (01:07:09, the same click): `settings.json` says true; the rules word stays
64453 and `ns_listed` stays 0. Ar'anda's 1st-level page is her four spells in the first row, as before the
tick, and Terrannus's 6th-level page is Sunstroke alone, with its name and description. The Loader's
Spells tab is made from the rules as held too: by a script on this game its list is 172 spells, and with
the box's rules, as before the guard, 188, the six new wizard spells among them, for a game that has none.

![With the guard: the page before the tick, after it with the box ticked, and the cleric's page](files/2026-12-14-new-spells-rav-guard-ticked-in-play.png)

## 3. The next start, the box still ticked (01:08 to 01:13)

The game stopped and started again with the settings as the tick left them (01:08:30 to 01:09:18, DOSBox
pid 8060): "left out by them: nothing", the copy 8,078,970 bytes with the records. A new window attached;
the rules word is 64485. The same two edits (01:09:39).

- Ar'anda's 1st-level page: Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends in the first row with
  their icons, her four below. Each shows its name in the bar under the pointer and its description on the
  scroll.

![After the next start: the five new 1st-level spells, with names and descriptions](files/2026-12-14-new-spells-rav-next-start-wizard.png)

- **Friends cast** on herself (01:11:02): "Friends" under her portrait, WIZ 4/4 to 3/4, `ns_casts` 1. The
  dice log: "Friends lasts 7 rounds (caster level 6: 1 for each caster level = 6 + 1 from the dice; dice
  1d4 = [1])", "Friends: 2d4 = [1 + 3] = 4 -> Ar'Anda's CHA +4 while it lasts (at most 25)", "Ar'Anda's CHA
  18 -> 22"; the Characters tab: "CHA: 22 (18 without spells)".

![Spook's and Friends' descriptions, Friends cast, and the dice log's lines](files/2026-12-14-new-spells-rav-next-start-friends.png)

- Terrannus's 6th-level page: Whirlwind, with its icon, name and description, and Blade Barrier.
- **Unticked in play** (01:11:56): the rules word is 64453 at once. Whirlwind is gone from Terrannus's page
  (Blade Barrier alone) and the five from Ar'anda's (her four alone); Friends, already cast, stays on her.
  **Ticked again** (01:12:31): 64485 at once, the five back. So over a copy that has the new spells the box
  works at once both ways, as it did before the guard. One thing waits for the next start all the same:
  Terrannus's page keeps Blade Barrier, where a game started with the box unticked shows Sunstroke there
  (parts 1 and 2). What the start put into the program and the copy for the 6th-level priest spells stays
  until the game is started again, which is what the Options tab's "from its next start" says.

![Whirlwind on the air cleric's page; then unticked in play, and ticked again](files/2026-12-14-new-spells-rav-next-start-cleric-untick.png)

The watchdog's log was empty in all three parts.

## 4. Shattered Lands (01:19 to 01:27)

Shattered Lands does not change with the branch; this is the same case played there to see whether it has
the hole. `settings.json` with `"new_spells": false`, `sh loadsave.sh pens-after-arena` (01:19:50 to
01:20:40, DOSBox pid 9426; the window 320x240; `buildcheck.py` the same but its usual lone `label_put`).
DSCLOG's rules word (`helpervars.py --sl rules`) is 65493 (FFD5h: the bit clear) and its `ns_state` FFh,
"not set up yet".

- Cilla (party member 3) was given the six new wizard spells' sheet bits (`sheetbyte.py 3 0x45 or0xF8`
  and `3 0x43 or0x80`, 01:21:50). With the rule off her 1st-level page is her own five spells.
- The kit's text dice log was stopped (`session.py stop $WORK/dice.pid`) and the Loader's window attached
  in its place (01:22:19), the box unticked in its Options tab.
- **The box ticked in play** (01:22:34): `settings.json` says true and the rules word is 65525 (FFF5h) at
  once. U, Cilla's portrait: a second row of five, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends,
  each with its icon (`ns_state` now has the rule's bit: DSCLOG made the records at the game's next
  question).

![Shattered Lands: the wizard's page before the tick and after it](files/2026-12-14-new-spells-sl-ticked-in-play.png)

- Each shows its name in the bar under the pointer and its description on a right-click.

![Shattered Lands: the five descriptions and the five names](files/2026-12-14-new-spells-sl-names-descriptions.png)

- **Friends cast** on herself (01:24:28): "FRIENDS" under her portrait, WIZ 2/2 to 1/2. The dice log:
  "Friends lasts 6 rounds (caster level 2: 1 for each caster level = 2 + 4 from the dice; dice 1d4 =
  [4])", "Friends: 2d4 = [3 + 1] = 4 -> Cilla's CHA +4 while it lasts (at most 25)", "Cilla's CHA 16 -> 20".
- **Unticked in play** (01:25:02): 65493 at once, her page back to her five, `ns_state` without the bit
  (the records emptied). **Ticked again** (01:25:28): 65525.
- **The priests' spells**: K'ratchek, a fire druid, raised to caster level 12 (`spellsetup.py 1=12 200`).
  His 6th-level page: Heal, Harm, Sunstroke, Fire Seeds and Restore Youth, each with its icon and name;
  Fire Seeds' description on a right-click.

![Shattered Lands: Friends cast with the dice log's lines, the druid's 6th-level page, and the page after the untick](files/2026-12-14-new-spells-sl-cast-priest-untick.png)

The watchdog's log was empty and no save was written (the game folder's `SAVE01.SAV` is the one
`loadsave.sh` copied in). **Why Shattered Lands is safe**: its new spells' records are DSCLOG's own, made
in the game's memory from other spells' records whenever the rule comes on and emptied when it goes off
(`ns_setup`, run before each of the helper's answers about a new spell), and the Loader's copy of
RESOURCE.GFF holds their icons and descriptions whatever the box says (`icons.write_resources` is told no
switch). The sequel keeps all three in the copy, which is made only with the box ticked.

## What the kit learned

In the guide: "The Loader's own window with the game" under [Builds, the Loader and the
tests](../PLAYTESTING.md#builds-the-loader-and-the-tests) (the Options tab's places, a switch changed in play, the
window on Shattered Lands), the USE screen's icons under [Casting spells for a
test](../PLAYTESTING.md#casting-spells-for-a-test), and for the sequel "The new spells' box in play" and the USE
screen's icons under [Its spells](../RESEARCH-RAVAGER.md#its-spells) and `RAV_SETTINGS=1` under [Its loading and
walking](../RESEARCH-RAVAGER.md#its-loading-and-walking).

## Not tried

- DOSBox-X (the Options tab's default engine) and the recompiled program: neither is in this container.
  The numbers a blank slot reads come from the interrupt table, so they can differ there.
- A cast of a blank slot going through. It never did here (out of range, no target, or the caster hit).
- A game file that is not GOG's and for which the new spells could not be made: by the code the copy then
  has no records and the guard keeps the rule off, as in part 2; no such file was at hand.
- The same dice log attached again after the game restarts inside one DOSBox: a unit test only
  (`tests/test_new_spells_copy.py`). Part 3's next start is a new DOSBox and a new window.
- Shattered Lands with its whole copy of RESOURCE.GFF missing (the audit's other open lead): not this case.
