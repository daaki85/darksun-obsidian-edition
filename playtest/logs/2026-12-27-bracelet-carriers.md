# 2026-12-27: the six bracelets' carriers, a follower in the sequel, the Underdark's white colors

Under test: `claude/old-game-bugs`, the old lists' repairs joined, Wake of the Ravager in DOSBox. The foes' hit points were lowered
and the party's raised by memory edits, so the fights were short; each foe was killed by real strikes. Nothing was saved.

## The six carriers

| Bracelet | Foe | How met | What lies there after the fight |
|---|---|---|---|
| Life Drain | Kalaobuta 290 | a new game, Tyr | the bracelet on the ground beside the body (the mod's drop script) |
| Animal Affinity | Ptar 139 | put beside the party by a script, the forest | bracelet, club, shield, armour |
| Flesh Armor | Senturnis 464 | the ambush, answer 5 | bracelet, shield |
| Psionic Blast | mind flayer 537 | the laboratory's own scene | bracelet, key, cloak |
| Synaptic Static | Primarch 527 | its own scene | bracelet, key, cloak |
| Intellect Fortress | chef 533 | the kitchen | bracelet, key, cloak |

- All six can be picked up. The creature and sheet records of all six are the game's own, byte for byte: only the pack has more in it.
- **An area already visited in a save keeps its people as they were saved**, so without the bracelet: Kalaobuta in `ravager-roost`
  has none, in a new game Kalaobuta has it.

## Followers who fall behind (Tyr's street, 32h)

The leader jumped 38 squares, between (100, 79) and (62, 79). Granger (57) and Fayina (59) followed; two more followers were shut in a house.

| | Granger there after | Fayina there after |
|---|---|---|
| With the repair | 2 to 4 s | 2 to 8 s |
| Without (`RAV_SKIP=follower_pace,follower_next,far_search,far_search_time`), three runs | 8 to 10 s | 8 to 10 s |

## The Underdark (3Ah) all white: a test jump's doing, not a player's

A second jump into 3Ah gave white walls and people. The game's own unchanged program and scripts do it too. The white is the loading
picture's palette (`RESOURCE.GFF` PAL 1002), still up because nothing put the area's in:

- MAS 58 ends by calling GPL 96 at 1 on the first arrival (276 not set), or at 70h if 212 is set (the way in from the Mines, GPL 82).
  Each of them lights the screen (22h 37). With 276 set and 212 not set neither is called.
- A player can't get there like that: 212 is set by the Mines' way in before the move, and the other way in (the Old Digs, GPL 269)
  works once (613).
- Proof: 212 set by `startat.py --rav 0x3A 95 95 --run 1600018dd4`, then a jump out and back: the right colors.

Once a jump into 3Ah stayed on its loading picture, after a long run of memory edits. Two more tries loaded; the cause wasn't found, and
the same missing call may be it.

## Learned

- `startat.py`'s box triggers stay round the leader when a run was missed, and a later step runs the script again (four Ptars). Run
  once, then walk away.
- A jump skips an area's view limits (36h and 3Ah too), so the view can stay elsewhere: widen them at DS:14D7h (left, top, right,
  bottom, in pixels) and jump again.
- GPL 96 at 101Ah puts the laboratory's flayers there, 12F1h the kitchen's; GPL 91 at D00h starts the Primarch's scene.
- A control with nothing of the mod's: a copy of the game's folder, `RAV_MENU=1 sh ravstart.sh FOLDER` with no `RAV_LOADER`, and a
  copy of startat.py whose script file is that folder's own `GPLDATA.GFF`.

Water: none, no new area visited.
