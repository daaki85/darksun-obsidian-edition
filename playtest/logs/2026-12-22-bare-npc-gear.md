# Gear for people who had none, 2026-12-22

Both games in DOSBox, the Loader's patched copies of `claude/bare-npc-gear`. Autosave and quick save off.
Shattered Lands from `arena-celgor-user`, Wake of the Ravager from `ravager-roost`, moved by `startat.py`.

## Shattered Lands

`npcgear.py` after each arrival, and a picture of each:

| Who | Where (area, square) | Held | Worn |
| --- | --- | --- | --- |
| Wild muls, two | the arena's second trip | Bone Cahulaks, no clubs left | |
| Tari, the three gate guards | the high warren, 0x28 | Bone Axe | Leather Chest Armor |
| Zeefram | 0x2D (62, 94) | Metal Polearm | |
| Mirlon | the pens, 0x29 | Bone Short Sword | Leather Chest Armor |
| Trustee | the pens | Wooden Club | |
| Dinos | the pens | Bone Dagger | |
| Merzol's three gladiators | the pens (106, 53) | two Double Spears, one Trikal | Leather Chest Armor, bone arms |
| Demothi | 0x07 (105, 84) | Bone Short Sword | Leather Chest Armor |
| Rogue Shaman | 0x0F (26, 53) | Metal Galefang +2 | Leather Chest Armor |

Seref (0x1A) was not found on the map from a plain jump; his armour was checked in the Loader's copy of SEGOBJEX.GFF.

The wild muls' fight: THAC0 14, 1d6 less 1 for bone, plus their Strength. A hit on a man-sized member rolls the
tangle save: one made it, K'ratchek failed and lost the next turn. The half-giant Gerakis rolls none. Worked out
for one mul against AC 4: about 1.9 damage a round with the two clubs, 3.15 with the cahulaks.

- Walking from the arena's start to the muls, `stepfight.sh` stuck on the bone fence. Its gap is at x 504.

## Wake of the Ravager

- The Pyramid garden's five defilers carry the bone dagger (item type 126). It is in the pack until a fight starts,
  then in the right hand. Their figures show it standing and walking. In the fights played they cast spells and never
  stabbed, so the stabbing frames were only looked at on a sheet.
- The laboratory's thief guard is made by a script there (GPL 87) that was not played. Her object was written over the
  defilers' in the test copy and she fought in the garden: the bone short sword was in the right hand, and on her figure
  standing and walking. The party killed her before she swung.
- Her figure's fall and bow frames keep the colours of the figure it was made from (blue and purple). Older than this
  change, and left alone.
