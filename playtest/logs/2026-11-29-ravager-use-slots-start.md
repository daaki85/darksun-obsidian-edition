# Test log: the sequel's opening party's spell slots on USE (2026-11-29)

Under test: the user's report (screenshots of Wake of the Ravager's USE screen at the start of a game):
Terrannus at CLERIC LEVEL 4 showed SPELLS LEFT with no line under it, and Thy'rokh "PRI 1/2" with nothing
cast. The fix: `game.spell_slots` shows a level the class reaches with the kit's rule or without it
(`max_spell_slots(kit=False)`), and `defaultparty.rav_ready` fills the opening party's slots
(`rav_fill_slots`) as it makes them ready, once, as a game begins.

## 1. Before (a new game: `RAV_LOADER=1 sh ravstart.sh`, `ravdice.py`; 17:40 UTC)

- The Loader's lines (SLOTS_TEXT, read with ravtail's symbols): Ar'Anda WIZ 3/4 2/2 2/2; Terrannus PRI
  7/5 6/5 4/3 and **no 4th-level line**; Thy'rokh PRI 6/6 5/6 4/4. USE on Ar'Anda's turn: WIZ 3/4.
- The game's own bytes (DS:4469h/4474h + 22h a member): Terrannus 7 6 4 2, Thy'rokh 6 5 4 1: SSI's
  opening data has slots spent (the 2026-11-20 log saw it under the game's own rules too: Thy'rokh 6/7 4/6
  3/4 1/2), and with the mod's rules (AD&D's tables, Terrannus a Crusader) some are above the most.
- Why Terrannus had no line: a Crusader's 1 fewer leaves cleric 7 no 4th-level slot of the class's own
  (AD&D's 1, less 1), so `max_spell_slots(wis=False)` was 0 and the level was hidden, though WIS 19's slot
  is there (most 1) and USE offers his 4th-level spells (the caster level decides those).

## 2. After (the same, the new Loader code; 17:55 UTC)

- The dice log's first lines: the party made ready (Terrannus a Crusader...), then the lines: Ar'Anda WIZ
  4/4 2/2 2/2; Terrannus PRI 5/5 5/5 3/3 **1/1**; Thy'rokh PRI 6/6 6/6 4/4.
- In the Draxans' ambush, C on each turn: Terrannus CLERIC LEVEL 1 PRI 5/5, LEVEL 4 **PRI 1/1** (the
  user's screen, now with its line); Thy'rokh LEVEL 1 6/6, 2 6/6, 3 4/4, then back to 1 (a 6th-level
  druid here: no 4th).
- Out of a fight, a click on a portrait turns USE to that member; in a fight it is a target click
  (the member whose turn it is stays): `ravfight.py until N` to get each member's turn, then C.
- Shattered Lands (`pens-after-arena`, U, K'ratchek's portrait): SPELLS LEFT / PRI 5/5, as before.
- Water: nothing new (Tyr's opening street).

Result: the opening party starts with every slot, and a level a kit empties but WIS fills is shown.
A game already begun keeps its slots until the next rest. Nothing saved; DOSBox and the dice logs stopped by pid.
