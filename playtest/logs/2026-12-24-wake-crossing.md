# 24 December 2026 · Letters, changed items and the story, taken into Wake

**Under test**: the branch `claude/carry-into-wake` (`carried.py`), after [the study](2026-12-24-wake-crossing-study.md). The same
save (its Lex with two letters, a changed Long Sword and the last battle won), taken across with the Loader's transfer. DOSBox 0.74
first, then Dark Sun Recompiled.

## In DOSBox

- **The crossing**: a new game, the four added. The log pays the money and tells the story. The words 188 on hold it after a save
  and a load.
- **A talk that asks** (a test map, area 53, its man's lines with `has brought 30063` and `past won the last battle`): he knows both.
  "Take it." and the letter is gone from the pack, the other one still there.
- **A letter read**: USE in the scroll's box, three pages, from "Count Kalkin," to "Templar Pehtucl". The arrow at the box's right turns the
  page. A click anywhere else closes it.
- **The changed sword** in Lex's hand: "Obsidian +2 Bloodwrath", and in the log "Obsidian Bloodwrath +2 (1d8+2)", with Shocking Grasp's
  damage on both hits.
- **Names**: "Messenger's Scroll" (92 pixels) just fits the item box. "Wandering Trader's Sword" goes on at the screen's left edge, and
  so does the rest after a line break in the name. So a name is cut to 92 pixels (`Names.fitting`).
- **An older crossing** (a roster and RAVITEMS.GFF made with the code before): its letters, 14058 and 14063, became 30073 and 30077 as the
  game loaded, with whole names, and the scroll opens.

## For the next play

- **Don't jump maps with a memory-writing helper running.** With the HP helper of the study on, or before Fayina's scene was over,
  `startat.py --rav` stuck at the dragon picture for good. With both out of the way the same jump worked every time, the dice log on.
- **A sword put in the hand by a memory edit isn't used**: the game works out the attack as the inventory equips it. Take it up and put it
  down in the inventory (pack cell, then the hand at (65,91)).
- **A melee attack needs the leader beside the target**: the pointer stays barred from further off.
- **`import -window` with no window waits for a click** and holds the pointer, so every later tool hangs. Give it a `timeout` and
  check that the window's number isn't empty.
- **Saving through Escape's SAVE** (game 110,93) quits the game after the save.
- Water: no new area.
