# 2027-01-01 Gerakis's double spear, and Thornwall a double spear +1

**Under test:** Shattered Lands' ready-made Gerakis with a double spear and its weapon spec in place of the gythka's, and Thornwall as a double spear +1
(branch `claude/gerakis-double-spear`, with `claude/lotulis-double-spear` merged for the extra attack). DOSBox, autosaves and quick saves off, nothing saved.

| Step | Seen |
|---|---|
| A new game (START GAME) | the log: "Gerakis specializes in the long sword and the double spear.", "carries a double spear in place of the club.", the double spear to the right hand and the Long Sword to the left |
| His inventory | Double Spear 1.5x1D8+14 T12, Long Sword 1D8+13 T15, 54/54 |
| `pens-thornwall-rack` (an older game, Thornwall on the rack) | item type 19, its old picture (2572), one Thornwall on the rack and no second one |
| `pens-after-arena`, `gameflags.py 756=1`, `startat.py 0x29 52 36` | flag 757 set, and one Thornwall on the rack: type 150 (the double spear), +1, picture 2762 |
| The rack opened, Thornwall right-clicked, taken, put in his right hand | its box "2 handed Wooden +1 Thornwall 1D8+1" with INFO below it, flag 758 set, the sheet "+1 Thornwall 1D8+13 T14" (he has the gythka's spec in that save) |
| The arena's second wave, the foes at 90 HP (`hp.py 90`), two Silt Runners put beside him (`placefoe.py`) | three attacks with the double spear on the first, then a fourth on the second Silt Runner (1d8[5] +2 +3 +12 -1 = 21), then the long sword's one attack on the first |

**The long sword doesn't spoil the double spear.** The extra attack belongs to the right hand, which holds the double spear. The left hand's attack comes
after it and goes to the first enemy, as it always did.

**Into Wake of the Ravager** (`ravtransfer.item` on a save with both, no play): the new Thornwall becomes object 22762, the sequel's double spear (type
39) +1, and an old one 22572, the bone polearm (type 80) +1. Both keep the name.

**Wake of the Ravager's ready-made Gerakis** (Daaki's card, 2027-01-01): `ravstart.sh` with `RAV_LOADER=1` to a new game's first talk, the dice log attached,
`ravspecs.py`: long sword, double spear, trikal. He carries Dragonsbane and a long sword +1 (the save `ravager-after-ambush`), so the gythka's spec did nothing.

**Learned:**

- **The pens' rack can be reached straight from a save**: `startat.py 0x29 52 36` sets the party down beside it with no walk. Its eye needs the leader one
  square off: `walkto.py 792 568`, then the eye on (100,40). On the lower half the party's figures are in the way and the eye stays crossed out.
- **Before `icons.BOX_TALL` and the helper's `box_tall` have a tall weapon's number**, its narrow box is too short: the dice run out below it.

**Not played:** the same on Dark Sun Recompiled, which needs new entry lists for the helpers.
