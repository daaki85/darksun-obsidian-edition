# Class and kit information beside character creation

**Proposal for Daaki. Estimate 4–6 developer days after the inventory package.** Move the intact creation board to the left and use the right third of a 1920×1080 canvas for the highlighted choice. Use the game’s own lettering inside the information panel. The guest keeps keyboard focus and receives every click on the creation board. The information panel is read-only. With DS_WIDE=0 the original board fills the usual 4:3 area.

| Choice | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Fighter selected | [Board](../playtest/reviews/wide-screens/creation-sl-class.png) | [Board](../playtest/reviews/wide-screens/creation-rav-class.png) |
| Grove Warden, including its restrictions | [Board](../playtest/reviews/wide-screens/creation-sl-kit.png) | [Board](../playtest/reviews/wide-screens/creation-rav-kit.png) |
| Elf cleric/fighter and its Battle Dancer option | [Board](../playtest/reviews/wide-screens/creation-sl-multiclass.png) | [Board](../playtest/reviews/wide-screens/creation-rav-multiclass.png) |

The class boards use the two census playthroughs. The kit and multiclass boards use the creation rows from pairs 04 and 25 in the two-game kit sweep. These are proposed layouts. The shots preserve the games’ actual marks and portraits. [Sweep and capture order](../playtest/logs/2026-11-28-kits-both-games.md)

### One source for the panel and the manual

Use the creation class IDs, race and class fields from game.py and the group, full kit name and eligibility from kitpages.KITS and MULTI. The kit slot is an ordinal within a group. A value of one alone cannot identify a kit. Read benefits, hindrances and restrictions from the existing class and multiclass tables in KITS.md. Read class play style, prime abilities, minima, alignment, weapon and armour restrictions from PLAYER-GUIDE.md, selecting game-specific rows where provided. Read sphere and discipline descriptions from the corresponding manual sections. The mock-ups use text extracted from those files. [Kit groups](../obsidian-edition/dsloader/kitpages.py) · [Kit rules](../obsidian-edition/KITS.md) · [Class rules](../obsidian-edition/PLAYER-GUIDE.md)

Generate a versioned UTF-8 index during the Loader build. Give each entry a game, subject ID and stable manual anchor. Have the manual generator and the panel consume the same normalized fields where Markdown currently lacks stable anchors. Check every eligible race/class group against kitpages and assert that each rendered field equals the normalized manual field. Fail generation on a missing anchor. Never infer missing requirements from another class.

### Selection and timing

Inspect the live window list and focused control in creation windows 3011–3013 or 19503–19505, plus the helper’s kit pages 3026–3044 and sphere/discipline pages 3022/3023. Translate pointer hover using the drawn row’s hit region. Use the sheet far pointer at DS:119Ch or DS:1429h for committed race, classes and kit. Read the kit byte at +43h or +3Dh respectively. Re-evaluate group eligibility when race or classes change. In the recorded sequel test, removing the class cleared the kit and changed the active window. FFh means an open selection. [Creation and reset trace](../playtest/logs/2026-11-25-ravager-kit-choice.md)

Preview a hovered or keyboard-focused row on the next presentation. On pointer exit show the committed entry. Sheet bytes establish selection only after the game handles input. Keyboard focus and hovering must be measured separately from committed choices in both games. The one-presentation latency is a target pending a live measurement. On the desktop Loader the same index could drive an optional read-only tab during DOSBox play. Polling shared memory can show committed choices directly. Hover needs the current window/control and guest coordinates there too.

| Work | Days | Main risk |
|---|---:|---|
| Generate and validate shared text and game-specific qualifiers | 1–2 | Manual sections describe some rules in prose or across tables |
| Observe focus, hover, selection and no-kit transitions in both games | 1–2 | A click can replace the window or clear multiple choices |
| Draw and test both fonts, resolutions, long descriptions and keyboard paths | 2 | Long multiclass entries need paging without taking creation focus |

Allow another 1–2 days for the optional desktop Loader tab. The creation feature awaits Daaki’s approval of the [game-style board](2026-12-wide-panel-art.md).

### Earlier font layout studies

| Screen | Smooth | Pixel |
|---|---|---|
| Gerakis’s inventory | [Smooth](../playtest/reviews/wide-screens/inventory-sl-smooth.png) | [Pixel](../playtest/reviews/wide-screens/inventory-sl-pixel.png) |
| Ravager inventory | [Smooth](../playtest/reviews/wide-screens/inventory-rav-smooth.png) | [Pixel](../playtest/reviews/wide-screens/inventory-rav-pixel.png) |
| Five-reply conversation | [Smooth](../playtest/reviews/wide-screens/dialogue-smooth.png) | [Pixel](../playtest/reviews/wide-screens/dialogue-pixel.png) |

These earlier plates establish the layout. The selected art direction is documented in the [four game-style boards](2026-12-wide-panel-art.md). The plates share bounds. The pixel sample uses the BSD-licensed Spleen glyphs already in Recompiled. The smooth sample is the census serif. Both are review mock-ups.
