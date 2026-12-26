# 2026-12-21: the Warden's Plate in Wake of the Ravager

**What**: the plate mail +1 set taken out of Shattered Lands and put in the sequel, one piece each on Raenika (object 496,
the helm), in the Underdark's kitchen crate (5164, the arms), on Keign (195, the legs) and on the Templar who breaks the
Volcano Core's bridge (210, the chest). Each piece found, taken and worn in the game, and one old Shattered Lands spot
opened.

**Build**: branch `claude/ravager-wardens-plate`, DOSBox, the Loader's own game copies. Autosave and quick save off
at first (a settings file, not committed). Hit points and foes' hit points were edited in memory; the working save made
after such an edit was scratch and is not committed.

| Piece | How | Seen |
| --- | --- | --- |
| Arms | `ravager-after-ambush`, `startat.py --rav` to the kitchen, the crate opened, T | "Metal Warden's Arms +1" with the crate's own things; worn by Gerakis, AC 5 to 2 |
| Helm | a new game, Raenika killed and looted | "Metal Warden's Helm +1" and her other mod items; worn, AC 5 to 3, "Brave on Gerakis" in the dice log |
| Legs | the same game, Keign killed and looted | worn in place of the bone brigandine legs (1), AC 3 to 1 |
| Chest | the same game, 0x3F (63,14), the Templar attacked: his talk, two Fireballs, the bridge falls, his guards fight | "Metal Warden's Chest +1", 36,000, AC bonus 4; worn in place of the old chest (2), AC 5 to 3, "Protected vs Fire on Gerakis" |
| None in Shattered Lands | `pens-after-arena`, 0x08 (48,67), the Wagon Train's chest | the game's own coins only |

Pictures: `img/2026-12-21-ravager-wardens-plate/`. The other three Shattered Lands spots were not opened: the unit test
reads them.

## What was learnt

- **Raenika had none of the mod's items** (`raenika-window.png`, her six stock things). The bracers pass had written her
  pack first and the mod's gear skipped packs already written; Fermin and the Runner were the same. Fixed on this
  branch, and `test_every_carrier_in_the_copy` reads every carrier now.
- **The Volcano Core erupted within seconds** of the first jump (game over). `startat.py --long 13=14000` is the answer.
- The end of the Core's fight was forced: the guards left beyond the broken bridge were marked dead in memory. The party
  in a real game crosses with the grappling hook, as the walkthrough tells.
- The recipes are in RESEARCH-RAVAGER, "Loot checks across the story".

**Water**: none seen in the kitchen, the pyramid or the Volcano Core.
