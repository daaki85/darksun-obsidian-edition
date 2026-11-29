# 2026-11-29: Wake of the Ravager at the Templars' offices on Dark Sun Recompiled

Daaki's ask: play both games on darksun-recompiled along the walkthrough, compare with DOSBox,
fix what differs. This stretch: Wake of the Ravager from `ravager-templar-offices` (outside the
Templars' storeroom, Fayina's key in Thy'rokh's pack) to the offices' gray chest, on the program
(`ravload_recomp.sh`, the mod at obsidian-edition 92bac21d, the program's `build/ds2o` from 05:43
that day) and in DOSBox (`ravload.sh`), step by step, pictures side by side.

## The storeroom

- **Using the key on the door**: dropping the key beside the door, a look click on it (it goes on
  the pointer, mode 3), then a click on the door: the door opens, the same on both. Carrying the
  key from the pack to the door does nothing. The door is thing 309 (object 2483, top-left 1958,146);
  MAS 50 has `op 112 (-2953, -2483, 2698, 300)` for the key on it.
- **Inside**: the conversation by the west wall and the chest (container 316): money, two gems, the
  Psionic Bracelet of Detonate, the Spellbook of Lightning Bolt, the same on both. Money 6000 before
  the chest's coins, 6100 after, on both.
- **Leaving**: the door shuts behind the party (grid value 128 on its squares). A click with the walk
  arrow on the arch (game 242,135 with the view at 1728,32) walks through it; a look click on it does
  nothing.

## Sirah and the knock

- **Where she is**: not near the storeroom: she sits by the offices' south door, thing 298 (object 13,
  top-left 1569,387). Found by the game's scripts: her talk is GPL 296 (the "brother" lines), hooked
  by MAS 50's `op 110 (1, 296, -13)`; the door knocker is GPL 300 at 1126, `op 109 (1126, 300,
  -2467)`: the door is thing 299 (object 2467, 1608,355). `ravroute.py 1600 410` reaches her.
- **The talk**: a look click on her (the eye). First talk: 3 "Why are you sitting by the door?", 4
  "Will you tell me about your brother?", goodbye. Second: 2 "Tell me more about your brother"
  (Abelard; she breaks down in sobs). Third: 2 "I'll watch for any sign of your brother": "Here's a
  piece of fruit for you. It's an orange, my brother Abelard's favorite." Every line and menu the
  same on both (pictures side by side).
- **The knock**: a look click on the door, the box's third icon (use, game 143,89): "The door is
  locked.", USE THE DOOR KNOCKER?, 4 "Rap twice, then once.": the door opens, on both. The walk arrow
  on the doorway (200,30) walks in.

## The southwest room and the gray chest

- `ravroute.py 1504 280` then `1400 356` (it stops at 1408,324 on the overheard talk): "You hear a
  woman say loudly, '...unwise to underestimate our power...'", "A man says, 'That is why we seek
  an alliance...'", "Another man agrees...", "The voices fade out of hearing.", on both.
- A look click on the gray chest (game 125,70): "Thy'rokh finds a scroll with what appears to be
  personal notes on it.", then the chest (container 302): six items, the same pictures on both
  (the walkthrough names three: a scroll, Fruit of Bless, Fruit of Protection from Lightning).
  Taken, money 6100 to 6200 on both; the four members' items (`ravitems.py 0 1 2 3`) identical.
- The creature records differ only where time differs: Gerakis 93 HP on the program, 91 in DOSBox
  (regeneration), the program having walked more (its game clock 3689 s against 3398). The clock:
  the scale byte DS:9C0Ah and the dword at the far pointer DS:9C0Ch, and it stands still while the
  party does (it moves with walking).

## A stale build, not the engine

Two pictures differed: the save window and the top-left icon.

- **The save window**: the program's showed the old "PAGE 1 / PGUP PGDN" text under EXIT, DOSBox the
  PAGE 1-4 and QUICK buttons (PR #374). The program's `build/ds2o` was built at 05:43 from a helper
  older than #374, so its DSCLOG2 was not today's. **Before a comparison, rebuild the program's mod
  entries from the mod being tested** (`tools/build_mod.sh <mod>/obsidian-edition ravager`, and
  without `ravager` for SL, then `cmake --build build/cmake`).
- **The top-left icon** turned from the grey dome to an orange half-sun on the program after its
  first save there (F1), and stayed; DOSBox kept the grey dome through a save and past 01:00. The
  program's second save also showed GAME SAVED over a map it had left minutes before. Both to check
  again on the rebuilt program.

## Saves

- `ravager-storeroom-done` (made on the program): the storeroom emptied, the party inside it.
- `ravager-offices-chest` (made on the program): Sirah's orange given, the knock done, the gray chest
  emptied, the party in the offices' southwest room.

## Water

None seen in the storeroom or the offices' south rooms.
