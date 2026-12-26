# A druid as a beast: poison, spell weapons, and what the fight rewrites (2026-12-26)

A study for the Shapeshift button, no feature code. Addresses are DSUN.EXE file offsets, Shattered Lands (SL) first,
then Wake of the Ravager. **Played** means seen in a running fight; everything else is read from the code.

## Set up

- SL: `loadsave.sh fountain-user`, the speech clicked away. Ester made a druid in memory, her held list (+0Ah) emptied,
  the Templar (25) given 900 hit points and put beside her with `placefoe.py`.
- Wake: `ravload.sh ravager-after-ambush`, `ravgo.py y 1224 x 1835 y 1253 x 1841`, answer 2, Space: Tyr's thieves. Terrannus
  made a 9th level fire druid (`ravlevel.py set 1 200000 1 7,0,0 9,0,0`), his lists emptied, the foes given 900 hit points.
- Autosave and quick save off, nothing saved.
- Tools: `files/2026-12-26-beast-form-*.py` (the kind and attack sets of a member, a timed effect made due now, a change to
  every copy of an overlay's code).

## Poison

| | SL | Wake |
|---|---|---|
| the kind | creature +16h, a word | creature +0Eh, a byte |
| wyvern | 1Ah casts 119, Poison. **Played**: one hit, saved | no such kind; 179, Poison. **Played**: one hit, saved |
| mastyrial | 0Bh casts 177, 30 damage. **Played**: two failed saves, one made | no such kind; 274, 30 damage. **Played**: one hit, save failed, 30 damage |

- Only the last attack set with a count above 0 stings.
- Wake's kind 0Eh is the big snakes' coil, not poison. **Played**: 303, 2d9 crushing and "Petrified".
- Wake's two poisons were played by changing the 303 in the game's table (87501h) in memory. The site proposed for a helper,
  873A7h (`8B F0 81 FE 1F 01`, SI the power), was not tried.
- A druid with an empty hand counts as bare-handed: foes in reach got attacks of opportunity (**played**, both games).
- Not done: a control in SL with kind 0 (its run ended before Ester's turn).

## A spell's weapon

Flame Blade cast in a fight, +0Ah written 270Fh as the change does, the effect's timer made due (**played**, both games): the log
says "Flame Blade ends", and with +0Ah put back the blade is still in the hand (SL type 29, Wake type 47), with no effect left to
take it. Control, Wake only: with the list left alone the blade goes.

The effect's end (SL 7872Fh, Wake 82770h) takes the item by its id from the member's lists. The fix proposed, not played: end the
effects before the lists are emptied, with the game's own routine (SL 598h:4Dh, 766ABh; Wake 608h:4Dh, 7FC3Fh; push the effect,
push the combatant). SL: 70, 71, 72. Wake: 17, 39, 43, 63, 81, 90, 95. Graft Weapon puts no item in the hand.

## What the fight rewrites

- The six scores, from the sheet and the effects: SL 7B758h, Wake 8527Bh, whenever an effect starts or ends. Wake's also rebuilds
  Move from sheet +22h.
- The natural attacks only at a level up (SL 875DFh, Wake 952C5h), which the fight does after its end block.
- No rewrite of a member's base AC was found.

## Sites

| | SL | Wake |
|---|---|---|
| the fight's end, before the revival and the experience | 572ADh | 5B0ADh |
| a member falls | 586E4h | 5CD2Ch |
| USE screen refuses in a fight | 892F3h | 97384h |
| the quick bar of ready spells refuses | 55BD0h | 5A150h |
| an item's own use refuses | 8B689h | 999B4h |
| an item placed on the inventory screen | 6EF7Eh | 77647h |
| END TURN | 41BEh:9Dh | 568h:98h (5D98Bh) |

## Learned for later plays

- Wake crosses out every icon of a member hit that round. The byte for each member at the load segment + 3C4Fh:0B2h, set to 0,
  clears it once the page is drawn again (LEVEL).
- `ravclick.py` takes the 320x200 picture's coordinates: divide the window's y by 2.4 at 640x480.
- An effect's end can be had at once: its event (17 bytes, kind 7) moved to the front of the timed events with time 1.
- A fight overlay's code changed in the stored copy above 1 MB is what the next load of that overlay runs.
