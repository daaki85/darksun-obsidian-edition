# Celgor's show spells and one charge a blow (2026-12-14)

Branch `claude/celgor-show-spells`, Daaki's asks after #834 merged: Celgor's base AC a human's 10, Spirit
Armor, Stoneskin and Mirror Image in the opening show only, no Cloak of Bravery on the Ashen Robe; then one
charge for a blow and the power it carries.

## What was played

- **Win rate**, 20 new games' shows on the final build (helpers DSCLOG f21757a9, DSCLOG2 8e95d361), each
  with the Loader: Celgor won 9, lost 11. Before the charge fix, the same spells won 9 of 20; Shield and
  Mirror Image alone 10 of 20.
- **Stoneskin against the rampager's claw**: in 64 hits over 25 shows the HP lost was always 20 (acid,
  save failed) or 10 (save made), whatever the claw rolled: Stoneskin stops the blow, the acid gets
  through. Before the fix each claw used two charges (the blow and the acid); now one, and the dice log
  says "Stoneskin on Defiler: the blow stopped, one charge used, N left".
- **Armor** put on Celgor for a test (memory edit, never saved): two charges a claw before the fix, one
  after.
- **Minor Spell Turning** on Celgor: never turned the acid and used no charge.
- **Wake of the Ravager**: Stone Skin put on the party before the Draxan ambush near Tyr: one charge a
  blow, blows stopped.
- **Mirror Image**: images vanish to the rampager's claws in every show (75% each hit).

## Codex's review: a blow carried into the next round

Codex found that the tracked blow (the target and whose turn it was) stayed until the next blow, so the same
attacker's spell on the same target a round later skipped Mirror Image's roll and a charge. Both helpers now
forget it as each round starts (ACID_ROUND). Played again on the rebuilt helpers (DSCLOG fb591760, DSCLOG2
3024346c): a show (one Stoneskin charge a claw, images vanishing, Celgor won) and the sequel's Draxan ambush with
Stone Skin (one charge a blow, the dice log's "Stone Skin on Terrannus: the blow stopped, one charge used").

## Blur added (Daaki's ask, 19:21 UTC)

Blur (effect 55, spell 12) put on Celgor with the other show spells. 20 new games' shows: Celgor won 16, lost
4. The dice log shows "-2 target's Blur" in each of the rampager's attacks (322 of them) and "+1 Blur" on his
saves: the Fear's (25 saved, 10 failed) and the acid's (paralysis/poison/death) too, since the game's Blur
counts on every save with the spells as the manual has them.

## Not seen

- The charge labels over Celgor ("Mirror Images: 3 left") show in a calm scene (the pens) but were not
  caught on screen during the show's fight in about 25 grabs.

## Water

No new area reached.
