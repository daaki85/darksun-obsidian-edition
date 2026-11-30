# The halfling's +1 limited to the sling and the staff sling: fight checks in both games (2026-11-30)

**Under test**: branch `claude/halfling-staff-sling-docs`. The Loader's patches `halfling_range` and the new
`halfling_sling` and `halfling_sling_types` (Shattered Lands 7C4E7h and 7C4FCh; Wake of the Ravager 85B35h and
85B4Ah), which give a halfling's +1 to hit for the weapon of the attack when it is a sling or a staff sling and
for nothing else, and the dice logs' `+1 halfling` part (`game.halfling_shot`, `DiceLog._halfling_shot`).

**How a shot is judged**: the dice log's THAC0 line takes the game's own number (the attack set-up's THAC0
after the to-hit routine) and prints what is left over, after the parts it can name, as `DEX`. So when the log
names `+1 halfling` and the game did not give it, the DEX part comes out 1 too low, and when the game gave it
and the log does not name it, 1 too high. Each shot below is right when the halfling part is as expected AND
the DEX part is the member's own (the game's DEX table).

All edits are in memory, for the test; nothing was saved (autosave and quick save off).

## Shattered Lands

`sh loadsave.sh fountain-user` (the slave pens, the fountain's ambush), window 320x240, `buildcheck.py` OK, the
three patches read back from the patched program DOSBox runs (`dos/DSUNLOG.EXE`: `halfling_range`,
`halfling_sling`, `halfling_sling_types` in place). The party: Lex (half-elf, DEX 21), Jenna (human, DEX 20),
Ester (elf, DEX 22) and Seneca, **the party's own halfling** (DEX 22), who carries a Leather Sling. The game's
missile adjustment (its DEX table): +4 at DEX 21 and 22, +3 at DEX 20.

**Load 1.** Before the ambush's speech: Lex, Jenna and Ester made halflings in memory (the sheet's race byte,
`slrace.py 0=6 1=6 2=6`, a scratch tool), Ester's bow made a Leather Staff Sling (`setitem.py 10 0`), Jenna's
bow an Obsidian Chatkcha (`setitem.py 25 48`: thrown, range 9). Seneca untouched. The speech clicked away
(`dismiss.sh`), every foe held (`foeset.py C eff=34`), each shot with the attack pointer on the Templar, 4 to 6
squares off.

| Who | Weapon | The dice log's THAC0 line | Halfling's +1 | DEX part |
|---|---|---|---|---|
| Jenna (made a halfling) | Obsidian Chatkcha, thrown from 4 squares | `THAC0 18, +2 unseen, +3 DEX = 13` | none, as wanted | +3, her own |
| Ester (made a halfling) | Leather Staff Sling, from 6 squares | `THAC0 19, +1 halfling, +4 DEX = 14` | given | +4, her own |
| Seneca (a halfling) | her Leather Sling, from 5 squares, hidden | `THAC0 19, +2 unseen, +1 halfling, +4 DEX = 12` | given | +4, her own |
| Seneca (a halfling) | her Leather Sling again, seen | `THAC0 19, +1 halfling, +4 DEX = 14` | given | +4, her own |

Before this change the chatkcha's throw would have had the +1 (a thrown weapon).

Learned on the way: **a race changed in memory changes the member's kit**. Lex is a Spellarcher (a half-elf
fighter/preserver); made a halfling he was none, and the Loader said `Lex's shocking arrows are put away in the
backpack: only a Spellarcher readies them (7)`, so his bow shot was "Out of ammo". For a bow shot by a made
halfling use a member with plain arrows (Jenna, Ester).

**Load 2.** Before the speech: Jenna and Ester made halflings (`slrace.py 1=6 2=6`), Lex left a half-elf with
his bow made a Leather Sling (`setitem.py 36 64`), Jenna's bow and arrows left as they are, Ester's bow made an
Obsidian Javelin and Seneca's sling Wooden Darts (`setitem.py 10 rec=...` and `17 rec=...`, the records from
`worldgear.weapon(worldgear.JAVELIN)` and `worldgear.DARTS`). The same fight, the same target.

| Who | Weapon | The dice log's THAC0 line | Halfling's +1 | DEX part |
|---|---|---|---|---|
| Lex (a half-elf) | Leather Sling, from 5 squares | `THAC0 18, +4 DEX = 14` | none: not a halfling | +4, his own |
| Ester (made a halfling) | Obsidian Javelin, thrown from 6 squares | `THAC0 19, +4 DEX = 15` | none, as wanted | +4, her own |
| Jenna (made a halfling) | Wooden Bow, three arrows from 4 squares, hidden | `THAC0 18, +2 unseen, +3 DEX = 13` (each) | none, as wanted | +3, her own |
| Seneca (a halfling) | Wooden Darts, two from 3 squares, hidden | `THAC0 19, +2 unseen, +4 DEX = 13` (each) | none, as wanted | +4, her own |

