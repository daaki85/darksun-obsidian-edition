# What to discover on the road to the Grey Isles

Design proposal for the [three playable maps](../../playtest/logs/2026-12-20-isles-crossing.md).
The message fix is playable. The encounters, searches and item moves below are
recommendations for review. They leave the main route open to any party.

## What the walk felt like

I took the high paths east and the low paths west. The Far Sands has
5,453 connected walkable squares, the Cliff 3,736 and the tunnel 3,240.
Those are four-way fills from the arrivals on the built grids. The
difference that matters in play is what makes you stop.

* **Far Sands.** The lookout offers a good view and the camp is easy
  to recognise. Both are scenery. Even the jars are dry. By day the
  entire map can pass without a single interaction.
* **Cliff.** By day there is no encounter at the wreck or on the high
  trail. On the first night crossing, entering columns 64–73, rows
  38–63 from either side brings four floaters. The encounter flag is
  set before they appear, so retreating doesn't call up another group.
* **Tunnel.** The longest quiet stretch is between the entrance and the
  lamps. The Old Watcher at (91,64) is the only new speaker. He tells
  how he sent the children ahead as the roof fell. The sign confirms
  that the east road is closed. Neither starts a boss fight.
  Laussa and the sage provide leads in their existing locations.

## The children and the collapse

The group of children and the Watcher's decision to send them ahead
were invented for [his Act 1 dialogue](../../obsidian-edition/grey-isles/areas/sl/collapsed-tunnel.json).
The footprints, voices and names suggested below are further ideas for
that story. They have yet to appear in play.

Three separate threads survive in the original Shattered Lands scripts.

* Laussa identifies her former tribe in GPL 78 at `0428h`. At
  `0667h–06B4h` she describes the collapsed tunnel between the merchants'
  isle and a cliff by the Silt Sea. She gives no account of who was
  inside when the roof fell.
* The sage in GPL 212 at `0DF7h–0E7Dh` says the Druid of the Grey Isles
  enchanted the Grey Scale for his newborn son. The mother took the
  child away and the Druid wore the Scale in his memory.
* Laussa speaks of Ssovan and his children in GPL 78 at `190Eh–1952h`.
  Ssovan talks about eggs and future hatchlings in GPL 160 at
  `1D46h–1E0Ah`.

I found no link between either family and the collapse. If we keep the
story close to the surviving clues, the Watcher can instead remember
the last crossing to the merchants' isle. The lamps could show which
way the road ran before it fell.

## A trail the party can follow

Give the player a question at the first fork. Why did the travellers
leave their tents and never come back for their gear?

| Place | What the player can do | What the player learns or finds |
|---|---|---|
| Far Sands lookout (42,17) | Examine a bearing cut into the obelisk. | The marks point to the two stones flanking the Cliff arch. From here the party can also spot the tents below. |
| Far Sands camp (35,69) | Search the packs and check the fire pit. | Find the crew's Hooded Lantern, a locker key and a warning about crossing at dusk. Make the pit a safe place to rest until daylight. |
| Cliff high trail (35,22) | Match the lookout marks against the stone. | See the wreck below and the way around the silt. A daylight party can investigate before deciding to risk a night crossing. |
| Cliff wreck (53,54) | Open the lashings and inspect the crates. | Recover the crew's weapon. Scratches show that someone dragged a lamp toward the arch. |
| Tunnel fork (25,64) | Examine the paving down the shorter side passage. | Small footprints go east. One adult set goes back toward the lamps. Remember the detail for the Watcher. |
| Broken hall (52,16) and Watcher (91,64) | Wake a lamp and ask the Watcher whose footsteps they were. | He recognises the trail of the children. Give a clue about the road beyond the fall. End with the mystery of where they went. |

Keep the optional clues independent. A player who misses the lookout
can still find the camp. Someone who walks straight to the Watcher
can still ask who he is and where the road leads. Keep the outward and
return paths different enough to reward exploring both.

## Class opportunities

Use the selected character on an object or in a conversation. A walk
trigger checks the first party member. Never silently test everyone
against the leader's skills.

