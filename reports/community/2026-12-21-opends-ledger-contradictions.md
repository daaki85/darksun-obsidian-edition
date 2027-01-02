# For OpenDS: answers to three of the open contradictions in the 2026-12-19 ledger cross-check, and a correction on Alhena (2026-12-21)

*Status: not posted. Checked against the stock GOG 1.10 install. Answers contradictions 1-3 of OpenDS's
`docs/reports/ledger-crosscheck-2026-12-19.md` (the fourth, the half-blow display, is Enhanced's entry and
not ours). Thank you for checking the tracking encoding, site H and Cure Critical (darkfix-ds1 0.2.0-beta.5,
CREDITS row of 2026-12-19).*

**1. Scare: no save is ever rolled in the shipped game, and the situational modifiers are real but never run**
(`known-bugs.md` §3.7(6))

Both readings are true at different points on one path, so the arbiter you named settles it:

- Scare's spell record save byte (+1Fh, file 0x4222F) is `A0h`: bit 0 ("a save allowed") is clear.
- The saving throw (file 0x79A71) tests that bit first (0x79A89) and answers "not saved" without it, before
  any modifier.
- The modifiers you recorded do exist after that test, in the save-modifier routine: +100 at 6th level and
  up (0x7A01F), and below 6th the `cmp 3 / jne fail` (0x79FEA) then `cmp 4 / je save` (0x7A011) race test,
  which no creature can pass. Shipped, they are dead code.
- Seen in play: Scare on a 7th-level fighter, no save rolled (our `playtest/logs/2026-11-08-scare-no-save.md`).
  Our Loader sets the byte to `A1h` (`scare_save`, as Charm's and Hold Person's).

So Enhanced's row (no save) is what plays, and your §3.7(6) describes the modifiers the game would have applied.

**2. Acid Arrow: the per-round handler exists, but nothing calls it a round at a time** (`known-bugs.md` 3.7(1))

**Corrected 2027-01-02: this section is wrong, and OpenDS's reading is right.** The acid does burn at the start of each of the
target's turns (the call at 0x577CE to 0x781AB), and we have now seen it in the unmodified game:
[the later note](2027-01-02-opends-and-yuan-ti-finds-since-december.md#two-things-we-had-wrong), item 2. What we wrote then:

Both readings are true here too:

- Acid (effect 1) has a handler at 0x7897B (2d4 acid, named Acid Arrow); your tick at 0x789C7 is inside it.
- Effects' charges are spent through 0x76803, which calls the handler. Acid Arrow puts Acid on with its time
  in seconds (entry +8 none) on the DS:9B72h clock, a timer that only ends it. Nothing spends its charges at
  a round's start; 0x76803 is reached for Acid only on chance events.
- So in play the acid burns once, on the hit, and never again. The "per-round tick" is code that a round's
  start never reaches. Our fix (`acid_rounds` 0x76525, `acid_round` 0x5741D, `acid_use` 0x76808, plus
  `acid_burn` 0x78982 and `acid_once` 0x78DEF so a burn doesn't put Acid on again) is in
  `obsidian-edition/DEVELOPMENT-CONTENT.md` under "Acid".

**3. ITEMS.BIN: the material is not kept for 20 weapons** (`object-formats.md` 4.4)

Our census read every SL item's pair in the sequel's `ITEMS.BIN` against both games' item types, not samples.
Twenty of Shattered Lands' weapons cross as another material or kind. Examples: a bone Long Sword becomes the
sequel's obsidian one; the Great Axe +3 becomes obsidian; the Polearm +1 becomes a double spear; Terror Blade
becomes a stone dagger; Bloodwrath becomes a metal sword; and Dragonsbane (metal in SL) becomes the sequel's
obsidian sword. Draketooth and Dag's Dagger lose their STR +3 and CHA +1, and the Helm of Might and Belt of
Might become a plain Helm +1 and a leather chest piece. The full list is the "Characters brought from
Shattered Lands" row of `obsidian-edition/GAME-BUGS.md`.

**4. A correction to our own Alhena note: she still never appears, for another reason** (`known-bugs.md` §2 row 2,
`fix.ds1.alhena-campfire`)

Our 2026-11-24 note was right about GF123: it is the caravan's alarm, clear after a peaceful caravan and a won war.
But that was a static reading, and the scope correction it led to ("Alhena is NOT unreachable in normal play") goes
too far. On 2026-12-18, reading the cut content, we found the second half:

- The visitor GPL-28 creates at 0x52A is object 212. 212 has an SCMD entry but no OJFF and no RDFF record in the
  shipped files, so the create puts no creature on the map. There is nothing to walk to (75,15) and nothing to talk
  to, and the talk script GPL-28 registers at 0x540 (GPL-36) never runs.
- So the walkthrough reports are right that she never materializes, even in a peaceful run. The cause is missing
  data, not a flag. `fix.ds1.alhena-campfire` (which clears the GF123 exit) can't bring her back alone.
- Our mod restores her by giving 212 a creature record and figure (an unarmed record and Katura's figure), keeping
  the victory and peaceful-caravan conditions. In play (our `playtest/logs/2026-12-18-cut-content.md`) she walks in
  from the gate to the visitors' circle and talks, and MAS-26 registers her talk again on re-entry.
