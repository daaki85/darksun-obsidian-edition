# 2026-12-01: the party not following its leader through some doors

The user saw it on Dark Sun Recompiled (Shattered Lands, Windows): through the slave pens' fire-room door and the
arena's bone gates only the leader went; the others stayed on the near side. Branch `claude/party-door-follow`.

## In DOSBox, before the fix (the helpers of `obsidian-edition` 0b8c8dee)

- `pens-kurzak-door`, `route.py` to (1832, 856), west of the fire-room door (square 115, 53), the look pointer on
  the door (game 199, 115): it opened (live grid 0). The arrow on (1896, 856) beyond it: the leader walked through,
  the other three stayed at (1832, 856), (1832, 840), (1816, 840). The same as the program: not Recompiled's.
- Sampling the live grid while they stood: squares (115, 53) and (116, 53), the open doorway, showed 64 now and
  then (the formation's marks, on only while its routine runs).
- The door's two pieces are map things 299 and 305 (objects 2149, 2150) with feet at (1855, 847) and (1855, 879),
  where four squares meet, and their draw entries have flag 4, as a figure's: #414's marks took them for creatures
  and marked the doorway's squares, so the members' ways stopped there. The leader's own square is never marked,
  so only it went. Every door piece in the pens is the same (objects 2141-2176, feet x 3, 7, 11 or 15 into the
  square, y 15).

## The fix

The game's things table (3 bytes a thing: kind, index; SL 3972h:0C36h, the sequel's 3F49h:0C33h) tells them
apart: kind 1 an object (the door pieces, chests, the fire ring), 2 a creature (the party, the slaves, Kurzak),
0 a scenery figure (the pens' gladiators, things 217, 248, 251: the figure #414 was played against), and in the
sequel Reyhan is kind 5. `formation_mark` now skips kind 1 only (`thingkinds.py` lists them).

## After the fix

- **SL**, `pens-fire-count4` (the party inside the fire room, its door open), `buildcheck.py` OK: the arrow
  west past the door, (1784, 856): all three followed, to (1800, 856), (1800, 840), (1816, 840). The arrow back
  east: all followed in, (1896..1880, 856). The doorway's squares stayed 0 in six samples.
- **Wake of the Ravager**, `ravager-roost`: the Roost's north doorway (square 101, 83) has a kind-1 thing (265)
  at (1622, 1339), which #414 would have marked over the doorway. `onfeet.py --rav 4` at the load: no member on
  Reyhan's feet (still kept clear). Up the arrow keys from (1624, 1352) through the doorway into the alley
  (1633, 1285): the members followed out (the shot showed the three in the alley). The doorway square read 0 in
  15 samples.
- The arena's bone gates weren't reached in this play (a trip there needs Kurzak's call); they are door objects
  as in the pens (the user's shot shows the same: the leader through, the others at the gap).

## The final build (the marks' list 16 long, for DSCLOG's segment margin)

- `pens-fire-count4` again, `buildcheck.py` OK, the arrow west and east through the fire-room door six times:
  the members followed every time, but going in (east) one member (party object 2) twice stayed at (1832, 840),
  just west of the doorway, with its formation goal set (118, 53) and not walking, until the leader was moved
  again (then all four came). `flick.py`-style sampling of the live grid for the 12 s after each walk saw **no
  mark at all** (no 64 appearing on a square that was 0), so the marks (and FORMATION_PICK, which does nothing
  with none) aren't the cause: it is the game's own walk for a member whose way runs round the door's frame
  (from the square diagonal to the doorway). In the stock game only the leader is drawn out of a fight, so there
  is nothing to compare there (`start_stock.sh` with this save: things 1-3 undrawn). Left for a follow-up.

Water: nothing new.
