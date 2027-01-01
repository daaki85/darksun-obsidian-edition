# A Rescuer's Tend Wounds

Under test: branch `claude/rescuer-tend-wounds` (pull request 2083), both games on DOSBox at 320x240. One fight in each, its foes at 1 hit point, the
party hurt in memory and by the foes. No save was made by hand, and none of these is kept.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Save | `fountain-user`, the ambush | `ravager-after-ambush`, the soldiers' house (`startat.py --rav 0x32 94 8`) |
| The Rescuer | Lex, a half-elf, `profset.py 0 cls=2,13 lv=9,7 kit=1 enemy=5` | Terrannus, `profset.py rav 1 race=4 cls=2,13 lv=9,7 kit=1 enemy=5` |
| The line | `Lex uses Tend Wounds: d20 = 18, needs 19 or less (WIS 25 - 2) -> heals 2d3 each: Lex +5, Jenna +4, Ester +5, Seneca +2` | `Terrannus uses Tend Wounds: d20 = 16, needs 19 or less (WIS 25 - 2) -> heals 2d3 each: Ar'Anda +4, Terrannus +4, Thy'rokh +4, Gerakis +3` |
| Hit points after | 43, 38, 27 and 59 of 60, as the line says | Ar'Anda 399 of 400, as the line says |

Two dice at ranger level 7 beside cleric level 9: the ranger level alone counts.

## Learned

- `profset.py` has `race=N` (4 a half-elf), for a multiclass kit on somebody of another race.
- The soldiers' house beats a party left at its own hit points, even with every foe at 1: give the party 400 (`hp=400`) and top it up between
  passes. The foes that come late need `ravlevel.py foes 1` again each pass.
