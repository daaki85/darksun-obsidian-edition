# Shattered Lands' playtest faults, third batch (2026-12-27)

DOSBox, the Loader's patched games. Memory edits where named; nothing saved after one.

- **The fallen hold a fight on.** Members 1 to 3 put down (0 hit points, Out Cold) beside the arena's guards, Lex far off: rounds 13 to 16
  had Lex's turns alone. With the mend the same scene ended at once ("Fight over: 9 rounds") and the three stood up with 1 hit point.
- **END MOVE over somebody Stuck.** Nobody beside them: the window opens, as before. With a Guard beside them it stays shut, and Tab and
  Enter struck twice (13 and 6 damage). In the sequel only the emulator ran it (`test_end_move_waits.py`).
- **A web between the sides.** Webbed squares laid in memory between the party and four archers: the fight went on, rounds 7 and 8, and
  everybody had turns, but nobody could shoot through.
- **Grease.** The record's time was 0d0 of unit 0, so every hold ended at the clock's next step (the playtest's two logs). With a round: a
  Guard and Jenna failed, "Stuck", the Guard struck from where they stood and never walked, and both were free after a round. In the
  sequel's ambush three Draxans failed and shot from where they stood ("Cannot Move", ended at the round's end; a new save each round).
- **Bless and a fight's end** (Daaki's question). Cast in round 4, the fight ended in the same round: 360 seconds left, then running down on the
  map (331 after 17 seconds of play). In the sequel both Blessed members still were, 100 seconds after the fight.
- **An aim cancelled by a right-click** (Shocking Grasp at an empty square, "no creature there", then the right button): the caster kept the turn.

Learned:

- **An icon's click on USE is 12 higher than the icon** (y 59 for the row drawn at 71), and the icon then hangs on the pointer.
- **`xdotool key e` on the map opens the Effects screen**: it is END TURN only while the END MOVE window is up. End turns with `passto.sh`.
- **A caster hit before its turn has every icon crossed**: loop `passto.sh 0` until a round without "hits Lex".
- **killfoes.py leaves the fight on** until the turn it was called in ends.

## The pens' lines, and gifts with full packs (SL, DOSBox, from pens-after-arena)

Each run with `startat.py 0x29 104 21 --run HEX`: a face set (54h), then a call (14h: where, which script).

1. **The grate's line** (137:399h): "You have escaped from the slavepens without sounding the alarm!" stays until a click, then the 8,000
   experience points come in a box of their own. A level-up window opens after them: reload before the next run.
2. **The zombie's and the stalker pen's buttons** (137:1908h, 137:1AE8h), a face set first: "too far away to press the button" has the
   narrator's sun, not the face.
3. **The Staff of Parting** (124:2E5h), the first two packs full (`giveitems.py 0 14`, `1 14 40`): it goes to the third member's. All four
   full: "Your packs are full, so it stays on the ground.", and it lies at the leader's feet.
4. **The chief's helm** (125:D4Bh), the first two full: the third member has it.

## A charm that ends in a fight (SL, `fountain-user`)

An Arena Guard of the ambush (side 2, on his sheet 4) given a timed Charmed effect in memory (effect 10, a record in the effects and an end in
the event queue, `fillevents.py`'s way; his side set to 1). When it ran out his side was 2 and he had his turns. Before `charm_end_foe` the
same code wrote the sheet's 4.

## The UNKNOWN page (SL, `pens-after-arena`, `giveobj.py 0 30044 30107`)

INVENTORY, a right-click on the Parting Staff: its page, the hood at its right. A second right-click, on the bowl under it: the page closes
(before `script_item_page`: a page with the hood and UNKNOWN). The same bytes are patched in Wake, not played there.

## A held thing that fell on a walk (SL, `pens-after-arena`)

The leader's sword taken out of the inventory, a right-click to the walk arrow, then three clicks on floor that nobody can reach. Before: the
pointer's mode (DS:11B8h) went 1, 0, 3 in a tenth of a second as NO PATH FROM HERE opened and shut, and the next click laid the sword down
(the thing held, DS:17A0h, -1). With `held_notes`: 1, 0, 1, and the sword is still held after every click. A thing taken out of the pack and
carried to the map is on the pointer at once (mode 3), as before.

## All of it again on Recompiled, 1920x1080 (the mod merged with `claude/second-patch` b2c91673f, Recompiled 700e596)

- **Shattered Lands**, `pens-after-arena`: the sword stays held through refused clicks and a walk; the escape line and the 8,000 points come one
  after the other; the button's line has the sun; the staff goes to the third member with two packs full; with four full the helm's box says so.
  The Elder's Bowl's page opens over the Parting Staff's (the wide view changes the page where the small one closes it): no UNKNOWN.
- **Shattered Lands**, `fountain-user`: a power at an empty place, then the right button: the turn goes on with Move 12. Grease held Lex, Jenna and
  a Guard for one round. In a Web, Ester with nobody beside her got the END MOVE window at once; Jenna beside a Guard, Stuck, Move 0, got none, and
  Tab and Enter struck three times. A charmed Arena Guard was on side 2 again when the charm ended.
- **Wake**, `ravager-fayina`: the gythka stays held through a walk, a robber's talk and the start of the fight. A Note's page, then a Scroll's
  (objects 30031 and 30035): no UNKNOWN. Grease was not cast again here (played in DOSBox above).

Learned: **`d.py` (project files, `playtest-2026-12-27/tools-sl`) drives the wide window**; the sheet's cells there are at twice the half-size
picture's places, and the USE screen's icons at 160 + 5x, 40 + 5y of the game's own.