Before this change the javelin and the darts would have had the +1 too. **Shattered Lands: as wanted.** The +1
comes with the sling and the staff sling and with nothing else, and the dice log names it exactly when the
game gives it.

Learned on the way: **darts and a javelin made in memory are thrown from the missile slot** like the chatkcha
(the attack pointer on a foe more than a square off), **inside the type's range**: the darts' is 4 squares, the
javelin's 6, the chatkcha's 9. Seneca stood 5 squares from the Templar, so she walked two closer first
(`pointer.py walk`, `squarewalk.py 57 96`), and the darts flew (two a turn).


## Wake of the Ravager

`RAV_LOADER=1 sh ravstart.sh` (a new game on the Loader's copy, the patched program `dos/DSUNLOG2.EXE`: the
three patches read back in place), `RAV_FRAMES=1 python3 -u ravdice.py --numbers 2700 FILE` for the dice log
(with `RAV_FRAMES=1` each THAC0 line ends with the attack set-up's own numbers: its THAC0 after the to-hit
routine, the attack's item type and its distance, "mode"). The opening party has no halfling, so **all four
were made halflings in memory** (`ravkits.py set 0 0x40 6`, `1 0x43 6`, `2 0x40 6`, `3 0x40 6`: the race byte,
the kit bytes as they were). Their DEX and the game's missile adjustment (its table at DS:084Ch): Ar'Anda 21
(+4), Terrannus 17 (+2), Thy'rokh 21 (+4), Gerakis 15 (+0). Before the fight (a fight sets each combatant's
ready weapon as it begins): Terrannus's item 4 made a Leather Staff Sling and Gerakis's items a Wooden Bow in
the bow's place with 24 Wooden Arrows in the quiver (`ravsetitem.py 4 706::2 14 700::2 13 701::1:24`).
Ar'Anda's own Leather Sling and Thy'rokh's own Obsidian Chatchka +1 as the game gives them. Terrannus's and
Thy'rokh's hit points raised (`ravmem.py hp=1:250 hp=2:250`, later the others'), since the party stands among
the Draxans. Then the Draxans' ambush, each shot with the attack pointer (one right click on bare floor from the
arrow: `ravmode.py`, a scratch read of DS:1440h, says 4) on a Draxan's body, its object's place + 12, + 18.

| Who (all made halflings) | Weapon | The dice log's THAC0 line | Type, distance | Halfling's +1 | DEX part |
|---|---|---|---|---|---|
| Ar'Anda | her Leather Sling, hidden | `THAC0 17, +2 unseen, +1 halfling, +4 DEX = 10` (set-up 10) | 93, 4 | given | +4, her own |
| Gerakis | Wooden Bow, a Wooden Arrow | `THAC0 14 = 14` (set-up 14) | 6, 4 | none, as wanted | +0, his own |
| Thy'rokh | its Obsidian Chatchka +1, thrown | `THAC0 15, +4 DEX, +1 weapon = 10` (set-up 11, bonus 1) | 25, 6 | none, as wanted | +4, its own |
| Ar'Anda | Leather Staff Sling (her sling made one in place, `ravsetitem.py 3 706`) | `THAC0 17, +1 halfling, +4 DEX = 12` (set-up 12) | 98, 4 | given | +4, her own |
| Ar'Anda | Wooden Darts (the same item made darts, `ravsetitem.py 3 703:::24`) | `THAC0 17, +4 DEX = 13` (set-up 13) | 38, 3 | none, as wanted | +4, her own |
| Thy'rokh | its Obsidian Chatchka +1 again | `THAC0 15, +4 DEX, +1 weapon = 10` (set-up 11, bonus 1) | 25, 4 | none, as wanted | +4, its own |
| Gerakis | the Rainbow in the bow's place (`ravsetitem.py 14 6981`), arrows in the quiver | `THAC0 14 = 14` (set-up 14), the attack "with Wooden Arrow" | 6, 4 | none, as wanted | +0, his own |

