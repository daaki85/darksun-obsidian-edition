# Grey Isles art review

## Market and maze in DOSBox

Day on the left and 23:00 on the right, with no local lights.
The two masks use the maze bank. The forked mark uses the ruins bank.
The awnings use teal for fruit and red for pottery.

![Shattered Lands](live/sl-carvings.png)

![Wake of the Ravager](live/wr-carvings.png)

## Full banks

Each row shows the same scene at 09:00 and 00:00. The strip along its
foot contains every tile in catalogue order. Read from the top down for
the shore, Green Age tunnel, market, merchant house, tribe, Druid, ruins,
fear maze and giants. The last row has the captain, son, giant chief,
elder and ruler, then the cure, device, floater hide, Grey's Scale,
harpoon, relic, signet and staff.

These native-size sheets render the actual picture chunks on the new
floors with installed palettes. The night views use the mod's outdoor
midnight table, cycle exclusions and light tables, including the warm
torch and cool coin bands. The outdoor treatment is a contrast test.
An interior can receive the game’s warmer indoor tint. The editor
captures below show both layouts at 2×. For the separate DOSBox runs,
see the [play log and live captures](../../playtest/logs/2026-12-18-grey-isles-assets.md).

## Shattered Lands

![SL day and night](sl.png)

![Dirssa to ruler, walk, attack, hit and fall](sl.gif)

![Grey's Scale, hide, harpoon, staff and lit fixtures](sl-gear.gif)

[All chest layers at game size](sl-worn.png) · [Outfit order](roster.md)

![SL editor](sl-editor.png)

## Wake of the Ravager

![Wake day and night](wr.png)

![Dirssa to ruler, walk, attack, hit and fall](wr.gif)

![Grey's Scale, hide, harpoon, staff and lit fixtures](wr-gear.gif)

[All chest layers at game size](wr-worn.png) · [Outfit order](roster.md)

![Wake editor](wr-editor.png)

## Try the layouts

Open [SL](sl.json), [SL with installed Wake floors](sl-with-wake.json)
or [Wake](wr.json) in the area editor. The gallery starts at the top
left. The two SL files are alternatives for the same slot. These are
art tests with template placements cleared from the display area.
They have no story entrance. Leave them out of a campaign.

The gallery uses template 28 or 56 for headroom. The individual palette
checks below use the suggested SL templates and Wake 50. The two layouts
with Wake floors use installed tiles 138–150 from 51 and 240–246 from
65. The standalone bank stays usable without the other game.

## Budgets

A tile is 16 × 16. Each game has nine banks of twenty unique tiles.
A region can address 255 nonzero numbers. Repeated stamps share one
number. The installed SL gallery references 157, or 177 with Wake floors.
Wake references 169 and retains its stock zero chunk. Each tile bank
uses existing colours only, so the free palette requirement is zero
out of 256 entries. The counts below are distinct destination indices
used by all twenty tiles after mapping, excluding scenery and figures.

| Bank | SL source → slot | SL colours | Wake colours |
|---|---|---:|---:|
| Shore | 2 → 1 | 22 | 24 |
| Tunnel | 31 → 22 | 13 | 15 |
| Market | 9 → 19 | 22 | 27 |
| House | 9 → 36 | 21 | 21 |
| Tribe | 7 → 16 | 19 | 23 |
| Druid | 35 → 24 | 15 | 17 |
| Ruins | 6 → 37 | 13 | 12 |
| Maze | 6 → 12 | 17 | 16 |
| Giants | 35 → 25 | 12 | 15 |

The largest single scenery chunk is the lodge, 3,053 / 3,378 bytes
against SL BMP 1970 and 3,063 / 3,374 against Wake BMP 1005.
Both references are 64 × 64. The lodge is 64 × 55. The two SL pit
states together use 1,246 bytes against the 1,305 of two-frame BMP 989.
The states have separate picture numbers so either can be placed.
Only 8100, 8101 and 8102 light the map. The ruler uses the stock SL
giant comparison from the earlier figure review, 14,725 bytes walking
and 10,177 fighting. SL uses 12,083 and 8,199. Wake uses 11,985 and
8,121. Each change reuses one of the nine existing disguise banks.
These are encoded picture comparisons. The live 300-picture store
also depends on other placements, spells and the party.

The five faces are 32 × 32 before the installed Wake frame. Each icon
fits the 16 × 16 box. The [wearable layers](../../obsidian-edition/art/grey-isles/items/README.md)
are separate from item records. Each game has 2,332 transparent banks,
33,814 frames. Each group on the outfit sheet shows scale and hide by
day followed by the same pair at midnight. The weapons use the mod's
bone polearm and staff grips.

## Checks

The area, installation, startup and night test modules passed with
both installed games, a virtual Tk display, NASM and Unicorn. The
emulator checked all three lit cores in both helpers. The layout checks
read back the built regions and object files in temporary folders.
The editor was also used to select a tunnel tile and place a lit orb.
