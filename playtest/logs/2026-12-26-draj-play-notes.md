# Draj's side stories after the play-through, and the item box after Codex's check

Dark Sun Recompiled at 1920x1080 (branch `claude/item-box-room`) with the mod's branch `claude/draj-play-notes`. *Shattered Lands* from `war-won-A`
(project files), *Wake of the Ravager* from `ravager-roost`; items given or rewritten in memory, nothing saved after it.

## The five notes on the side stories

| Note | What was seen |
|---|---|
| Citlali's strongbox doesn't open after her death | It does: she fell to a Lightning Bolt in the night fight, the fight was won, and the eye on the box from inside the store found the key on her and gave the robe. From outside the door the game says NO LINE OF SIGHT |
| Where are House Tsalaxa's stores? | The same words in both menus now, seen |
| House Voyan leads away from the silk | "Why isn't anybody buying your silk?" is in its menu now, seen |
| Ular's boy is asked about twice | Gone after the bait is known, seen |
| Ular's night hunt can't start | It works: from her cell, "Lead the way.", the tracks, eight daggorans, the clearing, the white jaguar, the net, 5,000 ceramic and the collar offered. `startat.py 41 37 50` puts the party inside her shut cell, which looks like NO PATH |

## The six faults of the item box

| Issue | *Shattered Lands* | *Wake of the Ravager* |
|---|---|---|
| #1809, the Fine Bow | (its +1 was there) | Hit +1 |
| #1810, powers by name | cahulaks named Emberlash keep their own rows | cahulaks named Shadowseeker keep theirs |
| #1811, the robe's spells | Veiled Robe: "+1 spell a day of each level 1-3 you can cast" | Dusk Robe: the same |
| #1812, two rings | Ring of Protection +1: "Only the better ring counts" | the same line on the +3 |
| #1813, invisibility | (no such cloak) | StalkerCloak: "+4 when a foe who can't see you casts at you alone" |
| Recompiled #444, TANGLE | whole, under Cause Light Wounds | whole, under Poison |

## Learned

- `startat.py` skips an area's own way out, so a "visit" roll made there isn't cleared: people who come by day stay away if the first visit was at
  night. Set the clock (`clockset.py 10`, 8 in the morning) before the first jump.
- The wide rows need `widedice.py` attached in *Wake* too; `ravdice.py` alone leaves the box with the game's own lines.
- `giveobj.py`'s member counts from 0.
