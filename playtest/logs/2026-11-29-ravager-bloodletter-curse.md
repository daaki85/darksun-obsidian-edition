# Test log: Bloodletter's curse, Wake of the Ravager (2026-11-29)

Under test: DSCLOG2's CURSED_AC (branch `claude/bloodletter-curse`): PROT_SCAN flags Bloodletter (an item whose
+0 is -30037, its object) in a hand (slot 3 or 10), and PROBE_AC, at the AC function's end, makes that
combatant's AC 4 worse, no worse than 10. The owner's choice: the clue book's curse, which the sword's record
(object 30037, type 13, plus 4, power 0) never had.

## In the game (ravager-roost, about 08:45 UTC)

No save holds Bloodletter (it is deep in Under Tyr), so a memory edit stood in, never saved: every item in a
hand (items 1, 2, 4, 8, 9, 13, 14 of the item table, slots 3 and 10) had its +0 written -30037 (a scratch
reader of the item table at DS:19C1h), and written back afterwards.

- USE (24,20), the inventory (74,171): Ar'Anda's AC **4** as saved.
  ![before](img/2026-11-29-bloodletter-ac-before.png)
- Her hands' items made Bloodletter, the screen redrawn (another member's portrait, then hers): AC **8**.
  ![held](img/2026-11-29-bloodletter-ac-held.png)
- The items put back: AC **4** again.

The inventory's AC goes through the same AC function the attacks use (as the helm rule's play found,
logs/2026-11-21-ravager-helms.md), so a fight's AC follows it; not fought here.

Learned: on the sequel's USE screen the bottom bar is at game y 171 (the window's 480 lines are the game's 200
scaled to 240); (74,171) opens the inventory from USE too. No water: the Roost's room only.