| Character | Optional contribution | How the existing editor could handle it |
|---|---|---|
| Ranger | Read the tracks at the fork stones (23,43) and distinguish the crew's boot prints from the older trail. | Ranger class and a Wisdom check. Point out the camp without revealing its contents. |
| Druid | Recognise floater traces on the Cliff and warn the party about the hours of danger. | Druid class and Wisdom. Give time to turn back before column 64. |
| Thief | Open a jammed locker at the wreck quietly. | A real `if skill open locks` roll on use. A second route uses a key from the camp. Never consume the search on failure. |
| Psionicist | Hear the last thought held in a lamp. | A Psionicist-only interaction reveals the children's voices. No invented power roll or PSP cost. |
| Cleric | Recognise a guardian keeping a vow and offer to carry the children's names onward. | Cleric-only answer, with an optional Wisdom check for the vow's meaning. Leave the spirit peaceful. |
| Preserver | Read the order of the surviving Green Age markings and distinguish the lit route from a fallen gallery. | Preserver class and Intelligence. Reveal the same clue available by following the footprints. |

For a Ranger, stack `if class Ranger` and `if check WIS 0`. Zero
removes the minimum score. The d20 still has to come in at or under
Wisdom. These are class and ability checks. Only the lock example
uses a native skill roll. Use explicit choices before rolling so that
opening a menu repeatedly cannot reroll an answer. A failed roll
should leave a clue available by exploration. The [compiler](../../obsidian-edition/dsloader/areastory.py)
distinguishes the speaker, the character using an object and the party leader.

## Fights and rest

The [stock encounter scripts](stock-encounters.md) suggest a better
time to roll than waiting for the player to rest. The Elven Slavers
and Nazca Lines both roll as the area script runs.

* **Far Sands.** Try the Nazca Lines' 35% chance once on entry from
  either direction. Record the attempt even on a miss. Only leaving
  and returning should give another chance. Once a group appears,
  keep track of it across visits and retire the encounter on defeat.
  Pick a site off the arrivals, out of sight of the camp and clear of
  the safe route. Let a ranger spot tracks and avoid the group.
  No roll per step or on reload. Check the book entry, group size,
  treasure and area limits before choosing a foe.
* **Cliff.** Keep the existing four and telegraph them. No random
  reinforcements or loot on the bodies. The [creature ledger](../grey-isles-stats/README.md#act-1-on-the-sl-shore)
  lists nil treasure for floaters.
* **Tunnel.** Keep the Watcher as a witness. No random patrols and
  no Act 1 boss. A boss blocking a road that still cannot be opened
  would promise a reward the player cannot claim yet.

The [area rest policy](../../obsidian-edition/DEVELOPMENT-AREAS.md#area-rest-policy)
rolls when a party chooses an exposed rest. It needs a group already
placed on that map. A scenery fire alone provides no scripted rest.
The editor has no roaming encounter table to turn on for these maps.

## Which treasures to move

Try one equipment find and one weapon move in a fresh private campaign.
Keep the ordinary game and existing campaign saves out of the experiment.

| Proposed destination | Item and source | Reason |
|---|---|---|
| Far Sands camp, crate (34,70) | An extra [Hooded Lantern](../../obsidian-edition/ITEMS.md#carried-lights) and the skimmer locker key | Any party can light the tunnel with both hands free. Mark the key with the same sign as the wreck. A thief can pick the lock without visiting the camp first. |
| Cliff wreck, crate (56,53) | Windlash, the Bowyer's staff sling +1 | A ranged weapon fits a skimmer crew. A concrete reason to explore the wreck by day. Leave Dunesong at the Bowyer and in the Dessalia prizes. |
| Tunnel side chamber (47,79) | No third unique item | Leave a small supply cache and a clue for the Watcher. The guardian keeps his charge and the Grey's Scale chest piece stays for Act 2. |

Leave the lantern for sale at Melkor's, the Bowyer and the Armor
Merchant. Leave both sources of the Boots of Elvenkind alone, Kel's
buried chest and the Assalia prize. Make the lamp memory accessible
through the Watcher as well. Leave Mindshard on Maris, Stillwater in Chaya's apology
chest, the Warden's Plate pieces with their existing challenges and
the Tome of Understanding with Father Garyn. Those places already
give the items a story or a cost.

**Before moving anything**, check the [item catalogue](../../obsidian-edition/ITEMS.md#the-mods-new-items),
[world placements](../../obsidian-edition/dsloader/worldgear.py) and
[festival prizes](../../obsidian-edition/dsloader/festivals.py). The
Loader applies the world gifts before installing layouts. A gift's
name or picture number isn't necessarily a usable item object number.
Use the actual item record, including its effects, and honour the new
magic items switch. Remove the source copy only if all linked layouts
and their rewards build successfully. A rejected layout must leave
the original gift in place. Check a fresh game with the campaign off,
on, broken and removed. Previously visited shops and chests can be
stored in saves, so do not strip earned items or assume their original
containers are still untouched.