**Wake of the Ravager: as wanted.** The +1 comes with the sling (type 93) and the staff sling (type 98) and with
nothing else. A bow's shot is made with the arrows' item (type 6: the coordinator's question, whether a
halfling's arrows get the +1 in the sequel, is answered no), and the chatkcha, which the game's own test passed
as a weapon that shoots without ammunition, gets none now. Tab's log line agrees: `Chosen with Tab: Draxan (70
HP), unarmed needs 7+ (70%); Wooden Bow needs 13+ (40%)` for Gerakis (THAC0 14 against AC 1, no +1).

Not thrown, and why:
- **The sequel's javelin is a hand weapon.** Its type record (type 59) has range 1 where the chatkcha, the darts
  and the throwing dagger have 9, the net 4, the sling 16, the staff sling 15 and the bow 17 (the sequel's type
  records are 15 bytes at the far DS:19CDh, the flags at +0 and the range at +6; `ravtypes.py TYPE...` prints
  them). With a javelin in the bow's place the attack pointer is barred on a foe more than a square off. So
  "no +1 for a thrown javelin" is Shattered Lands' case alone (its javelin's range is 6), seen above.
- **A cleric may not shoot a staff sling**: Terrannus (a cleric) got the barred pointer with the staff sling
  made for him, and the click did nothing. Ar'Anda's sling made a staff sling in place shot at once.
- The net (708), the throwing dagger (707), the Spirit hammer (6977, range 1 in its type record) and the
  Rainbow's own shot (it shot the quiver's arrows) were not played. The unit tests run each game's own code
  with the patches for every item type from 0 to 1,023 (`tests/test_enhanced_fixes.py`, HalflingTests): only
  the two slings' types reach the +1.

### Found on the way, not this change's: a shot with ammunition lost after an attack of opportunity

Three times a party member's shot drew an attack of opportunity (a Draxan that had come beside it that round),
the Draxan struck, and **the shot was never made**, the turn gone and the ammunition not spent:
- Thy'rokh with Wooden Darts (its chatkcha made darts in place), a Draxan 4 squares off: `Thy'rokh#2 shoots in
  Draxan#27's reach: an attack of opportunity (3 more this round)`, the Draxan's blow (a miss), no throw.
- Ar'Anda with Wooden Darts, walked beside Draxan#23 first: `Ar'Anda#0 shoots in Draxan#23's reach`, the blow,
  no throw (the darts still 24).
- Gerakis with the Wooden Bow and 24 arrows, walked beside two Draxans, then Tab and Enter on a third 4 squares
  off: two `Gerakis#3 shoots in Draxan's reach` lines and their blows (he kept standing), no arrow (still 24).

The controls, in the same fight: the same darts and arrows fly when no blow is drawn (the table above), and
Thy'rokh's **chatkcha is thrown after the blow** (`Thy'rokh#2 shoots in Draxan#23's reach`, the blow, then the
throw: the table's sixth row). So it is a shot with ammunition (arrows, darts) that is lost, in the sequel;
Shattered Lands played right when the attacks of opportunity went in
([that play's log](2026-11-29-attacks-of-opportunity.md): Lex's arrows after the guard's blow), and that log
says a shot provoking in the sequel was not seen in play. Told to the coordinator the same hour; the attacks
of opportunity's thread has it. A guess, not checked: the sequel's attack routine picks the ammunition before
the `AOO_SHOT` site and the neighbours' nested attack clears it.

A smaller one, the same thread's: with the attack pointer on a far foe the sequel's hover label shows the hand
weapon's chance (`16+ (25%)` for Ar'Anda's dagger) though the click throws the missile weapon (`needs 12+
(45%)` in the dice log). Tab's line gives both.

### Learned (the sequel)

- **A shot**: with a missile weapon in the bow's place (slot 2; the quiver is slot 1) the **attack pointer**
  (the sword, pointer mode 4) on a foe more than a square off shoots it, even with a hand weapon held. The
  pointer is barred on bare floor, on a party member, on a foe out of the weapon's range (the javelin's 1) and
  for a weapon the class may not use. Figures in a clump hide each other from the pointer: **Tab** (the nearest
  enemy, then the next) **and Enter** shoot a far foe just as well, and Tab's log line names the bow's chance.
- **An item changed in place in the middle of a fight** (the same item, the same slot: `ravsetitem.py ITEM OBJ`)
  is used at once: a sling made a staff sling and then darts on the member's own turn. `ravsetitem.py` takes a
  slot and a stack's count now (`ITEM OBJ:PLUS:SLOT:COUNT`).
- **A bow's shot is the arrows' attack**: the attack's item type is the arrows' (6), the dice log names the
  arrow, and a bow that needs no arrows (the Rainbow) still shoots the quiver's when there are some.
- **Walking out of a foe's reach draws its blow** and so does a shot beside a foe that came up that round:
  raise the party's hit points first (`ravmem.py hp=M:250`). Gerakis's went back to his maximum once as a round
  began (228 to 165), the others' stayed: look again before the next walk.
- `RAV_FRAMES=1` on `ravdice.py` prints the set-up's own numbers after each THAC0 line: the surest way to see
  which item type an attack was made with.
- Scratch tools of this play (in `/tmp/playtest`, not kept): `ravdex.py` (each member's race, DEX and the
  missile adjustment from the table at DS:084Ch; a creature's abilities at +19h STR, +1Ah DEX, +1Bh CON),
  `ravmode.py` (the pointer mode, DS:1440h), `ravitemraw.py` (an item's 17h bytes: the count at +2),
  `slrace.py` (Shattered Lands: the sheets' race bytes, DEX and the table at DS:07DCh).

## Water

No new area in either game (the slave pens' fountain square, Tyr's street of the opening): nothing to add.

## Tests

`tests/test_enhanced_fixes.py` (HalflingTests: each game's own block run patched in an emulator for every item
type, with and without a weapon, at a distance of 1 and more, with no weapons list) and `tests/test_ravager.py`
pass; the start-up tests on both games' real files pass (`tests/test_start_files.py`).
